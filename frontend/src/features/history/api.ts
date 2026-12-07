/* History API calls */
import { apiClient } from '@/core/api/client';

export const historyApi = {
  getConversations: (page: number = 1, pageSize: number = 10) =>
    apiClient.get(`/conversations/?page=${page}&page_size=${pageSize}`),

  getConversation: (id: string) => apiClient.get(`/conversations/${id}/`),

  deleteConversations: () => apiClient.delete('/conversations/'),
};
