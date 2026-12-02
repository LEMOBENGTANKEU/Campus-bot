"""Config de l'application rag.

Réf. : ARCHITECTURE.md §2.2 (propriétaire : voir la matrice du planning).
"""
from django.apps import AppConfig


class RagConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.rag"
    label = "rag"
