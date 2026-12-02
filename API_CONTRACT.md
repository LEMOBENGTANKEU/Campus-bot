# CampusBot — Contrat d'intégration API v1
**React Native ⇄ Django REST Framework** · Version 1.0.0 (brouillon à valider) · 22 novembre 2026

Ce document est la source de vérité pour l'équipe frontend et l'équipe backend. La spécification machine équivalente est `openapi.yaml`, et la structure de données est dans `DATABASE_SCHEMA.md` / `schema.sql`. En cas de divergence, ce document prévaut, puis les autres sont corrigés.

Les points **non validés** sont marqués `⚠ D-xx` et listés en section 9. Le contrat les traite par une valeur par défaut raisonnable pour que les deux équipes puissent avancer sans attendre.

---

## 1. Conventions

| Sujet | Règle |
|---|---|
| Base URL | `/api/v1` (ex. `http://localhost:8000/api/v1`) |
| Format | JSON UTF-8, `Content-Type: application/json` |
| Authentification | `Authorization: Bearer <access_token>` sur tout sauf les endpoints marqués **Public** |
| Identifiants | UUID v4 en chaîne (`"3f6c1d52-9b1e-4c1a-8f4e-2a7d5b9c0e11"`) ⚠ D-17 |
| Dates | ISO 8601 UTC, ex. `"2026-11-22T09:30:00Z"` ; dates seules `"2026-11-30"` |
| Casse | `snake_case` pour tous les champs JSON |
| Langue des messages d'erreur | Français (`message`) ; les `code` sont stables et destinés au code client |
| Collections paginées | `{"count": 42, "next": "<url>|null", "previous": "<url>|null", "results": [...]}` ; paramètres `page` (défaut 1) et `page_size` (défaut 20, max 100) |
| Collections non paginées | `{"results": [...]}` |
| Valeurs inconnues | Le client ignore les champs inconnus (évolution rétrocompatible) |
| Corps vide | `204 No Content` (suppression, déconnexion) |
| Limitation de débit | `429` + en-tête `Retry-After` (secondes) ⚠ D-14 |

---

## 2. Authentification (JWT)

- Mécanisme : JWT `access` + `refresh` (djangorestframework-simplejwt).
- `access` : durée de vie **15 min**. `refresh` : **7 jours**, **rotation à chaque usage** et ancien refresh mis en liste noire ⚠ D-14.
- Le client mobile stocke les jetons dans le stockage sécurisé du système (Keychain / Keystore), jamais en clair.
- Flux client : sur `401` avec `code = TOKEN_INVALID` ou `AUTHENTICATION_REQUIRED` → appeler une seule fois `POST /auth/token/refresh/` (file d'attente des requêtes en échec), rejouer la requête ; si le refresh échoue → retour à l'écran de connexion.
- Un compte suspendu (`is_active = false`) ne peut plus se connecter, et ses refresh tokens sont invalidés immédiatement. Ses `access` expirent au plus tard sous 15 min ; chaque requête vérifie aussi `is_active` côté serveur.
- Les autorisations sont toujours évaluées côté serveur depuis la base ; le rôle renvoyé au client sert uniquement à l'affichage (afficher « Espace administrateur »).

---

## 3. Rôles et permissions

Légende : **P** public · **E** étudiant (tout utilisateur authentifié) · **M** modérateur ou administrateur · **A** administrateur seul.

| Rôle (`users.role`) | Capacités |
|---|---|
| `student` | Espace étudiant complet (FAQ, chat, historique, profil) |
| `moderator` | Espace étudiant + gestion des FAQ et catégories + statistiques ⚠ D-05 |
| `admin` | Tout, y compris la gestion des utilisateurs |

Règles transverses :
- Un utilisateur ne voit que **ses propres** conversations. Aucun endpoint n'expose le contenu des conversations aux administrateurs (statistiques agrégées uniquement) ⚠ D-12.
- Un administrateur ne peut pas modifier son propre rôle ni suspendre son propre compte (`CANNOT_MODIFY_SELF`).
- Les étudiants ne voient que les FAQ publiées (`is_published = true`).
- L'inscription publique crée toujours un `student`. Les rôles `moderator` et `admin` s'attribuent via `PATCH /admin/users/{id}/` (le premier admin est créé par commande `createsuperuser`).

---

## 4. Format d'erreur et codes

Toute erreur (4xx/5xx) a ce corps :

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Certains champs sont invalides.",
    "details": {
      "email": [{"code": "invalid", "message": "Adresse e‑mail invalide."}],
      "password": [{"code": "min_length", "message": "8 caractères minimum."}]
    },
    "request_id": "7c1b0f3a-5d4e-4a2b-9c88-0f6e2d1a9b34"
  }
}
```

`details` n'est présent que pour `VALIDATION_ERROR` (clé = nom du champ, `non_field_errors` pour les erreurs globales). Le frontend affiche `details.<champ>[0].message` sous le champ concerné (comportement des maquettes : bordure rouge + message).

| HTTP | `code` | Cas |
|---|---|---|
| 400 | `VALIDATION_ERROR` | Champ manquant, format ou longueur invalide, paramètre de requête invalide |
| 401 | `AUTHENTICATION_REQUIRED` | En-tête `Authorization` absent |
| 401 | `TOKEN_INVALID` | Jeton expiré, mal formé ou en liste noire |
| 401 | `INVALID_CREDENTIALS` | E‑mail ou mot de passe incorrect (message identique dans les deux cas) |
| 403 | `PERMISSION_DENIED` | Rôle insuffisant |
| 403 | `ACCOUNT_SUSPENDED` | Compte suspendu (renvoyé seulement si le mot de passe est correct) |
| 403 | `CANNOT_MODIFY_SELF` | Admin qui modifie son propre rôle/statut |
| 404 | `NOT_FOUND` | Ressource inexistante, non publiée (étudiant) ou n'appartenant pas à l'utilisateur |
| 409 | `EMAIL_ALREADY_REGISTERED` | E‑mail déjà utilisé |
| 409 | `MATRICULE_ALREADY_REGISTERED` | Matricule déjà utilisé |
| 409 | `CATEGORY_NAME_TAKEN` | Nom de catégorie déjà existant (insensible à la casse) |
| 409 | `FAQ_QUESTION_TAKEN` | Question de FAQ déjà existante (insensible à la casse) |
| 409 | `CATEGORY_NOT_EMPTY` | Suppression d'une catégorie contenant des FAQ (`details.faq_count`) |
| 429 | `RATE_LIMITED` | Trop de requêtes |
| 500 | `INTERNAL_ERROR` | Erreur serveur inattendue |
| 503 | `SERVICE_UNAVAILABLE` | Base de données ou dépendance critique indisponible |

Pour `CATEGORY_NOT_EMPTY`, `details` vaut `{"faq_count": 4}` (objet libre, sans tableau), seul cas où `details` n'est pas un dictionnaire de listes.

---

## 5. Correspondance écrans → endpoints

| # | Écran (maquette) | Endpoints |
|---|---|---|
| 1 | Splash / onboarding | aucun (état d'onboarding local à l'appareil) |
| 2 | Connexion / inscription | `POST /auth/login/` · `POST /auth/register/` |
| 3 | Tableau de bord | `GET /users/me/` · `GET /categories/` · `GET /academic-events/` · `GET /faqs/?ordering=-view_count&page_size=3`. Cloche de notifications : contenu statique en v1 ⚠ D-09 |
| 4 | Discussion CampusBot | `POST /chat/messages/` (suggestions de questions = constantes dans l'app) |
| 5 | FAQ + recherche + filtres | `GET /faqs/?q=&category=` · `GET /categories/` |
| 6 | Détail d'une FAQ | `GET /faqs/{id}/` · `PUT /faqs/{id}/feedback/` · bouton « Demander à CampusBot » = `POST /chat/messages/` avec la question de la FAQ |
| 7 | Historique | `GET /conversations/` · `GET /conversations/{id}/` · `DELETE /conversations/` (« Tout effacer ») |
| 8 | Profil et paramètres | `GET/PATCH /users/me/` · `POST /auth/logout/` |
| 9 | Admin : statistiques | `GET /admin/stats/overview/` |
| 10 | Admin : FAQ | `GET/POST /admin/faqs/` · `GET/PATCH/DELETE /admin/faqs/{id}/` |
| 11 | Admin : catégories | `GET/POST /admin/categories/` · `PATCH/DELETE /admin/categories/{id}/` |
| 12 | Admin : utilisateurs | `GET /admin/users/` · `PATCH /admin/users/{id}/` |

---

## 6. Endpoints — espace étudiant

### 6.1 Authentification

#### `POST /auth/register/` — Public
Crée un compte étudiant et connecte directement l'utilisateur.

Requête :
```json
{
  "email": "aicha.nguemo@uhy.cm",
  "matricule": "UHY24001",
  "full_name": "Aïcha Nguemo",
  "program": "Génie Logiciel",
  "study_level": "Licence 3",
  "password": "MotDePasse2026"
}
```
Règles : `email` valide, unique (insensible à la casse) ⚠ D-07 · `matricule` `^[A-Za-z]{2,4}\d{4,}$`, normalisé en majuscules, unique · `full_name` 3–150 car. · `program` 1–100 car. (liste proposée par l'app) ⚠ D-18 · `study_level` optionnel, ≤ 30 car. · `password` ≥ 8 car. ⚠ D-06.

Réponse `201` :
```json
{
  "user": {
    "id": "3f6c1d52-9b1e-4c1a-8f4e-2a7d5b9c0e11",
    "email": "aicha.nguemo@uhy.cm",
    "matricule": "UHY24001",
    "full_name": "Aïcha Nguemo",
    "program": "Génie Logiciel",
    "study_level": "Licence 3",
    "role": "student",
    "language": "fr",
    "theme": "system",
    "notifications_enabled": true,
    "created_at": "2026-11-22T09:30:00Z"
  },
  "tokens": {"access": "eyJhbGciOi...", "refresh": "eyJhbGciOi...", "expires_in": 900}
}
```
Erreurs : `400 VALIDATION_ERROR` · `409 EMAIL_ALREADY_REGISTERED` · `409 MATRICULE_ALREADY_REGISTERED` · `429`.

#### `POST /auth/login/` — Public
Requête : `{"email": "aicha.nguemo@uhy.cm", "password": "MotDePasse2026"}`
Réponse `200` : même corps que l'inscription (`user` + `tokens`).
Erreurs : `400` · `401 INVALID_CREDENTIALS` · `403 ACCOUNT_SUSPENDED` · `429`.

#### `POST /auth/token/refresh/` — Public
Requête : `{"refresh": "eyJhbGciOi..."}`
Réponse `200` : `{"access": "...", "refresh": "...", "expires_in": 900}` (l'ancien refresh est invalidé).
Erreurs : `401 TOKEN_INVALID` (inclut compte suspendu).

#### `POST /auth/logout/` — E
Requête : `{"refresh": "eyJhbGciOi..."}` · Réponse `204`. Met le refresh en liste noire. Idempotent : un refresh déjà invalide renvoie aussi `204`.

### 6.2 Profil

#### `GET /users/me/` — E
Réponse `200` : objet `user` (voir 6.1).

#### `PATCH /users/me/` — E
Champs modifiables (tous optionnels) : `full_name`, `program`, `study_level`, `language` (`fr`|`en`), `theme` (`system`|`light`|`dark`) ⚠ D-15, `notifications_enabled` (bool). `email`, `matricule`, `role` ne sont **pas** modifiables ici.
Réponse `200` : objet `user` mis à jour. Erreurs : `400`.

### 6.3 Catégories

#### `GET /categories/` — E
Catégories triées par `position` puis `name`. `faq_count` = nombre de FAQ **publiées**.
```json
{"results": [
  {"id": "b1c2...", "name": "Inscriptions", "icon": "file", "position": 1, "faq_count": 2},
  {"id": "b1c3...", "name": "Frais & paiements", "icon": "card", "position": 2, "faq_count": 2}
]}
```
`icon` ∈ `file`, `card`, `cal`, `award`, `bld`, `grid` (jeu d'icônes embarqué dans l'app).

### 6.4 FAQ

#### `GET /faqs/` — E
Paramètres : `q` (recherche texte, voir ci-dessous) · `category` (UUID) · `ordering` ∈ `-updated_at` (défaut), `question`, `-view_count` · `page`, `page_size`.
Recherche `q` : correspondance plein texte français sur question + réponse **ou** sous-chaîne (insensible à la casse) dans la question. Chaîne vide = pas de filtre.
```json
{
  "count": 10, "next": null, "previous": null,
  "results": [{
    "id": "e5a1...",
    "question": "Quel est le montant des frais de scolarité ?",
    "category": {"id": "b1c3...", "name": "Frais & paiements", "icon": "card"},
    "view_count": 389,
    "updated_at": "2026-11-12T08:00:00Z"
  }]
}
```
Un résultat vide renvoie `count: 0` (l'app affiche l'état vide « Aucun résultat »).

#### `GET /faqs/{id}/` — E
Incrémente atomiquement `view_count` (une fois par appel : l'app n'appelle qu'à l'ouverture de l'écran).
```json
{
  "id": "e5a1...",
  "question": "Quel est le montant des frais de scolarité ?",
  "answer": "Les frais de scolarité de la licence sont de 150 000 FCFA par an...",
  "category": {"id": "b1c3...", "name": "Frais & paiements", "icon": "card"},
  "view_count": 390,
  "updated_at": "2026-11-12T08:00:00Z",
  "my_feedback": null,
  "related": [{"id": "e5a2...", "question": "Comment payer via Orange Money ou MTN MoMo ?"}]
}
```
`my_feedback` : `true` | `false` | `null`. `related` : jusqu'à 2 autres FAQ publiées de la même catégorie. Erreur : `404 NOT_FOUND` (FAQ absente ou non publiée).

#### `PUT /faqs/{id}/feedback/` — E
Requête : `{"is_helpful": true}` · Réponse `200` : `{"is_helpful": true}`. Un seul avis par étudiant et par FAQ ; un nouvel appel remplace l'avis précédent.

### 6.4 bis Événements académiques

#### `GET /academic-events/` — E
Prochaines échéances (celles dont la date de fin, ou de début à défaut, n'est pas passée), triées par date croissante. Paramètre : `limit` (défaut 5, max 20). Gestion du contenu via l'interface Django Admin ⚠ D-10.
```json
{"results": [
  {"id": "a901...", "title": "Clôture des inscriptions", "start_date": "2026-11-30", "end_date": null, "icon": "file"},
  {"id": "a902...", "title": "Examens du semestre 1", "start_date": "2027-01-12", "end_date": "2027-01-22", "icon": "award"}
]}
```

### 6.5 Chatbot RAG et conversations

#### `POST /chat/messages/` — E
Envoie une question et reçoit la réponse de CampusBot (synchrone, pas de streaming) ⚠ D-04.

Requête :
```json
{"conversation_id": null, "content": "Quel est le montant des frais de scolarité ?"}
```
- `conversation_id` : `null` ou absent → crée une conversation (titre = 42 premiers caractères du message, puis aucun changement de titre). UUID existant → ajoute à cette conversation.
- `content` : 1–1000 caractères après suppression des espaces de bord.

Réponse `201` :
```json
{
  "conversation": {"id": "c7d0...", "title": "Quel est le montant des frais de scolarité", "created_at": "2026-11-22T09:31:00Z", "updated_at": "2026-11-22T09:31:02Z"},
  "user_message": {"id": "m001...", "role": "user", "content": "Quel est le montant des frais de scolarité ?", "answer_status": null, "generation_mode": null, "sources": [], "created_at": "2026-11-22T09:31:00Z"},
  "assistant_message": {
    "id": "m002...", "role": "assistant",
    "content": "La licence coûte 150 000 FCFA par an, payables en trois tranches...",
    "answer_status": "answered",
    "generation_mode": "llm",
    "sources": [{"faq_id": "e5a1...", "question": "Quel est le montant des frais de scolarité ?", "category": {"id": "b1c3...", "name": "Frais & paiements"}}],
    "created_at": "2026-11-22T09:31:02Z"
  }
}
```
Valeurs de `answer_status` (assistant) : `answered` (réponse fondée sur au moins une FAQ, `sources` non vide) ou `no_answer` (aucune FAQ pertinente : `content` = message de repli fixe de l'établissement, `sources` vide, `generation_mode` = `null`).
Valeurs de `generation_mode` : `llm` (reformulation par Gemini Flash à partir des FAQ retrouvées) ou `faq_fallback` (LLM indisponible : texte de la FAQ la plus pertinente, repris tel quel) ⚠ D-04.
L'app affiche chaque entrée de `sources` comme pastille « Source · FAQ <catégorie> » ouvrant `GET /faqs/{faq_id}/` (si ce détail renvoie `404`, l'app affiche « Cette FAQ n'est plus disponible »).

Erreurs : `400 VALIDATION_ERROR` · `404 NOT_FOUND` (conversation inconnue ou d'un autre utilisateur) · `429 RATE_LIMITED` · `503 SERVICE_UNAVAILABLE`.
En cas d'erreur, **rien n'est enregistré** (ni message utilisateur, ni conversation) : le client peut rejouer la requête telle quelle.

#### `GET /conversations/` — E
Conversations de l'utilisateur, plus récentes d'abord (`updated_at` décroissant). Paginé.
```json
{"count": 3, "next": null, "previous": null, "results": [
  {"id": "c7d0...", "title": "Frais de scolarité semestre 1", "created_at": "2026-11-22T09:31:00Z", "updated_at": "2026-11-22T09:31:02Z", "message_count": 2}
]}
```
Liste vide → l'app affiche l'état vide « Aucune conversation ».

#### `GET /conversations/{id}/` — E
Retourne la conversation et tous ses messages (ordre chronologique, 200 max ⚠ D-11).
```json
{
  "id": "c7d0...", "title": "Frais de scolarité semestre 1",
  "created_at": "2026-11-22T09:31:00Z", "updated_at": "2026-11-22T09:31:02Z", "message_count": 2,
  "messages": [ { "id": "m001...", "role": "user", "...": "..." }, { "id": "m002...", "role": "assistant", "...": "..." } ]
}
```
Les messages ont la même forme que dans `POST /chat/messages/`. Erreur : `404`.

#### `DELETE /conversations/` — E
Supprime **définitivement toutes** les conversations et messages de l'utilisateur (« Tout effacer »). Réponse `204`. Aucune suppression individuelle en v1 ⚠ D-11.

---

## 7. Endpoints — espace administrateur

Tous exigent le rôle **M** (modérateur ou admin), sauf `/admin/users/*` (**A**). Rôle insuffisant → `403 PERMISSION_DENIED`.

### 7.1 Statistiques

#### `GET /admin/stats/overview/` — M
Paramètre : `days` ∈ `7` (défaut), `30`. Les variations comparent la période à la précédente de même durée (`null` si la période précédente est vide). Définitions ⚠ D-13.
```json
{
  "period": {"from": "2026-11-16", "to": "2026-11-22", "days": 7},
  "kpis": {
    "questions": {"value": 3120, "change_pct": 12.0},
    "resolution_rate": {"value": 92.0, "change_pts": 3.0},
    "active_students": {"value": 1948},
    "published_faqs": {"value": 10}
  },
  "daily_activity": [{"date": "2026-11-16", "questions": 620}, {"date": "2026-11-17", "questions": 800}],
  "category_distribution": [{"category_id": "b1c3...", "name": "Frais & paiements", "consultations": 690, "percent": 28.4}],
  "top_faqs": [{"id": "e5a1...", "question": "Quel est le montant des frais de scolarité ?", "consultations": 389}]
}
```
- `questions` : nombre de messages `user` sur la période.
- `resolution_rate` : % de réponses `answered` parmi les réponses de l'assistant.
- `active_students` : utilisateurs distincts ayant envoyé ≥ 1 message sur la période.
- `published_faqs` : nombre actuel de FAQ publiées.
- `category_distribution` / `top_faqs` : basés sur `view_count` cumulé (consultations), `top_faqs` limité à 4.

### 7.2 FAQ

Représentation admin (`AdminFaq`) :
```json
{
  "id": "e5a1...", "category": {"id": "b1c3...", "name": "Frais & paiements", "icon": "card"},
  "question": "Quel est le montant des frais de scolarité ?",
  "answer": "Les frais de scolarité de la licence sont de 150 000 FCFA par an...",
  "is_published": true, "view_count": 389, "helpful_count": 41, "unhelpful_count": 3,
  "embedding_status": "ready",
  "created_at": "2026-10-01T10:00:00Z", "updated_at": "2026-11-12T08:00:00Z"
}
```
`embedding_status` : `ready` (vecteur à jour) ou `pending` (vecteur absent ou périmé ; la FAQ n'est pas encore utilisable par le chatbot RAG) ⚠ D-03.

| Méthode | URL | Détails |
|---|---|---|
| `GET` | `/admin/faqs/` | Paginé. Filtres : `q`, `category`, `is_published`, `ordering` ∈ `-updated_at` (défaut), `question`, `-view_count`. Retourne aussi les FAQ non publiées |
| `POST` | `/admin/faqs/` | Corps : `{"category_id": "uuid", "question": "…", "answer": "…", "is_published": true}`. → `201 AdminFaq` |
| `GET` | `/admin/faqs/{id}/` | → `200 AdminFaq` |
| `PATCH` | `/admin/faqs/{id}/` | Corps partiel (mêmes champs que `POST`). → `200 AdminFaq`. Si `question`, `answer` ou `is_published` changent, le vecteur est recalculé |
| `DELETE` | `/admin/faqs/{id}/` | → `204`. Supprime aussi avis, vecteur et références de sources |

Validation : `question` 3–300 car. · `answer` ≥ 15 car. (limite haute 5000) · `category_id` doit exister. Erreurs : `400` · `404` · `409 FAQ_QUESTION_TAKEN`.

### 7.3 Catégories

Représentation admin : `{"id": "b1c3...", "name": "Frais & paiements", "icon": "card", "position": 2, "faq_count": 4}` (`faq_count` compte **toutes** les FAQ, publiées ou non).

| Méthode | URL | Détails |
|---|---|---|
| `GET` | `/admin/categories/` | Non paginé, trié par `position` puis `name` |
| `POST` | `/admin/categories/` | Corps : `{"name": "Bourses", "icon": "grid", "position": 6}` (`icon` défaut `grid`, `position` défaut = dernière + 1). → `201` |
| `PATCH` | `/admin/categories/{id}/` | Corps partiel (`name`, `icon`, `position`). → `200` |
| `DELETE` | `/admin/categories/{id}/` | → `204`, ou `409 CATEGORY_NOT_EMPTY` si des FAQ existent (l'app affiche « Catégorie non vide : déplacez d'abord ses FAQ ») |

Validation : `name` 3–80 car., unique sans tenir compte de la casse. Erreurs : `400` · `404` · `409 CATEGORY_NAME_TAKEN`.

### 7.4 Utilisateurs — **A**

Représentation : 
```json
{"id": "3f6c...", "email": "brice.tchoumi@uhy.cm", "matricule": "UHY24017", "full_name": "Brice Tchoumi", "program": "Télécoms & Réseaux", "study_level": "Licence 2", "role": "student", "is_active": true, "last_login": "2026-11-21T18:02:11Z", "created_at": "2026-10-03T07:45:00Z"}
```

| Méthode | URL | Détails |
|---|---|---|
| `GET` | `/admin/users/` | Paginé. Filtres : `q` (nom, e‑mail ou matricule, sous-chaîne), `role`, `is_active`, `ordering` ∈ `full_name` (défaut), `-created_at` |
| `PATCH` | `/admin/users/{id}/` | Corps : `{"role": "moderator"}` et/ou `{"is_active": false}` → `200` utilisateur. `is_active=false` invalide ses refresh tokens |

Erreurs : `400` · `403 CANNOT_MODIFY_SELF` · `404`. Pas de création ni de suppression d'utilisateur en v1 ⚠ D-11.

---

## 8. Pipeline RAG — comportement contractuel du chatbot

Le backend applique ces étapes pour chaque `POST /chat/messages/`. Les valeurs entre crochets sont des paramètres de configuration ⚠ D-01, D-02.

1. **Validation** du message, rattachement ou création de la conversation.
2. **Vectorisation** de la question avec le modèle d'embedding Gemini configuré (dimension 768). Si l'API d'embedding échoue : **repli sur la recherche plein texte** PostgreSQL (même moteur que `GET /faqs/?q=`).
3. **Recherche** pgvector (distance cosinus) parmi les FAQ **publiées** disposant d'un vecteur : `top_k = 4`, similarité minimale `0,55`.
4. **Aucun candidat** → réponse `no_answer` (message de repli fixe : « Je n'ai pas trouvé de réponse fiable à cette question. Contactez la scolarité : scolarite@uhy.cm ou bureau 12, bâtiment A. », configurable, **sans appel au LLM**).
5. **Génération** (LangChain + Gemini Flash) avec les FAQ retrouvées comme seul contexte et les 6 derniers messages de la conversation pour la cohérence ⚠ D-12 : réponse en français, sans information absente du contexte. Si le modèle juge le contexte insuffisant, résultat traité comme `no_answer`.
6. **Échec du LLM** (timeout 15 s, quota, erreur) → `faq_fallback` : texte de la FAQ la mieux classée, `answered`.
7. **Enregistrement** en une transaction : message utilisateur, message assistant, sources (rang et score de similarité conservés en base mais **non exposés**), temps de réponse.

---

## 9. Décisions non validées

Chaque décision porte une valeur par défaut déjà intégrée au contrat. Une validation différente demande la modification indiquée.

| ID | Décision à valider | Valeur retenue (par défaut) | Impact si modifiée |
|---|---|---|---|
| D-01 | Modèle d'embedding Gemini et dimension | 768 dimensions (modèle à confirmer par le backend) | Colonne `vector(768)`, index HNSW, réindexation complète |
| D-02 | Seuils RAG | `top_k = 4`, similarité min `0,55` | Configuration seule ; à calibrer avec les vraies FAQ |
| D-03 | Calcul du vecteur à la création/modification d'une FAQ | Tâche asynchrone (`embedding_status` `pending` → `ready`) | Si synchrone : `embedding_status` toujours `ready`, latence admin plus longue |
| D-04 | Réponse du chat | Synchrone, sans streaming ; repli `faq_fallback` si le LLM échoue, plein texte si l'embedding échoue | Streaming (SSE) = nouveau endpoint, impact RN |
| D-05 | Permissions du rôle `moderator` | FAQ + catégories + statistiques, pas les utilisateurs | Matrice de permissions |
| D-06 | Longueur minimale du mot de passe | 8 caractères (les maquettes exigent 6 : à aligner côté frontend) | Validation front/back |
| D-07 | Ouverture de l'inscription | Publique, sans vérification d'e‑mail ni contrôle du matricule contre un registre officiel, sans restriction de domaine | Fort impact sécurité : peut exiger confirmation d'e‑mail ou liste blanche de matricules |
| D-08 | Mot de passe oublié / changement de mot de passe | **Hors v1** (absent des maquettes) ; recommandé avant mise en production | Nouveaux endpoints `/auth/password/*` + service e‑mail |
| D-09 | Notifications | Cloche statique, aucune API ni push ; `notifications_enabled` stocké seulement | Table `notifications`, jetons push |
| D-10 | Événements académiques | Lecture seule via API, gestion par l'interface Django Admin (aucun écran admin dans les maquettes) | Endpoints admin + écran |
| D-11 | Rétention et suppression | « Tout effacer » = suppression définitive ; pas de suppression unitaire, pas de suppression de compte ; conversations conservées sans limite de durée ; 200 messages max par conversation affichés | Politique RGPD / durée de rétention |
| D-12 | Confidentialité des conversations | Non accessibles aux administrateurs ; aucun export des questions sans réponse | Ajouter `GET /admin/stats/unanswered` (utile pour enrichir la FAQ) après accord éthique |
| D-13 | Définition des indicateurs | Voir 7.1 (résolution = `answered` ÷ réponses ; actifs = expéditeurs distincts ; consultations = `view_count`) | Requêtes d'agrégation |
| D-14 | Sécurité opérationnelle | `access` 15 min, `refresh` 7 j avec rotation ; limites : connexion 10/min/IP, inscription 5/h/IP, chat 20/min/utilisateur, autres 120/min/utilisateur | Configuration |
| D-15 | Thème (clair/sombre) | Synchronisé côté serveur (`users.theme`) | Peut rester local à l'appareil |
| D-16 | Langue du contenu | Contenu FAQ en français uniquement ; `language` n'agit que sur l'interface (l'option « English » des maquettes était simulée) | Contenu multilingue = modèle de données à étendre |
| D-17 | Identifiants | UUID partout | Types de clés |
| D-18 | Filière et niveau | Texte libre ; la liste de choix est fournie par l'application | Table `programs` + endpoint de lecture |
