# Guide de contribution — CampusBot

## Workflow Git

1. Partir de `dev` pour une fonctionnalité : `git switch dev && git pull origin dev`.
2. Créer une branche dédiée : `feature/<nom>`, `backend/<nom>`, `frontend/<nom>`, `database/<nom>` ou `docs/<nom>`.
3. Faire des commits petits et explicites.
4. Ouvrir une Pull Request vers `dev`.
5. La fusion dans `main` est réservée à une version validée.

## Convention des commits

```text
feat(frontend): ajouter l’écran de connexion
fix(backend): corriger la validation du profil
chore(database): ajouter les migrations pgvector
docs: documenter l’installation locale
ci: corriger le workflow frontend
```

## Branche commune

`dev` est la branche d’intégration commune. Elle doit rester compatible avec :

- le contrat `API_CONTRACT.md`
- les types `SHARED_TYPES.ts`
- le schéma `DATABASE_SCHEMA.md`
- les scripts CI

## Avant une Pull Request

### Frontend

```powershell
cd frontend
npm install
npm run typecheck
npm start
```

### Backend

```powershell
cd backend
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py test
.\.venv\Scripts\python.exe manage.py runserver
```

## Secrets

Ne jamais committer :

- `.env`
- clés Gemini
- mots de passe
- jetons GitHub
- clés SSH
- certificats

Les variables nécessaires sont documentées dans `.env.example` et `frontend/.env.example`.

## Critères d’une Pull Request

- Le code respecte les conventions du dossier concerné.
- Aucun secret n’a été ajouté.
- Le frontend respecte le contrat partagé.
- Le backend passe `django check` et les tests.
- Les migrations sont incluses lorsqu’elles sont nécessaires.
- La documentation est mise à jour en cas de changement d’API ou d’environnement.
