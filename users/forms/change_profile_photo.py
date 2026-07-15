from django import forms
from django.utils.translation import gettext_lazy as _
from django.core.files import File
import datetime
from django_dev_toolkit.validators import validate_images

from django_dev_toolkit.convert_image import convert_image_to_webp

class ChangeProfilePhotoForm(forms.Form):
    profile_image = forms.ImageField(
        required=True,
        widget=forms.FileInput(attrs={
            'accept': 'image/*',
        }),
        label=_('Foto de perfil'),
    )

    def __init__(self, data=None, files=None, user=None, *args, **kwargs):
        super().__init__(data, files, *args, **kwargs)
        self.user = user

    def clean_profile_image(self):
        profile_image = self.cleaned_data.get('profile_image')
        try:
            validate_images(profile_image)
        except forms.ValidationError:
            raise
        return profile_image

    def save(self):
        if self.user:
            image_file = self.cleaned_data.get('profile_image')

            try:
                webp_image = convert_image_to_webp(image_file)
            except RuntimeError as e:
                raise forms.ValidationError(str(e))

            file_name = f"profile_{self.user.id}_{datetime.datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.webp"
            self.user.profile_image.save(file_name, File(webp_image), save=True)
            return self.user
