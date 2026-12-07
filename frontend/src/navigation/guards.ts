export type AppRole = 'student' | 'staff' | 'admin';

export const canAccessRoute = (role: AppRole | null, area: 'student' | 'admin') => {
  if (!role) return false;
  if (area === 'admin') return role === 'admin' || role === 'staff';
  return role === 'student';
};

export const mockSession: { role: AppRole; authenticated: boolean } = { role: 'student', authenticated: true };
