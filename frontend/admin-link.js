/* Admin button (admin-auth): right of the theme button, styled like it. Opens the maintainer
   login on the backend; visitors never need it.
   Theme sync (AUTH9): the admin is on another origin, so the two can't share localStorage. The
   current mode travels in the link (#theme=dark), and a mode sent back from the admin is saved here. */
(function (root, factory) {
  const api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  else { root.GAAdmin = api; api.applyHashTheme(document, root); api.mountAdminLink(document, root); }
})(typeof self !== 'undefined' ? self : this, () => {
  'use strict';
  const ADMIN_URL = 'https://gitanalyze-backend.vercel.app/admin/';
  // Accent fill, like the Check button and the logo, so maintainers can find it.
  const STYLE = '#adminLink{width:auto;padding:0 12px;font-size:14px;font-weight:600;white-space:nowrap;' +
    'background:var(--accent);border:1px solid var(--accent);color:var(--accent-ink);text-decoration:none}' +
    '#adminLink:hover{filter:brightness(1.08)}';

  function themeFromHash(hash) {
    const m = /^#theme=(dark|light)$/.exec(hash || '');
    return m ? m[1] : null;
  }
  const adminHref = (theme) => ADMIN_URL + '#theme=' + theme;

  function currentTheme(doc, win) {
    const t = doc.documentElement.dataset.theme;
    if (t === 'dark' || t === 'light') return t;
    return win && win.matchMedia && win.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
  }

  function applyHashTheme(doc, win) {
    const theme = themeFromHash(win.location.hash);
    if (!theme) return;
    doc.documentElement.dataset.theme = theme;
    try { win.localStorage.setItem('ga-theme', theme); } catch (err) { /* private mode: still applies */ }
    win.history.replaceState(null, '', win.location.pathname + win.location.search);
  }

  function mountAdminLink(doc, win) {
    const themeBtn = doc.getElementById('themeBtn');
    if (!themeBtn || doc.getElementById('adminLink')) return;
    const style = doc.createElement('style');
    style.textContent = STYLE;
    doc.head.appendChild(style);
    const link = doc.createElement('a');
    link.id = 'adminLink';
    link.className = 'icon-btn';
    link.href = ADMIN_URL;
    link.textContent = 'Admin';
    link.setAttribute('aria-label', 'Admin sign-in for maintainers');
    if (link.addEventListener) {
      // Set at click time, so the link always carries the mode showing right now.
      const update = () => { link.href = adminHref(currentTheme(doc, win)); };
      link.addEventListener('click', update);
      link.addEventListener('auxclick', update);
    }
    themeBtn.insertAdjacentElement('afterend', link);
  }

  return { ADMIN_URL, STYLE, adminHref, themeFromHash, applyHashTheme, mountAdminLink };
});
