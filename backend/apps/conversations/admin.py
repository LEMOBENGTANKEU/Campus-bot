from django.contrib import admin

from .models import Conversation, Message


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'created_at', 'updated_at')
    search_fields = ('title', 'user__email', 'user__matricule')
    ordering = ('-updated_at',)
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = (
        'conversation',
        'role',
        'answer_status',
        'generation_mode',
        'latency_ms',
        'created_at',
    )
    list_filter = ('role', 'answer_status', 'generation_mode')
    search_fields = ('content', 'conversation__title')
    ordering = ('created_at',)
    readonly_fields = ('created_at',)
