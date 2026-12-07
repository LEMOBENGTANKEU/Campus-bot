/** Mock handlers for the history feature */
import { rest } from 'msw';
import type { SetupWorker } from 'msw';

export const handlers = [
  // Mock: Get conversations list with pagination
  rest.get('/conversations/', (req, res, ctx) => {
    const { page = 1, page_size = 10 } = Object.fromEntries(req.url.searchParams.entries()) as {
      page: string;
      page_size: string;
    };
    return res(
      ctx.json({
        conversations: [
          {
            id: 'conv-1',
            title: 'Mathématiques',
            lastMessage: 'Quelle est la formule du théorème de Pythagore ?',
            lastMessageTime: 'il y a 2 minutes',
            unreadCount: 0,
          },
        ],
        total: 1,
        page: Number(page),
        page_size: Number(page_size),
      })
    );
  }),

  // Mock: Get conversation messages
  rest.get('/conversations/:id/', (req, res, ctx) => {
    const { id } = req.params;
    const messages = [
      { id: 'msg-1', content: 'Bonjour', source: 'bot', timestamp: '10:00' },
      { id: 'msg-2', content: 'Comment puis-je t\'aider ?', source: 'bot', timestamp: '10:01' },
    ];
    return res(ctx.json(messages));
  }),

  // Mock: Delete conversations
  rest.delete('/conversations/', (req, res, ctx) => {
    return res(ctx.json({ success: true }));
  }),
];

// Setup worker for tests
export const worker: SetupWorker = new SetupWorker(...handlers);
