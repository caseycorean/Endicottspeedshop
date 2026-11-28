// Claude sprint, 28 Nov 2026 — rated power peaking at the shift point.
// Eight archive cars publish peak power at the rev limit (Ferrari 360/F430, McLaren F1 LM, Audi S4 B6, …). The
// consistency gate used to reject them (hpRpm >= redline), so their specification pages and Lab views showed no
// acceleration. Equality is now valid; a power peak above the shift point is still rejected.
// Expected values: Supercar X archive road tests (engine/data/supercarx.mjs t60/et/trap, magazine clock).
// Independent re-derivation (separate Claude point-mass integration, 0.0005 s steps, clutch-slip launch) agreed with
// the shipped model to within 2.1% ET on all eight; see ess-knowledge inbox/2026-11-28_claude_sprint-1352_peak-at-shift.md.
import test from 'node:test';
import assert from 'node:assert/strict';
import { newSetup, resolve, straightLine, powerIssue } from '../../experience/models.mjs';

const published = {
  'sx-2002-ferrari-360-modena-f1': [3.9, 12.2],
  'sx-2005-ferrari-f430-f1': [3.7, 11.8],
  'sx-2005-kleemann-mercedes-benz-55s8-c55': [3.8, 12.2],
  'sx-2002-ferrari-360-challenge': [3.9, null],
  'sx-1996-mclaren-f1-lm': [3.2, 11.1],
  'sx-2004-ford-frs-focus-rs8': [4.4, 12.7],
  'sx-2004-audi-s4': [5.1, 13.7],
  'sx-2004-ferrari-360-challenge-stradale': [4.0, 12.4],
};

test('power peak at the shift point runs, within the archive accuracy band', () => {
  for (const [id, [t60, et]] of Object.entries(published)) {
    const v = resolve(newSetup(id), false);
    assert.equal(v.hpRpm, v.redline, id + ' still publishes peak power at the shift point');
    const run = straightLine(v);
    assert.ok(!run.issue, id + ': ' + run.issue);
    const g = run.magazine;
    // 0–60 within 25% (the model is slower off the line on these; the Kleemann C55, 570 hp RWD automatic, is traction-
    // limited for ~6 s and reads 4.64 vs 3.8 s, +22%), ET within 5% (worst: 360 Modena +3.9%).
    assert.ok(Math.abs(g.zeroTo60 - t60) / t60 < 0.25, `${id} 0–60 ${g.zeroTo60.toFixed(2)} vs ${t60}`);
    if (et) assert.ok(Math.abs(g.et - et) / et < 0.05, `${id} ET ${g.et.toFixed(2)} vs ${et}`);
    assert.ok(g.trap > 95 && g.trap < 145, id + ' trap ' + g.trap);
  }
});

test('a power peak above the shift point is still rejected', () => {
  const v = resolve(newSetup('sx-2005-ferrari-f430-f1'), false);
  assert.match(powerIssue({...v, redline: v.hpRpm - 100}), /Check torque, horsepower and RPM/);
  assert.equal(powerIssue({...v, redline: v.hpRpm}), '');
});
