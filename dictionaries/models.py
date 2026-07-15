import re
from django.db import models, IntegrityError, transaction
from django.db.models import Q, UniqueConstraint, CheckConstraint
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _


class DerivationType(models.TextChoices):
    ROOT = 'ROOT', _('Raíz')
    LINGUISTIC = 'LINGUISTIC', _('Lingüística')
    UNKNOWN = 'UNKNOWN', _('Desconocida')


class SourceVersion(models.Model):
    name = models.CharField(max_length=200, db_index=True, verbose_name=_('Nombre'))
    version = models.CharField(max_length=100, verbose_name=_('Versión'))
    imported_at = models.DateTimeField(auto_now_add=True, verbose_name=_('Importado el'))
    metadata = models.JSONField(default=dict, blank=True, verbose_name=_('Metadatos'))

    class Meta:
        verbose_name = _('Versión de Fuente')
        verbose_name_plural = _('Versiones de Fuente')
        ordering = ['-imported_at']
        indexes = [
            models.Index(fields=['name', 'version']),
        ]
        constraints = [
            UniqueConstraint(
                fields=['name', 'version'],
                name='unique_source_version_name_version'
            ),
        ]

    def __str__(self):
        return f"{self.name} v{self.version}"


class StrongsEntry(models.Model):
    LANGUAGE_CHOICES = [
        ('H', _('Hebreo')),
        ('G', _('Griego')),
    ]

    strong_number = models.CharField(max_length=10, db_index=True, verbose_name=_('Número Strong'))
    strong_number_int = models.IntegerField(db_index=True, null=True, blank=True, verbose_name=_('Número Strong (Entero)'))
    language = models.CharField(max_length=1, choices=LANGUAGE_CHOICES, db_index=True, verbose_name=_('Idioma'))
    lemma = models.CharField(max_length=500, db_index=True, verbose_name=_('Lema'))
    transliteration = models.CharField(max_length=500, blank=True, verbose_name=_('Transliteración'))
    pronunciation = models.CharField(max_length=500, blank=True, verbose_name=_('Pronunciación'))
    source_version = models.ForeignKey(
        SourceVersion,
        on_delete=models.PROTECT,
        related_name='entries',
        verbose_name=_('Versión de Fuente')
    )
    is_active = models.BooleanField(default=True, db_index=True, verbose_name=_('Está Activo'))
    valid_from = models.DateTimeField(null=True, blank=True, verbose_name=_('Válido Desde'))
    valid_to = models.DateTimeField(null=True, blank=True, verbose_name=_('Válido Hasta'))
    extra_data = models.JSONField(default=dict, blank=True, verbose_name=_('Datos Adicionales'))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('Creado el'))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_('Actualizado el'))

    class Meta:
        verbose_name = _('Entrada Strong')
        verbose_name_plural = _('Entradas Strong')
        ordering = ['language', 'strong_number']
        indexes = [
            models.Index(fields=['strong_number', 'language']),
            models.Index(fields=['strong_number', 'language', 'is_active']),
            models.Index(fields=['strong_number', 'language', '-created_at']),
            models.Index(fields=['strong_number_int', 'language']),
            models.Index(fields=['lemma', 'language']),
        ]
        constraints = [
            UniqueConstraint(
                fields=['strong_number', 'language', 'source_version'],
                name='unique_strong_number_language_source_version'
            ),
            UniqueConstraint(
                fields=['strong_number', 'language'],
                condition=Q(is_active=True),
                name='unique_active_strong_number_language'
            ),
            CheckConstraint(
                condition=(
                    Q(valid_to__isnull=True) |
                    Q(valid_from__isnull=True) |
                    Q(valid_to__gte=models.F('valid_from'))
                ),
                name='check_valid_from_before_valid_to'
            ),
        ]

    def _extract_strong_number_int(self):
        if not self.strong_number:
            return None
        digits = re.sub(r'\D', '', self.strong_number)
        if not digits:
            return None
        try:
            return int(digits)
        except (ValueError, OverflowError):
            return None

    def clean(self):
        if self.strong_number:
            self.strong_number = self.strong_number.strip().upper()

        if not self.strong_number or not re.search(r'\d', self.strong_number):
            raise ValidationError(
                {'strong_number': _('El número Strong debe contener al menos un dígito.')}
            )

        self.strong_number_int = self._extract_strong_number_int()

    def save(self, *args, **kwargs):
        self.full_clean()
        try:
            super().save(*args, **kwargs)
        except IntegrityError as e:
            if hasattr(e.__cause__, 'diag') and getattr(e.__cause__.diag, 'constraint_name', None) == 'unique_active_strong_number_language':
                raise ValidationError(
                    _('Ya existe una entrada activa con este número Strong e idioma.')
                )
            raise

    def __str__(self):
        return f"{self.strong_number} - {self.lemma}"


class Definition(models.Model):
    entry = models.ForeignKey(
        StrongsEntry,
        on_delete=models.CASCADE,
        related_name='definitions',
        verbose_name=_('Entrada')
    )
    source = models.CharField(max_length=100, db_index=True, verbose_name=_('Fuente'))
    text = models.TextField(verbose_name=_('Texto'))
    metadata = models.JSONField(default=dict, blank=True, verbose_name=_('Metadatos'))

    class Meta:
        verbose_name = _('Definición')
        verbose_name_plural = _('Definiciones')
        ordering = ['source']
        indexes = [
            models.Index(fields=['entry', 'source']),
        ]
        constraints = [
            UniqueConstraint(
                fields=['entry', 'source', 'text'],
                name='unique_definition_entry_source_text'
            ),
        ]

    def clean(self):
        if self.text:
            self.text = re.sub(r'\s+', ' ', self.text.strip())
        else:
            self.text = ''
        if self.source:
            self.source = self.source.strip()
        else:
            self.source = ''

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.entry.strong_number} - {self.source}"


class Derivation(models.Model):
    entry = models.ForeignKey(
        StrongsEntry,
        on_delete=models.CASCADE,
        related_name='derivations',
        verbose_name=_('Entrada')
    )
    related_entry = models.ForeignKey(
        StrongsEntry,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reverse_derivations',
        verbose_name=_('Entrada Relacionada')
    )
    text = models.TextField(blank=True, verbose_name=_('Texto'))
    type = models.CharField(
        max_length=50,
        choices=DerivationType.choices,
        default=DerivationType.UNKNOWN,
        blank=True,
        verbose_name=_('Tipo')
    )
    metadata = models.JSONField(default=dict, blank=True, verbose_name=_('Metadatos'))

    class Meta:
        verbose_name = _('Derivación')
        verbose_name_plural = _('Derivaciones')
        ordering = ['type']
        indexes = [
            models.Index(fields=['entry', 'type']),
            models.Index(fields=['related_entry']),
        ]
        constraints = [
            UniqueConstraint(
                fields=['entry', 'related_entry', 'text', 'type'],
                name='unique_derivation_entry_related_text_type'
            ),
            CheckConstraint(
                condition=(
                    ~Q(text='') | Q(related_entry__isnull=False)
                ),
                name='check_derivation_has_text_or_related_entry'
            ),
        ]

    def clean(self):
        if self.text:
            self.text = re.sub(r'\s+', ' ', self.text.strip())
        else:
            self.text = ''

        if self.related_entry is None and not self.text:
            raise ValidationError(
                _('Una derivación debe tener un texto no vacío o una entrada relacionada.')
            )

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        if self.related_entry:
            return f"{self.entry.strong_number} -> {self.related_entry.strong_number}"
        return f"{self.entry.strong_number} - {self.text[:50]}"


class LexicalRelation(models.Model):
    from_entry = models.ForeignKey(
        StrongsEntry,
        on_delete=models.CASCADE,
        related_name='lexical_relations_from',
        verbose_name=_('Entrada Origen')
    )
    to_entry = models.ForeignKey(
        StrongsEntry,
        on_delete=models.CASCADE,
        related_name='lexical_relations_to',
        verbose_name=_('Entrada Destino')
    )
    relation_type = models.CharField(max_length=50, db_index=True, verbose_name=_('Tipo de Relación'))
    is_symmetric = models.BooleanField(default=False, verbose_name=_('Es Simétrica'))
    metadata = models.JSONField(default=dict, blank=True, verbose_name=_('Metadatos'))

    class Meta:
        verbose_name = _('Relación Léxica')
        verbose_name_plural = _('Relaciones Léxicas')
        ordering = ['relation_type']
        indexes = [
            models.Index(fields=['from_entry', 'relation_type']),
            models.Index(fields=['to_entry', 'relation_type']),
            models.Index(fields=['from_entry', 'to_entry']),
        ]
        constraints = [
            UniqueConstraint(
                fields=['from_entry', 'to_entry', 'relation_type'],
                name='unique_lexical_relation_from_to_type'
            ),
            CheckConstraint(
                condition=~Q(from_entry=models.F('to_entry')),
                name='check_lexical_relation_no_self_reference'
            ),
        ]

    def clean(self):
        if not self.relation_type or not self.relation_type.strip():
            raise ValidationError(
                {'relation_type': _('El tipo de relación no debe estar vacío ni contener solo espacios.')}
            )

        self.relation_type = self.relation_type.strip()

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.from_entry.strong_number} -[{self.relation_type}]-> {self.to_entry.strong_number}"