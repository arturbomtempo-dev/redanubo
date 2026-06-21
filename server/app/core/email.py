import logging
import smtplib
import ssl
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path

import httpx
from pybars import Compiler

from app.core.config import settings

logger = logging.getLogger(__name__)

TEMPLATES_DIR = Path(__file__).resolve().parent.parent / 'templates' / 'email'

_compiler = Compiler()
_template_cache: dict[str, object] = {}


def _get_template(template_name: str):
    """Load and compile a Handlebars template, caching the result.

    Templates live in ``app/templates/email/<template_name>.hbs``.
    """
    if template_name in _template_cache:
        return _template_cache[template_name]

    template_path = TEMPLATES_DIR / f'{template_name}.hbs'
    if not template_path.exists():
        raise FileNotFoundError(f'Email template not found: {template_path}')

    source = template_path.read_text(encoding='utf-8')
    compiled = _compiler.compile(source)
    _template_cache[template_name] = compiled
    return compiled


def render_template(template_name: str, context: dict) -> str:
    """Render a Handlebars template with the given context variables."""
    template = _get_template(template_name)
    return template(context)


def _send_via_brevo(to_email: str, subject: str, html_body: str) -> bool:
    """Send email via Brevo HTTP API (works on Render free tier)."""
    response = httpx.post(
        'https://api.brevo.com/v3/smtp/email',
        headers={
            'api-key': settings.brevo_api_key,
            'Content-Type': 'application/json',
        },
        json={
            'sender': {'name': 'RedaNubo', 'email': settings.smtp_user},
            'to': [{'email': to_email}],
            'subject': subject,
            'htmlContent': html_body,
        },
        timeout=30,
    )
    if response.status_code not in (200, 201):
        logger.error(
            'Brevo API error %s sending to %s: %s',
            response.status_code,
            to_email,
            response.text,
        )
        return False
    return True


def _send_via_smtp(to_email: str, subject: str, html_body: str) -> bool:
    """Send email via SMTP (only works on paid hosting or local dev)."""
    message = MIMEMultipart('alternative')
    message['From'] = f'RedaNubo <{settings.smtp_user}>'
    message['To'] = to_email
    message['Subject'] = subject
    message.attach(MIMEText(html_body, 'html', 'utf-8'))

    context = ssl.create_default_context()
    with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=15) as server:
        server.ehlo()
        server.starttls(context=context)
        server.ehlo()
        server.login(settings.smtp_user, settings.smtp_password)
        server.sendmail(settings.smtp_user, to_email, message.as_string())
    return True


def send_email(
    to_email: str,
    subject: str,
    html_body: str,
) -> bool:
    """Send an HTML email.

    Uses Brevo HTTP API when ``BREVO_API_KEY`` is set (works on any hosting,
    including Render free tier). Falls back to SMTP for local development.

    Returns True on success, False on failure (errors are logged, never raised).
    """
    if not settings.smtp_user:
        logger.warning(
            'SMTP_USER not configured — skipping email to %s', to_email
        )
        return False

    try:
        if settings.brevo_api_key:
            return _send_via_brevo(to_email, subject, html_body)

        if not settings.smtp_password:
            logger.warning(
                'No email backend configured (BREVO_API_KEY or SMTP_PASSWORD) '
                '— skipping email to %s',
                to_email,
            )
            return False

        result = _send_via_smtp(to_email, subject, html_body)
        logger.info('Email sent successfully to %s', to_email)
        return result
    except Exception:
        logger.exception('Failed to send email to %s', to_email)
        return False
