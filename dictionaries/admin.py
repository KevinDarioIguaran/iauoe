from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from .models import SourceVersion, StrongsEntry, Definition, Derivation, LexicalRelation

@admin.register(SourceVersion)
class SourceVersionAdmin(admin.ModelAdmin):
    list_display = ('name', 'version', 'imported_at')
    list_filter = ('imported_at',)
    search_fields = ('name', 'version')
    readonly_fields = ('imported_at',)


class DefinitionInline(admin.TabularInline):
    model = Definition
    extra = 0
    fields = ('source', 'text')


class DerivationInline(admin.TabularInline):
    model = Derivation
    fk_name = 'entry'
    extra = 0
    fields = ('related_entry', 'text', 'type')


@admin.register(StrongsEntry)
class StrongsEntryAdmin(admin.ModelAdmin):
    list_display = ('strong_number', 'language', 'lemma', 'is_active', 'source_version')
    list_filter = ('language', 'is_active', 'source_version')
    search_fields = ('strong_number', 'lemma', 'transliteration', 'pronunciation')
    readonly_fields = ('created_at', 'updated_at')
    inlines = [DefinitionInline, DerivationInline]
    fieldsets = (
        (_('Información Básica'), {
            'fields': ('strong_number', 'language', 'lemma', 'transliteration', 'pronunciation')
        }),
        (_('Fuente y Estado'), {
            'fields': ('source_version', 'is_active', 'valid_from', 'valid_to')
        }),
        (_('Metadatos'), {
            'fields': ('extra_data', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Definition)
class DefinitionAdmin(admin.ModelAdmin):
    list_display = ('entry', 'source', 'text_preview')
    list_filter = ('source',)
    search_fields = ('entry__strong_number', 'entry__lemma', 'source', 'text')
    fields = ('entry', 'source', 'text', 'metadata')

    def text_preview(self, obj):
        return obj.text[:100] if obj.text else ''
    text_preview.short_description = _('Texto')


@admin.register(Derivation)
class DerivationAdmin(admin.ModelAdmin):
    list_display = ('entry', 'related_entry', 'type', 'text_preview')
    list_filter = ('type',)
    search_fields = ('entry__strong_number', 'related_entry__strong_number', 'text', 'type')
    fields = ('entry', 'related_entry', 'text', 'type', 'metadata')

    def text_preview(self, obj):
        return obj.text[:100] if obj.text else ''
    text_preview.short_description = _('Texto')


@admin.register(LexicalRelation)
class LexicalRelationAdmin(admin.ModelAdmin):
    list_display = ('from_entry', 'to_entry', 'relation_type', 'is_symmetric')
    list_filter = ('relation_type', 'is_symmetric')
    search_fields = ('from_entry__strong_number', 'to_entry__strong_number', 'relation_type')
    fields = ('from_entry', 'to_entry', 'relation_type', 'is_symmetric', 'metadata')