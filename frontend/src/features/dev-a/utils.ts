// Dev A: Utility functions - Conformément maquette CampusBot
// Fonctions utilitaires suivant le design system du mockup:
// - I() pour les icônes SVG
// - Formatage des tokens de validation
// - Helpers divers

// Icône SVG - Correspond à la fonction I() du mockup app.js
const I = (name, size = 20) => `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="${({
  home: 'M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z M9 22V12h6v10',
  chat: 'M21 11.5a8.4 8.4 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.4 8.4 0 0 1-3.8-.9L3 21l1.9-5.7a8.4 8.4 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.4 8.4 0 0 1 3.8-.9h.5a8.5 8.5 0 0 1 8 8z',
  book: 'M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 0-3-3H2z',
  clock: 'M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20z M12 6v6l4 2',
  user: 'M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2 M12 3a4 4 0 1 0 0 8 4 4 0 0 0 0-8z'
}[name] || '')}"/></svg>`;

// Helper: Vérifier si un champ de formulaire est valide (format matricule UHY)
const mat = (v) => /^[A-Z]{2,4}\d{4,}$/i.test(v) || 'Format attendu : UHY24001';

// Helper: Vérifier l'email (format du mockup)
const email = (v) => /^\S+@\S+\.\S+$/.test(v) || 'Adresse e‑mail invalide';

// Helper: Vérifier le mot de passe (6 caractères minimum minimum du mockup)
const pw = (v) => v.length >= 6 || '6 caractères minimum';

// Helper: Formatage de la réponse "non trouvée" (message du mockup)
const notFound = () => 'Je n\'ai pas trouvé de réponse fiable à cette question. Contactez la scolarité : scolarite@uhy.cm ou bureau 12, bâtiment A.';

// Export des utilitaires
export { I, mat, email, pw, notFound };