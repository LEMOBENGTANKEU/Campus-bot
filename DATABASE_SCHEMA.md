# CampusBot — Schéma de base de données
**PostgreSQL 16+ · pgvector ≥ 0.5 (index HNSW)** · Version 1.0.0 (brouillon à valider) · 22 novembre 2026

Documents liés : `schema.sql` (DDL exécutable), `ERD.md` (diagramme), `API_CONTRACT.md` (contrat REST, décisions `D-xx`), `openapi.yaml`.

---

## 1. Principes

- **Neuf tables métier** seulement, chacune justifiée par un écran ou un endpoint (voir section 5). Rien n'est stocké « au cas où ».
- Clés primaires **UUID** (`gen_random_uuid()`, natif depuis PostgreSQL 13) partout ⚠ D-17.
- Horodatages en `timestamptz` (UTC). `created_at` / `updated_at` quand la ressource est modifiable.
- Les énumérations sont des `varchar` + `CHECK` (et non des types `ENUM`) pour faciliter les migrations Django.
- Extensions requises : `citext` (e‑mail et noms insensibles à la casse), `pg_trgm` (recherche par sous-chaîne), `vector` (pgvector).
- Les tables techniques Django (`django_migrations`, `django_content_type`, `django_admin_log`, `django_session`, `token_blacklist_*` pour SimpleJWT) sont créées par les migrations et ne sont pas redéfinies ici.
- **Source de vérité en développement** : modèles Django + migrations. `schema.sql` est la référence commune pour valider les modèles (noms, types, contraintes, index) ; toute divergence est corrigée dans les deux sens avant fusion.

---

## 2. Tables

### 2.1 `users`
Modèle utilisateur personnalisé Django (`AUTH_USER_MODEL`, dérivé de `AbstractBaseUser`, identifiant de connexion = `email`). `is_staff` n'est pas stocké : l'accès à l'interface Django Admin se déduit de `role = 'admin'`.

| Colonne | Type | Contraintes | Rôle |
|---|---|---|---|
| `id` | uuid | **PK**, défaut `gen_random_uuid()` | Identifiant |
| `email` | citext | NOT NULL, **UNIQUE** | Identifiant de connexion |
| `matricule` | varchar(20) | NOT NULL, **UNIQUE**, `~ '^[A-Z]{2,4}[0-9]{4,}$'` | Matricule étudiant (stocké en majuscules) |
| `password` | varchar(128) | NOT NULL | Hash Django (jamais exposé) |
| `full_name` | varchar(150) | NOT NULL, longueur ≥ 3 | Nom affiché |
| `program` | varchar(100) | NOT NULL | Filière ⚠ D-18 |
| `study_level` | varchar(30) | NULL | Niveau (ex. « Licence 3 ») |
| `role` | varchar(10) | NOT NULL, défaut `student`, ∈ {`student`,`moderator`,`admin`} | Rôle ⚠ D-05 |
| `is_active` | boolean | NOT NULL, défaut `true` | `false` = compte suspendu |
| `language` | varchar(2) | NOT NULL, défaut `fr`, ∈ {`fr`,`en`} | Préférence d'interface ⚠ D-16 |
| `theme` | varchar(6) | NOT NULL, défaut `system`, ∈ {`system`,`light`,`dark`} | Préférence de thème ⚠ D-15 |
| `notifications_enabled` | boolean | NOT NULL, défaut `true` | Paramètre « Notifications » ⚠ D-09 |
| `last_login` | timestamptz | NULL | Dernière connexion (champ Django) |
| `created_at`, `updated_at` | timestamptz | NOT NULL, défaut `now()` | Audit minimal |

Index : `UNIQUE(email)`, `UNIQUE(matricule)`, partiel sur `role` (`<> 'student'`), GIN trigramme sur `full_name` et `matricule` (recherche admin).

### 2.2 `categories`

| Colonne | Type | Contraintes | Rôle |
|---|---|---|---|
| `id` | uuid | **PK** | |
| `name` | citext | NOT NULL, **UNIQUE**, longueur 3–80 | Nom (unicité insensible à la casse) |
| `icon` | varchar(10) | NOT NULL, défaut `grid`, ∈ {`file`,`card`,`cal`,`award`,`bld`,`grid`} | Clé d'icône embarquée dans l'app |
| `position` | integer | NOT NULL, défaut 0, ≥ 0 | Ordre d'affichage |
| `created_at`, `updated_at` | timestamptz | NOT NULL | |

Pas de `slug` : les filtres utilisent l'UUID.

### 2.3 `faqs`

| Colonne | Type | Contraintes | Rôle |
|---|---|---|---|
| `id` | uuid | **PK** | |
| `category_id` | uuid | NOT NULL, **FK → categories(id) ON DELETE RESTRICT** | Catégorie (RESTRICT = suppression refusée si FAQ présentes → API `409 CATEGORY_NOT_EMPTY`) |
| `question` | varchar(300) | NOT NULL, longueur ≥ 3, **UNIQUE sur `lower(question)`** | |
| `answer` | text | NOT NULL, longueur 15–5000 | |
| `is_published` | boolean | NOT NULL, défaut `true` | Visible des étudiants et utilisable par le RAG |
| `view_count` | integer | NOT NULL, défaut 0, ≥ 0 | Consultations (détail ouvert) |
| `created_at`, `updated_at` | timestamptz | NOT NULL | `updated_at` ne change **pas** lors d'un simple incrément de `view_count` (trigger conditionnel) |
| `search_vector` | tsvector | **GENERATED ALWAYS … STORED** : `to_tsvector('french', question || ' ' || answer)` | Recherche plein texte |

Index : GIN sur `search_vector` ; GIN trigramme sur `question` ; B‑tree partiels sur `(updated_at DESC)` et `(view_count DESC)` pour les FAQ publiées ; B‑tree sur `category_id`.
L'incrément de `view_count` doit se faire par `UPDATE … SET view_count = view_count + 1` atomique, sans réécrire les autres colonnes.

### 2.4 `faq_embeddings`
Vecteur RAG, relation **1:1** avec `faqs`. Table séparée pour que les requêtes courantes sur `faqs` ne chargent jamais les vecteurs.

| Colonne | Type | Contraintes | Rôle |
|---|---|---|---|
| `faq_id` | uuid | **PK**, **FK → faqs(id) ON DELETE CASCADE** | |
| `embedding` | vector(768) | NOT NULL | Vecteur de `question + réponse` ⚠ D-01 |
| `model` | varchar(80) | NOT NULL | Modèle d'embedding utilisé (permet de détecter un changement de modèle) |
| `content_hash` | char(64) | NOT NULL | SHA‑256 hex de `question || '\n' || answer` au moment du calcul |
| `embedded_at` | timestamptz | NOT NULL, défaut `now()` | |

Index : **HNSW** `vector_cosine_ops` (`m = 16`, `ef_construction = 64`). Similarité = `1 − (embedding <=> vecteur_requête)`.
**`embedding_status`** (API admin) est **calculé** : `ready` si la ligne existe et `content_hash` correspond au contenu courant, sinon `pending` ⚠ D-03. Une FAQ `pending` ou non publiée n'est jamais retournée par la recherche vectorielle.

Schéma de requête de référence pour la recherche RAG (le backend l'applique via l'ORM ou du SQL brut) :
```sql
SELECT f.id, 1 - (e.embedding <=> :query_vec) AS similarity
FROM faq_embeddings e
JOIN faqs f ON f.id = e.faq_id
WHERE f.is_published
ORDER BY e.embedding <=> :query_vec
LIMIT 4;   -- puis filtre applicatif : similarity >= 0.55 (D-02)
```

### 2.5 `faq_feedback`

| Colonne | Type | Contraintes | Rôle |
|---|---|---|---|
| `faq_id` | uuid | **PK (1/2)**, FK → faqs(id) ON DELETE CASCADE | |
| `user_id` | uuid | **PK (2/2)**, FK → users(id) ON DELETE CASCADE | |
| `is_helpful` | boolean | NOT NULL | 👍 / 👎 |
| `created_at`, `updated_at` | timestamptz | NOT NULL | |

Clé composite = un seul avis par étudiant et par FAQ (l'appel `PUT` remplace l'avis). Alimente `helpful_count` / `unhelpful_count` de l'API admin.

### 2.6 `academic_events`
Échéances affichées sur le tableau de bord. Aucune relation. Gérée via Django Admin ⚠ D-10.

| Colonne | Type | Contraintes |
|---|---|---|
| `id` | uuid | **PK** |
| `title` | varchar(150) | NOT NULL, longueur ≥ 3 |
| `start_date` | date | NOT NULL |
| `end_date` | date | NULL, `≥ start_date` |
| `icon` | varchar(10) | NOT NULL, défaut `cal`, même jeu que `categories.icon` |
| `created_at` | timestamptz | NOT NULL |

Index : expression `(COALESCE(end_date, start_date)), start_date` pour « événements à venir ».

### 2.7 `conversations`

| Colonne | Type | Contraintes | Rôle |
|---|---|---|---|
| `id` | uuid | **PK** | |
| `user_id` | uuid | NOT NULL, **FK → users(id) ON DELETE CASCADE** | Propriétaire |
| `title` | varchar(80) | NOT NULL | 42 premiers caractères du premier message |
| `created_at` | timestamptz | NOT NULL | |
| `updated_at` | timestamptz | NOT NULL | Date du dernier message, maintenue par trigger sur `messages` |

Index : `(user_id, updated_at DESC)` (liste de l'historique).

### 2.8 `messages`

| Colonne | Type | Contraintes | Rôle |
|---|---|---|---|
| `id` | uuid | **PK** | |
| `conversation_id` | uuid | NOT NULL, **FK → conversations(id) ON DELETE CASCADE** | |
| `role` | varchar(9) | NOT NULL, ∈ {`user`,`assistant`} | |
| `content` | text | NOT NULL, non vide ; ≤ 1000 car. si `role = 'user'` | |
| `answer_status` | varchar(9) | NULL, ∈ {`answered`,`no_answer`} | Assistant seulement |
| `generation_mode` | varchar(12) | NULL, ∈ {`llm`,`faq_fallback`} | Assistant `answered` seulement |
| `model` | varchar(60) | NULL | Modèle LLM (traçabilité ; assistant) |
| `latency_ms` | integer | NULL, ≥ 0 | Temps de traitement (assistant) |
| `created_at` | timestamptz | NOT NULL | |

Contrainte de cohérence `messages_role_fields_check` : un message `user` n'a ni statut, ni mode, ni modèle, ni latence ; un message `assistant` a toujours un `answer_status`, avec `generation_mode` renseigné si `answered` et nul si `no_answer`.
Index : `(conversation_id, created_at)` ; partiels sur `created_at` pour `role = 'user'` (compter questions et étudiants actifs) et sur `(created_at, answer_status)` pour `role = 'assistant'` (taux de résolution).

### 2.9 `message_sources`
FAQ ayant servi à construire une réponse assistant (relation N:N `messages` ↔ `faqs`).

| Colonne | Type | Contraintes | Rôle |
|---|---|---|---|
| `message_id` | uuid | **PK (1/2)**, FK → messages(id) ON DELETE CASCADE | |
| `faq_id` | uuid | **PK (2/2)**, FK → faqs(id) ON DELETE CASCADE | Supprimer une FAQ retire la source de l'historique (le message reste) |
| `rank` | smallint | NOT NULL, ≥ 1, **UNIQUE (message_id, rank)** | Ordre de pertinence |
| `similarity` | real | NULL, entre 0 et 1 | Score cosinus ; NULL en repli plein texte. **Non exposé par l'API** (calibration D-02) |

Règle applicative (non portée par une contrainte SQL) : des lignes n'existent que pour un message `assistant` avec `answer_status = 'answered'`.

---

## 3. Relations

| Relation | Cardinalité | Suppression |
|---|---|---|
| `users` 1 — N `conversations` | un étudiant a plusieurs conversations | CASCADE |
| `conversations` 1 — N `messages` | | CASCADE |
| `messages` N — N `faqs` via `message_sources` | | CASCADE des deux côtés |
| `categories` 1 — N `faqs` | | **RESTRICT** |
| `faqs` 1 — 0..1 `faq_embeddings` | | CASCADE |
| `faqs` 1 — N `faq_feedback` N — 1 `users` | | CASCADE |
| `academic_events` | indépendante | — |

Conséquence : « Tout effacer » (`DELETE /conversations/`) supprime en cascade messages et sources de l'utilisateur ; la suppression d'un utilisateur (hors périmètre API v1, ⚠ D-11) supprimerait aussi ses conversations et avis.

---

## 4. Règles d'intégrité gérées par triggers

| Trigger | Table | Effet |
|---|---|---|
| `trg_*_updated` | `users`, `categories`, `faq_feedback` | `updated_at := now()` à chaque modification |
| `trg_faqs_updated` | `faqs` | `updated_at := now()` uniquement si `question`, `answer`, `category_id` ou `is_published` change |
| `trg_messages_touch` | `messages` (après INSERT) | `conversations.updated_at := messages.created_at` |

Django maintient aussi ces champs côté application ; les triggers garantissent la cohérence pour toute écriture SQL directe (scripts, import de FAQ).

---

## 5. Cohérence application ↔ API ↔ base

| Fonctionnalité (écran) | Endpoint | Tables / colonnes |
|---|---|---|
| Inscription, connexion, profil (2, 8) | `/auth/*`, `/users/me/` | `users` (+ tables `token_blacklist_*`) |
| Catégories du tableau de bord et filtres FAQ (3, 5) | `/categories/` | `categories`, comptage de `faqs.is_published` |
| Liste, recherche, détail FAQ (5, 6) | `/faqs/`, `/faqs/{id}/` | `faqs` (`search_vector`, `view_count`) |
| 👍 / 👎 (6) | `/faqs/{id}/feedback/` | `faq_feedback` |
| Échéances (3) | `/academic-events/` | `academic_events` |
| Questions populaires (3) | `/faqs/?ordering=-view_count` | `faqs.view_count` |
| Chat RAG (4) | `/chat/messages/` | `faq_embeddings`, `faqs`, `conversations`, `messages`, `message_sources` |
| Historique (7) | `/conversations/…` | `conversations`, `messages`, `message_sources` |
| Stats admin (9) | `/admin/stats/overview/` | `messages` (questions, résolution, actifs), `faqs` (publiées, consultations), `categories` |
| Gestion FAQ (10) | `/admin/faqs/…` | `faqs`, `faq_embeddings` (`embedding_status`), `faq_feedback` (compteurs) |
| Gestion catégories (11) | `/admin/categories/…` | `categories` (RESTRICT → `CATEGORY_NOT_EMPTY`) |
| Gestion utilisateurs (12) | `/admin/users/…` | `users.role`, `users.is_active` |

Champs API calculés (non stockés) : `faq_count`, `message_count`, `my_feedback`, `related`, `helpful_count`, `unhelpful_count`, `embedding_status`, `change_pct`, `percent`.

---

## 6. Indications d'implémentation Django (sans code)

- `AUTH_USER_MODEL` personnalisé avec identifiant UUID, **à définir avant la première migration** (impossible à changer proprement ensuite).
- Le champ vecteur et l'index HNSW se déclarent avec le paquet `pgvector` pour Django ; la migration doit exécuter `CREATE EXTENSION` pour `citext`, `pg_trgm` et `vector` avant les tables.
- La colonne `search_vector` est une colonne générée : les modèles la déclarent en lecture seule (ou la laissent hors modèle et filtrent en SQL).
- Le recalcul du vecteur (création/modification de FAQ) est déclenché par le service FAQ, pas par la base ⚠ D-03. Une commande de gestion de réindexation complète est nécessaire après tout changement de modèle d'embedding (D-01).
- Les contraintes `CHECK` et les index partiels doivent être déclarés dans les `Meta.constraints` / `Meta.indexes` des modèles pour rester alignés avec `schema.sql`.

---

## 7. Décisions non validées touchant la base

| ID | Sujet | Conséquence sur le schéma |
|---|---|---|
| D-01 | Modèle d'embedding Gemini et dimension | `vector(768)`, index HNSW ; un autre modèle impose une migration et une réindexation complète |
| D-02 | Seuils RAG | Aucun (configuration) ; `message_sources.similarity` conservé pour calibrer |
| D-03 | Calcul asynchrone des vecteurs | `faq_embeddings` absente/périmée = `pending` ; sinon aucune colonne de statut à ajouter |
| D-05 | Rôle `moderator` | Valeur de `users.role` prévue ; permissions décidées côté API |
| D-09 | Notifications | Seul `users.notifications_enabled` existe ; pas de table `notifications` ni de jetons push |
| D-10 | Événements académiques | Table présente, sans API d'écriture |
| D-11 | Rétention / suppression de compte | Cascades définies, aucune purge automatique, pas de colonne de suppression logique |
| D-15 | Thème | `users.theme` supprimable si le thème reste local à l'appareil |
| D-17 | UUID partout | Types de toutes les clés |
| D-18 | Filière et niveau | Texte libre ; table `programs` à ajouter si une liste fermée est exigée |
