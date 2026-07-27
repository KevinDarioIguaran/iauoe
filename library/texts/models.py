from django.db import models
from django.utils.translation import gettext_lazy as _
from django_dev_toolkit.models import Language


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
    title = models.CharField(max_length=200, db_index=True, default='', verbose_name=_('Título'))
    catalog  = models.ForeignKey(Catalog, on_delete=models.SET_NULL, null=True, blank=True,
                                 related_name='books', verbose_name=_('Catálogo'))
    order    = models.IntegerField(unique=True, db_index=True, verbose_name=_('Orden'))

    class Meta:
        verbose_name        = _('Libro')
        verbose_name_plural = _('Libros')
        ordering            = ['order']

    def __str__(self):
        return self.title


class BookTranslation(models.Model):
    book         = models.ForeignKey(Book, on_delete=models.CASCADE,
                                     related_name='translations', verbose_name=_('Libro'))
    language     = models.ForeignKey(Language, on_delete=models.CASCADE,
                                     related_name='book_translations', verbose_name=_('Idioma'))
    title        = models.CharField(max_length=200, db_index=True, verbose_name=_('Título'))
    description  = models.TextField(blank=True, verbose_name=_('Descripción'))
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
        return f"{self.book.title} {self.number}"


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


class OriginalTextVersion(models.Model):
    language     = models.ForeignKey(Language, on_delete=models.CASCADE,
                                     related_name='original_text_versions',
                                     verbose_name=_('Idioma del texto'))
    name         = models.CharField(max_length=200, verbose_name=_('Nombre'))
    description  = models.TextField(blank=True, verbose_name=_('Descripción'))

    class Meta:
        verbose_name        = _('Versión del texto original')
        verbose_name_plural = _('Versiones del texto original')
        ordering            = ['name']

    def __str__(self):
        return f"{self.name} ({self.language.code})"


class VerseTranslation(models.Model):
    verse    = models.ForeignKey(Verse, on_delete=models.CASCADE,
                                 related_name='translations', verbose_name=_('Verso'))
    language = models.ForeignKey(Language, on_delete=models.CASCADE,
                                 null=True, blank=True,
                                 related_name='verse_translations', verbose_name=_('Idioma'))
    text     = models.TextField(verbose_name=_('Texto'))

    class Meta:
        verbose_name        = _('Traducción del verso')
        verbose_name_plural = _('Traducciones de los versos')
        unique_together     = ('verse', 'language')
        indexes             = [
            models.Index(fields=['verse']),
            models.Index(fields=['verse', 'language']),
        ]

    def __str__(self):
        return f"{self.verse} ({self.language.code})"

class VerseOriginalVersion(models.Model):
    verse        = models.ForeignKey(Verse, on_delete=models.CASCADE,
                                     related_name='original_versions', verbose_name=_('Verso'))
    text_version = models.ForeignKey(OriginalTextVersion, on_delete=models.CASCADE,
                                      null=True, blank=True,
                                      related_name='verse_originals',
                                      verbose_name=_('Versión del texto original'))

    class Meta:
        verbose_name        = _('Versión original del verso')
        verbose_name_plural = _('Versiones originales de los versos')
        unique_together     = ('verse', 'text_version')
        indexes             = [models.Index(fields=['verse', 'text_version'])]

    def __str__(self):
        return f"{self.verse} - {self.text_version.name}"



class VerseOriginalVersionWord(models.Model):
    verse_original_version = models.ForeignKey(VerseOriginalVersion, on_delete=models.CASCADE,
                                               related_name='words',
                                               verbose_name=_('Verso versión original'))
    position          = models.PositiveIntegerField(verbose_name=_('Posición'),
                                                     help_text=_('Orden de la palabra en el verso'))
    text              = models.CharField(max_length=200, verbose_name=_('Texto'))
    text_normalized   = models.CharField(max_length=200, blank=True, db_index=True,
                                          verbose_name=_('Texto normalizado'),
                                          help_text=_('Sin acentos ni signos diacríticos para búsquedas'))
    transliteration   = models.CharField(max_length=200, blank=True,
                                          verbose_name=_('Transliteración'))
    pronunciation     = models.CharField(max_length=200, blank=True,
                                          verbose_name=_('Pronunciación'))
    lemma             = models.ForeignKey('linguistics.Lemma', on_delete=models.SET_NULL,
                                           null=True, blank=True,
                                           related_name='original_words',
                                           verbose_name=_('Lema'))
    strong            = models.ForeignKey('linguistics.StrongEntry', on_delete=models.SET_NULL,
                                           null=True, blank=True,
                                           related_name='original_words',
                                           verbose_name=_('Strong'))
    part_of_speech    = models.ForeignKey('linguistics.PartOfSpeech', on_delete=models.SET_NULL,
                                           null=True, blank=True,
                                           related_name='original_words',
                                           verbose_name=_('Categoría gramatical'))
    is_rtl            = models.BooleanField(default=True, verbose_name=_('RTL'),
                                             help_text=_('True si es de derecha a izquierda'))
    is_punctuation    = models.BooleanField(default=False, verbose_name=_('Es puntuación'))

    class Meta:
        verbose_name        = _('Palabra original')
        verbose_name_plural = _('Palabras originales')
        unique_together     = ('verse_original_version', 'position')
        indexes             = [
            models.Index(fields=['verse_original_version', 'position']),
            models.Index(fields=['text_normalized']),
            models.Index(fields=['strong']),
            models.Index(fields=['lemma']),
        ]

    @property
    def strong_number(self):
        return self.strong.number if self.strong else ''

    @property
    def morphology(self):
        return self.part_of_speech.code if self.part_of_speech else ''

    @property
    def lema(self):
        return self.lemma.text if self.lemma else ''

    @property
    def morph_scheme(self):
        return ''

    def __str__(self):
        return f"{self.text} [{self.position}]"


class VerseOriginalVersionWordMorphologyTranslation(models.Model):
    original_word = models.ForeignKey(VerseOriginalVersionWord, on_delete=models.CASCADE,
                                      related_name='morphology_translations',
                                      verbose_name=_('Palabra original'))
    language      = models.ForeignKey(Language, on_delete=models.CASCADE,
                                      related_name='original_word_morphology_translations',
                                        verbose_name=_('Idioma'))

    class Meta:
        verbose_name        = _('Traducción de morfología de palabra original')
        verbose_name_plural = _('Traducciones de morfología de palabras originales')
        unique_together     = ('original_word', 'language')
        indexes             = [
            models.Index(fields=['original_word', 'language']),
        ]

    def __str__(self):
        return f"{self.original_word} ({self.language.code})"



class VerseTranslationWord(models.Model):
    verse_translation = models.ForeignKey(VerseTranslation, on_delete=models.CASCADE,
                                          related_name='words',
                                          verbose_name=_('Verso traducción'))
    position       = models.PositiveIntegerField(verbose_name=_('Posición'),
                                                  help_text=_('Orden de la palabra en el verso'))
    text           = models.CharField(max_length=200, verbose_name=_('Texto'))
    is_punctuation = models.BooleanField(default=False, verbose_name=_('Es puntuación'))

    class Meta:
        verbose_name        = _('Palabra de traducción')
        verbose_name_plural = _('Palabras de traducción')
        unique_together     = ('verse_translation', 'position')
        indexes             = [
            models.Index(fields=['verse_translation', 'position']),
        ]

    def __str__(self):
        return f"{self.text} [{self.position}]"


class WordAlignment(models.Model):
    original_word    = models.ForeignKey(VerseOriginalVersionWord, on_delete=models.CASCADE,
                                         related_name='alignments',
                                         verbose_name=_('Palabra original'))
    translation_word = models.ForeignKey(VerseTranslationWord, on_delete=models.CASCADE,
                                         related_name='alignments',
                                         verbose_name=_('Palabra traducida'))
    confidence       = models.FloatField(default=1.0,
                                          verbose_name=_('Confianza'),
                                          help_text=_('Valor entre 0 y 1'))

    class Meta:
        verbose_name        = _('Alineación de palabras')
        verbose_name_plural = _('Alineaciones de palabras')
        unique_together     = ('original_word', 'translation_word')
        indexes             = [
            models.Index(fields=['original_word']),
            models.Index(fields=['translation_word']),
        ]

    def __str__(self):
        return f"{self.original_word} → {self.translation_word}"

