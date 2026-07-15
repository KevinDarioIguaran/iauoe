from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, PendingUser, EmailChangeCode
from django.utils.translation import gettext_lazy as _
from django.contrib.admin.models import LogEntry
from django.contrib.contenttypes.models import ContentType


class AppListFilter(admin.SimpleListFilter):
    title = _('Aplicación')
    parameter_name = 'app_label'

    def lookups(self, request, model_admin):
        apps = ContentType.objects.values_list('app_label', flat=True).distinct()
        return [(app, app) for app in apps]

    def queryset(self, request, queryset):
        if self.value():
            return queryset.filter(content_type__app_label=self.value())
        return queryset

@admin.register(LogEntry)
class LogEntryAdmin(admin.ModelAdmin):
    list_display = (
        'action_time', 'get_user_email', 'content_type',
        'object_repr', 'get_action_flag', 'change_message',
    )
    list_filter = ('action_flag', AppListFilter, 'user', 'content_type')
    search_fields = ('object_repr', 'change_message', 'user__email')
    date_hierarchy = 'action_time'

    def get_user_email(self, obj):
        return obj.user.email if obj.user else "—"
    get_user_email.short_description = 'Email del usuario'

    def get_action_flag(self, obj):
        return {
            1: "Creó",
            2: "Editó",
            3: "Eliminó"
        }.get(obj.action_flag, "¿?")
    get_action_flag.short_description = 'Acción'


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    model = CustomUser

    list_display = ('email', 'first_name', 'last_name', 'is_active', 'is_staff',)
    search_fields = ('email', 'first_name', 'last_name',)
    ordering = ('id',)

    readonly_fields = ('last_login',)

    fieldsets = (
        (None, {'fields': ('email', 'password',)}),
        ('Información personal', {
            'fields': ('first_name', 'last_name', 'phone_number', 'bio', 'profile_image', 'is_profile_image_public')
        }),
        ('Permisos', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')
        }),
        ('Fechas importantes', {'fields': ('last_login',)}),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': (
                'email', 'first_name', 'last_name', 'phone_number',
                'password1', 'password2', 'is_active', 'is_staff', 'is_superuser'
            )
        }),
    )


@admin.register(PendingUser)
class PendingUserAdmin(admin.ModelAdmin):
    model = PendingUser

    list_display = ('email', 'created_at')
    search_fields = ('email',)
    ordering = ('created_at',)


@admin.register(EmailChangeCode)
class EmailChangeCodeAdmin(admin.ModelAdmin):
    model = EmailChangeCode

    list_display = ('user','created_at')
    search_fields = ('user__email', 'new_email', 'code')
    ordering = ('created_at',)