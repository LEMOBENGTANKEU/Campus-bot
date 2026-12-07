// Dev A: Feature A component - Conformément maquette CampusBot
// Couleurs: --b:#0B2A5B, --ac:#12408C, --t:#14B8A6, --c:#22D3EE, --bg:#F2F6FC
// Icônes: utilisant la fonction I() du mockup app.js

export const FeatureAComponent = () => {
  const icons = {
    home: 'M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z M9 22V12h6v10',
    chat: 'M21 11.5a8.4 8.4 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.4 8.4 0 0 1-3.8-.9L3 21l1.9-5.7a8.4 8.4 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.4 8.4 0 0 1 3.8-.9h.5a8.5 8.5 0 0 1 8 8z',
    book: 'M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 0-3-3H2z',
    clock: 'M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20z M12 6v6l4 2',
    user: 'M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2 M12 3a4 4 0 1 0 0 8 4 4 0 0 0 0-8z'
  };

  return `
    <div class="card" style="background:var(--cd); border:1px solid var(--bd); border-radius:18px; padding:14px; width:100%;">
      <div class="row" style="display:flex; align-items:center; gap:12px; margin-bottom:9px;">
        <span class="ic sm" style="width:36px;height:36px; border-radius:13px; background:linear-gradient(135deg,#22D3EE33,#14B8A633); color:var(--ac); display:grid; place-items:center; flex:none;">
          ${icons.home}
        </span>
        <span>
          <b>Feature A</b>
          <small>Interface utilisateur</small>
        </span>
      </div>
      <p style="white-space:pre-line; line-height:1.5;">
        Cette fonctionnalité a été développée conformément aux maquettes CampusBot.
        Elle suit le design system avec les couleurs officielles et les icônes SVG.
      </p>
    </div>
  `;
};