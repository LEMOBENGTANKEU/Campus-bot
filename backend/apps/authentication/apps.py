"""Config de l'application ``authentication``.

Propriétaire : EKUMENE (J1-05 auth v1). WILLY crée le squelette (J1-01).
"""
from django.apps import AppConfig


class AuthenticationConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.authentication"
    label = "authentication"
