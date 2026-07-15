from django import forms
from django.utils.translation import gettext_lazy as _
from django.contrib.auth import authenticate, login

class LoginForm(forms.Form):
    login = forms.EmailField(label=_("Correo Electrónico"))
    password = forms.CharField(label=_("Contraseña"), widget=forms.PasswordInput)
    remember = forms.BooleanField(required=False, label=_("Recuérdame"))

    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop("request", None) 
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned_data = super().clean()
        login_field = cleaned_data.get("login")
        password = cleaned_data.get("password")

        if login_field and password:
            user = authenticate(
                self.request,
                username=login_field,
                password=password
            )

            if not user:
                raise forms.ValidationError(_("Credenciales inválidas"))

            self.user = user

        return cleaned_data

    def save(self):
        """Hace el login del usuario"""
        if not hasattr(self, "user"):
            return None

        login(self.request, self.user)

        if not self.cleaned_data.get("remember"):
            self.request.session.set_expiry(0)
        else:
            from django.conf import settings
            self.request.session.set_expiry(settings.SESSION_COOKIE_AGE)

        return self.user