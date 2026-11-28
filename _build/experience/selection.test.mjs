// Selection rule C (visitor-value review, 28 Nov): two-car modes never require an automatically chosen Car B.
import test from 'node:test';
import assert from 'node:assert/strict';
import { newSetup } from '../../experience/models.mjs';
import { example, readFragment, shareFragment, lanes } from '../../experience/configuration.mjs';
import { matchupEntries, compare } from '../../experience/matchup.mjs';

test('a one-car share link round-trips with Car A only', () => {
  const state = {a: newSetup('miata'), aMode: 'before', focus: 'a'};
  const decoded = readFragment(shareFragment(state, 'compare'));
  assert.equal(decoded.invalid, undefined);
  assert.equal(decoded.view, 'compare');
  assert.deepEqual(lanes(decoded.state), ['a']);
});

test('a link focused on a missing lane, or without Car A, stays invalid', () => {
  const b = newSetup('mustang');
  assert.equal(readFragment(shareFragment({b, bMode: 'before', focus: 'b'})).invalid, true);
  assert.equal(readFragment(shareFragment({a: newSetup('miata'), aMode: 'before', focus: 'b'})).invalid, true);
});

test('explicit two-car links keep both cars', () => {
  assert.deepEqual(lanes(readFragment(shareFragment(example())).state), ['a', 'b']);
});

test('Compare with one car offers a second car or a change to this car, and no automatic rival', () => {
  const state = {a: newSetup('miata'), aMode: 'before', focus: 'a'};
  const html = compare(state, matchupEntries(state));
  assert.match(html, /Choose a second car/);
  assert.match(html, /data-action="compare-change"/);
  assert.match(html, /data-vehicle-key="b"/);
  assert.match(html, /Lineup · 1 car</);
  assert.equal((html.match(/class="performance-card /g) ?? []).length, 1);
  assert.equal((html.match(/class="lineup-car car-/g) ?? []).length, 1);
});
