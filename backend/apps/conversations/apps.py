"""Config de l'application conversations.

Réf. : ARCHITECTURE.md §2.2 (propriétaire : voir la matrice du planning).
"""
from django.apps import AppConfig


class ConversationsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.conversations"
    label = "conversations"
