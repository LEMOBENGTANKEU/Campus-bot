/* Mock handlers for CampusBot features */

/** Mock handler type */
export interface MockHandler {
  method: 'GET' | 'POST' | 'PUT' | 'DELETE';
  path: string;
  response: unknown | ((body?: unknown) => unknown);
  status?: number;
  delay?: number; // optional delay in ms
}

/** All mock handlers exported for the engine */
export const handlers: MockHandler[] = [];