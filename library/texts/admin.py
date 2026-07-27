from django.contrib import admin
from django.urls import path, reverse
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _

from library.texts.models import *


@admin.register(Catalog)
class CatalogAdmin(admin.ModelAdmin):
    list_display = ("name", "description")
    search_fields = ("name",)
    ordering = ("name",)


class ChapterInline(admin.TabularInline):
    model = Chapter
    extra = 0
    fields = ("number",)
    ordering = ("number",)


class BookTranslationInline(admin.TabularInline):
    model = BookTranslation
    extra = 0
    fields = ("language", "title")
    autocomplete_fields = ("language",)


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ("title", "catalog", "order")
    list_filter = ("catalog",)
    search_fields = ("title",)
    ordering = ("order",)
    inlines = (ChapterInline, BookTranslationInline)
    autocomplete_fields = ("catalog",)


@admin.register(BookTranslation)
class BookTranslationAdmin(admin.ModelAdmin):
    list_display = ("book", "language", "title", "chapter_count")
    list_filter = ("language",)
    search_fields = ("title",)
    autocomplete_fields = ("book", "language")


class VerseInline(admin.TabularInline):
    model = Verse
    extra = 0
    fields = ("number",)
    ordering = ("number",)


class ChapterTranslationInline(admin.TabularInline):
    model = ChapterTranslation
    extra = 0
    fields = ("language", "title")
    autocomplete_fields = ("language",)


@admin.register(Chapter)
class ChapterAdmin(admin.ModelAdmin):
    list_display = ("book", "number")
    list_filter = ("book",)
    search_fields = ("book__title",)
    ordering = ("book", "number")
    inlines = (VerseInline, ChapterTranslationInline)
    autocomplete_fields = ("book",)


class VerseTranslationInline(admin.TabularInline):
    model = VerseTranslation
    extra = 0
    fields = ("text",)


@admin.register(Verse)
class VerseAdmin(admin.ModelAdmin):
    list_display = ("chapter", "number")
    list_filter = ("chapter__book",)
    search_fields = ("chapter__book__title",)
    ordering = ("chapter", "number")
    inlines = (VerseTranslationInline,)
    autocomplete_fields = ("chapter",)


@admin.register(VerseTranslation)
class VerseTranslationAdmin(admin.ModelAdmin):
    list_display = ("verse",)
    search_fields = ("text",)
    autocomplete_fields = ("verse",)


@admin.register(OriginalTextVersion)
class OriginalTextVersionAdmin(admin.ModelAdmin):
    list_display = ("name", "language")
    list_filter = ("language",)
    search_fields = ("name",)
    autocomplete_fields = ("language",)


class VerseOriginalVersionWordInline(admin.TabularInline):
    model = VerseOriginalVersionWord
    extra = 0
    fields = ("position", "text", "transliteration")
    ordering = ("position",)


@admin.register(VerseOriginalVersion)
class VerseOriginalVersionAdmin(admin.ModelAdmin):
    list_display = ("verse", "text_version")
    list_filter = ("text_version", "verse__chapter__book")
    search_fields = ("verse__chapter__book__title",)
    ordering = ("verse",)
    inlines = (VerseOriginalVersionWordInline,)
    autocomplete_fields = ("verse", "text_version")


@admin.register(VerseOriginalVersionWord)
class VerseOriginalVersionWordAdmin(admin.ModelAdmin):
    list_display = ("verse_original_version", "position", "text", "transliteration")
    list_filter = ("verse_original_version__text_version",)
    search_fields = ("text", "transliteration")
    autocomplete_fields = ("verse_original_version",)


@admin.register(ChapterTranslation)
class ChapterTranslationAdmin(admin.ModelAdmin):
    list_display = ("chapter", "language", "title")
    list_filter = ("language", "chapter__book")
    search_fields = ("title",)
    autocomplete_fields = ("chapter", "language")
