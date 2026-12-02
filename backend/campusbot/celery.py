"""Client Celery de CampusBot.

Broker + backend de résultat : Redis. Voir docker-compose.yml (service redis).
Tâches déclarées dans les apps (ingestion documents, recalc d'embeddings, …).
Réf. : https://docs.celeryq.dev/en/stable/getting-started/first-steps-with-django.html
"""
import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "campusbot.settings")

app = Celery("campusbot")
# Charger les tâches via les paramètres Django (CELERY_TASK_*).
app.config_from_object("django.conf:settings", namespace="CELERY")
# Scanner les packages déclarés dans INSTALLED_APPS.
app.autodiscover_tasks()
