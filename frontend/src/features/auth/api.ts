/* Auth API calls */
import { apiClient } from '@/core/api/client';

export const authApi = {
  login: (email: string, password: string) =>
    apiClient.post('/auth/login/', { email, password }),

  register: (userData: {
    email: string;
    matricule: string;
    full_name: string;
    program: string;
    study_level?: string;
    password: string;
  }) => apiClient.post('/auth/register/', userData),

  refreshToken: (refreshToken: string) =>
    apiClient.post('/auth/token/refresh/', { refresh: refreshToken }),

  logout: (refreshToken: string) =>
    apiClient.post('/auth/logout/', { refresh: refreshToken }),
};
