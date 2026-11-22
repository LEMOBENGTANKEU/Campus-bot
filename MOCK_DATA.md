# CampusBot — Données simulées (mocks)

Objectif : permettre aux deux développeurs de construire et valider **toutes** les features sans backend, avec des données identiques et réalistes (université camerounaise fictive : Université Horizon de Yaoundé, UHY).

Documents liés : `SHARED_TYPES.ts` (types), `FRONTEND_STRUCTURE.md` (moteur de mocks), `FRONTEND_ROADMAP.md` (features), `API_CONTRACT.md` (comportement réel de l'API).

---

## 1. Principes

- **Une seule base en mémoire** (`src/mocks/db.ts`), initialisée depuis `src/mocks/seed.ts` (section 6). Toutes les features lisent et écrivent dedans : une FAQ créée côté admin apparaît côté étudiant, une conversation créée dans le chat apparaît dans l'historique.
- Le moteur de mocks (`src/mocks/engine.ts`, créé par la fondation F0-A) reproduit **le contrat API** : mêmes URL, mêmes codes HTTP, mêmes corps JSON, mêmes erreurs. Chaque feature fournit ses handlers dans `src/features/<feature>/mock.ts` (type `MockHandler` de `SHARED_TYPES.ts`).
- Les données ne sont **pas persistées** : un rechargement de l'application remet la base à l'état initial. `resetMockDb()` (exporté par `src/mocks/db.ts`) permet de réinitialiser dans les tests.
- Dates **relatives à l'heure courante** (helpers `ago()` et `inDays()`) pour que « Aujourd'hui », « Hier » et « prochaines échéances » restent cohérents à chaque lancement.
- Le seed fait foi pour les identifiants : UUID lisibles de la forme `<lettre>0000000-0000-4000-8000-<n sur 12 chiffres>` (`a` utilisateurs, `b` messages, `c` catégories, `d` conversations, `e` événements, `f` FAQ).

---

## 2. Comptes de démonstration

Mot de passe unique pour tous les comptes : `Demo2026!`

| E‑mail | Rôle | Particularité |
|---|---|---|
| `student@uhy.cm` | `student` | Aïcha Nguemo, UHY24001, Génie Logiciel, Licence 3. Possède 3 conversations et 1 avis sur une FAQ |
| `moderator@uhy.cm` | `moderator` | Grâce Kamdem. Accède à l'espace admin sauf la gestion des utilisateurs |
| `admin@uhy.cm` | `admin` | Accès complet |
| `suspended@uhy.cm` | `student` | Compte suspendu : la connexion renvoie `403 ACCOUNT_SUSPENDED` |
| `brice.tchoumi@uhy.cm`, `carine.fotso@uhy.cm`, `estelle.mballa@uhy.cm`, `fabrice.ngono@uhy.cm` | `student` | Remplissent la liste des utilisateurs admin |

Connexion automatique en développement : variable `EXPO_PUBLIC_MOCK_AUTOLOGIN=student|moderator|admin|none`. Elle évite à Dev B d'attendre la feature F1 (authentification) de Dev A.

---

## 3. Scénarios déclenchables (tester les états d'erreur et de vide)

Le moteur applique ces règles **en plus** des règles du contrat. Elles servent de jeu de test pour les critères de validation du `FRONTEND_ROADMAP.md`.

| Écran | Entrée | Résultat simulé |
|---|---|---|
| Connexion | e‑mail inconnu, ou mot de passe ≠ `Demo2026!` | `401 INVALID_CREDENTIALS` |
| Connexion | `suspended@uhy.cm` + bon mot de passe | `403 ACCOUNT_SUSPENDED` |
| Inscription | e‑mail `taken@uhy.cm` | `409 EMAIL_ALREADY_REGISTERED` |
| Inscription | matricule `UHY24001` | `409 MATRICULE_ALREADY_REGISTERED` |
| Inscription | autres données valides | `201`, nouvel étudiant connecté |
| Chat | message contenant `[429]` | `429 RATE_LIMITED` + `Retry-After: 12` |
| Chat | message contenant `[503]` | `503 SERVICE_UNAVAILABLE` (rien n'est enregistré) |
| Chat | message contenant `[llmdown]` | `201`, réponse `faq_fallback` (texte de la FAQ la plus proche) |
| Chat | message contenant `[slow]` | réponse après 6 s (tester l'indicateur de frappe et l'annulation) |
| Chat | message hors sujet (« Quel temps fait-il demain ? ») | `201`, `answer_status = no_answer`, `sources = []` |
| Chat | `conversation_id` inconnu | `404 NOT_FOUND` |
| FAQ | rechercher `zzzz` | liste vide (`count: 0`) → état vide |
| Admin FAQ | créer une question identique (sans tenir compte de la casse) à une existante | `409 FAQ_QUESTION_TAKEN` |
| Admin catégories | supprimer une catégorie contenant des FAQ | `409 CATEGORY_NOT_EMPTY` avec `details.faq_count` |
| Admin catégories | créer un nom déjà pris | `409 CATEGORY_NAME_TAKEN` |
| Admin utilisateurs | modifier son propre compte | `403 CANNOT_MODIFY_SELF` |
| Admin utilisateurs | appel avec un compte `moderator` | `403 PERMISSION_DENIED` |
| Réseau | variable `EXPO_PUBLIC_MOCK_OFFLINE=true` | toute requête échoue avec `NETWORK_ERROR` |
| Jetons | variable `EXPO_PUBLIC_MOCK_ACCESS_TTL_S=20` | l'access token expire après 20 s (défaut 900) : permet de tester le refresh automatique et son `single-flight` |

---

## 4. Règles de comportement du moteur

| Sujet | Règle |
|---|---|
| Latence | 400 ms par défaut (`EXPO_PUBLIC_MOCK_LATENCY_MS`), 1 200 ms pour `POST /chat/messages/` |
| Authentification | jetons factices `mock-access-<userId>-<n>` / `mock-refresh-<userId>-<n>` ; sans jeton valide : `401 AUTHENTICATION_REQUIRED` ; jeton expiré : `401 TOKEN_INVALID` ; refresh : rotation (l'ancien devient invalide) ; compte suspendu : `401 TOKEN_INVALID` |
| Permissions | `student` sur `/admin/*` : `403 PERMISSION_DENIED` ; `moderator` sur `/admin/users/*` : `403` |
| Pagination | `page`, `page_size` (défaut 20, max 100) ; `next`/`previous` sont des URL relatives (`?page=2`) ou `null` |
| Recherche `q` | insensible à la casse et aux accents. FAQ étudiant : sous-chaîne dans la question **ou** la réponse ; FAQ admin : sous-chaîne dans la question ; utilisateurs admin : sous-chaîne dans le nom, l'e‑mail ou le matricule |
| Tri FAQ | `-updated_at` (défaut), `question`, `-view_count` |
| `GET /faqs/{id}/` | incrémente `view_count` à chaque appel ; renvoie `related` = 2 autres FAQ publiées de la catégorie ; 404 si non publiée |
| `faq_count` | calculé : publiées côté étudiant, toutes côté admin |
| Événements | seuls ceux dont la date de fin (ou de début) n'est pas passée, triés par date, limite 5 |
| Chat — recherche | score = nombre de mots de 4 lettres ou plus de la question retrouvés (sans accents) dans question + réponse des FAQ publiées ; score ≥ 1 → `answered` avec la meilleure FAQ en source ; sinon `no_answer` |
| Chat — contenu | `answered/llm` : début de phrase « Voici ce que je sais : » + texte de la FAQ ; `no_answer` : texte de repli (section 6, `NO_ANSWER_TEXT`) |
| Chat — conversation | titre = 42 premiers caractères du premier message ; `updated_at` = date de la réponse |
| Admin FAQ | création/modification : `embedding_status = pending` pendant 3 s puis `ready` (simule D-03) |
| Stats | `kpis` et `daily_activity` viennent du seed ; `published_faqs`, `category_distribution` (sur `view_count`) et `top_faqs` sont recalculés depuis la base |

---

## 5. Cohérence attendue du seed (contrôles à garder verts)

- 8 utilisateurs, 5 catégories, 11 FAQ (10 publiées + 1 brouillon), 4 événements dont 1 passé, 3 conversations de 2 à 4 messages.
- Chaque catégorie contient au moins 2 FAQ publiées.
- Chaque source de message référence une FAQ existante, et seuls les messages `answered` ont des sources.
- Les trois FAQ les plus consultées (liste « Questions populaires » du tableau de bord) sont, dans l'ordre : « Comment finaliser mon inscription administrative ? » (412), « Quel est le montant des frais de scolarité ? » (389), « Quand sont publiés les résultats ? » (352).
- Pour chaque période, `kpis.questions.value` est égal à la somme de `daily_activity`.

---

## 6. Seed — `src/mocks/seed.ts`

À copier tel quel dans le dépôt (fondation F0-A). Les types viennent de `src/shared/types/api.ts` (`SHARED_TYPES.ts`).

```ts
import type {
  AcademicEvent,
  AdminFaq,
  CategoryIcon,
  EmbeddingStatus,
  ISODate,
  ISODateTime,
  Message,
  Source,
  StatsOverview,
  StatsPeriodDays,
  User,
  UUID,
} from '@/shared/types/api';

/* ---------- Types des lignes de la base mock ---------- */
export interface UserRow extends User {
  password: string;
  is_active: boolean;
  last_login: ISODateTime | null;
}
export interface CategoryRow {
  id: UUID;
  name: string;
  icon: CategoryIcon;
  position: number;
}
export interface FaqRow {
  id: UUID;
  category_id: UUID;
  question: string;
  answer: string;
  is_published: boolean;
  view_count: number;
  embedding_status: EmbeddingStatus;
  created_at: ISODateTime;
  updated_at: ISODateTime;
}
export interface FeedbackRow {
  faq_id: UUID;
  user_id: UUID;
  is_helpful: boolean;
}
export interface ConversationRow {
  id: UUID;
  user_id: UUID;
  title: string;
  created_at: ISODateTime;
  updated_at: ISODateTime;
}
export interface MessageRow extends Message {
  conversation_id: UUID;
}
export interface MockDb {
  users: UserRow[];
  categories: CategoryRow[];
  faqs: FaqRow[];
  feedback: FeedbackRow[];
  events: AcademicEvent[];
  conversations: ConversationRow[];
  messages: MessageRow[];
}

/* ---------- Constantes ---------- */
export const MOCK_PASSWORD = 'Demo2026!';
export const NO_ANSWER_TEXT =
  'Je n’ai pas trouvé de réponse fiable à cette question. Contactez la scolarité : scolarite@uhy.cm ou bureau 12, bâtiment A.';

/* ---------- Helpers (dates relatives, identifiants lisibles) ---------- */
const NOW = Date.now();
const iso = (ms: number): ISODateTime => new Date(ms).toISOString().replace(/\.\d{3}Z$/, 'Z');
export const ago = (hours: number): ISODateTime => iso(NOW - hours * 3_600_000);
export const inDays = (days: number): ISODate => iso(NOW + days * 86_400_000).slice(0, 10);
type IdPrefix = 'a' | 'b' | 'c' | 'd' | 'e' | 'f';
export const uid = (prefix: IdPrefix, n: number): UUID =>
  `${prefix}0000000-0000-4000-8000-${String(n).padStart(12, '0')}`;

/* ---------- Statistiques de base (le reste est recalculé par le handler) ---------- */
type StatsBase = Pick<StatsOverview, 'kpis' | 'daily_activity'>;
const sum = (values: number[]): number => values.reduce((a, b) => a + b, 0);
const dailySeven = [620, 800, 740, 950, 880, 400, 280];
const dailyThirty = Array.from({ length: 30 }, (_, i) => 420 + ((i * 37) % 360));
export const STATS_BASE: Record<StatsPeriodDays, StatsBase> = {
  7: {
    kpis: {
      questions: { value: sum(dailySeven), change_pct: 12.0 },
      resolution_rate: { value: 92.0, change_pts: 3.0 },
      active_students: { value: 1948 },
      published_faqs: { value: 0 }, // recalculé par le handler
    },
    daily_activity: dailySeven.map((questions, i) => ({ date: inDays(i - 6), questions })),
  },
  30: {
    kpis: {
      questions: { value: sum(dailyThirty), change_pct: 8.4 },
      resolution_rate: { value: 90.5, change_pts: -0.8 },
      active_students: { value: 3412 },
      published_faqs: { value: 0 }, // recalculé par le handler
    },
    daily_activity: dailyThirty.map((questions, i) => ({ date: inDays(i - 29), questions })),
  },
};

/* ---------- Seed ---------- */
export function createSeed(): MockDb {
  const user = (
    n: number,
    email: string,
    matricule: string,
    full_name: string,
    program: string,
    study_level: string | null,
    role: UserRow['role'] = 'student',
    is_active = true,
    lastLoginHours: number | null = n * 5,
  ): UserRow => ({
    id: uid('a', n),
    email,
    matricule,
    full_name,
    program,
    study_level,
    role,
    language: 'fr',
    theme: 'system',
    notifications_enabled: true,
    created_at: ago(24 * 60 - n),
    password: MOCK_PASSWORD,
    is_active,
    last_login: lastLoginHours === null ? null : ago(lastLoginHours),
  });

  const users: UserRow[] = [
    user(1, 'student@uhy.cm', 'UHY24001', 'Aïcha Nguemo', 'Génie Logiciel', 'Licence 3', 'student', true, 1),
    user(2, 'brice.tchoumi@uhy.cm', 'UHY24017', 'Brice Tchoumi', 'Télécoms & Réseaux', 'Licence 2'),
    user(3, 'carine.fotso@uhy.cm', 'UHY23045', 'Carine Fotso', 'Gestion', 'Licence 3'),
    user(4, 'suspended@uhy.cm', 'UHY22110', 'Daniel Ekani', 'Droit', 'Master 1', 'student', false, 400),
    user(5, 'estelle.mballa@uhy.cm', 'UHY24093', 'Estelle Mballa', 'Génie Logiciel', 'Licence 2'),
    user(6, 'fabrice.ngono@uhy.cm', 'UHY23078', 'Fabrice Ngono', 'Télécoms & Réseaux', 'Licence 3'),
    user(7, 'moderator@uhy.cm', 'UHY21006', 'Grâce Kamdem', 'Gestion', 'Master 2', 'moderator', true, 3),
    user(8, 'admin@uhy.cm', 'ADM20001', 'Administrateur CampusBot', 'Administration', null, 'admin', true, 0.5),
  ];

  const cat = (n: number, name: string, icon: CategoryIcon): CategoryRow => ({
    id: uid('c', n),
    name,
    icon,
    position: n,
  });
  const categories: CategoryRow[] = [
    cat(1, 'Inscriptions', 'file'),
    cat(2, 'Frais & paiements', 'card'),
    cat(3, 'Emplois du temps', 'cal'),
    cat(4, 'Examens & résultats', 'award'),
    cat(5, 'Services campus', 'bld'),
  ];

  const faq = (
    n: number,
    categoryNum: number,
    question: string,
    answer: string,
    view_count: number,
    is_published = true,
  ): FaqRow => ({
    id: uid('f', n),
    category_id: uid('c', categoryNum),
    question,
    answer,
    is_published,
    view_count,
    embedding_status: is_published ? 'ready' : 'pending',
    created_at: ago(24 * 50),
    updated_at: ago(24 * (12 - n) + 2),
  });
  const faqs: FaqRow[] = [
    faq(1, 1, 'Comment finaliser mon inscription administrative ?',
      '1. Connectez-vous au portail e‑scolarité avec votre matricule.\n2. Vérifiez vos informations et téléversez les pièces demandées.\n3. Réglez les droits d’inscription.\n4. Retirez votre reçu à la scolarité (bâtiment A, bureau 12).\n\nDate limite : 30 novembre 2026.', 412),
    faq(2, 1, 'Quels documents fournir pour une première inscription ?',
      'Acte de naissance, copie certifiée du baccalauréat ou du GCE A‑Level, 4 photos d’identité 4×4, copie de la CNI et le reçu de paiement des droits universitaires.', 236),
    faq(3, 2, 'Quel est le montant des frais de scolarité ?',
      'Les frais de scolarité de la licence sont de 150 000 FCFA par an, payables en trois tranches : 60 000 FCFA à l’inscription, puis 45 000 FCFA le 15 décembre et 45 000 FCFA le 15 mars.', 389),
    faq(4, 2, 'Comment payer via Orange Money ou MTN MoMo ?',
      'Composez #150# (Orange Money) ou *126# (MTN MoMo), choisissez « Paiement marchand », saisissez le code UHY‑2026 puis votre matricule comme référence. Conservez le SMS de confirmation.', 301),
    faq(5, 3, 'Où consulter mon emploi du temps ?',
      'Dans le portail e‑scolarité, rubrique « Emploi du temps », ou à l’affichage de votre faculté chaque lundi avant 8 h. Les changements de salle sont notifiés dans l’application.', 198),
    faq(6, 3, 'Quand commence et se termine le semestre 1 ?',
      'Le semestre 1 se déroule du 5 octobre 2026 au 22 janvier 2027. Les vacances de fin d’année vont du 21 décembre au 3 janvier.', 144),
    faq(7, 4, 'Quand sont publiés les résultats ?',
      'Les résultats sont publiés dans les 21 jours suivant la dernière épreuve, sur le portail et par affichage au département.', 352),
    faq(8, 4, 'Comment faire une réclamation de note ?',
      'Déposez une demande écrite à la scolarité dans les 7 jours après la publication, avec une photocopie de votre carte d’étudiant. Une commission répond sous 10 jours.', 177),
    faq(9, 5, 'Comment obtenir ma carte d’étudiant ?',
      'Après validation de l’inscription, présentez-vous au service de la vie estudiantine avec votre reçu et une photo. Le retrait se fait sous 5 jours ouvrables.', 121),
    faq(10, 5, 'Comment accéder au Wi‑Fi et à la bibliothèque ?',
      'Le Wi‑Fi campus s’active avec votre matricule (réseau UHY‑Etudiants). La bibliothèque est ouverte de 7 h 30 à 19 h, du lundi au samedi.', 96),
    // Brouillon : sert à tester le filtre « non publiées » et le badge « pending » côté admin
    faq(11, 5, 'Comment obtenir une attestation de scolarité ?',
      'Brouillon : la demande se fait au guichet de la scolarité sur présentation de la carte d’étudiant, délai de 48 heures.', 0, false),
  ];

  const feedback: FeedbackRow[] = [{ faq_id: uid('f', 3), user_id: uid('a', 1), is_helpful: true }];

  const events: AcademicEvent[] = [
    { id: uid('e', 1), title: 'Début des cours du semestre 1', start_date: inDays(-48), end_date: null, icon: 'cal' }, // passé
    { id: uid('e', 2), title: 'Clôture des inscriptions', start_date: inDays(8), end_date: null, icon: 'file' },
    { id: uid('e', 3), title: '2e tranche des frais', start_date: inDays(23), end_date: null, icon: 'card' },
    { id: uid('e', 4), title: 'Examens du semestre 1', start_date: inDays(51), end_date: inDays(61), icon: 'award' },
  ];

  const source = (faqNum: number): Source => {
    const f = faqs[faqNum - 1];
    const c = categories.find((x) => x.id === f.category_id)!;
    return { faq_id: f.id, question: f.question, category: { id: c.id, name: c.name, icon: c.icon } };
  };
  const msg = (
    n: number,
    conversationNum: number,
    role: Message['role'],
    content: string,
    hoursAgo: number,
    extra: Partial<Pick<Message, 'answer_status' | 'generation_mode' | 'sources'>> = {},
  ): MessageRow => ({
    id: uid('b', n),
    conversation_id: uid('d', conversationNum),
    role,
    content,
    answer_status: extra.answer_status ?? null,
    generation_mode: extra.generation_mode ?? null,
    sources: extra.sources ?? [],
    created_at: ago(hoursAgo),
  });

  const conversations: ConversationRow[] = [
    { id: uid('d', 1), user_id: uid('a', 1), title: 'Frais de scolarité semestre 1', created_at: ago(1.02), updated_at: ago(1) },
    { id: uid('d', 2), user_id: uid('a', 1), title: 'Date limite d’inscription', created_at: ago(26.02), updated_at: ago(26) },
    { id: uid('d', 3), user_id: uid('a', 1), title: 'Publication des résultats', created_at: ago(216.05), updated_at: ago(216) },
  ];

  const messages: MessageRow[] = [
    msg(1, 1, 'user', 'Quel est le montant des frais de scolarité ?', 1.02),
    msg(2, 1, 'assistant',
      'La licence coûte 150 000 FCFA par an, payables en trois tranches : 60 000 FCFA à l’inscription, puis 45 000 FCFA le 15 décembre et 45 000 FCFA le 15 mars.', 1,
      { answer_status: 'answered', generation_mode: 'llm', sources: [source(3)] }),
    msg(3, 2, 'user', 'Comment finaliser mon inscription ?', 26.02),
    msg(4, 2, 'assistant', faqs[0].answer, 26,
      { answer_status: 'answered', generation_mode: 'faq_fallback', sources: [source(1)] }),
    msg(5, 3, 'user', 'Quand sont publiés les résultats ?', 216.05),
    msg(6, 3, 'assistant',
      'Les résultats sont publiés dans les 21 jours suivant la dernière épreuve, sur le portail et au département.', 216.03,
      { answer_status: 'answered', generation_mode: 'llm', sources: [source(7)] }),
    msg(7, 3, 'user', 'Quel temps fait-il demain ?', 216.02),
    msg(8, 3, 'assistant', NO_ANSWER_TEXT, 216,
      { answer_status: 'no_answer', generation_mode: null, sources: [] }),
  ];

  return { users, categories, faqs, feedback, events, conversations, messages };
}

/** Projection admin d'une ligne FAQ (compteurs d'avis calculés depuis `feedback`). */
export function toAdminFaq(db: MockDb, row: FaqRow): AdminFaq {
  const c = db.categories.find((x) => x.id === row.category_id)!;
  const fb = db.feedback.filter((x) => x.faq_id === row.id);
  return {
    id: row.id,
    category: { id: c.id, name: c.name, icon: c.icon },
    question: row.question,
    answer: row.answer,
    is_published: row.is_published,
    view_count: row.view_count,
    helpful_count: fb.filter((x) => x.is_helpful).length + Math.round(row.view_count / 10),
    unhelpful_count: fb.filter((x) => !x.is_helpful).length + Math.round(row.view_count / 100),
    embedding_status: row.embedding_status,
    created_at: row.created_at,
    updated_at: row.updated_at,
  };
}
```
