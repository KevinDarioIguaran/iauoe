from django import forms
from django.utils.translation import gettext_lazy as _
from .models import StrongsEntry, Definition, Derivation, LexicalRelation, SourceVersion, DerivationType
from django_dev_toolkit.models import Language


class StrongsEntryForm(forms.ModelForm):
    class Meta:
        model = StrongsEntry
        fields = ['strong_number', 'language', 'lemma', 'transliteration', 'pronunciation', 'source_version', 'is_active', 'valid_from', 'valid_to']
        widgets = {
            'strong_number': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border-2 border-[#E8E0D0] focus:border-[#C65D3B] focus:outline-none rounded-lg text-sm text-[#2C3E50] transition-colors',
                'placeholder': _('Ej: H1 o G1')
            }),
            'language': forms.Select(attrs={
                'class': 'w-full px-4 py-2 border-2 border-[#E8E0D0] focus:border-[#C65D3B] focus:outline-none rounded-lg text-sm text-[#2C3E50] cursor-pointer transition-colors'
            }),
            'lemma': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border-2 border-[#E8E0D0] focus:border-[#C65D3B] focus:outline-none rounded-lg text-sm text-[#2C3E50] transition-colors',
                'placeholder': _('Lema de la entrada')
            }),
            'transliteration': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border-2 border-[#E8E0D0] focus:border-[#C65D3B] focus:outline-none rounded-lg text-sm text-[#2C3E50] transition-colors',
                'placeholder': _('Transliteración')
            }),
            'pronunciation': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border-2 border-[#E8E0D0] focus:border-[#C65D3B] focus:outline-none rounded-lg text-sm text-[#2C3E50] transition-colors',
                'placeholder': _('Pronunciación')
            }),
            'source_version': forms.Select(attrs={
                'class': 'w-full px-4 py-2 border-2 border-[#E8E0D0] focus:border-[#C65D3B] focus:outline-none rounded-lg text-sm text-[#2C3E50] cursor-pointer transition-colors'
            }),
            'is_active': forms.CheckboxInput(attrs={
                'class': 'w-4 h-4 text-[#C65D3B] border-[#E8E0D0] rounded focus:ring-[#C65D3B]'
            }),
            'valid_from': forms.DateTimeInput(attrs={
                'class': 'w-full px-4 py-2 border-2 border-[#E8E0D0] focus:border-[#C65D3B] focus:outline-none rounded-lg text-sm text-[#2C3E50] transition-colors',
                'type': 'datetime-local'
            }),
            'valid_to': forms.DateTimeInput(attrs={
                'class': 'w-full px-4 py-2 border-2 border-[#E8E0D0] focus:border-[#C65D3B] focus:outline-none rounded-lg text-sm text-[#2C3E50] transition-colors',
                'type': 'datetime-local'
            }),
        }

    def save(self, commit=True):
        instance = super().save(commit=False)
        if commit:
            instance.save()
        return instance


class DefinitionForm(forms.ModelForm):
    class Meta:
        model = Definition
        fields = ['source', 'text']
        widgets = {
            'source': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border-2 border-[#E8E0D0] focus:border-[#C65D3B] focus:outline-none rounded-lg text-sm text-[#2C3E50] transition-colors',
                'placeholder': _('Fuente de la definición')
            }),
            'text': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 border-2 border-[#E8E0D0] focus:border-[#C65D3B] focus:outline-none rounded-lg text-sm text-[#2C3E50] transition-colors resize-none',
                'rows': 4,
                'placeholder': _('Texto de la definición')
            }),
        }

    def save(self, commit=True):
        instance = super().save(commit=False)
        if commit:
            instance.save()
        return instance


class DerivationForm(forms.ModelForm):
    class Meta:
        model = Derivation
        fields = ['related_entry', 'text', 'type']
        widgets = {
            'related_entry': forms.Select(attrs={
                'class': 'w-full px-4 py-2 border-2 border-[#E8E0D0] focus:border-[#C65D3B] focus:outline-none rounded-lg text-sm text-[#2C3E50] cursor-pointer transition-colors'
            }),
            'text': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 border-2 border-[#E8E0D0] focus:border-[#C65D3B] focus:outline-none rounded-lg text-sm text-[#2C3E50] transition-colors resize-none',
                'rows': 3,
                'placeholder': _('Texto de la derivación')
            }),
            'type': forms.Select(attrs={
                'class': 'w-full px-4 py-2 border-2 border-[#E8E0D0] focus:border-[#C65D3B] focus:outline-none rounded-lg text-sm text-[#2C3E50] cursor-pointer transition-colors'
            }),
        }

    def save(self, commit=True):
        instance = super().save(commit=False)
        if commit:
            instance.save()
        return instance


class LexicalRelationForm(forms.ModelForm):
    class Meta:
        model = LexicalRelation
        fields = ['to_entry', 'relation_type', 'is_symmetric']
        widgets = {
            'to_entry': forms.Select(attrs={
                'class': 'w-full px-4 py-2 border-2 border-[#E8E0D0] focus:border-[#C65D3B] focus:outline-none rounded-lg text-sm text-[#2C3E50] cursor-pointer transition-colors'
            }),
            'relation_type': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border-2 border-[#E8E0D0] focus:border-[#C65D3B] focus:outline-none rounded-lg text-sm text-[#2C3E50] transition-colors',
                'placeholder': _('Tipo de relación')
            }),
            'is_symmetric': forms.CheckboxInput(attrs={
                'class': 'w-4 h-4 text-[#C65D3B] border-[#E8E0D0] rounded focus:ring-[#C65D3B]'
            }),
        }

    def save(self, commit=True):
        instance = super().save(commit=False)
        if commit:
            instance.save()
        return instance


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

    def save(self, commit=True):
        instance = super().save(commit=False)
        if commit:
            instance.save()
        return instance


class SearchForm(forms.Form):
    query = forms.CharField(
        max_length=200,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2 border-2 border-[#E8E0D0] focus:border-[#C65D3B] focus:outline-none rounded-lg text-sm text-[#2C3E50] transition-colors',
            'placeholder': _('Buscar por número Strong, lema o transliteración')
        })
    )
    language = forms.ChoiceField(
        choices=[('', _('Todos'))] + [
            (lang.code, lang.name) for lang in Language.objects.all().order_by('name')
        ],
        required=False,
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-2 border-2 border-[#E8E0D0] focus:border-[#C65D3B] focus:outline-none rounded-lg text-sm text-[#2C3E50] cursor-pointer transition-colors'
        })
    )
    source_version = forms.ModelChoiceField(
        queryset=SourceVersion.objects.all(),
        required=False,
        empty_label=_('Todas las versiones'),
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-2 border-2 border-[#E8E0D0] focus:border-[#C65D3B] focus:outline-none rounded-lg text-sm text-[#2C3E50] cursor-pointer transition-colors'
        })
    )
