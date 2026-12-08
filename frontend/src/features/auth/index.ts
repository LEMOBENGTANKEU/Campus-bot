/** Auth feature public API — point d'entrée unique pour les autres features */

export { authApi } from './api';
export {
  useLogin,
  useRegister,
  useRefreshToken,
  useLogout,
  useAuthSession,
  errorMessageForStatus,
} from './hooks';
export {
  signIn,
  signOut,
  setSession,
  getSession,
  subscribe,
  updateUser,
  useSession,
  type SessionState,
} from './session';