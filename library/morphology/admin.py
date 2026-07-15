from django.contrib import admin
from .models import MorphologyEntry


@admin.register(MorphologyEntry)
class MorphologyEntryAdmin(admin.ModelAdmin):
    list_display = ('strong_entry', 'grammatical_type', 'gender', 'number', 'hebrew_stem')
    list_filter = ('grammatical_type', 'gender', 'number', 'hebrew_stem')
    search_fields = ('strong_entry__strong_number', 'strong_entry__transliteration')
    raw_id_fields = ('strong_entry', 'root_entry')
