// Dev A: Feature A service - Conformément maquette CampusBot
// Service suivant les patterns du mockup: fonctions de récupération de données,
// format de réponse, et intégration avec le système RAG

export const FeatureAService = {
  // Récupérer les FAQ par catégorie (comme dans le mockup)
  getFaqsByCategory: (categoryId) => {
    const categories = {
      ins: 'Inscriptions',
      fra: 'Frais & paiements',
      edt: 'Emplois du temps',
      exa: 'Examens & résultats',
      srv: 'Services campus'
    };
    return {
      categoryName: categories[categoryId] || 'Catégorie inconnue',
      icon: categoryId // Icône correspondante
    };
  },

  // Formater une réponse de réponse (format du mockup)
  formatResponse: (faq) => {
    return {
      id: faq.id,
      question: faq.q,
      answer: faq.a,
      category: faq.c,
      views: faq.v,
      formattedAnswer: `<div class="card" style="background:var(--cd); border:1px solid var(--bd); border-radius:18px; padding:14px;">
        <p style="white-space:pre-line; line-height:1.5;">${faq.a}</p>
      </div>`
    };
  },

  // Formatter une notification (style toast du mockup)
  formatToast: (message, isError = false) => {
    const background = isError ? 'var(--er)' : 'var(--b)';
    return `<div class="toast ${isError ? 'er' : ''}" style="position:absolute; top:calc(env(safe-area-inset-top,0px) + 12px); left:16px; right:16px; z-index:30; background:${background}; color:#fff; padding:12px 14px; border-radius:14px; display:flex; gap:8px; align-items:center; font-weight:600; box-shadow:0 8px 24px #0004;">
      <span>${icons[message] || '✓'}</span>
      <span>${message}</span>
    </div>`;
  }
};