# Organisation des branches — CampusBot

## Branches prévues

| Branche | Usage |
|---|---|
| `main` | Version stable, livrable et déployable |
| `dev` | Intégration commune des équipes |
| `Frontend` | Travail React Native / Expo |
| `Backend` | Travail Django REST Framework |
| `Database` | Travail PostgreSQL, migrations et pgvector |

## Règle de fusion

```text
feature/*  -> dev -> main
Frontend   -> dev -> main
Backend    -> dev -> main
Database   -> dev -> main
docs/*     -> dev -> main
```

Les branches techniques ne doivent pas être poussées directement vers `main`. Elles passent par une Pull Request vers `dev`, puis une validation commune vers `main`.

## Préparation commune minimale

Chaque branche doit contenir ou respecter :

- `.gitignore`
- `.env.example`
- `CONTRIBUTING.md`
- `API_CONTRACT.md`
- `SHARED_TYPES.ts`
- `DATABASE_SCHEMA.md`
- les workflows dans `.github/workflows`
- aucune clé secrète dans le dépôt

## Synchronisation

```powershell
git switch dev
git pull origin dev
git switch <votre-branche>
git merge dev
```

En cas de conflit, résoudre d’abord les fichiers du contrat partagé, puis relancer les vérifications frontend et backend.
