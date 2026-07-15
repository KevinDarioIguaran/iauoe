from django import forms
from django.utils.translation import gettext_lazy as _
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

User = get_user_model()


class ChangePasswordForm(forms.Form):
    old_password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'placeholder': _('Contraseña actual'),
        }),
        label=_('Contraseña actual'),
        required=True,
    )

    new_password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'placeholder': _('Nueva contraseña'),
        }),
        label=_('Nueva contraseña'),
        required=True,
        help_text=_('Mínimo 8 caracteres, debe incluir mayúscula, minúscula y número.'),
    )

    new_password_confirm = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'placeholder': _('Confirma tu nueva contraseña'),
        }),
        label=_('Confirmar nueva contraseña'),
        required=True,
    )

    def __init__(self, data=None, user=None, *args, **kwargs):
        super().__init__(data, *args, **kwargs)
        self.user = user

    def clean_old_password(self):
        old_password = self.cleaned_data.get('old_password', '')

        if self.user and not self.user.check_password(old_password):
            raise forms.ValidationError(_('La contraseña actual es incorrecta.'))

        return old_password

    def clean_new_password(self):
        new_password = self.cleaned_data.get('new_password', '')

        if self.user and self.user.check_password(new_password):
            raise forms.ValidationError(
                _('La nueva contraseña es igual a la actual.')
            )

        try:
            validate_password(new_password, user=self.user)
        except ValidationError:
            raise forms.ValidationError(
                _('La contraseña no cumple los requisitos de seguridad.')
            )

        return new_password

    def clean_new_password_confirm(self):
        new_password = self.cleaned_data.get('new_password', '')
        new_password_confirm = self.cleaned_data.get('new_password_confirm', '')

        if not new_password_confirm:
            raise forms.ValidationError(_('Debes confirmar la nueva contraseña.'))

        if new_password and new_password != new_password_confirm:
            raise forms.ValidationError(_('Las contraseñas no coinciden.'))

        return new_password_confirm

    def save(self):
        if self.user:
            new_password = self.cleaned_data.get('new_password')
            self.user.set_password(new_password)
            self.user.save()
            return self.user
