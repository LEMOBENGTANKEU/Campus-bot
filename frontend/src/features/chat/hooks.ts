/* Chat hooks */
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { chatApi } from '@/features/chat/api';
import type { Conversation, Message } from '@/shared/types';

export type { Conversation, Message };

/** Get all conversations */
export function useConversations() {
  return useQuery({
    queryKey: ['conversations'],
    queryFn: chatApi.getConversations,
    staleTime: 30000,
  });
}

/** Get a specific conversation */
export function useConversation(id: string) {
  return useQuery({
    queryKey: ['conversation', id],
    queryFn: () => chatApi.getConversation(id),
    staleTime: 30000,
  });
}

/** Send a message and return the created message */
export function useSendMessage() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (content: string) => chatApi.sendMessage(content),
    onSuccess: (_, variables) => {
      // Invalidate conversations list to refresh
      queryClient.invalidateQueries({ queryKey: ['conversations'] });
    },
  });
}

/** Ask a question (synchronous, guarantees single ask call) */
export function useAsk() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ content, conversationId }: { content: string; conversationId?: string }) =>
      chatApi.ask(content, conversationId),
    onSuccess: (data, variables) => {
      // Cache the response to guarantee single ask call
      queryClient.setQueryData(['ask-response', variables.content], data);
    },
    onSettled: () => {
      // Always refetch conversations after ask
      queryClient.invalidateQueries({ queryKey: ['conversations'] });
    },
  });
}

/** Delete conversations */
export function useDeleteConversations() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: chatApi.deleteConversations,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['conversations'] });
    },
  });
}