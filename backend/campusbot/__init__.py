"""CampusBot — package du projet Django.

Importe le client Celery pour que Django le détecte au démarrage.
Réf. : https://docs.celeryq.dev/en/stable/getting-started/first-steps-with-django.html
"""
from .celery import app as celery_app

__all__ = ("celery_app",)
