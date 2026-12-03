/* Admin‑stats API calls */
import { apiClient } from '@/core/api/client';

export const adminStatsApi = {
  getOverview: (days?: number) =>
    apiClient.get(`/admin/stats/overview/?days=${days ?? 7}`),
};
