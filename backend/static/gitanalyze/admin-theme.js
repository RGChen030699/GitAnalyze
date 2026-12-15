/* Admin light/dark button (admin-auth AUTH8): two states with a label, like the dashboard's.
   Uses Django's own storage key ("theme"), so Django's theme.js applies the choice on every page. */
(function (root, factory) {
  const api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  else document.addEventListener('DOMContentLoaded', () => api.mount(document, root));
})(typeof self !== 'undefined' ? self : this, () => {
  'use strict';
  const isDark = (theme, prefersDark) => (theme === 'dark' || theme === 'light' ? theme === 'dark' : prefersDark);
  const nextTheme = (theme, prefersDark) => (isDark(theme, prefersDark) ? 'light' : 'dark');
  const labelFor = (theme, prefersDark) => (isDark(theme, prefersDark) ? 'Light mode' : 'Dark mode');

  function mount(doc, win) {
    const btn = doc.getElementById('themeBtn');
    if (!btn) return;
    const label = btn.querySelector('.tl');
    const mq = win.matchMedia('(prefers-color-scheme: dark)');
    const sync = () => {
      const text = labelFor(doc.documentElement.dataset.theme, mq.matches);
      label.textContent = text;
      btn.setAttribute('aria-label', 'Switch to ' + text.toLowerCase());
    };
    btn.addEventListener('click', () => {
      const next = nextTheme(doc.documentElement.dataset.theme, mq.matches);
      doc.documentElement.dataset.theme = next;
      try { win.localStorage.setItem('theme', next); } catch (err) { /* private mode: still switches */ }
      sync();
    });
    if (mq.addEventListener) mq.addEventListener('change', sync);
    sync();
  }

  return { nextTheme, labelFor, mount };
});
