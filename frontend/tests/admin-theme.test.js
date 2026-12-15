// Admin light/dark button (admin-auth AUTH8): two states like the dashboard's, not Django's three.
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const T = require('../../backend/static/gitanalyze/admin-theme.js');

test('a click switches between light and dark only', () => {
  assert.equal(T.nextTheme('light', false), 'dark');
  assert.equal(T.nextTheme('dark', false), 'light');
});

test('from auto, a click goes to the opposite of what the screen shows', () => {
  assert.equal(T.nextTheme('auto', false), 'dark');
  assert.equal(T.nextTheme('auto', true), 'light');
  assert.equal(T.nextTheme(undefined, true), 'light');
});

test('the label names the mode a click switches to', () => {
  assert.equal(T.labelFor('light', false), 'Dark mode');
  assert.equal(T.labelFor('dark', false), 'Light mode');
  assert.equal(T.labelFor('auto', true), 'Light mode');
});

// Theme sync (AUTH9): links back to the dashboard carry the admin's mode.
test('a link back to the dashboard carries the current mode', () => {
  assert.equal(T.withTheme('https://gitanalyze-eta.vercel.app/', 'dark'), 'https://gitanalyze-eta.vercel.app/#theme=dark');
  assert.equal(T.withTheme('https://gitanalyze-eta.vercel.app/#theme=dark', 'light'), 'https://gitanalyze-eta.vercel.app/#theme=light');
});

test('the admin reads a mode sent from the dashboard', () => {
  assert.equal(T.themeFromHash('#theme=dark'), 'dark');
  assert.equal(T.themeFromHash('#theme=auto'), null);
  assert.equal(T.themeFromHash(''), null);
});
