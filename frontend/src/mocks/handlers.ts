/* Mock handlers for CampusBot features */

/** Mock handler type */
export interface MockHandler {
  method: 'GET' | 'POST' | 'PUT' | 'DELETE';
  path: string;
  response: unknown | ((body?: unknown) => unknown);
  status?: number;
  delay?: number; // optional delay in ms
}

/** All mock handlers exported for the engine — agrège les handlers de chaque feature */
import { handlers as authHandlers } from '@/features/auth/mock';

export const handlers: MockHandler[] = [...authHandlers];