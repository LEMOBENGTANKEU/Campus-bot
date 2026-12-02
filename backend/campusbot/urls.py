"""CampusBot — configuration URL du projet.

Le contrat d'API (API_CONTRACT.md §1) fixe la base URL ``/api/v1``.
Chaque app expose sa portion sous ``/api/v1/<prefix>/``.
"""
from django.conf import settings
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path(
        "api/docs/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
    # Contrat API v1 — /api/v1
    path("api/v1/auth/", include("apps.authentication.urls")),
    path("api/v1/", include("apps.faq.urls")),
    path("api/v1/", include("apps.conversations.urls")),
    path("api/v1/", include("apps.rag.urls")),
    path("api/v1/", include("apps.documents.urls")),
    # NOTE (J1-05, EKUMENE) : l'endpoint de santé /api/v1/health/ sera monté ici
    # une fois le module apps/core livré. À activer :
    #   path("api/v1/", include("apps.core.urls")),
]

if settings.DEBUG:
    try:
        import debug_toolbar

        urlpatterns = [path("__debug__/", include(debug_toolbar.urls))] + urlpatterns
    except ImportError:
        pass
