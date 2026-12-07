/* Render function for tests with React Query providers */

import { createElement, type ReactNode } from 'react';
import { QueryClientProvider } from '@tanstack/react-query';
import { queryClient } from '@/core/api/query-client';

export { queryClient };

export function renderWithProviders(ui: ReactNode) {
  return createElement(
    QueryClientProvider,
    { client: queryClient },
    ui,
  );
}

export function renderWithMocks(ui: ReactNode) {
  return createElement(
    QueryClientProvider,
    { client: queryClient },
    ui,
  );
}