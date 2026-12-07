export const formatDate = (value: string | Date) => new Intl.DateTimeFormat('fr-FR', { dateStyle: 'medium' }).format(new Date(value));
export const formatRelativeTime = (value: string | Date) => {
  const minutes = Math.max(0, Math.round((Date.now() - new Date(value).getTime()) / 60000));
  if (minutes < 60) return `Il y a ${minutes} min`;
  if (minutes < 1440) return `Il y a ${Math.round(minutes / 60)} h`;
  return `Il y a ${Math.round(minutes / 1440)} j`;
};
export const validateEmail = (email: string) => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.trim());
export const validatePassword = (password: string) => password.length >= 8;
export const ERROR_MESSAGES = { required: 'Ce champ est requis.', invalidEmail: 'Adresse e-mail invalide.', weakPassword: 'Le mot de passe doit contenir au moins 8 caractères.', network: 'Impossible de joindre le serveur.', unauthorized: 'Votre session a expiré.' } as const;
