/** Mock handlers for the chat feature */
import { rest } from 'msw';
import type { SetupWorker } from 'msw';

export const handlers = [
  // Mock: Get conversations list
  rest.get('/conversations/', (req, res, ctx) => {
    return res(
      ctx.json([
        {
          id: 'conv-1',
          title: 'Mathématiques',
          lastMessage: 'Quelle est la formule du théorème de Pythagore ?',
          lastMessageTime: 'il y a 2 minutes',
          unreadCount: 0,
          source: 'faq',
        },
        {
          id: 'conv-2',
          title: 'Physique',
          lastMessage: 'Peux-tu m'expliquer la relativité ?',
          lastMessageTime: 'il y a 15 minutes',
          unreadCount: 1,
          source: 'user',
        },
      ])
    );
  }),

  // Mock: Get conversation messages
  rest.get('/conversations/:id/', (req, res, ctx) => {
    const { id } = req.params;
    const messages = [
      { id: 'msg-1', content: 'Bonjour', source: 'bot', timestamp: '10:00', sourceLabel: 'FAQ' },
      { id: 'msg-2', content: 'Comment puis-je t'aider ?', source: 'bot', timestamp: '10:01', sourceLabel: 'FAQ' },
    ];
    return res(ctx.json(messages));
  }),

  // Mock: Send message
  rest.post('/chat/messages/', (req, res, ctx) => {
    const { content, conversation_id } = req.body as { content: string; conversation_id?: string };
    return res(
      ctx.json({
        id: 'msg-new',
        content,
        conversation_id,
        source: 'user',
        timestamp: new Date().toISOString(),
      })
    );
  }),

  // Mock: Ask a question (synchronous with fallback)
  rest.post('/chat/ask/', (req, res, ctx) => {
    const { content, conversation_id } = req.body as { content: string; conversation_id?: string };

    // Simulate API delay
    const delay = Math.random() * 500;
    // Mock successful response with source
    return res(
      ctx.delay(delay),
      ctx.json({
        response: `Response to: "${content}"`,
        source: 'faq', // or 'ai', 'user', etc.
        conversationId: conversation_id || 'new-conv',
      })
    );
  }),

  // Mock: 429 Too Many Requests
  rest.post('/chat/ask/', (req, res, ctx) => {
    const { content, conversation_id } = req.body as { content: string; conversation_id?: string };
    return res(ctx.status(429), ctx.json({ error: 'Too Many Requests' }));
  }, { priority: 'high' }),

  // Mock: 503 Service Unavailable
  rest.post('/chat/ask/', (req, res, ctx) => {
    const { content, conversation_id } = req.body as { content: string; conversation_id?: string };
    return res(ctx.status(503), ctx.json({ error: 'Service Unavailable' }));
  }, { priority: 'low' }),
];

// Setup worker for tests
export const worker: SetupWorker = new SetupWorker(...handlers);
