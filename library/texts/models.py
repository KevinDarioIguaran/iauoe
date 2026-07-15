from django.db import models
from django.utils.translation import gettext_lazy as _
from django_dev_toolkit.models import Language

class Character(models.Model):
    hebrew = models.CharField(
        max_length=200,
        blank=True,
        null=True,
        verbose_name=_('Hebreo bíblico'),
        help_text=_('Forma original en hebreo antiguo')
    )
    greek = models.CharField(
        max_length=200,
        blank=True,
        null=True,
        verbose_name=_('Griego'),
        help_text=_('Forma en griego koiné o Septuaginta')
    )
    aramaic = models.CharField(
        max_length=200,
        blank=True,
        null=True,
        verbose_name=_('Arameo'),
        help_text=_('Arameo bíblico (también llamado arameo imperial tardío)')
    )
    phoenician = models.CharField(
        max_length=200,
        blank=True,
        null=True,
        verbose_name=_('Fenicio'),
        help_text=_('Forma comparativa semítica reconstruida (si existe)')
    )
    description = models.TextField(
        blank=True,
        verbose_name=_('Descripción'),
        help_text=_('Describa quién fue este personaje en las Escrituras (no incluya el nombre)')
    )
    meaning = models.TextField(
        blank=True,
        verbose_name=_("Significado"),
        help_text=_("Significado del nombre en español (no incluya el nombre)")
    )
    class Meta:
        verbose_name = _('Personaje')
        verbose_name_plural = _('Personajes')
        ordering = ['id']

    def __str__(self):
        return str(self.id)


class CharacterTranslation(models.Model):
    character = models.ForeignKey(
        Character,
        on_delete=models.CASCADE,
        related_name='translations',
        verbose_name=_('Personaje'),
        help_text=_('Personaje al que pertenece la traducción')
    )
    language = models.ForeignKey(
        Language,
        on_delete=models.CASCADE,
        related_name='character_translations',
        verbose_name=_('Idioma'),
        help_text=_('Idioma de la traducción')
    )
    name = models.CharField(
        max_length=200,
        db_index=True,
        verbose_name=_('Nombre'),
        help_text=_('Nombre del personaje en este idioma')
    )

    class Meta:
        verbose_name = _('Traducción de personaje')
        verbose_name_plural = _('Traducciones de personajes')
        unique_together = ('character', 'language')
        indexes = [
            models.Index(fields=['language', 'name']),
        ]

    def __str__(self):
        return self.name


class Catalog(models.Model):
    name        = models.CharField(max_length=100, db_index=True, verbose_name=_('Nombre'))
    description = models.TextField(blank=True, verbose_name=_('Descripción'))

    class Meta:
        verbose_name        = _('Catálogo')
        verbose_name_plural = _('Catálogos')
        ordering            = ['name']

    def __str__(self):
        return self.name


class Book(models.Model):
    title_es = models.CharField(max_length=200, db_index=True, verbose_name=_('Título en Español'))
    catalog       = models.ForeignKey(Catalog, on_delete=models.SET_NULL, null=True, blank=True,
                                      related_name='books', verbose_name=_('Catálogo'))
    order         = models.IntegerField(unique=True, db_index=True, verbose_name=_('Orden'))


    class Meta:
        verbose_name        = _('Libro')
        verbose_name_plural = _('Libros')
        ordering            = ['order']

    def __str__(self):
        return self.title_es


class BookTranslation(models.Model):
    book     = models.ForeignKey(Book, on_delete=models.CASCADE,
                                 related_name='translations', verbose_name=_('Libro'))
    language = models.ForeignKey(Language, on_delete=models.CASCADE,
                                 related_name='book_translations', verbose_name=_('Idioma'))
    title       = models.CharField(max_length=200, db_index=True, verbose_name=_('Título'))
    description = models.TextField(blank=True, verbose_name=_('Descripción'))
    chapter_count = models.IntegerField(default=0, verbose_name=_('Capítulos'))
    class Meta:
        verbose_name        = _('Traducción del libro')
        verbose_name_plural = _('Traducciones de los libros')
        unique_together     = ('book', 'language')
        indexes             = [
            models.Index(fields=['language']),
            models.Index(fields=['book', 'language']),
        ]


    def __str__(self):
        return f"{self.title} ({self.language.code})"


class Chapter(models.Model):
    book   = models.ForeignKey(Book, on_delete=models.CASCADE,
                               related_name='chapters', verbose_name=_('Libro'))
    number = models.IntegerField(db_index=True, verbose_name=_('Número'))

    class Meta:
        verbose_name        = _('Capítulo')
        verbose_name_plural = _('Capítulos')
        unique_together     = ('book', 'number')
        ordering            = ['number']
        indexes             = [models.Index(fields=['book', 'number'])]

    def __str__(self):
        return f"{self.book.title_es} {self.number}"


class ChapterTranslation(models.Model):
    chapter  = models.ForeignKey(Chapter, on_delete=models.CASCADE,
                                 related_name='translations', verbose_name=_('Capítulo'))
    language = models.ForeignKey(Language, on_delete=models.CASCADE,
                                 related_name='chapter_translations', verbose_name=_('Idioma'))
    title    = models.CharField(max_length=200, verbose_name=_('Título'))

    class Meta:
        verbose_name        = _('Traducción del capítulo')
        verbose_name_plural = _('Traducciones de los capítulos')
        unique_together     = ('chapter', 'language')
        indexes             = [models.Index(fields=['chapter', 'language'])]

    def __str__(self):
        return f"{self.chapter} ({self.language.code})"


class Verse(models.Model):
    chapter = models.ForeignKey(Chapter, on_delete=models.CASCADE,
                                related_name='verses', verbose_name=_('Capítulo'))
    number  = models.IntegerField(db_index=True, verbose_name=_('Versículo'))

    class Meta:
        verbose_name        = _('Verso')
        verbose_name_plural = _('Versos')
        unique_together     = ('chapter', 'number')
        ordering            = ['number']
        indexes             = [models.Index(fields=['chapter', 'number'])]

    def __str__(self):
        return f"{self.chapter} : {self.number}"


class VerseTranslation(models.Model):
    verse    = models.ForeignKey(Verse, on_delete=models.CASCADE,
                                 related_name='translations', verbose_name=_('Verso'))
    language = models.ForeignKey(Language, on_delete=models.CASCADE,
                                 related_name='verse_translations', verbose_name=_('Idioma'))
    text     = models.TextField(verbose_name=_('Texto'))

    class Meta:
        verbose_name        = _('Traducción del verso')
        verbose_name_plural = _('Traducciones de los versos')
        unique_together     = ('verse', 'language')
        indexes             = [
            models.Index(fields=['language', 'verse']),
            models.Index(fields=['verse']),
        ]

    def __str__(self):
        return f"{self.language.code} {self.verse}"


class VerseWord(models.Model):
    verse = models.ForeignKey(
        Verse, on_delete=models.CASCADE,
        related_name='words', verbose_name=_('Verso')
    )
    position = models.IntegerField(verbose_name=_('Posición'))
    original = models.CharField(max_length=200, verbose_name=_('Palabra original'))
    strongs_number = models.CharField(max_length=10, db_index=True, verbose_name=_('Número Strong'))
    translation = models.CharField(max_length=500, blank=True, verbose_name=_('Traducción'))

    class Meta:
        verbose_name = _('Palabra interlineal')
        verbose_name_plural = _('Palabras interlineales')
        unique_together = ('verse', 'position')
        ordering = ['verse', 'position']
        indexes = [
            models.Index(fields=['verse', 'position']),
            models.Index(fields=['strongs_number']),
        ]

    def __str__(self):
        return f"{self.original} ({self.strongs_number})"


class Codex(models.Model):
    STATUS_PENDING = 'pending'
    STATUS_PROCESSING = 'processing'
    STATUS_DONE = 'done'
    STATUS_ERROR = 'error'
    STATUS_CHOICES = [
        (STATUS_PENDING, _('Pendiente')),
        (STATUS_PROCESSING, _('Procesando')),
        (STATUS_DONE, _('Completado')),
        (STATUS_ERROR, _('Error')),
    ]

    title = models.CharField(max_length=300, db_index=True, verbose_name=_('Título'))
    pdf_file = models.FileField(upload_to='codex/', verbose_name=_('PDF'))
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING, verbose_name=_('Estado'))
    total_pages = models.IntegerField(default=0, verbose_name=_('Total de páginas'))
    processed_pages = models.IntegerField(default=0, verbose_name=_('Páginas procesadas'))
    error_message = models.TextField(blank=True, verbose_name=_('Error'))
    task_id = models.CharField(max_length=255, blank=True, verbose_name=_('ID de tarea Celery'))

    class Meta:
        verbose_name = _('Códex')
        verbose_name_plural = _('Códices')
        ordering = ['title']

    def __str__(self):
        return self.title


class CodexPage(models.Model):
    codex = models.ForeignKey(
        Codex,
        on_delete=models.CASCADE,
        related_name='pages',
        verbose_name=_('Códex')
    )
    page_number = models.IntegerField(db_index=True, verbose_name=_('Número de página'))
    image = models.ImageField(upload_to='codex/pages/', verbose_name=_('Imagen'))
    width = models.IntegerField(default=0, verbose_name=_('Ancho'))
    height = models.IntegerField(default=0, verbose_name=_('Alto'))

    class Meta:
        verbose_name = _('Página del Códex')
        verbose_name_plural = _('Páginas del Códex')
        ordering = ['codex', 'page_number']
        unique_together = ('codex', 'page_number')

    def __str__(self):
        return f"{self.codex.title} - p.{self.page_number}"