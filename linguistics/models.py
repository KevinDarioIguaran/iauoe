from django.db import models
from django.db.models import UniqueConstraint
from django.utils.translation import gettext_lazy as _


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


class Lemma(models.Model):
    text = models.CharField(max_length=200, db_index=True, verbose_name=_('Texto'))
    language = models.CharField(max_length=10, blank=True, verbose_name=_('Idioma'),
                                help_text=_('he, gr, etc.'))

    class Meta:
        verbose_name = _('Lema')
        verbose_name_plural = _('Lemas')
        unique_together = ('text', 'language')

    def __str__(self):
        return f"{self.text} ({self.language})"


class StrongEntry(models.Model):
    number = models.CharField(max_length=20, unique=True, db_index=True,
                              verbose_name=_('Número'),
                              help_text=_('Ej: H7225, G0976'))
    language = models.CharField(max_length=10, verbose_name=_('Idioma'),
                                help_text=_('he, gr'))
    definition = models.TextField(blank=True, verbose_name=_('Definición'))

    class Meta:
        verbose_name = _('Entrada Strong')
        verbose_name_plural = _('Entradas Strong')

    def __str__(self):
        return self.number


class PartOfSpeech(models.Model):
    code = models.CharField(max_length=30, unique=True, db_index=True,
                            verbose_name=_('Código'),
                            help_text=_('Ej: HVqp3ms, N-NSF'))
    description = models.CharField(max_length=200, blank=True,
                                   verbose_name=_('Descripción'))

    class Meta:
        verbose_name = _('Categoría gramatical')
        verbose_name_plural = _('Categorías gramaticales')

    def __str__(self):
        return self.code
