/* Mock database for CampusBot */

import { v4 as uuidv4 } from 'uuid';

const db = {
  users: new Map(),
  conversations: new Map(),
  messages: new Map(),
  faqs: new Map(),
  categories: new Map(),
} as const;

export function initializeDb(): void {
  if (db.users.size === 0) {
    db.users.set(uuidv4(), {
      id: uuidv4(),
      email: 'admin@campusbot.com',
      matricule: 'ADM001',
      full_name: 'Administrateur System',
      program: 'Informatique',
      created_at: new Date().toISOString(),
    });
  }
}

export function getUser(id: string) {
  return db.users.get(id);
}

export function getAllUsers() {
  return db.users;
}

export function resetDb(): void {
  db.users.clear();
  initializeDb();
}