from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from .models import User


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    ordering = ('email',)
    list_display = ('email', 'matricule', 'full_name', 'role', 'is_active', 'updated_at')
    list_filter = ('role', 'is_active', 'language', 'theme')
    search_fields = ('email', 'matricule', 'full_name')
    readonly_fields = ('last_login', 'created_at', 'updated_at')

    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Informations académiques', {
            'fields': ('matricule', 'full_name', 'program', 'study_level'),
        }),
        ('Permissions', {
            'fields': ('role', 'is_active', 'is_superuser', 'groups', 'user_permissions'),
        }),
        ('Préférences', {
            'fields': ('language', 'theme', 'notifications_enabled'),
        }),
        ('Audit', {'fields': ('last_login', 'created_at', 'updated_at')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': (
                'email',
                'password1',
                'password2',
                'matricule',
                'full_name',
                'program',
                'study_level',
                'role',
                'is_active',
            ),
        }),
    )
