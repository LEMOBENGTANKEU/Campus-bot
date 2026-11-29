# CampusBot — Architecture et structure du frontend mobile

**React Native (Expo) · TypeScript strict** · Version 1.0.0 (brouillon à valider) · 22 novembre 2026

Documents liés : `FRONTEND_ROADMAP.md` (features), `FEATURE_ASSIGNMENT.md` (répartition et Git), `SHARED_TYPES.ts`, `MOCK_DATA.md`, ainsi que `API_CONTRACT.md` et `openapi.yaml` (contrat backend). Référence visuelle : le prototype HTML cliquable (`campusbot/index.html`, `app.js`, `styles.css`) pour les textes, les couleurs et le comportement des 12 écrans.

---

## 0. Démarrage pour les développeurs

1. Lire `FRONTEND_ROADMAP.md` pour les jalons et les critères de feature.
2. Lire `FEATURE_ASSIGNMENT.md` pour la branche, l'exclusivité de fichiers et l'ordre G0/G1/G2.
3. Partir de `SHARED_TYPES.ts` puis travailler en mode mock avec `MOCK_DATA.md`.
4. Ne modifier aucun fichier partagé après G0 ; toute évolution passe par une petite PR commune relue par les deux développeurs.

---

## 1. Principes d'architecture

1. **Fondation minimale, puis features indépendantes.** La fondation F0 crée *tous* les fichiers partagés et *tous* les fichiers de routes une fois pour toutes. Après la porte G0, chaque développeur n'édite que les dossiers de ses features : plus aucun fichier commun n'est modifié, donc aucun conflit de fusion structurel.
2. **Une feature = un dossier** `src/features/<feature>/` autonome (écrans, composants, appels API, hooks, mocks, tests).
3. **Les routes sont minces.** Les fichiers de `app/` ne contiennent qu'une ligne de ré-export vers l'écran de la feature.
4. **Mock d'abord, API ensuite.** Le client HTTP a deux modes (`mock` | `live`) qui partagent le même code d'appel : passer à l'API réelle ne change aucun écran.
5. **Contrat typé.** Tous les corps de requête/réponse sont typés avec `src/shared/types/api.ts` (copie de `SHARED_TYPES.ts`).
6. **Peu de dépendances** (liste fermée, section 2).

---

## 2. Pile technique et dépendances (liste fermée)

| Besoin | Choix | Justification |
|---|---|---|
| Socle | **Expo** (SDK courant à l'initialisation, version figée dans `package.json`), TypeScript `strict` | Démarrage rapide, build Android via EAS |
| Navigation | **expo-router** (routage par fichiers) | Une route = un fichier : pas de registre central partagé donc pas de conflit |
| Données serveur | **@tanstack/react-query** | Cache, états de chargement/erreur, pagination infinie, invalidation après mutation |
| Jetons | **expo-secure-store** | Stockage sécurisé Keychain/Keystore (D-14) |
| Icônes | **@expo/vector-icons** (jeu Feather, livré avec Expo) | Aucune dépendance en plus |
| Police | **expo-font** + **@expo-google-fonts/plus-jakarta-sans** | Même typographie que le prototype |
| Écrans / zones sûres | react-native-screens, react-native-safe-area-context | Imposés par expo-router |
| Qualité (dev) | typescript, eslint + eslint-config-expo, prettier, jest-expo, @testing-library/react-native | Contrôles CI |

**Interdit sans PR dédiée approuvée par les deux développeurs** (`chore(deps): …`) : axios, Redux/Zustand/MobX, bibliothèques de composants (Paper, NativeBase…), bibliothèques de formulaires, d'i18n, de dates, de graphiques, d'animation. Les besoins correspondants sont couverts ainsi : `fetch` natif, état local + Context, composants `shared/ui`, validateurs maison, textes français en dur (D-16), `Intl`/helpers `format.ts`, graphiques en `View` (barres), `Animated` de React Native.

Modification de `package.json` / `package-lock.json` : uniquement par la PR de dépendances (ou par F0). Jamais dans une PR de feature.

---

## 3. Variables d'environnement (`.env`, modèle dans `.env.example`)

| Variable | Valeurs | Rôle |
|---|---|---|
| `EXPO_PUBLIC_API_MODE` | `mock` (défaut en développement) \| `live` | Choix du client |
| `EXPO_PUBLIC_API_URL` | ex. `http://10.0.2.2:8000/api/v1` | Base URL (mode `live`) |
| `EXPO_PUBLIC_MOCK_AUTOLOGIN` | `none` (défaut) \| `student` \| `moderator` \| `admin` | Session simulée au démarrage |
| `EXPO_PUBLIC_MOCK_LATENCY_MS` | entier, défaut `400` | Latence simulée |
| `EXPO_PUBLIC_MOCK_ACCESS_TTL_S` | entier, défaut `900` | Expiration simulée du jeton d'accès |
| `EXPO_PUBLIC_MOCK_OFFLINE` | `true` \| `false` | Simule une panne réseau |

Scripts `npm` (créés par F0-A) : `start` (mock), `start:live`, `android`, `typecheck`, `lint`, `test`, `check` (= typecheck + lint + test).

---

## 4. Arborescence

Légende des propriétaires : **[F0-A]** fondation Dev A · **[F0-B]** fondation Dev B · **[A]** / **[B]** : propriétaire de la feature après G0. Un fichier marqué `🔒` est **verrouillé après G0** (modification par PR relue par les deux développeurs).

```
campusbot-mobile/
├─ app/                                        # Routes expo-router : UNE ligne de ré-export par fichier
│  ├─ _layout.tsx                              # 🔒 Providers (Theme, Query, Session, Toast) + chargement police [F0-B]
│  ├─ index.tsx                                # Splash + redirection selon la session            [A · F1]
│  ├─ (auth)/
│  │  ├─ _layout.tsx                           # 🔒 Stack ; redirige vers /home si connecté      [F0-B]
│  │  ├─ onboarding.tsx                        #                                                  [A · F1]
│  │  ├─ login.tsx                             #                                                  [A · F1]
│  │  └─ register.tsx                          #                                                  [A · F1]
│  ├─ (student)/
│  │  ├─ _layout.tsx                           # 🔒 Barre d'onglets (5) ; redirige si déconnecté  [F0-B]
│  │  ├─ home.tsx                              #                                                  [B · F2]
│  │  ├─ chat.tsx                              # Params : conversationId?, ask?                   [A · F3]
│  │  ├─ history.tsx                           #                                                  [A · F5]
│  │  ├─ profile.tsx                           #                                                  [A · F6]
│  │  └─ faq/
│  │     ├─ _layout.tsx                        # 🔒 Stack (liste → détail)                        [F0-B]
│  │     ├─ index.tsx                          # Param : category?                                [B · F4]
│  │     └─ [id].tsx                           #                                                  [B · F4]
│  └─ (admin)/
│     ├─ _layout.tsx                           # 🔒 Onglets admin + garde de rôle                 [F0-B]
│     ├─ index.tsx                             # Statistiques                                     [A · F7]
│     ├─ faqs.tsx                              #                                                  [B · F8]
│     ├─ categories.tsx                        #                                                  [B · F9]
│     └─ users.tsx                             #                                                  [B · F10]
│
├─ src/
│  ├─ core/                                    # Infrastructure transverse — 🔒 après G0 [F0-A]
│  │  ├─ config/env.ts                         # Lecture typée des variables EXPO_PUBLIC_*
│  │  ├─ api/
│  │  │  ├─ client.ts                          # api.get/post/put/patch/delete, Bearer, refresh, timeout, bascule mock/live
│  │  │  ├─ errors.ts                          # ApiError, normalisation (NormalizedApiError)
│  │  │  ├─ queryClient.ts                     # Configuration React Query
│  │  │  └─ queryKeys.ts                       # Toutes les clés de cache (section 7)
│  │  └─ auth/
│  │     ├─ SessionProvider.tsx                # État de session + persistance
│  │     ├─ sessionStorage.ts                  # Lecture/écriture SecureStore
│  │     ├─ useSession.ts                      # { status, user, signIn, signOut, updateUser }
│  │     └─ useRequireRole.ts                  # Garde de rôle pour les layouts
│  │
│  ├─ shared/                                  # Composants et utilitaires communs — [F0-B], évolutions par PR vers B
│  │  ├─ theme/{tokens.ts, ThemeProvider.tsx, useTheme.ts}
│  │  ├─ ui/                                   # Voir section 6
│  │  │  ├─ Screen.tsx TopBar.tsx Button.tsx TextField.tsx SearchBar.tsx Card.tsx Chip.tsx
│  │  │  ├─ SegmentedControl.tsx Toggle.tsx Avatar.tsx Badge.tsx Icon.tsx ListRow.tsx
│  │  │  ├─ EmptyState.tsx ErrorState.tsx Skeleton.tsx Toast.tsx BottomSheet.tsx ConfirmSheet.tsx
│  │  │  └─ index.ts
│  │  ├─ hooks/useDebouncedValue.ts
│  │  ├─ utils/{validators.ts, format.ts, normalizeText.ts}
│  │  ├─ strings/errorMessages.ts              # code d'erreur → message français
│  │  └─ types/api.ts                          # 🔒 copie de SHARED_TYPES.ts
│  │
│  ├─ features/                                # 1 dossier par feature (propriétaire unique)
│  │  ├─ auth/              [A · F1]
│  │  ├─ chat/              [A · F3]
│  │  ├─ history/           [A · F5]
│  │  ├─ profile/           [A · F6]
│  │  ├─ admin-stats/       [A · F7]
│  │  ├─ home/              [B · F2]
│  │  ├─ faq/               [B · F4]
│  │  ├─ admin-faq/         [B · F8]
│  │  ├─ admin-categories/  [B · F9]
│  │  └─ admin-users/       [B · F10]
│  │
│  ├─ mocks/                                   # Moteur de mocks — 🔒 sauf seed/db évolutifs par PR commune [F0-A]
│  │  ├─ engine.ts                             # mockRequest(method, path, options) : routage, jetons, latence, erreurs
│  │  ├─ match.ts                              # Association chemin → motif (/faqs/:id/)
│  │  ├─ handlers.ts                           # Agrège les `handlers` de chaque feature (créé avec TOUS les imports)
│  │  ├─ db.ts                                 # Base en mémoire + resetMockDb()
│  │  └─ seed.ts                               # Données de MOCK_DATA.md
│  └─ test/renderWithProviders.tsx             # Utilitaire de tests (Session + Query + Theme en mode mock) [F0-A]
│
├─ docs/                                       # Les 5 documents frontend + contrat API (copies de référence)
├─ .github/{CODEOWNERS, pull_request_template.md, workflows/ci.yml}
├─ .env.example  app.json  eas.json  package.json  tsconfig.json  jest.config.js  eslint/prettier config
```

### Structure type d'un dossier de feature

```
src/features/<feature>/
├─ index.ts              # API publique : SEUL point d'entrée autorisé pour les autres features
├─ api.ts                # Fonctions d'appel typées (une par endpoint), sans React
├─ hooks.ts              # Hooks React Query (queries, mutations, invalidations)
├─ mock.ts               # export const handlers: MockHandler[]  (créé vide par F0-A)
├─ screens/<Nom>Screen.tsx
├─ components/*.tsx      # Composants propres à la feature
├─ constants.ts          # (si besoin) listes, libellés
└─ __tests__/            # *.test.ts(x)
```
F0-B crée pour chaque feature un écran **placeholder** (`screens/<Nom>Screen.tsx` affichant le nom de la feature) afin que toute la navigation fonctionne dès G0.

---

## 5. Carte des routes

| Route (URL expo-router) | Fichier `app/` | Écran (feature) | Écran de la maquette |
|---|---|---|---|
| `/` | `index.tsx` | `auth/SplashScreen` | 1 Splash |
| `/onboarding` | `(auth)/onboarding.tsx` | `auth/OnboardingScreen` | 1 Onboarding |
| `/login` | `(auth)/login.tsx` | `auth/LoginScreen` | 2 Connexion |
| `/register` | `(auth)/register.tsx` | `auth/RegisterScreen` | 2 Inscription |
| `/home` | `(student)/home.tsx` | `home/HomeScreen` | 3 Tableau de bord |
| `/chat` | `(student)/chat.tsx` | `chat/ChatScreen` | 4 Discussion |
| `/faq` | `(student)/faq/index.tsx` | `faq/FaqListScreen` | 5 FAQ |
| `/faq/[id]` | `(student)/faq/[id].tsx` | `faq/FaqDetailScreen` | 6 Détail FAQ |
| `/history` | `(student)/history.tsx` | `history/HistoryScreen` | 7 Historique |
| `/profile` | `(student)/profile.tsx` | `profile/ProfileScreen` | 8 Profil |
| `/(admin)` | `(admin)/index.tsx` | `admin-stats/AdminStatsScreen` | 9 Admin : statistiques |
| `/faqs` | `(admin)/faqs.tsx` | `admin-faq/AdminFaqScreen` | 10 Admin : FAQ |
| `/categories` | `(admin)/categories.tsx` | `admin-categories/AdminCategoriesScreen` | 11 Admin : catégories |
| `/users` | `(admin)/users.tsx` | `admin-users/AdminUsersScreen` | 12 Admin : utilisateurs |

**Contrat de paramètres de route** (seul couplage entre les features de deux développeurs différents) :

| Navigation | Appel |
|---|---|
| Ouvrir une FAQ (depuis home, chat, FAQ liées) | `router.push({ pathname: '/faq/[id]', params: { id } })` |
| FAQ filtrée par catégorie (depuis home) | `router.push({ pathname: '/faq', params: { category: <uuid> } })` |
| « Demander à CampusBot » (depuis détail FAQ, F4) | `router.push({ pathname: '/chat', params: { ask: <question> } })` — le chat envoie la question **une seule fois** puis retire le paramètre |
| Ouvrir une conversation (depuis l'historique) | `router.push({ pathname: '/chat', params: { conversationId } })` |
| Nouvelle discussion | `router.setParams({ conversationId: undefined })` dans le chat |
| Espace administrateur (depuis le profil) | `router.push('/(admin)')` |
| Retour à l'espace étudiant (onglet « Étudiant » de l'admin) | `router.replace('/home')` |

### Gardes de navigation (dans les layouts, créés par F0-B)
- `(auth)/_layout` : session `signedIn` → `<Redirect href="/home" />`.
- `(student)/_layout` : session `signedOut` → `<Redirect href="/login" />`.
- `(admin)/_layout` : rôle `student` → redirection vers `/home` ; rôle `moderator` → l'onglet « Utilisateurs » est masqué.
- Le rôle sert à l'affichage ; le serveur reste l'autorité (`403 PERMISSION_DENIED`).

---

## 6. Design system minimal (`shared/theme` et `shared/ui`)

### Jetons (identiques au prototype)

| Jeton | Clair | Sombre |
|---|---|---|
| `bg` | `#F2F6FC` | `#071326` |
| `card` | `#FFFFFF` | `#0E2142` |
| `text` | `#0B1B33` | `#EAF1FB` |
| `muted` | `#5B6B82` | `#93A5C0` |
| `border` | `#E1E8F2` | `#1B3158` |
| `primary` | `#12408C` | `#22D3EE` |
| `primaryDark` | `#0B2A5B` | `#0B2A5B` |
| `cyan` | `#22D3EE` | `#22D3EE` |
| `turquoise` | `#14B8A6` | `#14B8A6` |
| `error` / `success` | `#DC2626` / `#16A34A` | idem |

Rayons : 12 (champs), 14 (boutons), 18 (cartes), 22 (héros). Espacement : multiples de 4. Police : Plus Jakarta Sans (400/500/600/700/800), corps 14, titres 21. Zone tactile ≥ 44 px. Le thème suit `user.theme` (`system` | `light` | `dark`) et revient à `system` hors session.

### Composants de `shared/ui` (livrés par F0-B)

| Composant | Rôle / props essentielles | Utilisé par |
|---|---|---|
| `Screen` | Zone sûre + défilement + `RefreshControl` optionnel | toutes |
| `TopBar` | Titre, sous-titre, bouton retour, action droite | toutes |
| `Button` | `variant` primary/secondary/danger, `loading`, `disabled` | toutes |
| `TextField` | Libellé, valeur, `error`, `valid`, `secure`, `onBlur` ; états rouge/vert comme le prototype | F1, F8, F9 |
| `SearchBar` | Champ de recherche avec icône et bouton d'effacement | F4, F8, F10 |
| `Card` | Conteneur élevé, variante pressable | toutes |
| `Chip` | Filtre sélectionnable | F4, F6, F7, F8, F10 |
| `SegmentedControl` | 2–3 choix exclusifs | F6 (thème), F7 (période) |
| `Toggle` | Interrupteur accessible | F6, F10 |
| `Avatar` | Initiales | F6, F10 |
| `Badge` | Étiquette colorée (rôle, statut, date) | F2, F8, F10 |
| `Icon` | `name: IconName` (UI) ou `category: CategoryIcon` | toutes |
| `ListRow` | Ligne icône + titre + sous-titre + chevron/action | F2, F4, F5, F8–F10 |
| `EmptyState` | Icône, titre, texte, action | F4, F5, F8–F10 |
| `ErrorState` | Message d'erreur + bouton « Réessayer » | toutes |
| `Skeleton` | Placeholder de chargement | F2, F4, F5, F7–F10 |
| `ToastProvider` / `useToast()` | `toast.success(msg)`, `toast.error(msg)` | toutes |
| `BottomSheet` | Feuille modale (formulaires, listes) | F1, F2, F8, F9, F10 |
| `ConfirmSheet` | Confirmation destructive (titre, texte, bouton danger) | F5, F6, F8–F10 |

Correspondance `CategoryIcon` → Feather : `file`→`file-text`, `card`→`credit-card`, `cal`→`calendar`, `award`→`award`, `bld`→`map-pin`, `grid`→`grid`. Icônes UI : `home`, `message-circle`, `book-open`, `clock`, `user`, `send`, `search`, `plus`, `edit-2`, `trash-2`, `chevron-left`, `chevron-right`, `bell`, `check`, `x`, `users`, `bar-chart-2`, `log-out`, `shield`, `grid`.

Règle de propriété : `shared/ui` appartient à **Dev B** ; Dev A demande une évolution par petite PR (`ui: …`) relue par B, ou crée un composant spécifique dans son propre dossier de feature. Aucune feature ne duplique un composant existant de `shared/ui`.

### Validateurs (`shared/utils/validators.ts`)
Fonctions pures `(value: string) => string | null` (message d'erreur ou `null`) : `email`, `passwordNew` (≥ 8, D-06), `required`, `fullName` (3–150), `matricule` (`^[A-Za-z]{2,4}\d{4,}$`), `faqQuestion` (3–300), `faqAnswer` (15–5000), `categoryName` (3–80), `chatMessage` (1–1000 après trim). Messages identiques à ceux du prototype (« Adresse e‑mail invalide », « 8 caractères minimum », « Format attendu : UHY24001 », …). Le formulaire de connexion ne vérifie que la présence des champs et le format d'e‑mail (le serveur reste juge du mot de passe).

---

## 7. Client API, session et cache

### Client HTTP (`core/api/client.ts`)
- Interface : `api.get<T>(path, { query?, signal? })`, `api.post<T>(path, body?)`, `api.put<T>`, `api.patch<T>`, `api.delete<T>`. Les chemins sont relatifs à `/api/v1` et conservent le slash final (`'/faqs/'`).
- Retourne le JSON typé, ou `undefined` pour `204`.
- En-têtes : `Content-Type: application/json`, `Accept-Language: fr`, `Authorization: Bearer <access>` (sauf endpoints publics).
- **Timeout 20 s** (> au délai LLM de 15 s) → `ApiError` de code `TIMEOUT`.
- **Refresh automatique** : sur `401 TOKEN_INVALID`, un seul appel `POST /auth/token/refresh/` partagé par toutes les requêtes en attente (*single-flight*), puis rejeu unique de la requête d'origine. Si le refresh échoue : `signOut()` local, retour à `/login` et toast « Session expirée ».
- **Erreurs** : toute réponse non 2xx est convertie en `ApiError` (porte un `NormalizedApiError` de `SHARED_TYPES.ts` : `status`, `code`, `message`, `fieldErrors`, `faqCount`, `retryAfterSeconds`). Les écrans ne manipulent jamais de réponse brute.
- **Bascule** : `EXPO_PUBLIC_API_MODE=mock` → le client appelle `mockRequest()` du moteur au lieu de `fetch`, et passe par la même normalisation d'erreurs et le même mécanisme de refresh.

### Cache React Query (`core/api/queryKeys.ts`, créé entièrement par F0-A)

| Clé | Construction |
|---|---|
| Catégories | `['categories']` |
| Liste FAQ | `['faqs', params]` |
| Détail FAQ | `['faq', id]` |
| Événements | `['events']` |
| Conversations | `['conversations']` |
| Conversation | `['conversation', id]` |
| Admin FAQ | `['admin', 'faqs', params]` |
| Admin catégories | `['admin', 'categories']` |
| Admin utilisateurs | `['admin', 'users', params]` |
| Admin stats | `['admin', 'stats', days]` |

Réglages par défaut : `staleTime` 60 s, `retry` 1 sauf pour les erreurs 4xx, pas de nouvelle tentative sur `401/403/404/409`.
Exception obligatoire : `['faq', id]` a `staleTime: Infinity` et `refetchOnMount: false` car `GET /faqs/{id}/` incrémente `view_count` côté serveur.

Invalidations après mutation (à respecter pour que les écrans restent cohérents) :

| Mutation | Invalide |
|---|---|
| Envoi d'un message de chat | `['conversations']`, `['conversation', id]` |
| « Tout effacer » | `['conversations']` (+ suppression des `['conversation', *]`) |
| Avis sur une FAQ | `['faq', id]` |
| Création / modification / suppression de FAQ (admin) | `['admin','faqs']`, `['faqs']`, `['faq']`, `['categories']`, `['admin','categories']`, `['admin','stats']` |
| Création / modification / suppression de catégorie (admin) | `['admin','categories']`, `['categories']`, `['admin','faqs']`, `['faqs']` |
| Changement de rôle ou de statut d'un utilisateur | `['admin','users']` |
| Modification du profil | mise à jour de la session via `updateUser()` (pas de cache serveur) |

### Session (`core/auth`)
- `status` : `loading` → `signedIn` | `signedOut`. Au démarrage, la session stockée est restaurée **sans appel réseau**.
- `signIn(authResponse)` : enregistre `user` + `tokens` dans SecureStore ; `signOut()` : appelle `POST /auth/logout/` (échec ignoré), purge le stockage et le cache React Query ; `updateUser(user)` : met à jour l'utilisateur courant.
- Aucun mot de passe n'est stocké. Aucun jeton n'est loggé.

### Moteur de mocks
`mockRequest()` applique le contrat (section 4 de `MOCK_DATA.md`) : authentification, permissions, latence, pagination, erreurs. Les features déclarent leurs handlers dans `features/<f>/mock.ts` ; `mocks/handlers.ts` (créé par F0-A avec **tous** les imports dès le départ) les agrège. Aucune feature ne modifie ce fichier.

---

## 8. Messages d'erreur (`shared/strings/errorMessages.ts`)

`getErrorMessage(error)` renvoie le texte affiché à l'utilisateur. Les erreurs de champ (`fieldErrors`) s'affichent sous le champ concerné ; les autres via `toast.error` ou `ErrorState`.

| Code | Message |
|---|---|
| `VALIDATION_ERROR` | Certains champs sont invalides. |
| `INVALID_CREDENTIALS` | E‑mail ou mot de passe incorrect. |
| `ACCOUNT_SUSPENDED` | Votre compte est suspendu. Contactez la scolarité. |
| `PERMISSION_DENIED` | Vous n'avez pas accès à cette action. |
| `CANNOT_MODIFY_SELF` | Vous ne pouvez pas modifier votre propre compte. |
| `NOT_FOUND` | Élément introuvable ou supprimé. |
| `EMAIL_ALREADY_REGISTERED` | Cet e‑mail est déjà utilisé. |
| `MATRICULE_ALREADY_REGISTERED` | Ce matricule est déjà utilisé. |
| `CATEGORY_NAME_TAKEN` | Une catégorie porte déjà ce nom. |
| `FAQ_QUESTION_TAKEN` | Cette question existe déjà. |
| `CATEGORY_NOT_EMPTY` | Catégorie non vide : déplacez d'abord ses FAQ. |
| `RATE_LIMITED` | Trop de requêtes. Réessayez dans {n} s. |
| `SERVICE_UNAVAILABLE`, `INTERNAL_ERROR` | Service momentanément indisponible. Réessayez. |
| `NETWORK_ERROR` | Connexion impossible. Vérifiez votre réseau. |
| `TIMEOUT` | Le serveur met trop de temps à répondre. Réessayez. |
| `TOKEN_INVALID`, `AUTHENTICATION_REQUIRED`, `UNKNOWN` | Une erreur est survenue. Réessayez. |

---

## 9. Règles d'import (appliquées par ESLint `no-restricted-imports`, configuré par F0-A)

| Depuis | Peut importer | Ne peut pas importer |
|---|---|---|
| `app/**` | `@/features/*/screens/*`, `@/shared/*`, `@/core/*` | le reste des features |
| `features/<x>/**` | `@/shared/*`, `@/core/*`, `@/mocks/db` (dans `mock.ts` uniquement), ses propres fichiers | les fichiers internes d'une autre feature |
| Feature → autre feature | **uniquement** via `@/features/<y>` (`index.ts`), et seulement les liaisons ci-dessous | — |
| `shared/**` | `@/shared/*` | `@/features/*`, `@/core/*` |
| `core/**` | `@/shared/types`, `@/mocks/engine` | `@/features/*` |
| `mocks/**` | `@/shared/types`, `@/features/*/mock` (dans `handlers.ts` uniquement) | écrans, composants |

Liaisons inter-features autorisées (toutes **à l'intérieur de Dev B**, donc sans coordination) :
- `home` → `faq` : `useCategories`, `useFaqs`, `FaqListItem`.
- `admin-faq` → `faq` : `useCategories`.

Toute autre interaction entre features passe par une **route** (section 5) ou par `core`.

---

## 10. Conventions

- **Nommage** : composants `PascalCase.tsx`, hooks `useXxx.ts`, fichiers utilitaires `camelCase.ts`, tests `*.test.ts(x)`. Un composant par fichier.
- **Imports** : alias `@/*` → `src/*` (`tsconfig.json` + Jest). Pas d'import relatif qui remonte de plus d'un dossier.
- **Données** : un écran ne fait jamais `fetch` : il utilise les hooks de sa feature, qui appellent `api.ts`, qui appelle `core/api/client`.
- **États obligatoires** pour tout écran qui charge des données : chargement (`Skeleton`), vide (`EmptyState`), erreur (`ErrorState` + « Réessayer »), succès. Pull-to-refresh sur les listes.
- **Listes** : `FlatList` avec `keyExtractor` stable ; pagination par `useInfiniteQuery` quand l'API est paginée.
- **Formulaires** : validation au `blur` puis à chaque saisie une fois le champ touché, et à la soumission ; bouton en `loading` pendant l'envoi ; erreurs serveur (`fieldErrors`) rattachées aux champs.
- **Accessibilité** : `accessibilityLabel` sur tous les boutons-icônes, zones tactiles ≥ 44 px, contraste conforme aux jetons.
- **Textes** : français, apostrophes et guillemets typographiques (’ « »), textes d'interface alignés sur le prototype.
- **Tests** : par feature, au minimum (1) un test de logique pure (validation, transformation, hook) et (2) un test de rendu de l'écran principal avec `renderWithProviders` en mode mock. `npm run check` doit rester vert.
- **Commits** : Conventional Commits (`feat(chat): …`, `fix(faq): …`, `chore(deps): …`, `ui: …`, `contract: …`).

---

## 11. CODEOWNERS (`.github/CODEOWNERS`, créé par F0-A)

```
# Remplacer @dev-a / @dev-b par les comptes GitHub des deux développeurs
*                                  @dev-a @dev-b

# Dev A
/src/features/auth/                @dev-a
/src/features/chat/                @dev-a
/src/features/history/             @dev-a
/src/features/profile/             @dev-a
/src/features/admin-stats/         @dev-a
/src/core/                         @dev-a
/src/mocks/                        @dev-a
/app/index.tsx                     @dev-a
/app/(auth)/onboarding.tsx         @dev-a
/app/(auth)/login.tsx              @dev-a
/app/(auth)/register.tsx           @dev-a
/app/(student)/chat.tsx            @dev-a
/app/(student)/history.tsx         @dev-a
/app/(student)/profile.tsx         @dev-a
/app/(admin)/index.tsx             @dev-a

# Dev B
/src/features/home/                @dev-b
/src/features/faq/                 @dev-b
/src/features/admin-faq/           @dev-b
/src/features/admin-categories/    @dev-b
/src/features/admin-users/         @dev-b
/src/shared/                       @dev-b
/app/_layout.tsx                   @dev-b
/app/(auth)/_layout.tsx            @dev-b
/app/(student)/_layout.tsx         @dev-b
/app/(student)/home.tsx            @dev-b
/app/(student)/faq/                @dev-b
/app/(admin)/_layout.tsx           @dev-b
/app/(admin)/faqs.tsx              @dev-b
/app/(admin)/categories.tsx        @dev-b
/app/(admin)/users.tsx             @dev-b

# Fichiers sensibles : relecture des deux
/package.json                      @dev-a @dev-b
/package-lock.json                 @dev-a @dev-b
/src/shared/types/api.ts           @dev-a @dev-b
/app.json                          @dev-a @dev-b
```
Le motif `*` en tête impose les deux relecteurs par défaut ; les lignes suivantes (dernier motif gagnant) donnent le propriétaire d'un dossier. Règle d'équipe : **toute PR est relue par l'autre développeur**, quelle que soit la ligne de CODEOWNERS.

---

## 12. Décisions et hypothèses non validées

| ID | Sujet | Valeur retenue |
|---|---|---|
| FE-01 | Expo (managed) plutôt que React Native « nu » | Expo + expo-router ; si un module natif hors Expo devient nécessaire, passage en *prebuild* |
| FE-02 | Version de l'Expo SDK | Version stable courante au jour de l'initialisation (non précisée ici) |
| FE-03 | Cible de test principale | Android (Expo Go puis build EAS) ; iOS non bloquant |
| FE-04 | Langue de l'interface | Français uniquement (alignée sur D-16 du contrat API) ; pas de bibliothèque d'i18n |
| FE-05 | Hébergement du dépôt et CI | GitHub (CODEOWNERS, Actions) ; à adapter si un autre outil est utilisé |
| FE-06 | Onboarding vu / non vu | Drapeau local dans SecureStore, non synchronisé avec le serveur |
| FE-07 | Notifications | Cloche statique sans push (D-09 du contrat) |
