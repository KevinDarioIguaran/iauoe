from django.contrib import admin
from django.urls import path, reverse
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _

from library.texts.models import *


class CharacterTranslationInline(admin.TabularInline):
    model = CharacterTranslation
    extra = 0
    fields = ("character", "language",)


@admin.register(Character)
class CharacterAdmin(admin.ModelAdmin):
    list_display = ("phoenician", "hebrew", "greek",)
    search_fields = ("phoenician",)
    ordering = ("id",)
    inlines = (CharacterTranslationInline,)


@admin.register(CharacterTranslation)
class CharacterTranslationAdmin(admin.ModelAdmin):
    list_display = ("character", "language", "name")
    list_filter = ("language",)
    search_fields = ("name",)
    autocomplete_fields = ("character", "language")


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
    list_display = ("title_es", "catalog", "order")
    list_filter = ("catalog",)
    search_fields = ("title_es",)
    ordering = ("order",)
    inlines = (ChapterInline, BookTranslationInline)
    autocomplete_fields = ("catalog",)


@admin.register(BookTranslation)
class BookTranslationAdmin(admin.ModelAdmin):
    list_display = ("book", "language", "title", "chapter_count", "get_book_title_es")
    list_filter = ("language",)
    search_fields = ("title",)
    autocomplete_fields = ("book", "language")

    @admin.display(description="Título en español", ordering="book__title_es")
    def get_book_title_es(self, obj):
        return obj.book.title_es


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
    search_fields = ("book__title_es",)
    ordering = ("book", "number")
    inlines = (VerseInline, ChapterTranslationInline)
    autocomplete_fields = ("book",)


class VerseTranslationInline(admin.TabularInline):
    model = VerseTranslation
    extra = 0
    fields = ("language", "text")
    autocomplete_fields = ("language",)


@admin.register(Verse)
class VerseAdmin(admin.ModelAdmin):
    list_display = ("chapter", "number")
    list_filter = ("chapter__book",)
    search_fields = ("chapter__book__title_es",)
    ordering = ("chapter", "number")
    inlines = (VerseTranslationInline,)
    autocomplete_fields = ("chapter",)


@admin.register(VerseTranslation)
class VerseTranslationAdmin(admin.ModelAdmin):
    list_display = ("verse", "language")
    list_filter = ("language", "verse__chapter__book")
    search_fields = ("text",)
    autocomplete_fields = ("verse", "language")


@admin.register(ChapterTranslation)
class ChapterTranslationAdmin(admin.ModelAdmin):
    list_display = ("chapter", "language", "title")
    list_filter = ("language", "chapter__book")
    search_fields = ("title",)
    autocomplete_fields = ("chapter", "language")


@admin.register(CodexPage)
class CodexPageAdmin(admin.ModelAdmin):
    list_display = ('codex', 'page_number', 'image_preview')
    list_filter = ('codex',)
    search_fields = ('codex__title',)
    ordering = ('codex', 'page_number')
    list_per_page = 100

    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="max-height:40px;max-width:60px" />',
                obj.image.url,
            )
        return ''
    image_preview.short_description = _('Vista previa')


@admin.register(Codex)
class CodexAdmin(admin.ModelAdmin):
    list_display = ('title', 'status_badge', 'progress_bar', 'total_pages')
    search_fields = ('title',)
    actions = ['reprocess_pdf', 'clear_pages']

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path(
                '<int:pk>/status/',
                self.admin_site.admin_view(self.codex_status_json),
                name='library_codex_status',
            ),
        ]
        return custom_urls + urls

    def status_badge(self, obj):
        colors = {
            Codex.STATUS_PENDING: '#999',
            Codex.STATUS_PROCESSING: '#C65D3B',
            Codex.STATUS_DONE: '#2E7D32',
            Codex.STATUS_ERROR: '#C62828',
        }
        labels = dict(Codex.STATUS_CHOICES)
        color = colors.get(obj.status, '#999')
        return format_html(
            '<span style="color:{};font-weight:bold" data-codex-status="{}">{}</span>',
            color,
            obj.status,
            labels.get(obj.status, obj.status),
        )
    status_badge.short_description = _('Estado')

    def progress_bar(self, obj):
        if obj.total_pages == 0:
            return format_html('<span style="color:#999">-</span>')
        pct = int((obj.processed_pages / obj.total_pages) * 100) if obj.total_pages else 0
        color = '#C65D3B' if obj.status == Codex.STATUS_PROCESSING else '#2E7D32'
        return format_html(
            '<div style="display:flex;align-items:center;gap:6px">'
            '<div style="width:100px;height:8px;background:#eee;border-radius:4px;overflow:hidden">'
            '<div style="width:{}%;height:100%;background:{};border-radius:4px;transition:width 0.5s"></div>'
            '</div>'
            '<span style="font-size:11px;color:#555">{}/{} - {}%</span>'
            '</div>',
            pct, color,
            obj.processed_pages, obj.total_pages, pct,
        )
    progress_bar.short_description = _('Progreso')

    @admin.action(description=_('Reprocesar PDF'))
    def reprocess_pdf(self, request, queryset):
        from library.texts.tasks import process_codex_pdf
        for codex in queryset:
            codex.pages.all().delete()
            codex.status = Codex.STATUS_PENDING
            codex.total_pages = 0
            codex.processed_pages = 0
            codex.error_message = ''
            codex.task_id = ''
            codex.save(update_fields=[
                'status', 'total_pages', 'processed_pages', 'error_message', 'task_id',
            ])
            task = process_codex_pdf.delay(codex.id)
            Codex.objects.filter(pk=codex.pk).update(task_id=task.id)
        self.message_user(request, _('Reprocesamiento iniciado para los códigos seleccionados.'))

    @admin.action(description=_('Purgar páginas'))
    def clear_pages(self, request, queryset):
        for codex in queryset:
            codex.pages.all().delete()
            codex.status = Codex.STATUS_PENDING
            codex.total_pages = 0
            codex.processed_pages = 0
            codex.error_message = ''
            codex.task_id = ''
            codex.save(update_fields=[
                'status', 'total_pages', 'processed_pages', 'error_message', 'task_id',
            ])
        self.message_user(request, _('Páginas eliminadas para los códigos seleccionados.'))

    def codex_status_json(self, request, pk):
        from django.http import JsonResponse
        try:
            codex = Codex.objects.get(pk=pk)
            return JsonResponse({
                'status': codex.status,
                'processed_pages': codex.processed_pages,
                'total_pages': codex.total_pages,
                'error_message': codex.error_message,
            })
        except Codex.DoesNotExist:
            return JsonResponse({'error': 'not found'}, status=404)
