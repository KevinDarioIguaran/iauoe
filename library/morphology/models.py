from django.db import models
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _


class GrammaticalType(models.TextChoices):
    NOUN = 'NOUN', _('Sustantivo')
    VERB = 'VERB', _('Verbo')
    ADJECTIVE = 'ADJ', _('Adjetivo')
    ADVERB = 'ADV', _('Adverbio')
    PREPOSITION = 'PREP', _('Preposición')
    CONJUNCTION = 'CONJ', _('Conjunción')
    PARTICLE = 'PART', _('Partícula')
    PRONOUN = 'PRON', _('Pronombre')
    ARTICLE = 'ART', _('Artículo')
    INTERJECTION = 'INTJ', _('Interjección')
    NUMERAL = 'NUM', _('Numeral')


class Gender(models.TextChoices):
    MASCULINE = 'M', _('Masculino')
    FEMININE = 'F', _('Femenino')
    NEUTER = 'N', _('Neutro')
    COMMON = 'C', _('Común')
    UNKNOWN = 'U', _('Desconocido')


class Number(models.TextChoices):
    SINGULAR = 'SG', _('Singular')
    PLURAL = 'PL', _('Plural')
    DUAL = 'DU', _('Dual')
    UNKNOWN = 'U', _('Desconocido')


class HebrewStem(models.TextChoices):
    QAL = 'QAL', _('Qal')
    NIPHAL = 'NIPH', _('Niphal')
    PIEL = 'PIEL', _('Piel')
    PUAL = 'PUAL', _('Pual')
    HIPHIL = 'HIPH', _('Hiphil')
    HOPHAL = 'HOPH', _('Hophal')
    HITHPAEL = 'HITHP', _('Hithpael')
    POLEL = 'POLEL', _('Polel')
    OTHER = 'OTHER', _('Otro')


class MorphologyEntry(models.Model):
    strong_entry = models.OneToOneField(
        'dictionaries.StrongsEntry',
        on_delete=models.CASCADE,
        related_name='morphology',
        verbose_name=_('Entrada Strong')
    )
    grammatical_type = models.CharField(
        max_length=10,
        choices=GrammaticalType.choices,
        verbose_name=_('Tipo gramatical')
    )
    gender = models.CharField(
        max_length=1,
        choices=Gender.choices,
        blank=True,
        verbose_name=_('Género')
    )
    number = models.CharField(
        max_length=2,
        choices=Number.choices,
        blank=True,
        verbose_name=_('Número')
    )
    hebrew_stem = models.CharField(
        max_length=10,
        choices=HebrewStem.choices,
        blank=True,
        verbose_name=_('Patrón verbal hebreo')
    )
    root_entry = models.ForeignKey(
        'dictionaries.StrongsEntry',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='morphology_derived',
        verbose_name=_('Raíz morfológica')
    )
    notes = models.TextField(blank=True, verbose_name=_('Notas'))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('Morfología')
        verbose_name_plural = _('Morfologías')

    def clean(self):
        if not self.grammatical_type:
            raise ValidationError({'grammatical_type': _('El tipo gramatical es obligatorio.')})

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Morfología de {self.strong_entry.strong_number}"
