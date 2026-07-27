from django import forms
from django.utils.translation import gettext_lazy as _
from .models import SourceVersion


class SourceVersionForm(forms.ModelForm):
    class Meta:
        model = SourceVersion
        fields = ['name', 'version', 'metadata']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border-2 border-[#E8E0D0] focus:border-[#C65D3B] focus:outline-none rounded-lg text-sm text-[#2C3E50] transition-colors',
                'placeholder': _('Nombre de la fuente')
            }),
            'version': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border-2 border-[#E8E0D0] focus:border-[#C65D3B] focus:outline-none rounded-lg text-sm text-[#2C3E50] transition-colors',
                'placeholder': _('Versión')
            }),
            'metadata': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 border-2 border-[#E8E0D0] focus:border-[#C65D3B] focus:outline-none rounded-lg text-sm text-[#2C3E50] transition-colors resize-none',
                'rows': 3,
                'placeholder': _('Metadatos en formato JSON')
            }),
        }


class SearchForm(forms.Form):
    LANGUAGE_CHOICES = [
        ('', _('Todos')),
        ('he', _('Hebreo')),
        ('gr', _('Griego')),
    ]

    query = forms.CharField(
        max_length=200,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2 border-2 border-[#E8E0D0] focus:border-[#C65D3B] focus:outline-none rounded-lg text-sm text-[#2C3E50] transition-colors',
            'placeholder': _('Buscar por número Strong o lema')
        })
    )
    language = forms.ChoiceField(
        choices=LANGUAGE_CHOICES,
        required=False,
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-2 border-2 border-[#E8E0D0] focus:border-[#C65D3B] focus:outline-none rounded-lg text-sm text-[#2C3E50] cursor-pointer transition-colors'
        })
    )
