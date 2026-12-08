/* Chat API calls */
import { apiClient } from '@/core/api/client';

export const chatApi = {
  sendMessage: (content: string, conversationId?: string) =>
    apiClient.post('/chat/messages/', { conversation_id: conversationId, content }),

  getConversations: () => apiClient.get('/conversations/'),

  getConversation: (id: string) => apiClient.get(`/conversations/${id}/`),

  deleteConversations: () => apiClient.delete('/conversations/'),

  // New: ask a question (synchronous, single call guarantee)
  ask: (content: string, conversationId?: string) =>
    apiClient.post('/chat/ask/', { conversation_id: conversationId, content }),
};
