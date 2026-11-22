/**
 * CampusBot — types partagés frontend (React Native / Expo)
 * Destination dans le dépôt : src/shared/types/api.ts
 *
 * Source de vérité : API_CONTRACT.md v1.0.0 et openapi.yaml.
 * Règle : ce fichier est créé par la fondation (F0-A) puis MODIFIÉ UNIQUEMENT par une PR
 * "contract:" relue par les deux développeurs, alignée sur une évolution du contrat API.
 * Aucune dépendance, aucun import : types et constantes uniquement.
 */

/* ------------------------------------------------------------------ */
/* 1. Primitives                                                       */
/* ------------------------------------------------------------------ */

/** UUID v4 en chaîne (D-17). */
export type UUID = string;
/** ISO 8601 UTC, ex. "2026-11-22T09:30:00Z". */
export type ISODateTime = string;
/** Date seule, ex. "2026-11-30". */
export type ISODate = string;

/* ------------------------------------------------------------------ */
/* 2. Énumérations (valeurs identiques à l'API et aux CHECK SQL)      */
/* ------------------------------------------------------------------ */

export const ROLES = ['student', 'moderator', 'admin'] as const;
export type Role = (typeof ROLES)[number];

/** Clés d'icônes embarquées dans l'app (mappées sur @expo/vector-icons/Feather, voir FRONTEND_STRUCTURE.md). */
export const CATEGORY_ICONS = ['file', 'card', 'cal', 'award', 'bld', 'grid'] as const;
export type CategoryIcon = (typeof CATEGORY_ICONS)[number];

export const LANGUAGES = ['fr', 'en'] as const;
export type Language = (typeof LANGUAGES)[number];

export const THEME_PREFERENCES = ['system', 'light', 'dark'] as const;
export type ThemePreference = (typeof THEME_PREFERENCES)[number];

export type MessageRole = 'user' | 'assistant';
/** Assistant seulement. `no_answer` = aucune FAQ pertinente. */
export type AnswerStatus = 'answered' | 'no_answer';
/** `llm` = reformulé par Gemini Flash ; `faq_fallback` = texte de la FAQ repris tel quel (D-04). */
export type GenerationMode = 'llm' | 'faq_fallback';
/** `pending` = vecteur absent ou périmé : FAQ pas encore utilisable par le RAG (D-03). */
export type EmbeddingStatus = 'ready' | 'pending';

/* ------------------------------------------------------------------ */
/* 3. Enveloppes de collection                                         */
/* ------------------------------------------------------------------ */

/** Collections paginées (page / page_size). */
export interface Paginated<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

/** Collections non paginées (catégories, événements). */
export interface ListResponse<T> {
  results: T[];
}

export interface PaginationParams {
  page?: number; // défaut 1
  page_size?: number; // défaut 20, max 100
}

/* ------------------------------------------------------------------ */
/* 4. Erreurs                                                          */
/* ------------------------------------------------------------------ */

/** Codes renvoyés par l'API (API_CONTRACT.md §4). */
export type ApiErrorCode =
  | 'VALIDATION_ERROR'
  | 'AUTHENTICATION_REQUIRED'
  | 'TOKEN_INVALID'
  | 'INVALID_CREDENTIALS'
  | 'PERMISSION_DENIED'
  | 'ACCOUNT_SUSPENDED'
  | 'CANNOT_MODIFY_SELF'
  | 'NOT_FOUND'
  | 'EMAIL_ALREADY_REGISTERED'
  | 'MATRICULE_ALREADY_REGISTERED'
  | 'CATEGORY_NAME_TAKEN'
  | 'FAQ_QUESTION_TAKEN'
  | 'CATEGORY_NOT_EMPTY'
  | 'RATE_LIMITED'
  | 'INTERNAL_ERROR'
  | 'SERVICE_UNAVAILABLE';

/** Codes produits uniquement par le client HTTP (jamais renvoyés par le serveur). */
export type ClientErrorCode = 'NETWORK_ERROR' | 'TIMEOUT' | 'UNKNOWN';

export type ErrorCode = ApiErrorCode | ClientErrorCode;

export interface FieldError {
  code: string;
  message: string;
}

/** Corps JSON de toute réponse d'erreur 4xx/5xx. */
export interface ApiErrorBody {
  error: {
    code: ApiErrorCode;
    message: string;
    /**
     * VALIDATION_ERROR : { champ: FieldError[] } (clé "non_field_errors" pour les erreurs globales).
     * CATEGORY_NOT_EMPTY : { faq_count: number }.
     */
    details?: Record<string, FieldError[]> | { faq_count: number };
    request_id?: string;
  };
}

/** Forme normalisée côté client (instance créée par src/core/api/errors.ts). */
export interface NormalizedApiError {
  status: number; // 0 pour NETWORK_ERROR / TIMEOUT
  code: ErrorCode;
  message: string;
  fieldErrors?: Record<string, FieldError[]>;
  faqCount?: number; // CATEGORY_NOT_EMPTY
  retryAfterSeconds?: number; // 429
  requestId?: string;
}

/* ------------------------------------------------------------------ */
/* 5. Authentification et utilisateur                                  */
/* ------------------------------------------------------------------ */

export interface User {
  id: UUID;
  email: string;
  matricule: string;
  full_name: string;
  program: string;
  study_level: string | null;
  role: Role;
  language: Language;
  theme: ThemePreference;
  notifications_enabled: boolean;
  created_at: ISODateTime;
}

/** PATCH /users/me/ — tous les champs sont optionnels. */
export interface UserUpdate {
  full_name?: string; // 3–150
  program?: string; // 1–100
  study_level?: string | null; // ≤ 30
  language?: Language;
  theme?: ThemePreference;
  notifications_enabled?: boolean;
}

export interface RegisterRequest {
  email: string;
  matricule: string; // ^[A-Za-z]{2,4}\d{4,}$, normalisé en majuscules par le serveur
  full_name: string; // 3–150
  program: string; // 1–100
  study_level?: string; // ≤ 30
  password: string; // ≥ 8 (D-06)
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface RefreshRequest {
  refresh: string;
}

export interface Tokens {
  access: string;
  refresh: string;
  /** Durée de vie du jeton d'accès en secondes (900). */
  expires_in: number;
}

export interface AuthResponse {
  user: User;
  tokens: Tokens;
}

/** Session persistée dans le stockage sécurisé (géré par src/core/auth). */
export interface StoredSession {
  user: User;
  tokens: Tokens;
  /** Date d'expiration du jeton d'accès, en ms epoch, calculée à la réception. */
  accessExpiresAt: number;
}

export type SessionStatus = 'loading' | 'signedOut' | 'signedIn';

/* ------------------------------------------------------------------ */
/* 6. Catégories, FAQ, événements (espace étudiant)                    */
/* ------------------------------------------------------------------ */

export interface CategoryRef {
  id: UUID;
  name: string;
  icon?: CategoryIcon;
}

/** `faq_count` : FAQ publiées côté étudiant, toutes les FAQ côté admin. */
export interface Category {
  id: UUID;
  name: string;
  icon: CategoryIcon;
  position: number;
  faq_count: number;
}

export interface CategoryCreate {
  name: string; // 3–80, unique sans tenir compte de la casse
  icon?: CategoryIcon; // défaut "grid"
  position?: number; // défaut : dernière + 1
}

export type CategoryUpdate = Partial<CategoryCreate>;

export interface FaqListItem {
  id: UUID;
  question: string;
  category: CategoryRef;
  view_count: number;
  updated_at: ISODateTime;
}

export interface FaqRelated {
  id: UUID;
  question: string;
}

export interface FaqDetail extends FaqListItem {
  answer: string;
  /** true = utile, false = pas utile, null = pas d'avis. */
  my_feedback: boolean | null;
  related: FaqRelated[]; // 2 max
}

export interface FaqFeedbackBody {
  is_helpful: boolean;
}

export type FaqOrdering = '-updated_at' | 'question' | '-view_count';

export interface FaqListParams extends PaginationParams {
  q?: string;
  category?: UUID;
  ordering?: FaqOrdering;
}

export interface AcademicEvent {
  id: UUID;
  title: string;
  start_date: ISODate;
  end_date: ISODate | null;
  icon: CategoryIcon;
}

/* ------------------------------------------------------------------ */
/* 7. Chatbot RAG, conversations, messages                             */
/* ------------------------------------------------------------------ */

export interface Source {
  faq_id: UUID;
  question: string;
  category: CategoryRef;
}

export interface Message {
  id: UUID;
  role: MessageRole;
  content: string;
  /** null pour les messages de l'utilisateur. */
  answer_status: AnswerStatus | null;
  /** null pour l'utilisateur et pour `no_answer`. */
  generation_mode: GenerationMode | null;
  sources: Source[];
  created_at: ISODateTime;
}

export interface Conversation {
  id: UUID;
  title: string;
  created_at: ISODateTime;
  updated_at: ISODateTime;
  /** Présent sur la liste, le détail ; absent dans la réponse de POST /chat/messages/. */
  message_count?: number;
}

export interface ConversationDetail extends Conversation {
  messages: Message[]; // ordre chronologique, 200 max (D-11)
}

export interface ChatRequest {
  /** null ou absent = nouvelle conversation. */
  conversation_id?: UUID | null;
  content: string; // 1–1000 après trim
}

export interface ChatResponse {
  conversation: Conversation;
  user_message: Message;
  assistant_message: Message;
}

/* ------------------------------------------------------------------ */
/* 8. Administration                                                   */
/* ------------------------------------------------------------------ */

export interface AdminFaq {
  id: UUID;
  category: CategoryRef;
  question: string;
  answer: string;
  is_published: boolean;
  view_count: number;
  helpful_count: number;
  unhelpful_count: number;
  embedding_status: EmbeddingStatus;
  created_at: ISODateTime;
  updated_at: ISODateTime;
}

export interface AdminFaqCreate {
  category_id: UUID;
  question: string; // 3–300
  answer: string; // 15–5000
  is_published?: boolean; // défaut true
}

export type AdminFaqUpdate = Partial<AdminFaqCreate>;

export interface AdminFaqListParams extends PaginationParams {
  q?: string;
  category?: UUID;
  is_published?: boolean;
  ordering?: FaqOrdering;
}

export interface AdminUser {
  id: UUID;
  email: string;
  matricule: string;
  full_name: string;
  program: string;
  study_level: string | null;
  role: Role;
  is_active: boolean;
  last_login: ISODateTime | null;
  created_at: ISODateTime;
}

/** Au moins un des deux champs. */
export interface AdminUserUpdate {
  role?: Role;
  is_active?: boolean;
}

export interface AdminUserListParams extends PaginationParams {
  q?: string;
  role?: Role;
  is_active?: boolean;
  ordering?: 'full_name' | '-created_at';
}

export type StatsPeriodDays = 7 | 30;

export interface StatsOverview {
  period: { from: ISODate; to: ISODate; days: StatsPeriodDays };
  kpis: {
    questions: { value: number; change_pct: number | null };
    resolution_rate: { value: number; change_pts: number | null }; // pourcentage 0–100
    active_students: { value: number };
    published_faqs: { value: number };
  };
  daily_activity: Array<{ date: ISODate; questions: number }>;
  category_distribution: Array<{
    category_id: UUID;
    name: string;
    consultations: number;
    percent: number;
  }>;
  top_faqs: Array<{ id: UUID; question: string; consultations: number }>; // 4 max
}

/* ------------------------------------------------------------------ */
/* 9. Moteur de mocks (src/mocks) — partagé par toutes les features    */
/* ------------------------------------------------------------------ */

export type HttpMethod = 'GET' | 'POST' | 'PUT' | 'PATCH' | 'DELETE';

/**
 * public : aucun jeton requis.
 * authenticated : tout utilisateur connecté (défaut).
 * staff : moderator ou admin.
 * admin : admin seul.
 */
export type MockAccess = 'public' | 'authenticated' | 'staff' | 'admin';

export interface MockRequest {
  method: HttpMethod;
  /** Chemin sans préfixe /api/v1, avec slash final, ex. "/faqs/3f6c.../". */
  path: string;
  /** Paramètres de chemin extraits du motif, ex. { id: "..." }. */
  params: Record<string, string>;
  query: Record<string, string>;
  body: unknown;
  /** Id de l'utilisateur authentifié par le moteur, null si public. */
  userId: UUID | null;
}

export interface MockResponse<T = unknown> {
  status: number; // 200, 201, 204, 4xx, 5xx
  body?: T | ApiErrorBody;
  headers?: Record<string, string>; // ex. { 'Retry-After': '12' }
}

export interface MockHandler {
  method: HttpMethod;
  /** Motif avec paramètres nommés, ex. "/faqs/:id/". */
  path: string;
  access?: MockAccess;
  /** Latence simulée en ms (défaut : EXPO_PUBLIC_MOCK_LATENCY_MS). */
  latencyMs?: number;
  handle: (req: MockRequest) => MockResponse | Promise<MockResponse>;
}
