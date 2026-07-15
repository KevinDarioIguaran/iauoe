from django import forms
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinLengthValidator, MaxLengthValidator
from django.contrib.auth import get_user_model

User = get_user_model()


class ChangeBioForm(forms.Form):
    bio = forms.CharField(
        max_length=255,
        required=False,
        widget=forms.Textarea(attrs={
            'rows': 4,
            'placeholder': _('Escribe tu biografía aquí...'),
        }),
        label=_('Biografía'),
        validators=[MinLengthValidator(5, _('La biografía debe tener al menos 5 caracteres.'))],
    )

    def __init__(self, data=None, user=None, *args, **kwargs):
        super().__init__(data, *args, **kwargs)
        self.user = user

    def clean_bio(self):
        bio = self.cleaned_data.get('bio', '').strip()
        return bio

    def save(self):
        if self.user:
            bio = self.cleaned_data.get('bio', '')
            self.user.bio = bio
            self.user.save()
            return self.user
