from django import forms
from django.utils.translation import gettext_lazy as _
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError

User = get_user_model()


class ChangeEmailForm(forms.Form):
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'placeholder': _('nuevo@email.com'),
        }),
        label=_('Nuevo correo electrónico'),
    )

    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'placeholder': _('Contraseña'),
        }),
        label=_('Contraseña'),
        required=True,
        help_text=_('Debes confirmar tu contraseña para cambiar tu correo.'),
    )

    def __init__(self, data=None, user=None, *args, **kwargs):
        super().__init__(data, *args, **kwargs)
        self.user = user

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip().lower()

        if self.user and email == self.user.email:
            raise forms.ValidationError(
                _('Este es tu correo actual. Usa uno diferente.')
            )

        if User.objects.filter(email=email).exists():
            raise forms.ValidationError(
                _('Este correo electrónico ya está registrado.')
            )

        return email

    def clean_password(self):
        password = self.cleaned_data.get('password', '')
        
        if not password:
            raise forms.ValidationError(_('La contraseña es obligatoria.'))

        if self.user and not self.user.check_password(password):
            raise forms.ValidationError(_('La contraseña es incorrecta.'))

        return password

    def save(self):
        if self.user:
            new_email = self.cleaned_data.get('email')
            self.user.email = new_email
            self.user.save()
            return self.user
