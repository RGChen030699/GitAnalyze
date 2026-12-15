/* Admin light/dark button (admin-auth AUTH8): two states with a label, like the dashboard's.
   Uses Django's own storage key ("theme"), so Django's theme.js applies the choice on every page.
   Theme sync (AUTH9): a mode sent from the dashboard (#theme=dark) is applied and saved; links back
   to the dashboard carry the admin's mode the same way. */
(function (root, factory) {
  const api = factory();
  if (typeof module === 'object' && module.exports) return void (module.exports = api);
  api.applyHashTheme(document, root);
  document.addEventListener('DOMContentLoaded', () => api.mount(document, root));
})(typeof self !== 'undefined' ? self : this, () => {
  'use strict';
  const isDark = (theme, prefersDark) => (theme === 'dark' || theme === 'light' ? theme === 'dark' : prefersDark);
  const nextTheme = (theme, prefersDark) => (isDark(theme, prefersDark) ? 'light' : 'dark');
  const labelFor = (theme, prefersDark) => (isDark(theme, prefersDark) ? 'Light mode' : 'Dark mode');

  function themeFromHash(hash) {
    const m = /^#theme=(dark|light)$/.exec(hash || '');
    return m ? m[1] : null;
  }
  const withTheme = (url, theme) => url.split('#')[0] + '#theme=' + theme;

  function save(win, theme) {
    try { win.localStorage.setItem('theme', theme); } catch (err) { /* private mode: still switches */ }
  }

  function applyHashTheme(doc, win) {
    const theme = themeFromHash(win.location.hash);
    if (!theme) return;
    doc.documentElement.dataset.theme = theme;
    save(win, theme);
    win.history.replaceState(null, '', win.location.pathname + win.location.search);
  }

  function mount(doc, win) {
    const mq = win.matchMedia('(prefers-color-scheme: dark)');
    const shown = () => (isDark(doc.documentElement.dataset.theme, mq.matches) ? 'dark' : 'light');
    // Back and "View site" go to the dashboard; set their links at click time to carry the mode.
    const siteLinks = doc.querySelectorAll('a.ga-back, #user-tools a[href^="http"]');
    siteLinks.forEach((a) => {
      const update = () => { a.href = withTheme(a.href, shown()); };
      a.addEventListener('click', update);
      a.addEventListener('auxclick', update);
    });
    const btn = doc.getElementById('themeBtn');
    if (!btn) return;
    const label = btn.querySelector('.tl');
    const sync = () => {
      const text = labelFor(doc.documentElement.dataset.theme, mq.matches);
      label.textContent = text;
      btn.setAttribute('aria-label', 'Switch to ' + text.toLowerCase());
    };
    btn.addEventListener('click', () => {
      const next = nextTheme(doc.documentElement.dataset.theme, mq.matches);
      doc.documentElement.dataset.theme = next;
      save(win, next);
      sync();
    });
    if (mq.addEventListener) mq.addEventListener('change', sync);
    sync();
  }

  return { nextTheme, labelFor, themeFromHash, withTheme, applyHashTheme, mount };
});
