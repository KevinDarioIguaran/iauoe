from django.contrib import admin
from django import forms
from django.utils.html import format_html
from .models import (
    CountEvent, CountEventDay, CountMonthNote, CountYear, CountMonth, CountDay,
    GregorianYear, SeasonChangeEvent
)
from .widgets import ColorPickerWidget



class CountEventAdminForm(forms.ModelForm):
    class Meta:
        model = CountEvent
        fields = '__all__'
        widgets = {
            'color_count': ColorPickerWidget(),
        }


class CountEventDayInline(admin.TabularInline):
    model = CountEventDay
    extra = 1
    fields = ('day',)
    autocomplete_fields = ('day',)

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('day__month__year')


@admin.register(CountEvent)
class CountEventAdmin(admin.ModelAdmin):
    form = CountEventAdminForm
    list_display = ('title', 'color_preview', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('title', 'description', 'justification')
    inlines = [CountEventDayInline]
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('Información principal', {
            'fields': ('title', 'description', 'justification', 'color_count')
        }),
        ('Multimedia', {
            'fields': ('image', 'attachment')
        }),
        ('Metadatos', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def color_preview(self, obj):
        if not obj.color_count:
            return "-"
        return format_html(
            '<div style="display:flex;align-items:center;">'
            '<div style="width:20px;height:20px;border-radius:4px;'
            'border:1px solid #ccc;background:{};margin-right:6px;"></div>'
            '<code>{}</code>'
            '</div>',
            obj.color_count, obj.color_count
        )
    color_preview.short_description = "Color"
    color_preview.admin_order_field = "color_count"


@admin.register(SeasonChangeEvent)
class SeasonChangeEventAdmin(admin.ModelAdmin):
    form = CountEventAdminForm
    list_display = ('title', 'color_preview', 'created_at')
    search_fields = ('title', 'description', 'justification')
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('Información principal', {
            'fields': ('title', 'description', 'justification', 'color_count')
        }),
        ('Multimedia', {
            'fields': ('image', 'attachment')
        }),
        ('Metadatos', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def has_delete_permission(self, request, obj=None):
        return False

    def has_add_permission(self, request):
        return False

    def color_preview(self, obj):
        if not obj.color_count:
            return "-"
        return format_html(
            '<div style="display:flex;align-items:center;">'
            '<div style="width:20px;height:20px;border-radius:4px;'
            'border:1px solid #ccc;background:{};margin-right:6px;"></div>'
            '<code>{}</code>'
            '</div>',
            obj.color_count, obj.color_count
        )
    color_preview.short_description = "Color"
    color_preview.admin_order_field = "color_count"


@admin.register(CountYear)
class CountYearAdmin(admin.ModelAdmin):
    list_display = ('number',)
    search_fields = ('number',)
    ordering = ('number',)
    fields = ("number",)



@admin.register(CountMonth)
class CountMonthAdmin(admin.ModelAdmin):
    list_display = ('number', 'year', 'change_season')
    list_filter = ('change_season', 'year')
    search_fields = ('number', 'year__number')
    ordering = ('year', 'number')


@admin.register(CountDay)
class CountDayAdmin(admin.ModelAdmin):
    list_display = ('number', 'month')
    list_filter = ('month',)
    search_fields = ('number', 'month__number')
    ordering = ('month', 'number')


@admin.register(CountEventDay)
class CountEventDayAdmin(admin.ModelAdmin):
    list_display = ('event', 'day')
    list_filter = ('event',)
    search_fields = ('event__title', 'day__number')


@admin.register(CountMonthNote)
class CountMonthNoteAdmin(admin.ModelAdmin):
    list_display = ('year', 'month', 'notes_preview', 'created_at')
    list_filter = ('year', 'month', 'created_at')
    search_fields = ('notes', 'year__number', 'month__number')
    readonly_fields = ('created_at', 'updated_at')

    def notes_preview(self, obj):
        return obj.notes[:50] + '...' if len(obj.notes) > 50 else obj.notes
    notes_preview.short_description = 'Notas'


