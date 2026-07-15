from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static

app_name = 'users'

urlpatterns = [
    path("registro/", views.register_view, name="register"),
    path("registro/activate/<str:token>/", views.activate_view, name="activate"),
    path("registro/reenviar-activacion/", views.resend_activation_view, name="resend_activation"),
    path("registro/iniciar-sesion/", views.login_view, name="login"),
    path("registro/recuperar-contraseña/", views.recover_password_view, name="recover_password"),


    path("perfil/", views.profile_view, name="profile"),
    path("perfil/nombre/cambiar/", views.change_name_view, name="change_name"),
    path("perfil/email/cambiar/", views.change_email_view, name="change_email"),
    path("perfil/email/reenviar-codigo/", views.resend_email_verification_code_view, name="resend_email_verification_code"),
    path("perfil/email/verificar-nuevo/", views.verify_new_email_view, name="verify_new_email"),
    path("perfil/verificar-cambio-email/", views.check_email_change_status_view, name="check_email_change_status"),
    path("perfil/cancelar-cambio-email/", views.cancel_email_change_view, name="cancel_email_change"),
    path("perfil/restablecer-contraseña/", views.reset_password_view, name="reset_password"),
    path("perfil/contraseña/cambiar/", views.change_password_view, name="change_password"),
    path("perfil/bio/cambiar/", views.change_bio_view, name="change_bio"),
    path("perfil/bio/eliminar/", views.delete_bio_view, name="delete_bio"),
    path("perfil/imagen/actualizar/", views.change_profile_image, name="change_profile_image"),
    path("perfil/imagen/eliminar/", views.delete_profile_image, name="delete_profile_image"),
    path("perfil/imagen/privacidad/", views.update_profile_image_privacy, name="update_profile_image_privacy"),
    
    path("peligroso/salir/", views.logout_view, name="logout"),
    path("peligroso/desactivar/", views.deactivate_account_view, name="deactivate_account"),
    path("peligroso/eliminar/", views.delete_account_view, name="delete_account"),
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)