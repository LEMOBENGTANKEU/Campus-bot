/* Gestion de session — authentification CampusBot (mode mock) */
/* État en mémoire, persistant durant le cycle de vie de l'application. */

import { useState, useEffect } from 'react';
import type { User, Tokens, AuthResponse, SessionStatus } from '@/shared/types/api';

export interface SessionState {
  status: SessionStatus;
  user: User | null;
  tokens: Tokens | null;
}

/* État interne (singleton) */
let _state: SessionState = { status: 'loading', user: null, tokens: null };
let _listeners: (() => void)[] = [];

function _notify(): void {
  _listeners.forEach((listener) => listener());
}

/** Lecture de l'état de session courant. */
export function getSession(): SessionState {
  return _state;
}

/** Abonnement aux changements de session. Retourne une fonction de désabonnement. */
export function subscribe(listener: () => void): () => void {
  _listeners.push(listener);
  return () => {
    _listeners = _listeners.filter((fn) => fn !== listener);
  };
}

/** Mise à jour partielle de l'état de session. */
export function setSession(partial: Partial<SessionState>): void {
  _state = { ..._state, ...partial };
  _notify();
}

/** Connexion réussie : enregistre user + tokens et passe en signedIn. */
export function signIn(response: AuthResponse): void {
  _state = {
    status: 'signedIn',
    user: response.user,
    tokens: response.tokens,
  };
  _notify();
}

/** Déconnexion : purge la session et passe en signedOut. */
export function signOut(): void {
  _state = { status: 'signedOut', user: null, tokens: null };
  _notify();
}

/** Mise à jour des infos utilisateur courant. */
export function updateUser(user: User): void {
  _state = { ..._state, user };
  _notify();
}

/** Hook React : expose l'état de session et se ré-rend sur changement. */
export function useSession(): SessionState {
  const [session, setSession] = useState<SessionState>(getSession());
  useEffect(() => {
    return subscribe(() => setSession(getSession()));
  }, []);
  return session;
}