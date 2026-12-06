from django.contrib import admin

from .models import FaqEmbedding


@admin.register(FaqEmbedding)
class FaqEmbeddingAdmin(admin.ModelAdmin):
    list_display = ('faq', 'model', 'embedded_at')
    search_fields = ('faq__question', 'model', 'content_hash')
    readonly_fields = ('faq', 'embedding', 'model', 'content_hash', 'embedded_at')
