import logging
import smtplib
import ssl
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path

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
    """Render a Handlebars template with the given context variables.

    Args:
        template_name: Name of the ``.hbs`` file without extension.
        context: Dictionary of variables available inside the template.

    Returns:
        The rendered HTML string.
    """
    template = _get_template(template_name)
    return template(context)


def send_email(
    to_email: str,
    subject: str,
    html_body: str,
) -> bool:
    """Send an HTML email via SMTP (Gmail App Password).

    Uses TLS on port 587 by default. Returns True on success, False on
    failure (errors are logged, never raised to the caller).

    Configuration is read from ``settings``:
    - ``smtp_host`` / ``smtp_port`` — SMTP server address and port.
    - ``smtp_user`` — the Gmail address used as sender.
    - ``smtp_password`` — Gmail App Password (16-char).
    """
    if not settings.smtp_user or not settings.smtp_password:
        logger.warning(
            'SMTP credentials not configured — skipping email to %s', to_email
        )
        return False

    message = MIMEMultipart('alternative')
    message['From'] = f'RedaNubo <{settings.smtp_user}>'
    message['To'] = to_email
    message['Subject'] = subject
    message.attach(MIMEText(html_body, 'html', 'utf-8'))

    try:
        context = ssl.create_default_context()
        if settings.cloudinary_disable_ssl_verify:
            context.check_hostname = False
            context.verify_mode = ssl.CERT_NONE
        with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=15) as server:
            server.ehlo()
            server.starttls(context=context)
            server.ehlo()
            server.login(settings.smtp_user, settings.smtp_password)
            server.sendmail(settings.smtp_user, to_email, message.as_string())
        logger.info('Email sent successfully to %s', to_email)
        return True
    except Exception:
        logger.exception('Failed to send email to %s', to_email)
        return False
