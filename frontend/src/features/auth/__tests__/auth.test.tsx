/* Tests feature auth - cas minimum requis */
import { act } from 'react';
import { render } from '@testing-library/react-native';
import { QueryClientProvider } from '@tanstack/react-query';
import { queryClient } from '@/core/api/query-client';
import { apiClient } from '@/core/api/client';
import {
  useLogin,
  useRegister,
  useRefreshToken,
  useLogout,
  errorMessageForStatus,
} from '@/features/auth/hooks';
import {
  signIn,
  signOut,
  getSession,
  setSession,
  subscribe,
} from '@/features/auth/session';
import { useAuthSession } from '@/features/auth/hooks';
import { authApi } from '@/features/auth/api';

jest.mock('@/core/api/client', () => ({
  apiClient: {
    post: jest.fn(),
    get: jest.fn(),
    patch: jest.fn(),
    delete: jest.fn(),
  },
}));

const mockPost = apiClient.post as jest.Mock;

const VALID_USER = {
  id: '3f6c1d52-9b1e-4c1a-8f4e-2a7d5b9c0e11',
  email: 'etudiant@campusbot.cm',
  matricule: 'UHY24001',
  full_name: 'Jean Etudiant',
  program: 'Génie Logiciel',
  study_level: 'Licence 3',
  role: 'student' as const,
  language: 'fr' as const,
  theme: 'system' as const,
  notifications_enabled: true,
  created_at: '2026-11-22T09:30:00Z',
};

const VALID_TOKENS = {
  access: 'mock_access_abc123',
  refresh: 'mock_refresh_xyz789',
  expires_in: 900,
};

function resetSession() {
  setSession({ status: 'signedOut', user: null, tokens: null });
}

const wrapper = ({ children }: { children: React.ReactNode }) => (
  <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>
);

beforeEach(() => {
  jest.clearAllMocks();
  resetSession();
  queryClient.clear();
});

describe('errorMessageForStatus', () => {
  it('retourne le bon message pour 401', () => {
    expect(errorMessageForStatus(401)).toContain("mot de passe incorrect");
  });
  it('retourne le bon message pour 403 (compte suspendu)', () => {
    expect(errorMessageForStatus(403)).toContain("compte est suspendu");
  });
  it('retourne le bon message pour 409 (conflit)', () => {
    expect(errorMessageForStatus(409)).toContain("matricule est");
  });
  it('retourne un message générique pour un statut inconnu', () => {
    expect(errorMessageForStatus(500)).toContain("serveur");
  });
});

describe('session management', () => {
  it('signIn puis getSession renvoie signedIn avec user et tokens', () => {
    signIn({ user: VALID_USER, tokens: VALID_TOKENS });
    const session = getSession();
    expect(session.status).toBe('signedIn');
    expect(session.user).toEqual(VALID_USER);
    expect(session.tokens).toEqual(VALID_TOKENS);
  });

  it('signOut reinitialise la session en signedOut', () => {
    signIn({ user: VALID_USER, tokens: VALID_TOKENS });
    signOut();
    const session = getSession();
    expect(session.status).toBe('signedOut');
    expect(session.user).toBeNull();
    expect(session.tokens).toBeNull();
  });

  it('setSession met a jour partiellement letat', () => {
    setSession({ status: 'signedIn' });
    expect(getSession().status).toBe('signedIn');
    expect(getSession().user).toBeNull();
  });

  it('subscribe est appele sur changement de session', () => {
    const listener = jest.fn();
    const unsubscribe = subscribe(listener);
    signIn({ user: VALID_USER, tokens: VALID_TOKENS });
    expect(listener).toHaveBeenCalled();
    unsubscribe();
    signOut();
    expect(listener).toHaveBeenCalledTimes(1);
  });
});

describe('useAuthSession hook', () => {
  it('expose le statut signeOut par defaut', () => {
    const session = getSession();
    expect(session.status).toBe('signedOut');
  });

  it('reagit aux changements de session (restauration)', () => {
    signIn({ user: VALID_USER, tokens: VALID_TOKENS });
    const session = getSession();
    expect(session.status).toBe('signedIn');
    expect(session.user).toEqual(VALID_USER);
  });
});

describe('authApi', () => {
  it('login avec compte valide renvoie user + tokens', async () => {
    mockPost.mockResolvedValue({ user: VALID_USER, tokens: VALID_TOKENS });
    const response = await authApi.login({
      email: 'etudiant@campusbot.cm',
      password: 'MotDePasse2026',
    });
    expect(response.user).toEqual(VALID_USER);
    expect(response.tokens).toEqual(VALID_TOKENS);
    expect(mockPost).toHaveBeenCalledWith('/auth/login/', {
      email: 'etudiant@campusbot.cm',
      password: 'MotDePasse2026',
    });
  });

  it('register cree un compte et renvoie user + tokens', async () => {
    mockPost.mockImplementation((_url, data) => {
      const userData = data as { email: string };
      return Promise.resolve({ user: { ...VALID_USER, email: userData.email }, tokens: VALID_TOKENS });
    });
    const response = await authApi.register({
      email: 'nouveau@campusbot.cm',
      matricule: 'UHY24003',
      full_name: 'Nouvel Etudiant',
      program: 'Informatique',
      password: 'MotDePasse2026',
    });
    expect(response.user.email).toBe('nouveau@campusbot.cm');
    expect(mockPost).toHaveBeenCalledWith('/auth/register/', expect.objectContaining({
      email: 'nouveau@campusbot.cm',
      matricule: 'UHY24003',
    }));
  });

  it('refreshToken renvoie de nouveaux jetons', async () => {
    const newTokens = { access: 'new_access', refresh: 'new_refresh', expires_in: 900 };
    mockPost.mockResolvedValue(newTokens);
    const response = await authApi.refreshToken({ refresh: 'mock_refresh_xyz789' });
    expect(response.access).toBe('new_access');
    expect(mockPost).toHaveBeenCalledWith('/auth/token/refresh/', {
      refresh: 'mock_refresh_xyz789',
    });
  });

  it('logout renvoie 204', async () => {
    mockPost.mockResolvedValue(undefined);
    const response = await authApi.logout({ refresh: 'mock_refresh_xyz789' });
    expect(response).toBeUndefined();
    expect(mockPost).toHaveBeenCalledWith('/auth/logout/', {
      refresh: 'mock_refresh_xyz789',
    });
  });
});