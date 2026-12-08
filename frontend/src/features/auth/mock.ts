/* Mock handlers pour la feature auth — conforme API_CONTRACT.md §6.1 */
import type { MockHandler } from '@/mocks/handlers';
import { v4 as uuidv4 } from 'uuid';

/* Utilisateurs en seed pour le mode mock */
const MOCK_USERS: Array<{
  id: string;
  email: string;
  matricule: string;
  full_name: string;
  program: string;
  study_level: string | null;
  role: 'student' | 'moderator' | 'admin';
  password: string;
  is_active: boolean;
}> = [
  {
    id: '3f6c1d52-9b1e-4c1a-8f4e-2a7d5b9c0e11',
    email: 'etudiant@campusbot.cm',
    matricule: 'UHY24001',
    full_name: 'Jean Etudiant',
    program: 'Génie Logiciel',
    study_level: 'Licence 3',
    role: 'student',
    password: 'MotDePasse2026',
    is_active: true,
  },
  {
    id: '4f6c1d52-9b1e-4c1a-8f4e-2a7d5b9c0e12',
    email: 'suspendu@campusbot.cm',
    matricule: 'UHY24002',
    full_name: 'Paul Suspendu',
    program: 'Informatique',
    study_level: 'Master 1',
    role: 'student',
    password: 'MotDePasse2026',
    is_active: false,
  },
];

const ACCESS_TTL = 900;

function makeTokens() {
  return {
    access: `mock_access_${uuidv4()}`,
    refresh: `mock_refresh_${uuidv4()}`,
    expires_in: ACCESS_TTL,
  };
}

function makeUserObject(u: typeof MOCK_USERS[number]) {
  return {
    id: u.id,
    email: u.email,
    matricule: u.matricule,
    full_name: u.full_name,
    program: u.program,
    study_level: u.study_level,
    role: u.role,
    language: 'fr' as const,
    theme: 'system' as const,
    notifications_enabled: true,
    created_at: new Date().toISOString(),
  };
}

function makeAuthResponse(u: typeof MOCK_USERS[number]) {
  return {
    user: makeUserObject(u),
    tokens: makeTokens(),
  };
}

function findUserByEmail(email: string) {
  return MOCK_USERS.find((u) => u.email.toLowerCase() === email.toLowerCase());
}

function errorResponse(code: string, message: string, status: number, details?: unknown) {
  return {
    status,
    data: {
      error: {
        code,
        message,
        ...(details ? { details } : {}),
      },
    },
  };
}

export const handlers: MockHandler[] = [
  /* ── POST /auth/register/ ── */
  {
    method: 'POST',
    path: '/auth/register',
    response: (body: unknown) => {
      const data = body as { email?: string; matricule?: string; password?: string; [key: string]: unknown };
      const existingEmail = findUserByEmail(data.email || '');
      if (existingEmail) {
        return errorResponse(
          'EMAIL_ALREADY_REGISTERED',
          'Cet e‑mail est déjà utilisé.',
          409,
          { email: [{ code: 'already_registered', message: 'Cet e‑mail est déjà utilisé.' }] },
        );
      }
      const existingMatricule = MOCK_USERS.find((u) => u.matricule === data.matricule);
      if (existingMatricule) {
        return errorResponse(
          'MATRICULE_ALREADY_REGISTERED',
          'Ce matricule est déjà utilisé.',
          409,
          { matricule: [{ code: 'already_registered', message: 'Ce matricule est déjà utilisé.' }] },
        );
      }
      const newUser = {
        id: uuidv4(),
        email: data.email,
        matricule: data.matricule,
        full_name: data.full_name,
        program: data.program,
        study_level: data.study_level ?? null,
        role: 'student' as const,
        password: data.password,
        is_active: true,
      };
      MOCK_USERS.push(newUser);
      return { status: 201, data: makeAuthResponse(newUser) };
    },
  },

  /* ── POST /auth/login/ ── */
  {
    method: 'POST',
    path: '/auth/login',
    response: (body: unknown) => {
      const data = body as { email?: string; password?: string };
      const user = findUserByEmail(data.email || '');
      if (!user || user.password !== data.password) {
        return errorResponse(
          'INVALID_CREDENTIALS',
          'E‑mail ou mot de passe incorrect.',
          401,
        );
      }
      if (!user.is_active) {
        return errorResponse(
          'ACCOUNT_SUSPENDED',
          'Votre compte est suspendu. Contactez la scolarité.',
          403,
        );
      }
      return { status: 200, data: makeAuthResponse(user) };
    },
  },

  /* ── POST /auth/token/refresh/ ── */
  {
    method: 'POST',
    path: '/auth/token/refresh',
    response: (body: unknown) => {
      const data = body as { refresh?: string };
      if (!data.refresh || !data.refresh.startsWith('mock_refresh_')) {
        return errorResponse(
          'TOKEN_INVALID',
          'Jeton expiré, mal formé ou en liste noire.',
          401,
        );
      }
      return {
        status: 200,
        data: { access: `mock_access_${uuidv4()}`, refresh: `mock_refresh_${uuidv4()}`, expires_in: ACCESS_TTL },
      };
    },
  },

  /* ── POST /auth/logout/ ── */
  {
    method: 'POST',
    path: '/auth/logout',
    response: () => ({ status: 204, data: null }),
  },
];
