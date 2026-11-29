// Replay quick changes: presets that toggle, remove one quantity at a time and never silently replace an exact value.
// Owner 50/50 walkthrough, 29 Nov 2026 (S2000 corner test): "200 lb lighter" could not be removed on its own and
// "CG 1 in lower" replaced an exact −2 in with −1 in. Also pins the model's response to CG and to total weight.
import test from 'node:test';
import assert from 'node:assert/strict';
import { NO_CHANGE, quickChangeState, toggleQuickChange, removeChange, changeParts, runLane, WEIGHT_NEUTRAL } from '../../experience/replay/runs.mjs';

const S2000 = 'honda-s2000-ap--2005-ap2-2.2-m6-roadster';

test('a pressed quick change turns off on a second tap and keeps the other changes', () => {
  let c = { ...NO_CHANGE, cg: -2 };
  c = toggleQuickChange(c, { weight: -200 });
  assert.deepEqual(c, { ...NO_CHANGE, cg: -2, weight: -200 });
  assert.equal(quickChangeState(c, { weight: -200 }).state, 'on');
  c = toggleQuickChange(c, { weight: -200 });
  assert.deepEqual(c, { ...NO_CHANGE, cg: -2 });
});

test('a preset that would replace an exact value says so', () => {
  const c = { ...NO_CHANGE, cg: -2 };
  assert.deepEqual(quickChangeState(c, { cg: -1 }), { state: 'replaces', replaces: 'CG −2 in' });
  assert.equal(quickChangeState(NO_CHANGE, { cg: -1 }).state, 'off');
});

test('each applied change can be removed on its own', () => {
  const c = { ...NO_CHANGE, tire: 'radial70s', weight: -200, cg: -2, power: 20 };
  assert.deepEqual(changeParts(c).map(([k]) => k), ['tire', 'weight', 'power', 'cg']);
  assert.deepEqual(removeChange(c, 'weight'), { ...c, weight: 0 });
  assert.deepEqual(removeChange(c, 'tire'), { ...c, tire: '' });
  assert.deepEqual(removeChange(c, 'nonsense'), c);
});

test('corner speed rises monotonically as the CG is lowered (1 in and 2 in are distinct)', () => {
  const mph = [0, -1, -2, -3].map(cg => runLane('corner', { radius: 100 }, { id: S2000, change: { ...NO_CHANGE, cg } }).mph);
  for (let i = 1; i < mph.length; i++) assert.ok(mph[i] > mph[i - 1], `cg step ${i}: ${mph[i]} > ${mph[i - 1]}`);
  assert.ok(mph[2] - mph[1] > .05);
});

test('tests marked weight-neutral really are (so the note beside the change is true), and acceleration is not', () => {
  const params = { brake: { from: 60 }, corner: { radius: 100 }, entry: { mph: 80, radius: 150 }, accelerate: { ft: 1320 } };
  for (const key of WEIGHT_NEUTRAL) {
    const [a, b] = [0, -200].map(weight => runLane(key, params[key], { id: S2000, change: { ...NO_CHANGE, weight } }).time);
    assert.ok(Math.abs(a - b) / a < .002, `${key}: ${a} vs ${b}`);
  }
  const [a, b] = [0, -200].map(weight => runLane('accelerate', params.accelerate, { id: S2000, change: { ...NO_CHANGE, weight } }).time);
  assert.ok(a - b > .1, `accelerate: ${a} vs ${b}`);
});
