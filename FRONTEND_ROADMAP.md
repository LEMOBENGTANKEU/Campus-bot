# CampusBot — Roadmap frontend React Native

**Cible** : application Expo / React Native / TypeScript stricte  
**Principe** : fondation commune minimale, développement parallèle sur mocks, intégration API en dernier.

## 0. Jalons

| Jalon | Contenu | Sortie attendue | Porte |
|---|---|---|---|
| G0 — fondation | F0-A infrastructure API/mocks/auth, F0-B navigation/design system | Application démarrable, 12 routes, session simulée, mocks actifs | Deux développeurs peuvent démarrer |
| G1 — features | Développement des 10 features sur branches indépendantes | Chaque feature fonctionne seule en mode mock | PR revues, sans fichier partagé modifié |
| G2 — intégration | Basculage progressif `mock` → `live`, smoke tests | Parcours étudiant et admin validés contre Django | API disponible |
| G3 — qualité | Tests, builds, recette Android | `npm run check` vert, APK debug | Livrable |

## 1. Fondation commune — F0

**Objectif** : fournir uniquement les socles nécessaires aux features sans implémenter les écrans métier.

### F0-A — Infrastructure Dev A
- Projet Expo, TypeScript strict, alias `@/*`, scripts npm.
- `src/core/config/env.ts`, `src/core/api/client.ts`, `errors.ts`, `queryClient.ts`, `queryKeys.ts`.
- Auth context, SecureStore, garde de rôle et utilitaire de test.
- Moteur mock, base mémoire, seed initial et agrégateur de handlers.
- Types de contrat copiés dans `src/shared/types/api.ts`.

**Validation** : `npm run typecheck` passe ; mode mock/live sélectionnable ; 401/refresh/erreur normalisée testés.

### F0-B — Navigation et UI Dev B
- Layouts Expo Router, onglets étudiant/admin, redirections de rôle.
- Toutes les routes avec écrans `placeholder`.
- Thème, composants `shared/ui`, validations, formatage, toasts.
- `.env.example`, configuration Expo, thème clair/sombre.

**Validation** : les 12 écrans sont accessibles ; gardes auth/rôle fonctionnelles ; composants principaux rendent en mode clair/sombre.

**Après G0, les fichiers de fondation sont verrouillés** : une feature ne les modifie pas. Toute évolution de contrat ou de dépendance passe par une PR commune dédiée.

---

## 2. Features

### F1 — Authentification
- **Objectif** : onboarding, inscription, connexion, session persistante et déconnexion.
- **Écrans/composants** : `SplashScreen`, `OnboardingScreen`, `LoginScreen`, `RegisterScreen`, champ, validation et états d'erreur.
- **Fichiers** : `app/(auth)/**`, `app/index.tsx`, `src/features/auth/**`.
- **API** : `POST /auth/register/`, `POST /auth/login/`, `POST /auth/token/refresh/`, `POST /auth/logout/`.
- **Dépendances** : F0-A (session/client), F0-B (UI/navigation), SecureStore.
- **Validation** : auto-login mock ; erreurs 400/401/403/409 ; refresh ; suspension ; inscription puis redirection étudiant ; mot de passe non enregistré.
- **Branche** : `feature/f1-auth`.

### F2 — Dashboard étudiant
- **Objectif** : accueil personnalisé, catégories, FAQ populaires, événements et notifications statiques.
- **Écrans/composants** : `HomeScreen`, cartes utilisateur/catégories, liste FAQ populaire, calendrier, cloche statique.
- **Fichiers** : `app/(student)/home.tsx`, `src/features/home/**`.
- **API** : `GET /users/me/`, `GET /categories/`, `GET /academic-events/`, `GET /faqs/?ordering=-view_count&page_size=3`.
- **Dépendances** : F0, types communs, navigation vers FAQ/chat ; session mock au démarrage.
- **Validation** : trois FAQ populaires dans l'ordre contractuel ; filtres catégorie ; échéances futures ; états loading/empty/error ; raccourci chat.
- **Branche** : `feature/f2-home`.

### F3 — Chatbot
- **Objectif** : conversation synchronisée avec CampusBot et affichage des sources.
- **Écrans/composants** : `ChatScreen`, bulle utilisateur/bot, saisie, frappe, sources, bannière d'erreur.
- **Fichiers** : `app/(student)/chat.tsx`, `src/features/chat/**`.
- **API** : `POST /chat/messages/`; lien source vers `GET /faqs/{id}/` via la feature FAQ.
- **Dépendances** : F0, session, types `Conversation/Message/Source`, paramètre route `conversationId` et `ask`.
- **Validation** : nouvelle conversation ; reprise ; message hors sujet ; fallback LLM ; 429/503 hors enregistrement ; source supprimée gérée ; une question de paramètre envoyée une seule fois.
- **Branche** : `feature/f3-chat`.

### F4 — FAQ et recherche
- **Objectif** : rechercher, filtrer et lire les FAQ publiées.
- **Écrans/composants** : `FaqListScreen`, `FaqDetailScreen`, recherche, catégories, résultat, avis utile/pas utile, FAQ liées.
- **Fichiers** : `app/(student)/faq/**`, `src/features/faq/**`.
- **API** : `GET /faqs/`, `GET /categories/`, `GET /faqs/{id}/`, `PUT /faqs/{id}/feedback/`, `POST /chat/messages/` pour « Demander à CampusBot ».
- **Dépendances** : F0, paramètres `category`, `ask`; aucun accès interne à une autre feature.
- **Validation** : recherche accent-insensible en mock ; filtres; état vide `zzzz`; détail unique; avis remplaçable; FAQ liée ouvre une route valide.
- **Branche** : `feature/f4-faq`.

### F5 — Historique
- **Objectif** : lister, rouvrir et supprimer définitivement les conversations propres à l'utilisateur.
- **Écrans/composants** : `HistoryScreen`, cartes de conversation, confirmation « Tout effacer », état vide.
- **Fichiers** : `app/(student)/history.tsx`, `src/features/history/**`.
- **API** : `GET /conversations/`, `GET /conversations/{id}/`, `DELETE /conversations/`.
- **Dépendances** : F0, route `chat` avec `conversationId`, invalidation du cache chat.
- **Validation** : tri récent; ouverture du bon fil; pagination; confirmation; 204 vide l'historique et le cache; aucune suppression individuelle.
- **Branche** : `feature/f5-history`.

### F6 — Profil
- **Objectif** : consulter/modifier le profil, les préférences et clôturer la session.
- **Écrans/composants** : `ProfileScreen`, formulaire, sélecteur thème/langue, interrupteur notifications, confirmation déconnexion.
- **Fichiers** : `app/(student)/profile.tsx`, `src/features/profile/**`.
- **API** : `GET /users/me/`, `PATCH /users/me/`, `POST /auth/logout/`.
- **Dépendances** : F0-A session/theme, UI formulaire; accès admin conditionné au rôle.
- **Validation** : champs en lecture seule protégés ; PATCH partiel ; thème appliqué; session supprimée; erreurs de champ; moderator/admin voient l'entrée administration.
- **Branche** : `feature/f6-profile`.

### F7 — Dashboard administrateur
- **Objectif** : présenter l'activité et les indicateurs agrégés pour moderator/admin.
- **Écrans/composants** : `AdminStatsScreen`, KPIs, période 7/30 jours, courbe, répartition, top FAQ.
- **Fichiers** : `app/(admin)/index.tsx`, `src/features/admin-stats/**`.
- **API** : `GET /admin/stats/overview/?days=7|30`.
- **Dépendances** : F0, garde staff; composants graphiques maison autorisés.
- **Validation** : somme quotidienne égale aux KPI questions; périodes recalculées; changement de période sans cache incorrect; role student/moderator autorisé selon contrat.
- **Branche** : `feature/f7-admin-stats`.

### F8 — Gestion des FAQ admin
- **Objectif** : rechercher, créer, modifier, publier et supprimer les FAQ.
- **Écrans/composants** : `AdminFaqScreen`, filtres, liste, formulaire, confirmation, statut d'embedding.
- **Fichiers** : `app/(admin)/faqs.tsx`, `src/features/admin-faq/**`.
- **API** : `GET/POST /admin/faqs/`, `GET/PATCH/DELETE /admin/faqs/{id}/`, `GET /admin/categories/`.
- **Dépendances** : F0; liste catégories (import via API publique de la feature FAQ ou appel partagé, sans fichier interne); UI formulaire.
- **Validation** : création/modification; question duplicate 409; limite 300/answer 15–5000; publication/brouillon; pending→ready; suppression et invalidations; garde staff.
- **Branche** : `feature/f8-admin-faq`.

### F9 — Gestion des catégories admin
- **Objectif** : organiser les catégories FAQ avec ordre et icône.
- **Écrans/composants** : `AdminCategoriesScreen`, formulaire catégorie, réordonnancement simple, confirmation suppression.
- **Fichiers** : `app/(admin)/categories.tsx`, `src/features/admin-categories/**`.
- **API** : `GET/POST /admin/categories/`, `PATCH/DELETE /admin/categories/{id}/`.
- **Dépendances** : F0, types `Category/CategoryCreate/Update`, UI; invalidation des listes FAQ.
- **Validation** : nom unique; position/icône; catégorie non vide renvoie 409 avec faq_count; catégorie vide supprimée; nombres FAQ recalculés étudiant/admin.
- **Branche** : `feature/f9-admin-categories`.

### F10 — Gestion des utilisateurs admin
- **Objectif** : rechercher les utilisateurs et modifier uniquement leur rôle/statut.
- **Écrans/composants** : `AdminUsersScreen`, recherche, filtres rôle/statut, feuilles de rôle et suspension, confirmation.
- **Fichiers** : `app/(admin)/users.tsx`, `src/features/admin-users/**`.
- **API** : `GET /admin/users/`, `PATCH /admin/users/{id}/`.
- **Dépendances** : F0, garde admin uniquement, types `AdminUser/AdminUserUpdate`.
- **Validation** : masque admin sur cet onglet pour moderator; recherche nom/e-mail/matricule; impossible de modifier soi-même; suspension visible; aucun bouton créer/supprimer.
- **Branche** : `feature/f10-admin-users`.

---

## 3. Ordre d'exécution

1. F0-A + F0-B en deux branches courtes, puis fusion de G0 sur `main`/`develop`.
2. Premier lot parallèle : A développe F1/F3 mock ; B développe F2/F4 mock — chaque feature reste isolée.
3. Chaque développeur livre sa feature en PR indépendante après tests mock.
4. Après stabilisation des interfaces, basculer `EXPO_PUBLIC_API_MODE=live` feature par feature.
5. Les seules PR concurrentes autorisées hors feature sont celles de contrat, dépendances ou corrections partagées.

## 4. Critères de fin frontend

- Tous les parcours de `API_CONTRACT.md` sont représentés.
- Aucun écran ne fait directement `fetch`.
- Aucune feature importe un fichier interne d'une autre feature.
- Mode mock et mode live utilisent les mêmes hooks, types et normalisation d'erreurs.
- 100 % des endpoints contractuels sont appelés à travers `src/features/*/api.ts`.
- `npm run check` vert sur chaque PR et une PR d'intégration finale.
