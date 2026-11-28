// ESS Plan: record validation, progress, share codec and model-backed effects.
import test from 'node:test';
import assert from 'node:assert/strict';
import { cleanProject, cleanStore, newObjective, setStep, nextStep, completed, summary, stage, encodePlan, decodePlan, upsert, remove, LIMITS, loadStore, saveStore, PLAN_KEY, projectsForVehicle, planHref } from '../../experience/plan/plan-store.mjs';
import { OBJECTIVES, OBJECTIVE_KEYS, STEPS, relationsFor } from '../../experience/plan/objectives.mjs';
import { baseline, crossEffects, resolveChange, replayHref, missingPlanInputs } from '../../experience/plan/effects.mjs';
import { newSetup } from '../../experience/models.mjs';
import { decodeState } from '../../experience/replay/share-state.mjs';

const mem = () => { const m = new Map(); return { getItem: k => m.has(k) ? m.get(k) : null, setItem: (k, v) => m.set(k, String(v)), m }; };

test('objective progression: choice and measurement steps need their values', () => {
  let o = newObjective('handling');
  assert.equal(nextStep(o).key, 'question');
  o = setStep(o, 'question', true); o = setStep(o, 'learn', true);
  assert.equal(nextStep(o).key, 'experiment');
  assert.equal(setStep(o, 'approaches', true).done.approaches, undefined, 'no approach → not done');
  o = setStep({ ...o, approach: 'geometry' }, 'approaches', true);
  assert.equal(o.done.approaches, true);
  assert.equal(setStep(o, 'verify', true).done.verify, undefined, 'no measurement → not verified');
  o = setStep(o, 'verify', true, { measured: '0.84 g', measuredOn: '2026-11-26' });
  assert.deepEqual(completed(o), ['Question framed', 'Mechanism learned', 'Approach: Correct the geometry', 'Result measured']);
  assert.equal(stage(o), 'Verified');
  assert.equal(setStep({ ...o, approach: 'nope' }, 'approaches', true).done.decision, undefined);
});

test('project validation drops bad input and duplicates; bounds text', () => {
  const p = cleanProject({ name: 'x'.repeat(500), vehicle: { id: 'not-a-car' }, objectives: [{ key: 'power' }, { key: 'power' }, { key: 'bogus' }, { key: 'weight', blockers: Array(20).fill('b') }] });
  assert.equal(p.name.length, LIMITS.name);
  assert.equal(p.vehicle, null);
  assert.deepEqual(p.objectives.map(o => o.key), ['power', 'weight']);
  assert.equal(p.objectives[1].blockers.length, LIMITS.blockers);
  assert.equal(cleanProject({ vehicle: { id: 'firebird', garageKey: '../x' } }).vehicle.garageKey, undefined);
});

test('store: upsert, limit, remove, storage round trip, corrupt storage', () => {
  let s = cleanStore(null);
  for (let i = 0; i < LIMITS.projects; i++) s = upsert(s, cleanProject({ name: 'p' + i }));
  assert.equal(s.projects.length, LIMITS.projects);
  assert.equal(upsert(s, cleanProject({ name: 'over' })), null);
  s = remove(s, s.active);
  assert.equal(s.projects.length, LIMITS.projects - 1);
  const st = mem(); assert.ok(saveStore(s, st));
  assert.equal(loadStore(st).projects.length, LIMITS.projects - 1);
  st.setItem(PLAN_KEY, '{not json'); assert.deepEqual(loadStore(st).projects, []);
});

test('share codec reproduces the plan, new id, no Garage key', () => {
  const p = cleanProject({ name: 'Formula', vision: 'Modern manners', vehicle: { id: 'firebird', garageKey: 'abc-1' },
    objectives: [setStep({ ...newObjective('handling'), approach: 'setup' }, 'approaches', true), newObjective('comfort')] });
  const frag = encodePlan(p);
  const back = decodePlan('#' + frag);
  assert.equal(back.name, 'Formula'); assert.equal(back.vehicle.id, 'firebird'); assert.equal(back.vehicle.garageKey, undefined);
  assert.notEqual(back.id, p.id);
  assert.deepEqual(back.objectives.map(o => o.key), ['handling', 'comfort']);
  assert.equal(back.objectives[0].approach, 'setup');
  assert.equal(decodePlan('#p=!!!'), null); assert.equal(decodePlan('#nothing'), null); assert.equal(decodePlan('#p=' + btoa('{}')), null);
});

test('summary counts activities, not percentages', () => {
  const p = cleanProject({ objectives: [setStep(newObjective('braking'), 'question', true), { ...newObjective('weight'), blockers: ['scales?'] }] });
  assert.deepEqual(summary(p), { objectives: 2, decisions: 0, measured: 0, blockers: 1, activities: 1 });
});

test('catalogue: every objective has the full content and valid relations', () => {
  assert.equal(STEPS.length, 7);
  for (const k of OBJECTIVE_KEYS) {
    const o = OBJECTIVES[k];
    assert.ok(o.question && o.learn.length && o.approaches.length >= 3 && o.verify, k);
    assert.ok(o.experiment || o.experimentNote, k);
    for (const a of o.approaches) for (const e of Object.keys(a.effects)) assert.ok(OBJECTIVE_KEYS.includes(e), `${k}.${a.key} → ${e}`);
  }
  assert.ok(relationsFor('power', ['braking']).length);
});

test('effects run the shared engines on the plan car', () => {
  const v = { id: 'firebird' };
  const b = baseline(v);
  assert.ok(b.runs.accelerate.ok && b.runs.brake.ok && b.runs.corner.ok);
  const tires = crossEffects(v, resolveChange({ tire: 'next' }, v));
  assert.ok(tires.rows.every(r => r.ok && r.verdict === 'better'), 'stickier tires help all three');
  const power = crossEffects(v, resolveChange({ power: 20 }, v));
  assert.equal(power.rows.find(r => r.key === 'accelerate').verdict, 'better');
  assert.equal(power.rows.find(r => r.key === 'corner').verdict, 'same');
  const href = replayHref(v, resolveChange({ weight: -200 }, v), 'brake');
  const st = decodeState(href.split('#')[1]);
  assert.equal(st.lanes.length, 2); assert.equal(st.lanes[1].change.weight, -200);
  assert.equal(baseline(null), null);
});

test('Garage resumes the canonical plan against the correct saved setup and mode', () => {
  const stock = newSetup('firebird');
  const modified = { ...stock, tune: { hp: 240 } };
  const stockPlan = cleanProject({ id: 'stock', vehicle: { id: 'firebird' } });
  const modifiedPlan = cleanProject({ id: 'modified', vehicle: { id: 'firebird', setup: modified, mode: 'after' } });
  const named = cleanProject({ id: 'linked', vehicle: { id: 'firebird', garageKey: 'keep', setup: stock, mode: 'before' } });
  const plans = [stockPlan, modifiedPlan, named];
  assert.deepEqual(projectsForVehicle(plans, { key: 'a', setup: stock, mode: 'before' }), [stockPlan]);
  assert.deepEqual(projectsForVehicle(plans, { key: 'b', setup: modified, mode: 'after' }), [modifiedPlan]);
  assert.deepEqual(projectsForVehicle(plans, { key: 'keep', setup: stock, mode: 'before' }), [stockPlan, named]);
  assert.equal(planHref('linked'), '../plan/?project=linked');
  assert.equal(planHref('../wrong'), '../plan/');
});

test('an original Garage configuration keeps owner-entered baseline inputs in Plan and replay', () => {
  const setup = { ...newSetup('firebird'), base: { weight: 3500 }, tune: { hp: 240 } };
  const vehicle = { id: 'firebird', setup, mode: 'before' };
  assert.equal(baseline(vehicle).v.weight, 3500);
  assert.equal(baseline(vehicle).v.hp, 200);
  const hash = replayHref(vehicle, { weight: -200 }, 'accelerate').split('#')[1];
  const decoded = decodeState('#' + hash);
  assert.equal(decoded.lanes[0].setup.base.weight, 3500);
  assert.equal(decoded.lanes[1].change.weight, -200);
});

// ------------------------------------------------------------------ Claude 26 Nov: expectation → prediction → measurement
import { predictionFrom, compareLoop, signature, accomplishments, suggestion, progress, LOOP_METRIC } from '../../experience/plan/outcomes.mjs';

test('prediction is a frozen snapshot of the shared model, attributable to its configuration', () => {
  const v = { id: 'firebird' };
  const change = resolveChange({ weight: -200 }, v);
  const pr = predictionFrom('weight', v, change, crossEffects(v, change), { vname: '1977 Firebird Trans Am', label: '200 lb lighter', on: '2026-11-26' });
  assert.equal(pr.metric, 'accelerate');
  assert.equal(Number(pr.before.toFixed(2)), 16.27); assert.equal(Number(pr.after.toFixed(2)), 16.08);
  assert.equal(pr.clock, 'timeslip');
  assert.equal(pr.sig, signature(v)); assert.deepEqual(pr.change, { weight: -200 });
  // round trip through the store and the share codec keeps it unchanged
  const p = cleanProject({ vehicle: v, objectives: [{ key: 'weight', prediction: pr }] });
  assert.deepEqual(p.objectives[0].prediction, pr);
  assert.deepEqual(decodePlan('#' + encodePlan(p)).objectives[0].prediction, pr);
  // a prediction for the wrong metric or impossible values is dropped
  assert.equal(cleanProject({ objectives: [{ key: 'weight', prediction: { ...pr, metric: 'brake' } }] }).objectives[0].prediction, undefined);
  assert.equal(cleanProject({ objectives: [{ key: 'weight', prediction: { ...pr, after: 9999 } }] }).objectives[0].prediction, undefined);
});

test('loop comparison only compares like with like, and only when confirmed', () => {
  const v = { id: 'firebird' }, sig = signature(v);
  const prediction = { metric: 'accelerate', before: 16.65, after: 16.47, vehicle: v, sig };
  const base = { key: 'weight', prediction, blockers: [], done: {} };
  const ok = { metric: 'accelerate', before: 16.9, after: 16.7, method: 'standstill', sameConditions: true, sameChange: true, sameConfig: true, sig };
  let c = compareLoop({ ...base, measurement: ok }, sig);
  assert.equal(c.measured.kind, 'compare');
  assert.ok(Math.abs(c.measured.measured - 0.2) < 1e-9 && Math.abs(c.measured.predicted - 0.18) < 1e-9, 'improvements, positive = quicker');
  const reasons = m => compareLoop({ ...base, measurement: { ...ok, ...m } }, sig).measured.reasons;
  // Work QA 26 Nov: different tires/surface with a "standard" method must not produce a numeric verdict.
  assert.deepEqual(reasons({ sameConditions: false, conditions: 'dry before, wet after, different tire' }), ['conditions']);
  assert.deepEqual(reasons({ method: 'timeslip' }), ['timing'], 'a timeslip (rollout) is not the model’s standstill clock');
  assert.deepEqual(reasons({ method: 'other' }), ['timing-unknown']);
  assert.deepEqual(reasons({ before: undefined }), ['before'], 'no absolute after-vs-predicted claims');
  assert.deepEqual(reasons({ sameChange: false }), ['change']);
  assert.deepEqual(reasons({ sameConfig: false }), ['config']);
  assert.deepEqual(reasons({ sig: signature({ id: 'miata' }) }), ['config-differs']);
  // defaults are "not confirmed": a bare record never compares
  const bare = cleanProject({ objectives: [{ key: 'weight', measurement: { metric: 'accelerate', before: 16.9, after: 16.7 } }] }).objectives[0].measurement;
  assert.deepEqual([bare.method, bare.sameConditions, bare.sameChange, bare.sameConfig], ['other', false, false, false]);
  // the earlier quarter-mile 'standard' ("timeslip or timing gear") is ambiguous and becomes unknown
  assert.equal(cleanProject({ objectives: [{ key: 'weight', measurement: { metric: 'accelerate', after: 16.7, method: 'standard' } }] }).objectives[0].measurement.method, 'other');
  assert.equal(compareLoop(base, signature({ id: 'miata' })).configChanged, true, 'a later car change is flagged, never rewritten');
  // expectation is an expected improvement, compared with the predicted improvement
  c = compareLoop({ ...base, expectation: { metric: 'accelerate', gain: 0.3, afterReveal: false } }, sig);
  assert.ok(Math.abs(c.expected.expected - 0.3) < 1e-9 && Math.abs(c.expected.predicted - 0.18) < 1e-9);
  assert.equal(compareLoop({ ...base, expectation: { metric: 'accelerate', value: 16.2 } }, sig).expected, null, 'old absolute entries are not compared');
});

test('progress is accomplishments, not ticked steps; Garage summary unchanged', () => {
  const o = cleanProject({ objectives: [{ key: 'handling', done: { question: true, learn: true } }] }).objectives[0];
  assert.deepEqual(accomplishments(o), [], 'reading the question or the lesson is not an accomplishment');
  assert.equal(suggestion(o, { hasCar: false, modeled: true }).view, 'car');
  assert.equal(suggestion(o, { hasCar: true, modeled: true }).view, 'experiment');
  const done = cleanProject({ objectives: [{ key: 'handling', approach: 'setup', done: { approaches: true, decision: true }, decisionNote: 'Tires first',
    measurement: { metric: 'corner', after: 0.86, method: 'standard' } }] });
  assert.deepEqual(accomplishments(done.objectives[0]).map(a => a.key), ['approach', 'decision', 'measured']);
  assert.equal(progress(done).measured, 1);
  assert.deepEqual(Object.keys(summary(done)), ['objectives', 'decisions', 'measured', 'blockers', 'activities']);
  for (const k of Object.keys(LOOP_METRIC)) assert.ok(OBJECTIVES[k].experiment, k);
  for (const k of OBJECTIVE_KEYS) assert.ok(OBJECTIVES[k].checklist?.length >= 3, k);
});

test('Plan names the exact missing inputs, the same fields Replay names (owner finding 27 Nov)', () => {
  const amx = { id: 'amc-amx-1st-gen--1969-amx-390-m4-coupe' };
  assert.deepEqual(missingPlanInputs(amx), ['weight', 'wheelbase', 'gears', 'finalDrive', 'frontTrack', 'rearTrack']);
  assert.deepEqual(missingPlanInputs({ id: 'pontiac-firebird-2nd-gen--1977-trans-am-w72-400-m4-coupe' }), []);
  // Inputs supplied in a saved setup clear the list.
  const setup = { ...newSetup(amx.id), base: { weight: 3205, wheelbase: 97, frontTrack: 59.7, rearTrack: 57, gears: [2.23, 1.77, 1.35, 1], finalDrive: 3.54 } };
  assert.deepEqual(missingPlanInputs({ ...amx, setup, mode: 'before' }), []);
});
