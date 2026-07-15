import logging
import secrets
from datetime import timedelta

from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from .logging import log_task_error

logger = logging.getLogger(__name__)


@shared_task(
    name="users.tasks.send_activation_email",
    bind=True,
    max_retries=3,
    default_retry_delay=30,
)
def send_activation_email(self, email: str, activation_link: str) -> None:
    """
    Email sending fully decoupled from the view.
    Exponential backoff: 30s -> 60s -> 120s.
    Never blocks or exposes errors to the client.
    """
    try:
        send_mail(
            subject="Activate your account",
            message=(
                "Click the link below to activate your account "
                "(valid for 1 hour):\n\n"
                f"{activation_link}"
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[email],
            fail_silently=False,
        )
        logger.info(
            "send_activation_email: sent to domain=%s",
            email.split("@")[-1],
        )
    except Exception as exc:
        log_task_error("send_activation_email", exc)
        raise self.retry(exc=exc, countdown=30 * (2 ** self.request.retries))


@shared_task(
    name="users.tasks.cleanup_pending_users",
    bind=True,
    max_retries=3,
    default_retry_delay=60,
)
def cleanup_pending_users(self) -> dict:
    """
    Periodic cleanup of expired PendingUser records.
    Query optimized by the index on created_at.
    Fully decoupled from requests.
    """
    from users.models import PendingUser

    try:
        timeout = getattr(settings, "ACTIVATION_TIMEOUT_SECONDS", 3600)
        cutoff = timezone.now() - timedelta(seconds=timeout)

        deleted, _ = PendingUser.objects.filter(created_at__lt=cutoff).delete()
        logger.info("cleanup_pending_users: %d record(s) deleted", deleted)
        return {"deleted": deleted}

    except Exception as exc:
        log_task_error("cleanup_pending_users", exc)
        raise self.retry(exc=exc)


@shared_task(
    name="users.tasks.send_email_change_code",
    bind=True,
    max_retries=3,
    default_retry_delay=30,
)
def send_email_change_code(self, user_id: int, new_email: str) -> None:
    """
    Generates an EmailChangeCode and sends the verification token
    to the user's new email address.
    Exponential backoff: 30s -> 60s -> 120s.
    Never blocks or exposes errors to the client.
    """
    from django.contrib.auth import get_user_model

    from .models import EmailChangeCode

    User = get_user_model()

    try:
        user = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        logger.error("send_email_change_code: user_id=%s not found", user_id)
        return

    EmailChangeCode.objects.filter(user=user).delete()

    token = str(secrets.randbelow(900000) + 100000)
    EmailChangeCode.objects.create(user=user, email=new_email, token=token)

    timeout_minutes = getattr(settings, "EMAIL_CHANGE_TIMEOUT_SECONDS", 3600) // 60
    context = {
        "user": user,
        "token": token,
        "new_email": new_email,
        "timeout_minutes": timeout_minutes,
        "site_name": getattr(settings, "SITE_NAME", "My Site"),
    }

    try:
        html_message = render_to_string("emails/email_change_code.html", context)
        plain_message = render_to_string("emails/email_change_code.txt", context)
    except Exception:
        plain_message = (
            f"Hi {user.get_full_name() or user.username},\n\n"
            f"Your verification code is: {token}\n\n"
            f"It expires in {timeout_minutes} minutes.\n"
        )
        html_message = None

    try:
        send_mail(
            subject=str(_("Confirm your new email address")),
            message=plain_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[new_email],
            html_message=html_message,
            fail_silently=False,
        )
        logger.info(
            "send_email_change_code: sent to domain=%s for user_id=%s",
            new_email.split("@")[-1],
            user_id,
        )
    except Exception as exc:
        log_task_error("send_email_change_code", exc)
        raise self.retry(exc=exc, countdown=30 * (2 ** self.request.retries))