import logging

from django import forms
from django.conf import settings
from django.contrib.auth import get_user_model, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.hashers import make_password
from django.db import IntegrityError, transaction
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from django.views.decorators.http import require_http_methods, require_POST, require_GET

from django_ratelimit.decorators import ratelimit

from .models import EmailChangeCode, PendingUser

from .forms.change_bio import ChangeBioForm
from .forms.change_email import ChangeEmailForm
from .forms.change_name import ChangeNameForm
from .forms.change_password import ChangePasswordForm
from .forms.change_profile_photo import ChangeProfilePhotoForm
from .forms.delete_account import DeleteAccountForm
from .forms.deactivate_account import DeactivateAccountForm
from .forms.login import LoginForm
from .forms.register import Register

from .logging import (
    log_activation_attempt,
    log_activation_failure,
    log_activation_success,
    log_register_attempt,
    log_register_success,
    log_resend_attempt,
    log_resend_success,
)

from .tasks import send_activation_email, send_email_change_code
from .utilities import build_activation_link
from django_dev_toolkit.decorators import no_session_required

from django_dev_toolkit.renderers import MessageRenderer

User = get_user_model()
logger = logging.getLogger(__name__)

@no_session_required
#@ratelimit(key="post:email", rate="3/h", method="POST", block=True)
#@ratelimit(key="ip",         rate="3/h", method="POST", block=True)
def login_view(request):
    form = LoginForm(request.POST or None, request=request)

    if request.method == "POST" and form.is_valid():
        form.save()  
        return redirect(settings.LOGIN_REDIRECT_URL)

    return render(request, "account/login.html", {
        "form": form
    })

@no_session_required
@ratelimit(key="ip", rate="5/h", method="POST", block=True)
def register_view(request):
    form = Register(request.POST or None)
    if request.method == "POST":
        log_register_attempt(request, request.POST.get("email", ""))

        if not form.is_valid():
            return render(request, "account/register.html", {"form": form})

        email     = form.cleaned_data["email"]
        raw_token = PendingUser.generate_token()

        pending = PendingUser.objects.create(
            email=email,
            first_name=form.cleaned_data["first_name"],
            last_name=form.cleaned_data["last_name"],
            password=make_password(form.cleaned_data["password1"]),
            token_hash=PendingUser.hash_token(raw_token),
        )


        link = build_activation_link(request, raw_token)
        send_activation_email.delay(pending.email, link)

        log_register_success(request, email)

        return render(request, "account/register_success.html", {"email": email})
    else:
        return render(request, "account/register.html", {"form": form})

@no_session_required
@ratelimit(key="ip", rate="5/h", method="GET", block=True)
def activate_view(request, token: str):
    token_prefix = token[:8]
    log_activation_attempt(request, token_prefix)

    try:
        with transaction.atomic():
            token_hash = PendingUser.hash_token(token)

            try:
                pending = (
                    PendingUser.objects
                    .select_for_update()
                    .get(token_hash=token_hash)
                )
            except PendingUser.DoesNotExist:
                log_activation_failure(request, "token_not_found", token_prefix)
                return JsonResponse(
                    {"error": _("The link is not valid or has already been used.")},
                    status=400,
                )  
            if not PendingUser.verify_token(token, pending.token_hash):
                log_activation_failure(request, "token_mismatch", token_prefix)
                return JsonResponse(
                    {"error": _("The link is not valid or has already been used.")},
                    status=400,
                )  

            if pending.is_expired():
                pending.delete()
                log_activation_failure(request, "token_expired", token_prefix)
                return JsonResponse(
                    {"error": _("The link is not valid or has already been used.")},
                    status=400,
                )
            if User.objects.filter(email=pending.email).exists():
                pending.delete()
                log_activation_failure(request, "email_collision", token_prefix)
                return JsonResponse(
                    {"error": _("The link is not valid or has already been used.")},
                    status=400,
                )
            user = User.objects.create(
                email=pending.email,
                password=pending.password,
                first_name=pending.first_name,
                last_name=pending.last_name,
                is_active=True,
            )
            pending.delete()

    except IntegrityError:
        logger.warning(
            "activation_race_condition | token_prefix=%s", token_prefix
        )
        return JsonResponse(
            {"error": _("The link is not valid or has already been used.")},
            status=400,
        )  


    log_activation_success(request, user.email)
    login(request, user)
    return JsonResponse({"success": "Tu cuenta ha sido activada correctamente."})


@no_session_required
@ratelimit(key="post:email", rate="3/h", method="POST", block=True)
@ratelimit(key="ip",         rate="3/h", method="POST", block=True)
def resend_activation_view(request):
    if request.method != "POST":
        return JsonResponse({"error": "Método no permitido"}, status=405)

    log_resend_attempt(request)

    email = request.POST.get("email", "").lower().strip()

    if email:
        try:
            pending = PendingUser.objects.get(email=email)

            raw_token = PendingUser.generate_token()
            PendingUser.objects.filter(pk=pending.pk).update(
                token_hash=PendingUser.hash_token(raw_token),
                created_at=timezone.now(),
            )

            link = build_activation_link(request, raw_token)
            send_activation_email.delay(email, link)

            log_resend_success(request, email)

        except PendingUser.DoesNotExist:
            pass
        except Exception:
            logger.exception(
                "resend_error | email_domain=%s", email.split("@")[-1]
            )

    return JsonResponse(
        {"success": "En breve recibirás instrucciones para completar tu registro."}
    )


@login_required
def profile_view(request):
    context = {
        'default_profile_image_url': settings.DEFAULT_PROFILE_IMAGE_URL,
    }
    if request.user.profile_image:
        context['current_profile_image_url'] = request.user.profile_image.url
    return render(request, "account/profile.html", context)


@login_required
@require_POST
def change_profile_image(request):
    form = ChangeProfilePhotoForm(request.POST, request.FILES, user=request.user)
    
    if not form.is_valid():
        return JsonResponse({'error': MessageRenderer('error', form.errors).render()}, status=400)

    try:
        form.save()
    except forms.ValidationError:
        return JsonResponse({'error': MessageRenderer('error', 'Error al guardar la imagen.').render()}, status=500)
    
    profile_image = getattr(request.user, "profile_image", None)
   


    return JsonResponse({'profile_image_url':  profile_image.url if profile_image and profile_image.name else None}, status=200)


@login_required
@require_http_methods(["DELETE"])
def delete_profile_image(request):
    if request.user.profile_image:
        request.user.profile_image.delete(save=True)
    else:
        return JsonResponse({'error': MessageRenderer('error', 'No tienes una foto de perfil para eliminar.').render()}, status=400)
    return JsonResponse({}, status=200)

#TODO: Arreglar esto, no funciona el form ni el endpoint
@login_required
@require_POST
def update_profile_image_privacy(request):
    form = ChangeProfilePhotoPrivacyForm(request.POST, user=request.user)
    
    if not form.is_valid():
        errors = form.errors.as_json()
        return JsonResponse({"error": MessageRenderer('error', "No se pudo actualizar la privacidad de la imagen.").render()}, status=400)

    privacy = form.cleaned_data.get('privacy')
    form.save()

    return JsonResponse({
        "message": "Privacidad actualizada correctamente.",
        "privacy": privacy
    })


@login_required
@require_POST
def change_name_view(request):
    form = ChangeNameForm(request.POST, user=request.user)
    if not form.is_valid():
        return JsonResponse({
            'error': MessageRenderer('error', form.errors).render()
        }, status=400)
    form.save()
    return JsonResponse({
        'first_name': request.user.first_name,
        'last_name': request.user.last_name,
    })


@login_required
@require_POST
def change_bio_view(request):
    form = ChangeBioForm(request.POST, user=request.user)
    
    if not form.is_valid():
        return JsonResponse({'error': MessageRenderer('error', form.errors).render()}, status=400)

    form.save()


    return JsonResponse({"bio": request.user.bio}, status=200)

@login_required
@require_POST
def delete_bio_view(request):
    try:
        request.user.bio = ""
        request.user.save()
    except Exception as e:
        logger.exception("Error al eliminar la biografía del usuario %s: %s", request.user.id, str(e))
        return JsonResponse({'error': MessageRenderer('error', {'bio': ['Ocurrió un error al eliminar la biografía.']}).render()}, status=500)
    
    return JsonResponse({}, status=200)


@login_required
def logout_view(request):
    logout(request)
    return redirect('users:login') 



#TODO
@require_POST
@no_session_required
def recover_password_view(request):
    pass


#TODO
def change_password_view(request):
    pass



# TODO
def resend_verification_email(request):
    pass

# TODO
def reset_password_view(request):
    pass

@login_required
@require_POST
def change_email_view(request):
    """
        Receive the new email, validate the form, and queue the Celery task
        which generates the token and sends the verification code.
    """
    form = ChangeEmailForm(request.POST, user=request.user)
 
    if not form.is_valid():
        return JsonResponse({"error": MessageRenderer('error', form.errors).render()}, status=400)
 
    new_email = form.cleaned_data["email"]
 
    send_email_change_code.delay(
        user_id=request.user.pk,
        new_email=new_email,
    )
 
    return JsonResponse({
        "message": MessageRenderer('success', "Se envió un código de verificación de 6 dígitos a tu nuevo correo electrónico.").render()
    },status=202)
 

# TODO
def resend_email_verification_code_view(request):
    pass


@login_required
@require_POST
def verify_new_email_view(request):
    """
    Recibe el token enviado por email, lo valida y actualiza
    el correo electrónico del usuario si es correcto y no ha expirado.
    """
    token = request.POST.get("token", "").strip()
 
    if not token:
        return JsonResponse({"error": "El token es requerido."}, status=400)
 
    try:
        code = EmailChangeCode.objects.select_related("user").get(
            token=token,
            user=request.user,
        )
    except EmailChangeCode.DoesNotExist:
        return JsonResponse({"error": "Token inválido."}, status=400)
 
    if code.is_expired():
        code.delete()
        return JsonResponse(
            {"error": "El token ha expirado. Solicita un nuevo código."},
            status=400,
        )
 
    new_email = code.email
 
    request.user.email = new_email
    request.user.save(update_fields=["email"])
 
    code.delete()
 
    logger.info(
        "Usuario %s cambió su email a %s.",
        request.user.pk,
        new_email,
    )
 
    return JsonResponse(
        {
            "message": "Correo electrónico actualizado correctamente.",
            "email": new_email,
        }
    )

@login_required
@require_GET
def check_email_change_status_view(request):
    try:
        code = EmailChangeCode.objects.get(user=request.user)
        if code.is_expired():
            code.delete()
            return JsonResponse({"pending": False})
        elapsed = (timezone.now() - code.created_at).total_seconds()
        resend_cooldown = 60
        seconds_until_resend = max(0, int(resend_cooldown - elapsed))
        return JsonResponse({
            "pending": True,
            "new_email": code.email,
            "seconds_until_resend": seconds_until_resend,
        })
    except EmailChangeCode.DoesNotExist:
        return JsonResponse({"pending": False})


@login_required
@require_POST
def cancel_email_change_view(request):
    deleted, _ = EmailChangeCode.objects.filter(user=request.user).delete()
    if deleted:
        return JsonResponse({"success": True})
    return JsonResponse({"success": False, "error": "No había cambio pendiente."}, status=404)
 

@require_POST
@ratelimit(key="ip", rate="3/h", method="POST", block=True)
def delete_account_view(request):
    form = DeleteAccountForm(request.POST, user=request.user)
    if form.is_valid():
        form.save()
        logout(request)
        return JsonResponse({'redirect_url': settings.INDEX_URL})
    return JsonResponse({'errors': form.errors}, status=400)

@login_required
@require_POST
def deactivate_account_view(request):
    form = DeactivateAccountForm(request.POST, user=request.user)
    
    if not form.is_valid():
        errors = form.errors.as_json()
        return JsonResponse({"error": "Validación fallida", "details": errors}, status=400)

    form.save()

    return JsonResponse({
        "message": "Cuenta desactivada correctamente."
    })
