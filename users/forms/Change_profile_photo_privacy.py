from django import forms
from django.utils.translation import gettext_lazy as _


class ChangeProfilePhotoPrivacyForm(forms.Form):
    PRIVACY_CHOICES = [
        ('public', _('Pública')),
        ('private', _('Privada')),
    ]

    privacy = forms.ChoiceField(
        choices=PRIVACY_CHOICES,
        required=True,
        widget=forms.RadioSelect(),
        label=_('Privacidad de la foto de perfil'),
    )

    def __init__(self, data=None, user=None, *args, **kwargs):
        super().__init__(data, *args, **kwargs)
        self.user = user

    def clean_privacy(self):
        privacy = self.cleaned_data.get('privacy')
        return privacy

    def save(self):
        if self.user:
            privacy = self.cleaned_data.get('privacy')
            is_public = privacy == 'public'
            self.user.is_profile_image_public = is_public
            self.user.save()
            return self.user
