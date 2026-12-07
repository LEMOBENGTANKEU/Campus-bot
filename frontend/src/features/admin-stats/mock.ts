/** Mock handlers for the admin‑stats feature */
import { rest } from 'msw';
import type { SetupWorker } from 'msw';

export const handlers = [
  // Mock: Get stats for 7 days
  rest.get('/admin/stats/7days/', (req, res, ctx) => {
    return res(
      ctx.json({
        kpis: {
          newUsers: 42,
          messagesSent: 128,
          avgResponseTime: 15,
        },
        dailyData: [
          { date: '2026-01-01', newUsers: 5, messagesSent: 12 },
          { date: '2026-01-02', newUsers: 3, messagesSent: 8 },
        ],
        period: '7d',
      })
    );
  }),

  // Mock: Get stats for 30 days
  rest.get('/admin/stats/30days/', (req, res, ctx) => {
    return res(
      ctx.json({
        kpis: {
          newUsers: 185,
          messagesSent: 542,
          avgResponseTime: 18,
        },
        dailyData: [
          { date: '2026-01-01', newUsers: 5, messagesSent: 12 },
          { date: '2026-01-15', newUsers: 8, messagesSent: 25 },
        ],
        period: '30d',
      })
    );
  }),

  // Mock: Get period stats
  rest.get('/admin/stats/:period', (req, res, ctx) => {
    const { period } = req.params;
    return res(
      ctx.json({
        kpis: {
          newUsers: period === '7d' ? 42 : 185,
          messagesSent: period === '7d' ? 128 : 542,
          avgResponseTime: period === '7d' ? 15 : 18,
        },
        period,
      })
    );
  }),
];

// Setup worker for tests
export const worker: SetupWorker = new SetupWorker(...handlers);
