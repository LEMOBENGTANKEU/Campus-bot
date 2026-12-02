"""Config de l'application documents.

Réf. : ARCHITECTURE.md §2.2 (propriétaire : voir la matrice du planning).
"""
from django.apps import AppConfig


class DocumentsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.documents"
    label = "documents"
