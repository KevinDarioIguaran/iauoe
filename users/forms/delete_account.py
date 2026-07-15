from django import forms
from django.utils.translation import gettext_lazy as _
from django.core.validators import RegexValidator


class DeleteAccountForm(forms.Form):
    confirm_text = forms.CharField(
        required=True,
        widget=forms.TextInput(attrs={
            'placeholder': _('Escribe ELIMINAR CUENTA para confirmar'),
        }),
        label=_('Confirmación'),
        help_text=_('Esta acción es irreversible. Escribe "ELIMINAR CUENTA" para confirmar.'),
        validators=[RegexValidator(
            regex=r'^ELIMINAR CUENTA$',
            message=_('Debes escribir exactamente "ELIMINAR CUENTA" para confirmar.')
        )],
    )

    password = forms.CharField(
        required=True,
        widget=forms.PasswordInput(attrs={
            'placeholder': _('Ingresa tu contraseña para confirmar'),
        }),
        label=_('Contraseña'),
    )

    def __init__(self, data=None, user=None, *args, **kwargs):
        super().__init__(data, *args, **kwargs)
        self.user = user

    def clean_confirm_text(self):
        confirm_text = self.cleaned_data.get('confirm_text', '').strip()
        return confirm_text
    
    def clean_password(self):
        password = self.cleaned_data.get('password')
        if self.user and not self.user.check_password(password):
            raise forms.ValidationError(_('Contraseña incorrecta.'))
        return password

    def save(self):
        if self.user:
            self.user.delete()
