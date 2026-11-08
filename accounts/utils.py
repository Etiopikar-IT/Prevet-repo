import logging
import secrets
import string

from django.conf import settings
from django.core.mail import send_mail
from django.template.loader import render_to_string

logger = logging.getLogger(__name__)


def generate_strong_password(length: int = 14) -> str:
    if length < 12:
        length = 12
    alphabet = string.ascii_letters + string.digits
    specials = "!@#$%^&*()-_=+"
    while True:
        candidate = "".join(
            secrets.choice(alphabet) for _ in range(length - 2)
        )
        candidate += secrets.choice(specials)
        candidate += secrets.choice(string.digits)
        if (
            any(c.islower() for c in candidate)
            and any(c.isupper() for c in candidate)
            and any(c.isdigit() for c in candidate)
        ):
            return candidate


def send_talent_pool_credentials_email(
    *, to_email: str, full_name: str, password: str
) -> bool:
    from_email = getattr(settings, "DEFAULT_FROM_EMAIL", None)
    backend = getattr(settings, "EMAIL_BACKEND", "")

    if not from_email:
        logger.error(
            "[email] FAILED to %s — DEFAULT_FROM_EMAIL not set", to_email
        )
        return False

    if "console" in backend:
        logger.warning(
            "[email] SKIPPED to %s — EMAIL_BACKEND is console; "
            "switch to smtp.EmailBackend to send for real",
            to_email,
        )
        return False

    login_url = getattr(
        settings, "PUBLIC_LOGIN_URL", "http://localhost:5173/login"
    )
    company_name = getattr(settings, "COMPANY_NAME", "Pre-Vet")

    subject = f"Your {company_name} talent pool account"
    context = {
        "full_name": full_name or "there",
        "email": to_email,
        "password": password,
        "login_url": login_url,
        "company_name": company_name,
    }

    try:
        text_body = render_to_string(
            "accounts/emails/talent_pool_credentials.txt", context
        )
    except Exception:
        text_body = (
            f"Hi {context['full_name']},\n\n"
            f"Thanks for joining the {company_name} talent pool.\n\n"
            f"Email: {to_email}\nPassword: {password}\n"
            f"Log in: {login_url}\n\n"
            f"— The {company_name} team"
        )

    logger.info(
        "[email] SENDING '%s' from=%s to=%s", subject, from_email, to_email
    )

    try:
        sent = send_mail(
            subject=subject,
            message=text_body,
            from_email=from_email,
            recipient_list=[to_email],
            fail_silently=False,
        )
    except Exception:
        logger.exception(
            "[email] FAILED to send to %s via %s", to_email, backend
        )
        return False

    if sent == 1:
        logger.info("[email] SENT to %s via %s", to_email, backend)
        return True

    logger.warning(
        "[email] NOT SENT to %s — send_mail returned %s", to_email, sent
    )
    return False