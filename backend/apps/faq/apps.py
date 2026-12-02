"""Config de l'application faq.

Réf. : ARCHITECTURE.md §2.2 (propriétaire : voir la matrice du planning).
"""
from django.apps import AppConfig


class FaqConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.faq"
    label = "faq"
