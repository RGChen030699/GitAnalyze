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
