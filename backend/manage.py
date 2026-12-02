#!/usr/bin/env python
"""CampusBot — point d'entrée des commandes Django.

Usage courant (voir README) :
    python manage.py migrate
    python manage.py runserver 0.0.0.0:8000
    python manage.py shell
"""
import os
import sys


def main() -> None:
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "campusbot.settings")
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Impossible d'importer Django. Est-il installé et disponible sur "
            "PYTHONPATH ? (Ouvrir l'environnement virtuel d'abord : "
            "source .venv/bin/activate ou .venv\\Scripts\\activate.)"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
