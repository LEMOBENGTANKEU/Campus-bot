/* History hooks */
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { historyApi } from '@/features/history/api';

export type { Conversation } from '@/shared/types';

export function useConversations(page: number = 1, pageSize: number = 10) {
  return useQuery({
    queryKey: ['conversations', page, pageSize],
    queryFn: () => historyApi.getConversations(page, pageSize),
    staleTime: 30000,
  });
}

export function useConversation(id: string) {
  return useQuery({
    queryKey: ['conversation', id],
    queryFn: () => historyApi.getConversation(id),
    staleTime: 30000,
  });
}

export function useDeleteConversations() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: historyApi.deleteConversations,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['conversations'] });
    },
  });
}