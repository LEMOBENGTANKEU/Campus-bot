# CampusBot — Répartition des features frontend

Deux développeurs travaillent en parallèle après la fondation G0. Chaque feature possède un propriétaire unique, une branche, des dossiers exclusifs et une porte de validation autonome.

## 1. Équilibre

| Développeur | Features | Charge | Branches principales |
|---|---|---|---|
| **Dev A** | F1 Auth, F3 Chat, F5 Historique, F6 Profil, F7 Admin stats | 5 features ; forte intégration session/navigation | `feature/f1-auth`, `feature/f3-chat`, `feature/f5-history`, `feature/f6-profile`, `feature/f7-admin-stats` |
| **Dev B** | F2 Dashboard étudiant, F4 FAQ/recherche, F8 FAQ admin, F9 Catégories admin, F10 Utilisateurs admin | 5 features ; écrans riches, listes et formulaires | `feature/f2-home`, `feature/f4-faq`, `feature/f8-admin-faq`, `feature/f9-admin-categories`, `feature/f10-admin-users` |

Cette répartition évite les modifications croisées : Dev A ne touche pas aux dossiers de Dev B, sauf demandes ciblées de fondation via PR commune.

---

## 2. Fondation commune G0

Avant G0, aucune feature n'est démarrée.

### Dev A — branche `foundation/f0-a-infrastructure`
- Initialiser Expo / TypeScript / alias.
- Créer `core/api`, `core/auth`, `core/config`, `mocks` et `test/renderWithProviders`.
- Copier tous les types communs dans `src/shared/types/api.ts`.
- Créer les fichiers de routes avec placeholders si nécessaire.
- Préparer les scripts `start`, `start:live`, `typecheck`, `lint`, `test`, `check`.

**Livrable** : appels mock/live possibles, session mock, React Query configuré, aucune feature métier.

### Dev B — branche `foundation/f0-b-ui-navigation`
- Configurer expo-router et tous les layouts/routes.
- Créer `shared/theme`, `shared/ui`, validateurs, formatage et chaînes d'erreur.
- Ajouter les écrans placeholder requis par la navigation.
- Vérifier les gardes auth/rôle et le thème.

**Livrable** : application navigable avec placeholders et design system prêt.

### Fusion G0
- Les deux PR sont revue par les deux développeurs.
- Le merge sur `develop` est suivi d'un tag Git local `g0-foundation`.
- Les fichiers `core`, `mocks`, `shared`, les layouts et `package.json` deviennent verrouillés.
- Les développeurs créent ensuite chacun leur branche depuis `develop`.

---

## 3. Assignation détaillée

### Dev A

#### F1 — Authentification
**Objectif** : inscription, connexion, restauration de session, déconnexion.
- Dossiers exclusifs : `src/features/auth/**`, routes `(auth)/**` et `app/index.tsx`.
- Tests minimum : compte valide, mauvais identifiant, compte suspendu, inscriptions en conflit, refresh.
- Point d'attente : F0-A/F0-B.

#### F3 — Chatbot
**Objectif** : chat synchrone, reprise de conversation, sources et erreurs.
- Dossiers exclusifs : `src/features/chat/**`, `app/(student)/chat.tsx`.
- Tests minimum : création/reprise, fallback, hors sujet, 429/503, `ask` unique.
- Point d'attente : F0-A uniquement ; route vers FAQ via paramètres, sans import de fichier FAQ.

#### F5 — Historique
**Objectif** : liste paginée, reprise, suppression totale.
- Dossiers exclusifs : `src/features/history/**`, `app/(student)/history.tsx`.
- Tests minimum : liste vide, ouverture, tout effacer, cache invalidé.
- Point d'attente : F0-A, contrat chat.

#### F6 — Profil
**Objectif** : lecture/modification du profil, préférences, déconnexion.
- Dossiers exclusifs : `src/features/profile/**`, `app/(student)/profile.tsx`.
- Tests minimum : PATCH partiel, erreurs serveur, thème, déconnexion, accès admin selon rôle.
- Point d'attente : F0-A session, F0-B UI.

#### F7 — Dashboard administrateur
**Objectif** : statistiques 7/30 jours.
- Dossiers exclusifs : `src/features/admin-stats/**`, `app/(admin)/index.tsx`.
- Tests minimum : calcul KPIs, changement période, rôle moderator/student.
- Point d'attente : F0-A garde admin, aucun travail sur FAQ/catégories.

### Dev B

#### F2 — Dashboard étudiant
**Objectif** : accueil, FAQ populaires, catégories, événements.
- Dossiers exclusifs : `src/features/home/**`, `app/(student)/home.tsx`.
- Tests minimum : top 3 FAQ, événements futurs, navigation catégorie/chat/FAQ.
- Point d'attente : F0-B UI, données mock communes.

#### F4 — FAQ/recherche
**Objectif** : recherche, filtres, détail, feedback.
- Dossiers exclusifs : `src/features/faq/**`, `app/(student)/faq/**`.
- Tests minimum : liste vide, recherche, filtre, détail, feedback, demande au chatbot.
- Point d'attente : F0-B UI, route chat via paramètre.

#### F8 — Gestion FAQ admin
**Objectif** : CRUD FAQ et état d'embedding.
- Dossiers exclusifs : `src/features/admin-faq/**`, `app/(admin)/faqs.tsx`.
- Tests minimum : CRUD, duplicate, validation, publication, pending/ready.
- Point d'attente : F0-B UI; peut utiliser uniquement les types/API publiques de FAQ si nécessaire.

#### F9 — Gestion catégories admin
**Objectif** : CRUD catégories et ordre.
- Dossiers exclusifs : `src/features/admin-categories/**`, `app/(admin)/categories.tsx`.
- Tests minimum : nom unique, position, icône, suppression non vide, invalidations.
- Point d'attente : F0-B UI.

#### F10 — Gestion utilisateurs admin
**Objectif** : recherche et changement rôle/statut.
- Dossiers exclusifs : `src/features/admin-users/**`, `app/(admin)/users.tsx`.
- Tests minimum : garde admin, recherche, filtres, modification propre interdite, aucune création/suppression.
- Point d'attente : F0-A garde rôle.

---

## 4. Isolation Git et conflits

### Règle de propriété
- Une PR ne modifie que son feature, ses mocks propres, ses écrans et ses tests.
- Le seul propriétaire du fichier `src/mocks/handlers.ts` est la fondation : les features ajoutent uniquement leur export `handlers` dans `mock.ts`.
- Aucun développeur ne modifie `core`, `shared`, `package.json`, layouts ou types après G0 sans PR commune dédiée.
- Les paramètres de navigation sont les seuls contrats inter-features ; ils ne requièrent aucun import de fichier interne.

### Workflow recommandé

```bash
# Après fusion G0
git switch develop
git pull --ff-only
git switch -c feature/f3-chat   # Dev A
git switch -c feature/f4-faq    # Dev B

# Avant PR
git switch develop
git pull --ff-only
git rebase develop
git push --force-with-lease
```

Une feature est mergeable uniquement si :
- elle démarre en mode mock sans modification partagée;
- `npm run check` passe;
- ses écrans couvrent loading, empty, error, success;
- sa PR contient uniquement les fichiers de son domaine;
- elle est testée par l'autre développeur.

## 5. Mocks et intégration

Toutes les features utilisent d'abord `EXPO_PUBLIC_API_MODE=mock`.

| Phase | Dev A | Dev B |
|---|---|---|
| Mock | F1/F3/F5/F6/F7 | F2/F4/F8/F9/F10 |
| Revue croisée | Dev B relit chaque PR A | Dev A relit chaque PR B |
| Intégration live | Auth et parcours chat/historique/profil | Home/FAQ/admin CRUD |
| Smoke final | Étudiant complet puis admin/moderator | Recherche, filtres et maintenance FAQ/catégories |

## 6. Porte finale

La branche d'intégration `integration/api-live` peut modifier temporairement :
- les variables `.env` locales (jamais les secrets dans Git);
- les tests de contrat;
- les handlers mock si le backend révèle une divergence documentée.

Aucun changement live n'est mergé tant que les contrats, les types communs et `API_CONTRACT.md` ne sont pas alignés.
