/* Mock engine for CampusBot */

import { resetDb, initializeDb } from './db';
import { handlers } from './handlers';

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
export function getHandlers() {
  return handlers;
}