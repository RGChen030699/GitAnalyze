// What the report and compare pages say when a lookup fails (refresh limit, RL1).
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const D = require('../data.js');

test('over the refresh limit, the page shows the server\'s message', () => {
  const detail = 'Refresh limit reached: 50 full refreshes per hour. Try again in 12 minutes.';
  assert.equal(D.lookupProblem(429, detail, 'a/b', '700'), detail);
});

test('over the refresh limit without a message, it still names the limit', () => {
  assert.equal(D.lookupProblem(429, undefined, 'a/b', '700'),
    'Refresh limit reached: 50 full refreshes per hour. Try again in 12 minutes.');
});

test('an unknown repository keeps its not-found message', () => {
  assert.equal(D.lookupProblem(404, undefined, 'a/b', null), 'We couldn’t find a public repository at a/b');
  assert.equal(D.lookupProblem(404, 'Custom', 'a/b', null), 'Custom');
});

test('other failures still say GitHub is busy', () => {
  assert.equal(D.lookupProblem(503, undefined, 'a/b', '120'), 'GitHub is busy. Try again in 2 minutes.');
  assert.equal(D.lookupProblem(null, undefined, 'a/b', null), 'GitHub is busy. Try again in a few minutes.');
});
