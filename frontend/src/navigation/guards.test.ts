import { canAccessRoute, mockSession } from './guards';

describe('navigation guards', () => {
  it('allows the student session to access student routes', () => {
    expect(canAccessRoute(mockSession.role, 'student')).toBe(true);
  });

  it('allows admin and staff roles to access admin routes', () => {
    expect(canAccessRoute('admin', 'admin')).toBe(true);
    expect(canAccessRoute('staff', 'admin')).toBe(true);
  });

  it('denies unauthenticated or mismatched routes', () => {
    expect(canAccessRoute(null, 'student')).toBe(false);
    expect(canAccessRoute('student', 'admin')).toBe(false);
  });
});
