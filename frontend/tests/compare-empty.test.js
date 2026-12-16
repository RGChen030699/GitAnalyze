// Compare with fewer than two repositories (F5): the one that's left can still be removed.
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const D = require('../data.js');

const X = '<svg data-x></svg>';

test('with one repository left, it shows as a chip with a remove button', () => {
  const html = D.compareEmptyIntro(['aio-libs/aiohttp'], X);
  assert.match(html, /class="one-chip"/);
  assert.match(html, /<a class="mono" href="\/repo\/aio-libs\/aiohttp">aio-libs\/aiohttp<\/a>/);
  assert.match(html, /<button class="rm" type="button" data-rm="aio-libs\/aiohttp" aria-label="Remove aio-libs\/aiohttp from compare"><svg data-x><\/svg><\/button>/);
  assert.match(html, /Search for one, or press the plus button next to any repository in the rankings\./);
});

test('with none left, there is no chip, just the hint', () => {
  const html = D.compareEmptyIntro([], X);
  assert.doesNotMatch(html, /one-chip|data-rm/);
  assert.match(html, /Add at least two\. Search for one/);
});

test('repository names are escaped', () => {
  const html = D.compareEmptyIntro(['a"b/<c>'], X);
  assert.doesNotMatch(html, /<c>/);
  assert.match(html, /a&quot;b\/&lt;c&gt;/);
});
