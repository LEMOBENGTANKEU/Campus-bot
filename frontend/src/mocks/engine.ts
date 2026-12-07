/* Mock engine for CampusBot */

import { resetDb, initializeDb } from './db';
import { handlers, type MockHandler } from './handlers';

/** Initialize the mock database with seed data */
export function startMocks(): void {
  initializeDb();
  console.log('Mocks initialized');
}

/** Reset the mock database */
export function stopMocks(): void {
  resetDb();
  console.log('Mocks reset');
}

/** Get all mock handlers */
export function getHandlers(): MockHandler[] {
  return handlers;
}

/** Execute a mock request and return the response */
export async function executeMockRequest(
  method: 'GET' | 'POST' | 'PUT' | 'DELETE',
  url: string,
  body?: unknown,
): Promise<{ status: number; data: unknown }> {
  const pathname = url.split('?')[0].replace(/\/$/, '');
  const delay = handlers.find((handler) => handler.method === method && handler.path.replace(/\/$/, '') === pathname)?.delay;

  if (delay) {
    await new Promise((resolve) => setTimeout(resolve, delay));
  }

  const handler = handlers.find((candidate) =>
    candidate.method === method
    && candidate.path.replace(/\/$/, '') === pathname
  );

  if (!handler) {
    return { status: 404, data: { detail: 'Mock route not found' } };
  }

  const data = typeof handler.response === 'function'
    ? handler.response(body)
    : handler.response;

  return { status: handler.status ?? 200, data };
}