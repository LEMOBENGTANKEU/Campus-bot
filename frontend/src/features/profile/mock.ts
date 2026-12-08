/** Mock handlers for the profile feature */
import { rest } from 'msw';
import type { SetupWorker } from 'msw';

export const handlers = [
  // Mock: Get current user profile
  rest.get('/users/me/', (req, res, ctx) => {
    return res(
      ctx.json({
        id: 'user-1',
        full_name: 'Mohamed Diallo',
        program: 'Licence Informatique',
        study_level: 'L3',
        language: 'fr',
        theme: 'system',
        notifications_enabled: true,
      })
    );
  }),

  // Mock: Patch user profile
  rest.patch('/users/me/', (req, res, ctx) => {
    const data = req.body as {
      full_name?: string;
      program?: string;
      study_level?: string;
      language?: 'fr' | 'en';
      theme?: 'system' | 'light' | 'dark';
      notifications_enabled?: boolean;
    };
    return res(
      ctx.json({
        id: 'user-1',
        ...data,
      })
    );
  }),

  // Mock: Logout
  rest.post('/auth/logout/', (req, res, ctx) => {
    return res(ctx.json({ success: true }));
  }),
];

// Setup worker for tests
export const worker: SetupWorker = new SetupWorker(...handlers);
