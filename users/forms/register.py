from django import forms
from django.utils.translation import gettext_lazy as _
from django.contrib.auth import get_user_model

User = get_user_model()


class Register(forms.Form):
    email      = forms.EmailField(label=_("Correo electrónico"))
    first_name = forms.CharField(label=_("Nombre"),             max_length=150)
    last_name  = forms.CharField(label=_("Apellido"),           max_length=150)
    password1  = forms.CharField(label=_("Contraseña"),          widget=forms.PasswordInput)
    password2  = forms.CharField(label=_("Confirmar contraseña"), widget=forms.PasswordInput)

    def clean_email(self):
        email = self.cleaned_data["email"].lower().strip()
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError(_("Este correo ya está registrado"))
        return email
    
    def clean_first_name(self):
        first_name = self.cleaned_data["first_name"].strip()
        if len(first_name) < 2:
            raise forms.ValidationError(_("El nombre debe tener al menos 2 caracteres"))
        return first_name
    
    def clean_last_name(self):
        last_name = self.cleaned_data["last_name"].strip()
        if len(last_name) < 2:
            raise forms.ValidationError(_("El apellido debe tener al menos 2 caracteres"))
        return last_name

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get("password1")
        p2 = cleaned_data.get("password2")
        if p1 and p2 and p1 != p2:
            raise forms.ValidationError(_("Las contraseñas no coinciden"))
        return cleaned_data
