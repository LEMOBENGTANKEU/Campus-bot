/* Auth hooks — React Query mutations + session management */
import { useMutation } from '@tanstack/react-query';
import { authApi } from './api';
import { signIn, signOut, setSession, useSession } from './session';
import type {
  LoginRequest,
  RegisterRequest,
  RefreshRequest,
} from '@/shared/types/api';

/** Message d'erreur lisible selon le code HTTP (contrat API §4). */
export function errorMessageForStatus(status: number): string {
  switch (status) {
    case 401:
      return "E‑mail ou mot de passe incorrect.";
    case 403:
      return "Votre compte est suspendu. Contactez la scolarité.";
    case 409:
      return "Cet e‑mail ou ce matricule est déjà utilisé.";
    case 400:
      return "Certains champs sont invalides.";
    case 429:
      return "Trop de requêtes. Réessayez plus tard.";
    case 500:
      return "Erreur serveur. Réessayez.";
    default:
      return "Une erreur est survenue. Réessayez.";
  }
}

/** Mutation de connexion (POST /auth/login/). */
export function useLogin() {
  return useMutation({
    mutationFn: (data: LoginRequest) => authApi.login(data),
    onSuccess: (response) => {
      signIn(response);
      setSession({ status: 'signedIn' });
    },
  });
}

/** Mutation d'inscription (POST /auth/register/). */
export function useRegister() {
  return useMutation({
    mutationFn: (data: RegisterRequest) => authApi.register(data),
    onSuccess: (response) => {
      signIn(response);
      setSession({ status: 'signedIn' });
    },
  });
}

/** Mutation de refresh de jeton (POST /auth/token/refresh/). */
export function useRefreshToken() {
  return useMutation({
    mutationFn: (data: RefreshRequest) => authApi.refreshToken(data),
  });
}

/** Mutation de déconnexion (POST /auth/logout/). */
export function useLogout() {
  return useMutation({
    mutationFn: (data: RefreshRequest) => authApi.logout(data),
    onSuccess: () => {
      signOut();
    },
    onError: () => {
      signOut(); // logout est idempotent : on purge la session même en cas d'erreur
    },
  });
}

/** Hook de session (état courant : loading | signedIn | signedOut). */
export function useAuthSession() {
  return useSession();
}
