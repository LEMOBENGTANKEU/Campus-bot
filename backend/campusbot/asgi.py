"""ASGI entrypoint (WebSockets / streaming si D-04 évolue)."""
import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "campusbot.settings")
application = get_asgi_application()
