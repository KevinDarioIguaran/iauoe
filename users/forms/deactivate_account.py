from django import forms
from django.utils.translation import gettext_lazy as _
from django.core.validators import RegexValidator


class DeactivateAccountForm(forms.Form):
    confirm_text = forms.CharField(
        required=True,
        widget=forms.TextInput(attrs={
            'placeholder': _('Escribe DESACTIVAR para confirmar'),
        }),
        label=_('Confirmación'),
        help_text=_('Tu cuenta será desactivada pero podrás reactivarla después. Escribe "DESACTIVAR" para confirmar.'),
        validators=[RegexValidator(
            regex=r'^DESACTIVAR$',
            message=_('Debes escribir exactamente "DESACTIVAR" para confirmar.')
        )],
    )

    def __init__(self, data=None, user=None, *args, **kwargs):
        super().__init__(data, *args, **kwargs)
        self.user = user

    def clean_confirm_text(self):
        confirm_text = self.cleaned_data.get('confirm_text', '').strip()
        return confirm_text

    def save(self):
        if self.user:
            self.user.is_active = False
            self.user.save()
