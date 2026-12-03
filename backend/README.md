# CampusBot — Backend (Django REST Framework)

API REST de CampusBot : assistant universitaire RAG (recherche vectorielle
pgvector + génération Gemini), authentification JWT, FAQ, conversations et
gestion documentaire.

> **Source de vérité** : [`../API_CONTRACT.md`](../API_CONTRACT.md) (contrat d'API v1)
> et [`../DATABASE_SCHEMA.md`](../DATABASE_SCHEMA.md) (schéma 9 tables). En cas de
> divergence, le contrat prévaut.

---

## 1. Prérequis

- Python **3.10+** (Docker fourni, mais dev local possible)
- PostgreSQL **16+** avec l'extension `pgvector` ≥ 0.5
- Redis **7** (broker Celery)
- Une **clé Google AI** (Gemini) — voir §4

---

## 2. Démarrage rapide (Docker)

Depuis la **racine du dépôt** :

```bash
# 1. Variables d'environnement
cp .env.example .env          # puis renseigner GEMINI_API_KEY, DB_*, etc.

# 2. Tout lancer (postgres+pgvector, redis, backend, celery, beat, nginx)
docker compose up --build

# 3. Migrations + static (le service backend le fait déjà au démarrage ;
#    relancer manuellement si besoin)
docker compose exec backend python manage.py migrate
docker compose exec backend python manage.py collectstatic --noinput
```

L'API est exposée sur `http://localhost:8000` (direct Gunicorn) ou via Nginx
(`http://localhost`). La documentation Swagger : `http://localhost/api/docs/`.

---

## 3. Démarrage local (sans Docker)

```bash
cd backend

# Environnement
python -m venv .venv
source .venv/bin/activate          # Windows : .venv\Scripts\activate
pip install -r requirements.txt

# Variables
cd .. && cp .env.example .env      # renseigner
cd backend

# Base de données : activer les extensions pgvector + citext + pg_trgm
# (la migration initiale le fait ; sinon manuellement) :
psql -d campusbot -c 'CREATE EXTENSION IF NOT EXISTS vector;
                      CREATE EXTENSION IF NOT EXISTS citext;
                      CREATE EXTENSION IF NOT EXISTS pg_trgm;'

python manage.py migrate
python manage.py createsuperuser   # premier admin (rôle "admin")
python manage.py runserver 0.0.0.0:8000

# En parallèle, si besoin des tâches asynchrones :
python manage.py celery worker
python manage.py celery beat
```

---

## 4. Clé Google AI (J1-02)

1. Créer une clé sur [Google AI Studio](https://aistudio.google.com/apikey) (ou
   la Console Cloud pour les API Gemini).
2. La placer **uniquement** dans `.env` (`GEMINI_API_KEY=...`). Ne **jamais**
   la committer.
3. Valider clé + modèle d'embedding + dimension :

   ```bash
   python scripts/smoke_gemini.py
   ```

   Sortie attendue : `✓ embedding : 768 valeurs (modèle …)` et une génération
   Flash en français. Consigner le résultat dans [`docs/DECISIONS.md`](docs/DECISIONS.md).

---

## 5. Structure du projet

```
backend/
├── campusbot/            # Configuration du projet Django
│   ├── settings.py       #   Config globale (tout par variables d'env)
│   ├── urls.py           #   Routage principal (base /api/v1)
│   ├── celery.py         #   Client Celery (broker Redis)
│   ├── wsgi.py / asgi.py #   Entry points Gunicorn / ASGI
│   └── __init__.py       #   Déclare le client Celery
├── apps/                 # Applications Django modulaires
│   ├── authentication/   #   Users, rôles, JWT (propriétaire : EKUMENE)
│   ├── faq/              #   FAQ + catégories (EKUMENE CRUD / WILLY RAG)
│   ├── conversations/    #   Historique (RAYANNE models / EKUMENE views /
│   │                     #   WILLY views_ask)
│   ├── rag/             #   Moteur RAG (WILLY — J2-01)
│   └── documents/        #   Ingestion documents (MICHEL)
├── core/                 # Modules partagés (erreurs, pagination, throttles)
├── scripts/             # Scripts de maintenance (smoke_gemini, benchmarks)
├── tests/               # Tests transverses
├── requirements.txt     # Dépendances Python
├── Dockerfile           # Conteneurisation
└── manage.py            # Point d'entrée des commandes Django
```

> **Propriété des zones de code** (planning §2.2) : chaque app a un
> propriétaire qui crée ses migrations. Les fichiers partagés (`settings.py`,
> `urls.py`, `core/`) ne se modifient que via PR courte annoncée au point du
> matin.

---

## 6. Endpoints (rappel — détail dans `API_CONTRACT.md`)

Base : `/api/v1`

| Domaine | Exemples |
|---|---|
| Auth | `POST /auth/register/` · `POST /auth/login/` · `POST /auth/token/refresh/` |
| Profil | `GET /users/me/` · `PATCH /users/me/` |
| FAQ | `GET /faqs/?q=&category=` · `GET /faqs/{id}/` · `PUT /faqs/{id}/feedback/` |
| Chat RAG | `POST /chat/messages/` |
| Historique | `GET /conversations/` · `GET /conversations/{id}/` · `DELETE /conversations/` |
| Admin | `/admin/stats/` · `/admin/faqs/` · `/admin/categories/` · `/admin/users/` |

Format d'erreur standard (contrat §4) :

```json
{ "error": { "code": "VALIDATION_ERROR", "message": "…", "details": {}, "request_id": "…" } }
```

---

## 7. Tests

```bash
# Unitaires + intégration (Django)
python manage.py test

# Tests RAG avec faux (pas d'appel API)
pytest apps/rag/tests/ -m "not integration"

# Appel réel Gemini (clé requise)
pytest apps/rag/tests/ -m integration
```

---

## 8. Décisions d'architecture

Toute décision notable (modèle d'embedding, seuils, replis, quotas) est
consignée dans [`docs/DECISIONS.md`](docs/DECISIONS.md). Les points ouverts du
contrat y sont référencés par leur ID `D-xx`.
