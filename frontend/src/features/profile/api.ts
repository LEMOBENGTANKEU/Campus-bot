/* Profile API calls */
import { apiClient } from '@/core/api/client';

export const profileApi = {
  getMe: () => apiClient.get('/users/me/'),
  patchMe: (data: {
    full_name?: string;
    program?: string;
    study_level?: string;
    language?: 'fr' | 'en';
    theme?: 'system' | 'light' | 'dark';
    notifications_enabled?: boolean;
  }) => apiClient.patch('/users/me/', data),
};
