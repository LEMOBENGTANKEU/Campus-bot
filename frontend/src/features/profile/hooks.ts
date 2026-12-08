/* Profile hooks */
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { profileApi } from '@/features/profile/api';
import type { User } from '@/shared/types';

export type { User };

export function useProfile() {
  return useQuery({
    queryKey: ['profile'],
    queryFn: profileApi.getMe,
    staleTime: 30000,
  });
}

export function useUpdateProfile() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (data: {
      full_name?: string;
      program?: string;
      study_level?: string;
      language?: 'fr' | 'en';
      theme?: 'system' | 'light' | 'dark';
      notifications_enabled?: boolean;
    }) => profileApi.patchMe(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['profile'] });
    },
  });
}

export function useLogout() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: profileApi.logout,
    onSuccess: () => {
      queryClient.removeQueries({ queryKey: ['profile'] });
    },
  });
}