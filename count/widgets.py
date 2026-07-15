from django import forms
from django.template.loader import render_to_string
from django.utils.safestring import mark_safe


class ColorPickerWidget(forms.TextInput):
    template_name = 'admin/widgets/color_picker.html'
    
    def render(self, name, value, attrs=None, renderer=None):
        context = {
            'name': name,
            'value': value or '#000000',
        }
        return mark_safe(render_to_string(self.template_name, context))
    
    class Media:
        js = ('admin/color_picker.js',)