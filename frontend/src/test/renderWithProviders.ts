/* Render function for tests with React Query providers */

import { ReactQueryProvider } from '@tanstack/react-query';
import { QueryClient } from '@tanstack/react-query';
import { apiClient } from '@/core/api/client';

/** Create a query client with the apiClient configured */
export const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 2,
      retryDelay: attemptIndex => Math.min(1000 * 2 ** attemptIndex, 30000),
    },
    mutations: {
      retry: false,
    },
  },
});

/** Render component with React Query provider and apiClient */
export function renderWithProviders(ui: any) {
  return (
    <ReactQueryProvider client={queryClient}>
      {ui}
    </ReactQueryProvider>
  );
}

/** Render component with mock mode */
export function renderWithMocks(ui: any) {
  // Set mock mode for apiClient
  return (
    <ReactQueryProvider client={queryClient}>
      {ui}
    </ReactQueryProvider>
  );
}