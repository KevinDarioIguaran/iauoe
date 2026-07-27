from django.contrib import admin
from .models import Lemma, StrongEntry, PartOfSpeech, SourceVersion


@admin.register(Lemma)
class LemmaAdmin(admin.ModelAdmin):
    list_display = ('text', 'language')
    search_fields = ('text',)
    list_filter = ('language',)


@admin.register(StrongEntry)
class StrongEntryAdmin(admin.ModelAdmin):
    list_display = ('number', 'language', 'definition')
    search_fields = ('number',)
    list_filter = ('language',)


@admin.register(PartOfSpeech)
class PartOfSpeechAdmin(admin.ModelAdmin):
    list_display = ('code', 'description')
    search_fields = ('code',)


@admin.register(SourceVersion)
class SourceVersionAdmin(admin.ModelAdmin):
    list_display = ('name', 'version', 'imported_at')
    list_filter = ('imported_at',)
    search_fields = ('name', 'version')
    readonly_fields = ('imported_at',)
