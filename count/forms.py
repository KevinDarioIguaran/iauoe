from django import forms
from .models import Event
from .widgets import TailwindColorPickerWidget


class EventAdminForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = '__all__'
        widgets = {
            'color_count': TailwindColorPickerWidget(),
            'description': forms.Textarea(attrs={'rows': 4, 'class': 'vLargeTextField'}),
            'justification': forms.Textarea(attrs={'rows': 4, 'class': 'vLargeTextField'}),
        }