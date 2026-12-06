from django.contrib import admin

from .models import Conversation


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'created_at', 'updated_at')
    search_fields = ('title', 'user__email', 'user__matricule')
    ordering = ('-updated_at',)
    readonly_fields = ('created_at', 'updated_at')
