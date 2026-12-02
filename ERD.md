# CampusBot — Diagramme entité-relation

Source : `schema.sql` (v1.0.0). Détail des colonnes et contraintes : `DATABASE_SCHEMA.md`.
Légende : `PK` clé primaire · `FK` clé étrangère · `UK` unique · `o{` zéro ou plusieurs · `|o` zéro ou un · `||` exactement un.

```mermaid
erDiagram
    USERS ||--o{ CONVERSATIONS : "possède"
    CONVERSATIONS ||--o{ MESSAGES : "contient"
    MESSAGES ||--o{ MESSAGE_SOURCES : "cite"
    FAQS ||--o{ MESSAGE_SOURCES : "est citée par"
    CATEGORIES ||--o{ FAQS : "classe"
    FAQS ||--o| FAQ_EMBEDDINGS : "est vectorisée par"
    FAQS ||--o{ FAQ_FEEDBACK : "reçoit"
    USERS ||--o{ FAQ_FEEDBACK : "donne"

    USERS {
        uuid id PK
        citext email UK
        varchar matricule UK
        varchar password "hash Django"
        varchar full_name
        varchar program
        varchar study_level "nullable"
        varchar role "student | moderator | admin"
        boolean is_active "false = suspendu"
        varchar language "fr | en"
        varchar theme "system | light | dark"
        boolean notifications_enabled
        timestamptz last_login
        timestamptz created_at
        timestamptz updated_at
    }

    CATEGORIES {
        uuid id PK
        citext name UK
        varchar icon "file card cal award bld grid"
        integer position
        timestamptz created_at
        timestamptz updated_at
    }

    FAQS {
        uuid id PK
        uuid category_id FK "ON DELETE RESTRICT"
        varchar question "unique lower(question)"
        text answer
        boolean is_published
        integer view_count
        tsvector search_vector "colonne générée, config french"
        timestamptz created_at
        timestamptz updated_at
    }

    FAQ_EMBEDDINGS {
        uuid faq_id PK "FK vers FAQS"
        vector embedding "768 dimensions, index HNSW cosinus"
        varchar model
        char content_hash "SHA-256"
        timestamptz embedded_at
    }

    FAQ_FEEDBACK {
        uuid faq_id PK "FK vers FAQS"
        uuid user_id PK "FK vers USERS"
        boolean is_helpful
        timestamptz created_at
        timestamptz updated_at
    }

    ACADEMIC_EVENTS {
        uuid id PK
        varchar title
        date start_date
        date end_date "nullable"
        varchar icon
        timestamptz created_at
    }

    CONVERSATIONS {
        uuid id PK
        uuid user_id FK "ON DELETE CASCADE"
        varchar title
        timestamptz created_at
        timestamptz updated_at "date du dernier message"
    }

    MESSAGES {
        uuid id PK
        uuid conversation_id FK "ON DELETE CASCADE"
        varchar role "user | assistant"
        text content
        varchar answer_status "answered | no_answer, assistant seul"
        varchar generation_mode "llm | faq_fallback"
        varchar model
        integer latency_ms
        timestamptz created_at
    }

    MESSAGE_SOURCES {
        uuid message_id PK "FK vers MESSAGES"
        uuid faq_id PK "FK vers FAQS"
        smallint rank "UK avec message_id"
        real similarity "non exposé par l'API"
    }
```

Notes :
- `ACADEMIC_EVENTS` est volontairement isolée : table de contenu sans relation (gérée via Django Admin, décision D-10).
- Les tables techniques Django (`django_*`, `token_blacklist_*`) ne figurent pas ici.
- `FAQ_EMBEDDINGS` : l'absence de ligne ou un `content_hash` périmé correspond à `embedding_status = pending` côté API.
