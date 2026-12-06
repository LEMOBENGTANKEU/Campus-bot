from django.contrib import admin

from .models import AcademicEvent, Category, Faq, FaqFeedback


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'icon', 'position', 'created_at', 'updated_at')
    list_editable = ('icon', 'position')
    ordering = ('position', 'name')
    search_fields = ('name',)


@admin.register(Faq)
class FaqAdmin(admin.ModelAdmin):
    list_display = (
        'question',
        'category',
        'is_published',
        'view_count',
        'updated_at',
    )
    list_filter = ('is_published', 'category')
    list_editable = ('is_published',)
    search_fields = ('question', 'answer')
    ordering = ('-updated_at',)
    readonly_fields = ('view_count', 'created_at', 'updated_at')


@admin.register(FaqFeedback)
class FaqFeedbackAdmin(admin.ModelAdmin):
    list_display = ('faq', 'user', 'is_helpful', 'created_at', 'updated_at')
    list_filter = ('is_helpful',)
    search_fields = ('faq__question', 'user__email', 'user__matricule')
    ordering = ('-updated_at',)
    readonly_fields = ('created_at', 'updated_at')


@admin.register(AcademicEvent)
class AcademicEventAdmin(admin.ModelAdmin):
    list_display = ('title', 'start_date', 'end_date', 'icon', 'created_at')
    list_filter = ('icon',)
    search_fields = ('title',)
    ordering = ('start_date', 'title')
    readonly_fields = ('created_at',)
