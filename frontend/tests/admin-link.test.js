// Admin button in the header (admin-auth): sits right of the theme button on every page and
// opens the maintainer login. Run: node --test frontend/tests/*.js
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const A = require('../admin-link.js');

function fakeDocument() {
  const inserted = [];
  const themeBtn = { insertAdjacentElement: (where, el) => inserted.push({ where, el }) };
  const head = { appendChild: () => {} };
  const doc = {
    head,
    getElementById: (id) => (id === 'themeBtn' ? themeBtn : id === 'adminLink' ? inserted[0]?.el ?? null : null),
    createElement: (tag) => ({ tag, attrs: {}, setAttribute(k, v) { this.attrs[k] = v; } }),
  };
  return { doc, inserted };
}

test('the Admin button opens the maintainer login on the backend', () => {
  assert.equal(A.ADMIN_URL, 'https://gitanalyze-backend.vercel.app/admin/');
});

test('the Admin button goes right after the theme button and looks like it', () => {
  const { doc, inserted } = fakeDocument();

  A.mountAdminLink(doc);

  assert.equal(inserted.length, 1);
  assert.equal(inserted[0].where, 'afterend');
  const link = inserted[0].el;
  assert.equal(link.tag, 'a');
  assert.equal(link.href, A.ADMIN_URL);
  assert.equal(link.textContent, 'Admin');
  assert.equal(link.className, 'icon-btn');
  assert.equal(link.id, 'adminLink');
});

test('mounting twice adds one button', () => {
  const { doc, inserted } = fakeDocument();

  A.mountAdminLink(doc);
  A.mountAdminLink(doc);

  assert.equal(inserted.length, 1);
});

for (const page of ['index', 'repo', 'compare', 'about']) {
  test(`${page}.html loads the Admin button after the theme script`, () => {
    const html = fs.readFileSync(path.join(__dirname, '..', `${page}.html`), 'utf8');
    const theme = html.indexOf('src="/theme.js"');
    const admin = html.indexOf('src="/admin-link.js"');
    assert.ok(admin > theme && theme > -1, 'admin-link.js must load after theme.js');
  });
}

// Theme sync (AUTH9): the two sites can't share storage, so the mode travels in the link's #theme=.
test('the Admin link carries the current mode', () => {
  assert.equal(A.adminHref('dark'), A.ADMIN_URL + '#theme=dark');
  assert.equal(A.adminHref('light'), A.ADMIN_URL + '#theme=light');
});

test('the dashboard reads a mode sent back from the admin', () => {
  assert.equal(A.themeFromHash('#theme=dark'), 'dark');
  assert.equal(A.themeFromHash('#theme=light'), 'light');
  assert.equal(A.themeFromHash('#theme=blue'), null);
  assert.equal(A.themeFromHash('#readme'), null);
  assert.equal(A.themeFromHash(''), null);
});

// The Admin button uses the accent fill, like Check and the logo, so it stands out.
test('the Admin button uses the same accent fill as the Check button', () => {
  assert.match(A.STYLE, /#adminLink\{[^}]*background:var\(--accent\)/);
  assert.match(A.STYLE, /#adminLink\{[^}]*color:var\(--accent-ink\)/);
  assert.match(A.STYLE, /#adminLink\{[^}]*font-weight:600/);
  assert.match(A.STYLE, /#adminLink:hover\{[^}]*filter:brightness\(1\.08\)/);
});
