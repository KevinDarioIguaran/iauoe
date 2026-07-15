from django import forms
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinLengthValidator, RegexValidator
from django.contrib.auth import get_user_model

User = get_user_model()


class ChangeNameForm(forms.Form):
    first_name = forms.CharField(
        max_length=50,
        required=True,
        widget=forms.TextInput(attrs={
            'placeholder': _('Primer nombre'),
        }),
        label=_('Primer nombre'),
        validators=[
            MinLengthValidator(2, _('El primer nombre debe tener al menos 2 caracteres.')),
            RegexValidator(
                regex=r"^[a-zA-ZáéíóúÁÉÍÓÚñÑ\s\-]+$",
                message=_('El primer nombre solo debe contener letras, espacios y guiones.')
            ),
        ],
    )

    last_name = forms.CharField(
        max_length=50,
        required=True,
        widget=forms.TextInput(attrs={
            'placeholder': _('Primer apellido'),
        }),
        label=_('Primer apellido'),
        validators=[
            MinLengthValidator(2, _('El apellido debe tener al menos 2 caracteres.')),
            RegexValidator(
                regex=r"^[a-zA-ZáéíóúÁÉÍÓÚñÑ\s\-]+$",
                message=_('El apellido solo debe contener letras, espacios y guiones.')
            ),
        ],
    )

    def __init__(self, data=None, user=None, *args, **kwargs):
        super().__init__(data, *args, **kwargs)
        self.user = user

    def clean_first_name(self):
        first_name = self.cleaned_data.get('first_name', '').strip()
        return first_name

    def clean_last_name(self):
        last_name = self.cleaned_data.get('last_name', '').strip()
        return last_name

    def save(self):
        if self.user:
            first_name = self.cleaned_data.get('first_name')
            last_name = self.cleaned_data.get('last_name')
            self.user.first_name = first_name
            self.user.last_name = last_name
            self.user.save()
            return self.user
