import logging

security_logger = logging.getLogger("users.security")
app_logger      = logging.getLogger("users.app")


def _get_ip(request) -> str:
    """Extrae la IP real considerando proxies con X-Forwarded-For."""
    x_forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    if x_forwarded:
        return x_forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR", "unknown")


def log_register_attempt(request, email: str) -> None:
    app_logger.info(
        "register_attempt | ip=%s email_domain=%s",
        _get_ip(request),
        email.split("@")[-1],
    )


def log_register_success(request, email: str) -> None:
    app_logger.info(
        "register_success | ip=%s email_domain=%s",
        _get_ip(request),
        email.split("@")[-1],
    )


def log_activation_attempt(request, token_prefix: str) -> None:
    """token_prefix: solo los primeros 8 chars — suficiente para correlacionar logs."""
    security_logger.info(
        "activation_attempt | ip=%s token_prefix=%s",
        _get_ip(request),
        token_prefix,
    )


def log_activation_success(request, email: str) -> None:
    app_logger.info(
        "activation_success | ip=%s email_domain=%s",
        _get_ip(request),
        email.split("@")[-1],
    )


def log_activation_failure(request, reason: str, token_prefix: str) -> None:
    security_logger.warning(
        "activation_failure | ip=%s reason=%s token_prefix=%s",
        _get_ip(request),
        reason,
        token_prefix,
    )


def log_resend_attempt(request) -> None:
    security_logger.info(
        "resend_attempt | ip=%s",
        _get_ip(request),
    )


def log_resend_success(request, email: str) -> None:
    app_logger.info(
        "resend_success | ip=%s email_domain=%s",
        _get_ip(request),
        email.split("@")[-1],
    )


def log_task_error(task_name: str, exc: Exception) -> None:
    app_logger.error(
        "task_error | task=%s error=%s",
        task_name,
        type(exc).__name__,
    )
