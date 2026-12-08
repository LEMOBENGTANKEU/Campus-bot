/* Auth API calls — conforme API_CONTRACT.md §6.1 */
import { apiClient } from '@/core/api/client';
import type {
  LoginRequest,
  RegisterRequest,
  RefreshRequest,
  AuthResponse,
} from '@/shared/types/api';

export const authApi = {
  login: (data: LoginRequest) => apiClient.post<AuthResponse>('/auth/login/', data),

  register: (data: RegisterRequest) =>
    apiClient.post<AuthResponse>('/auth/register/', data),

  refreshToken: (data: RefreshRequest) =>
    apiClient.post<{ access: string; refresh: string; expires_in: number }>(
      '/auth/token/refresh/',
      data,
    ),

  logout: (data: RefreshRequest) =>
    apiClient.post('/auth/logout/', data),
};
