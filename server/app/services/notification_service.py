import logging
from datetime import UTC, datetime
from threading import Thread
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.email import render_template, send_email
from app.core.jwt import create_magic_link_token
from app.db.session import SessionLocal
from app.exceptions.base import NotFoundError
from app.models.enums import EssayStatus, UserRole
from app.models.essay import Essay
from app.models.user import User

logger = logging.getLogger(__name__)


def _send_release_emails_background(
    theme_id: str,
    theme_title: str,
    released_at: datetime,
) -> None:
    """Background task that sends release notification emails.

    Opens its own database session so the calling request can return
    immediately without waiting for SMTP round-trips.
    """
    db = SessionLocal()
    try:
        newly_released_essays = (
            db.query(Essay, User)
            .join(User, Essay.user_id == User.id)
            .filter(
                Essay.theme_id == theme_id,
                Essay.status == EssayStatus.CORRECTED,
                Essay.results_released_at == released_at,
                Essay.email_notified_at.is_(None),
            )
            .all()
        )

        if not newly_released_essays:
            logger.info('No new students to notify for theme %s', theme_id)
            return

        frontend_base = settings.cors_allowed_origins.split(',')[0].strip()
        sent_count = 0

        for essay, student in newly_released_essays:
            correction_url = (
                f'{frontend_base}/aluno/redacao/correcao?essayId={essay.id}'
            )

            html_body = render_template(
                'results_released',
                {
                    'student_name': student.name.split()[0],
                    'theme_title': theme_title,
                    'submitted_at': essay.submitted_at.strftime('%d/%m/%Y às %H:%M'),
                    'correction_url': correction_url,
                },
            )

            success = send_email(
                to_email=student.email,
                subject=f'Resultado disponível: {theme_title}',
                html_body=html_body,
            )

            if success:
                essay.email_notified_at = released_at
                sent_count += 1

        db.commit()
        logger.info('Notified %d student(s) for theme "%s"', sent_count, theme_title)
    except Exception:
        logger.exception('Error sending release notifications for theme %s', theme_id)
    finally:
        db.close()


class NotificationService:
    """Service responsible for sending email notifications.

    This service is designed to be reusable across features. Each public
    method corresponds to a specific notification use-case and encapsulates
    the template rendering, recipient resolution, and sending logic.

    Email sending runs in a background thread so it never blocks the
    HTTP response to the caller.
    """

    def __init__(self, db: Session):
        self.db = db

    def notify_results_released(
        self,
        theme_id: str,
        theme_title: str,
        released_at: datetime,
    ) -> None:
        """Dispatch release notification emails in a background thread.

        Only notifies students whose essays:
        - belong to the given theme,
        - have status CORRECTED,
        - have ``results_released_at`` equal to ``released_at`` (just stamped),
        - have ``email_notified_at`` still NULL (never notified).

        This guarantees idempotency: re-releasing already-released essays
        won't trigger duplicate emails.
        """
        thread = Thread(
            target=_send_release_emails_background,
            args=(theme_id, theme_title, released_at),
            daemon=True,
        )
        thread.start()

    def broadcast_testimonial_request(self) -> dict:
        """Send a testimonial request email to alumni who haven't been notified yet.

        Only targets alumni with ``testimonial_request_sent_at`` still NULL,
        guaranteeing idempotency: re-running won't email alumni who already
        received the request. After a successful send the field is stamped with
        the current UTC timestamp and persisted.
        """
        subject = 'Compartilhe sua história com a RedaNubo 🎓'
        message = (
            'Esperamos que você esteja bem!\n\n'
            'Sua jornada na RedaNubo foi especial para nós, e gostaríamos muito '
            'de ouvir sobre ela.\n\n'
            'Você poderia dedicar alguns minutos para compartilhar seu depoimento? '
            'Sua experiência pode inspirar e motivar novos alunos que estão '
            'começando essa mesma trajetória.\n\n'
            'Clique no botão abaixo para acessar a área de ex-alunos e registrar '
            'seu depoimento. É rápido e faz toda a diferença!\n\n'
            'Obrigado por fazer parte dessa comunidade.'
        )

        alumni = (
            self.db.query(User)
            .filter(
                User.role == UserRole.ALUMNI,
                User.testimonial_request_sent_at.is_(None),
            )
            .all()
        )
        total = len(alumni)

        if total == 0:
            return {'sent': 0, 'total': 0}

        frontend_base = settings.cors_allowed_origins.split(',')[0].strip()
        sent_count = 0
        now = datetime.now(UTC)

        for alumnus in alumni:
            html_body = self._build_testimonial_email_body(
                alumnus, message, frontend_base
            )
            success = send_email(
                to_email=alumnus.email,
                subject=subject,
                html_body=html_body,
            )
            if success:
                alumnus.testimonial_request_sent_at = now
                sent_count += 1

        self.db.commit()

        logger.info(
            'Alumni broadcast: sent %d/%d testimonial request emails.',
            sent_count,
            total,
        )
        return {'sent': sent_count, 'total': total}

    def send_testimonial_request_to_single_alumni(self, user_id: UUID) -> dict:
        """Send a testimonial request email to a single alumni.

        Stamps ``testimonial_request_sent_at`` after a successful send.
        Raises ``NotFoundError`` if the user doesn't exist or isn't an alumni.
        """
        alumnus = (
            self.db.query(User)
            .filter(User.id == user_id, User.role == UserRole.ALUMNI)
            .first()
        )

        if not alumnus:
            raise NotFoundError('Alumni not found')

        subject = 'Compartilhe sua história com a RedaNubo 🎓'
        message = (
            'Esperamos que você esteja bem!\n\n'
            'Sua jornada na RedaNubo foi especial para nós, e gostaríamos muito '
            'de ouvir sobre ela.\n\n'
            'Você poderia dedicar alguns minutos para compartilhar seu depoimento? '
            'Sua experiência pode inspirar e motivar novos alunos que estão '
            'começando essa mesma trajetória.\n\n'
            'Clique no botão abaixo para acessar a área de ex-alunos e registrar '
            'seu depoimento. É rápido e faz toda a diferença!\n\n'
            'Obrigado por fazer parte dessa comunidade.'
        )

        frontend_base = settings.cors_allowed_origins.split(',')[0].strip()
        html_body = self._build_testimonial_email_body(alumnus, message, frontend_base)

        success = send_email(
            to_email=alumnus.email,
            subject=subject,
            html_body=html_body,
        )

        if success:
            alumnus.testimonial_request_sent_at = datetime.now(UTC)
            self.db.commit()

        logger.info(
            'Single alumni notify: sent=%s to user %s',
            success,
            user_id,
        )
        return {'sent': 1 if success else 0, 'total': 1}

    def _build_testimonial_email_body(
        self,
        alumnus: User,
        message: str,
        frontend_base: str,
    ) -> str:
        """Render the testimonial request HTML email for a given alumni."""
        magic_token = create_magic_link_token(str(alumnus.id), alumnus.role)
        testimonial_url = f'{frontend_base}/magic-link?token={magic_token}'
        return render_template(
            'alumni_testimonial_request',
            {
                'alumni_name': alumnus.name.split()[0],
                'custom_message': message,
                'testimonial_url': testimonial_url,
            },
        )
