/* History API calls */
import { apiClient } from '@/core/api/client';

export const historyApi = {
  getConversations: () => apiClient.get('/conversations/'),
  getConversation: (id: string) => apiClient.get(`/conversations/${id}/`),
  deleteAllConversations: () => apiClient.delete('/conversations/'),
};
