/* Admin button (admin-auth): right of the theme button, styled like it. Opens the maintainer
   login on the backend; visitors never need it. */
(function (root, factory) {
  const api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  else { root.GAAdmin = api; api.mountAdminLink(document); }
})(typeof self !== 'undefined' ? self : this, () => {
  'use strict';
  const ADMIN_URL = 'https://gitanalyze-backend.vercel.app/admin/';
  const STYLE = '#adminLink{width:auto;padding:0 12px;font-size:14px;font-weight:500;white-space:nowrap;' +
    'border:1px solid var(--line);text-decoration:none}';

  function mountAdminLink(doc) {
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
    themeBtn.insertAdjacentElement('afterend', link);
  }

  return { ADMIN_URL, mountAdminLink };
});
