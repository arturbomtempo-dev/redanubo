import logging
from datetime import datetime
from threading import Thread

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.email import render_template, send_email
from app.db.session import SessionLocal
from app.models.essay import Essay
from app.models.enums import EssayStatus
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
