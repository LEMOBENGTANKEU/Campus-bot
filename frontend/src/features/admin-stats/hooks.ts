/* Admin‑stats hooks */
import { useQuery } from '@tanstack/react-query';
import { adminStatsApi } from '@/features/admin-stats/api';

export function useStats7Days() {
  return useQuery({
    queryKey: ['admin-stats-7d'],
    queryFn: adminStatsApi.getStats7Days,
    staleTime: 60000,
  });
}

export function useStats30Days() {
  return useQuery({
    queryKey: ['admin-stats-30d'],
    queryFn: adminStatsApi.getStats30Days,
    staleTime: 60000,
  });
}

export function usePeriodStats(days: '7' | '30') {
  return useQuery({
    queryKey: ['admin-stats-period', days],
    queryFn: () => adminStatsApi.getPeriodStats(days === '7' ? '7d' : '30d'),
    staleTime: 60000,
  });
}