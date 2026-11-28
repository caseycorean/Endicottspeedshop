// Graphical simulations: the replay must be the model. Claude, 26 Nov 2026.
// For every experiment and preset, on several cars: the replay ends at the model's time and distance, distance never
// runs backwards, speeds match the trace, and the drawn road is the road the path solver used (length, turns, S-curve
// direction). Run: node --test engine/test/replay.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { buildPath, pathLength, circleSegments, turnSigns } from '../path-geometry.mjs';
import { MANEUVERS, runPath, entrySegments, exitSegments, accelerationProfile, brakeBetween, steadyCorner, MPH } from '../maneuvers.mjs';
import { EXPERIMENTS, EXPERIMENT_KEYS, runLane, sampleAt, road, laneVehicle, summarize, replayDuration, NO_CHANGE } from '../../experience/replay/runs.mjs';
import { encodeState, decodeState } from '../../experience/replay/share-state.mjs';

const cars = ['camaro', 'mustang', 'corvette', 'miata', 'fiero'];
const deg = r => r * 180 / Math.PI;

test('road geometry: same length as the path solver, turns as designed', () => {
  const expected = { corner90: 90, hairpin: 180, sweeper: 120, esses: 19, entry: 68, exit: 135 };
  const all = { ...Object.fromEntries(Object.entries(MANEUVERS).map(([k, m]) => [k, m.segments])) };
  for (const [k, segs] of Object.entries(all)) {
    const p = buildPath(segs);
    assert.ok(Math.abs(p.length - pathLength(segs)) < 1e-6, `${k} length`);
    const run = runPath(laneVehicle({ id: 'camaro' }), segs, { startMph: 60 });
    assert.ok(Math.abs(run.lengthFt - p.length) < 1e-6, `${k}: runPath length ${run.lengthFt} vs road ${p.length}`);
    assert.ok(Math.abs(deg(p.points.at(-1).heading) - expected[k]) < 1, `${k} heading ${deg(p.points.at(-1).heading)}`);
  }
  const c = buildPath(circleSegments(100));
  assert.ok(Math.hypot(c.points.at(-1).x, c.points.at(-1).y) < 0.01, 'circle closes');
  assert.ok(Math.abs(c.length - 2 * Math.PI * 100) < 1e-6);
});

test('S-curve: turns left, then right (signed direction), as the preset says', () => {
  const segs = MANEUVERS.esses.segments, p = buildPath(segs), signs = turnSigns(segs);
  assert.deepEqual(signs, [0, 1, 1, 1, -1, -1, 0]);
  const at = i => p.points.filter(q => q.seg === i).at(-1).heading;
  assert.ok(at(3) > at(0) + 0.5, 'heading rises through the left-hand part');
  assert.ok(at(5) < at(3) - 0.5, 'heading falls through the right-hand part');
  // curvature signs on the drawn road
  assert.ok(p.points.filter(q => q.seg === 2).every(q => q.k > 0));
  assert.ok(p.points.filter(q => q.seg === 4).every(q => q.k < 0));
  // every other preset is one-directional
  for (const k of ['corner90', 'hairpin', 'sweeper']) assert.ok(turnSigns(MANEUVERS[k].segments).every(x => x >= 0));
});

test('replay ends at the model time and distance for every experiment, preset and car', () => {
  for (const key of EXPERIMENT_KEYS) {
    for (const [value] of EXPERIMENTS[key].presets) {
      const params = { ...EXPERIMENTS[key].params, ...(key === 'accelerate' ? { ft: value } : key === 'brake' ? { from: value } : key === 'corner' ? { radius: value } : key === 'entry' ? { mph: value } : key === 'exit' ? { radius: value } : { key: value }) };
      for (const id of cars) {
        const run = runLane(key, params, { id, change: NO_CHANGE });
        if (!run.ok) continue;
        const end = sampleAt(run, run.time);
        assert.ok(Math.abs(end.s - run.distance) < 0.5, `${key} ${value} ${id}: ends at ${end.s} ft, model ${run.distance}`);
        // monotonic distance, finite speeds
        let last = -1;
        for (let t = 0; t <= run.time; t += run.time / 200) {
          const q = sampleAt(run, t);
          assert.ok(q.s >= last - 1e-6 && Number.isFinite(q.mph), `${key} ${id} t=${t}`);
          last = q.s;
        }
        // independent model call agrees with the replay figure
        const v = laneVehicle({ id });
        if (key === 'accelerate') assert.ok(Math.abs(accelerationProfile(v, { distanceFt: params.ft }).distance.t - run.time) < 1e-9);
        if (key === 'brake') assert.ok(Math.abs(brakeBetween(v, params.from, 0, { convention: 'roadTest', abs: true }).distance - run.distance) < 1e-9);
        if (key === 'corner') assert.ok(Math.abs(steadyCorner(v, { radiusFt: params.radius }).mph * MPH * run.time - 2 * Math.PI * params.radius) < 1e-6);
        if (key === 'entry') assert.ok(Math.abs(runPath(v, entrySegments(params.radius), { startMph: params.mph, vmaxMph: params.mph }).time - run.time) < 1e-9);
        if (key === 'exit') assert.ok(Math.abs(runPath(v, exitSegments(params.radius), {}).time - run.time) < 1e-9);
      }
    }
  }
});

test('replay position matches the trace between samples (speed consistent within 1 mph, distance within 1 ft)', () => {
  const run = runLane('accelerate', { ft: 1320 }, { id: 'camaro', change: NO_CHANGE });
  const tr = accelerationProfile(laneVehicle({ id: 'camaro' }), { distanceFt: 1320 }).trace;
  for (const q of tr.filter((_, i) => i % 7 === 3 && _.x < 1300)) {
    const r = sampleAt(run, q.t);
    assert.ok(Math.abs(r.s - q.x) < 1 && Math.abs(r.mph - q.speed / MPH) < 1, `t=${q.t}`);
  }
  const path = runLane('sequence', { key: 'hairpin' }, { id: 'corvette', change: NO_CHANGE });
  for (let i = 5; i < path.samples.length; i += 37) {
    const q = path.samples[i], r = sampleAt(path, q.t);
    assert.ok(Math.abs(r.s - q.s) < 0.01, 'path sample');
  }
});

test('changes act through the model, and the summary names the winner', () => {
  const lanes = [{ id: 'camaro', change: NO_CHANGE }, { id: 'camaro', change: { ...NO_CHANGE, tire: 'track200' } }];
  const runs = lanes.map(l => runLane('brake', { from: 60 }, l));
  assert.ok(runs[1].distance < runs[0].distance, 'stickier tires stop shorter');
  const s = summarize('brake', { from: 60 }, lanes, runs);
  assert.match(s.headline, /stops \d+ ft shorter/);
  assert.match(s.headline, /track tire/);
  assert.equal(replayDuration(runs), Math.max(runs[0].time, runs[1].time));
  const tech = [{ id: 'mustang', technique: 'trail' }, { id: 'mustang', technique: 'straight' }].map(l => runLane('entry', { mph: 80, radius: 150 }, l));
  assert.ok(tech[0].time < tech[1].time, 'trail braking is quicker in the model');
});

test('share state round-trips and rejects junk without throwing', () => {
  const st = { x: 'sequence', p: { key: 'esses' }, lanes: [{ id: 'camaro', change: { ...NO_CHANGE, power: 20 } }, { id: 'mustang', change: NO_CHANGE, diff: 'lsd' }] };
  const back = decodeState(encodeState(st));
  assert.equal(back.x, 'sequence'); assert.equal(back.p.key, 'esses'); assert.equal(back.lanes[0].change.power, 20); assert.equal(back.lanes[1].diff, 'lsd');
  for (const junk of ['', 'r=%%%', 'r=e30', 'r=' + Buffer.from('{"x":"nope","lanes":[{"id":"zzz"}]}').toString('base64url')]) assert.equal(decodeState(junk), null);
  // values are clamped to the experiment's ranges
  const wild = decodeState(encodeState({ x: 'brake', p: { from: 9999 }, lanes: [{ id: 'camaro', change: { weight: 1e6, power: -500 } }] }));
  assert.ok(wild.p.from <= 200 && wild.lanes[0].change.weight <= 2000 && wild.lanes[0].change.power >= -50);
});

test('records without the needed inputs get no run, never a number; matchups all run', async () => {
  const { MATCHUPS, readiness, readyIds, fullyReadyIds, readyFor } = await import('../../experience/replay/runs.mjs');
  const { browseIds } = await import('../../experience/vehicles.mjs');
  // e.g. 1987 Grand National: weight 0 in its record → previously a 0.85 g corner and a 2.4e12 s corner sequence
  const gn = browseIds.find(id => id.startsWith('buick-regal-g-body'));
  for (const key of EXPERIMENT_KEYS) assert.equal(runLane(key, EXPERIMENTS[key].params, { id: gn }).ok, false, key);
  // every run on every catalogue car is physically plausible (average speed 5–250 mph) or explicitly not run
  for (const id of browseIds) for (const key of EXPERIMENT_KEYS) {
    const r = runLane(key, EXPERIMENTS[key].params, { id });
    if (r.ok) { const mph = r.distance / r.time / MPH; assert.ok(mph > 5 && mph < 250, `${id} ${key} ${mph}`); }
  }
  const ready = fullyReadyIds(browseIds), some = readyIds(browseIds);
  assert.ok(ready.length >= 80 && !ready.includes(gn) && !some.includes(gn));
  // tool-specific readiness: a car with brake/corner data but no drivetrain data stays available for those tests
  const partial = some.filter(id => !ready.includes(id));
  assert.ok(partial.length > 0 && partial.every(id => readyFor(id).length > 0 && readyFor(id).length < EXPERIMENT_KEYS.length));
  for (const [key, list] of Object.entries(MATCHUPS)) for (const m of list) {
    const p = { ...EXPERIMENTS[key].params, ...(m.params ?? {}) };
    const runs = m.lanes.map(l => runLane(key, p, l));
    assert.ok(runs.every(r => r.ok), `${key} ${m.label}`);
    assert.ok(m.lanes.every(l => ready.includes(l.id)), `${m.label} uses a ready car`);
    assert.ok(summarize(key, p, m.lanes, runs).headline.length > 10);
  }
});

test('one input boundary: what the sender runs is what the recipient runs (QA P0)', async () => {
  const { cleanLane, LIMITS } = await import('../../experience/replay/share-state.mjs');
  const wild = [{ power: -500 }, { power: 900 }, { weight: -5000 }, { weight: 9000 }, { cg: -30 }, { cg: 12 }];
  for (const w of wild) {
    const lanes = [{ id: 'miata', change: NO_CHANGE }, cleanLane({ id: 'miata', change: { ...NO_CHANGE, ...w } })];
    const sent = lanes.map(l => runLane('sequence', { key: 'corner90' }, l));
    const got = decodeState(encodeState({ x: 'sequence', p: { key: 'corner90' }, lanes }));
    const recv = got.lanes.map(l => runLane('sequence', got.p, l));
    assert.deepEqual(got.lanes[1].change, lanes[1].change, JSON.stringify(w));
    assert.equal(sent[1].time, recv[1].time, JSON.stringify(w));
  }
  const m = cleanLane({ id: 'miata', change: { power: -500, weight: -5000, cg: -30 } }).change;
  assert.equal(m.power, LIMITS.power.min); assert.equal(m.cg, LIMITS.cg.min);
  assert.ok(m.weight >= -700 && m.weight <= -600, `weight floor ${m.weight}`);   // 30% of a 2,160 lb Miata
  // the clamped car still runs and is physically plausible
  const r = runLane('accelerate', { ft: 1320 }, cleanLane({ id: 'miata', change: { power: -500 } }));
  assert.ok(r.ok && r.time > 16 && r.time < 40);
});

test('a one-car Replay carries a custom build and bounds changes against its loaded weight', async () => {
  const { newSetup } = await import('../../experience/models.mjs');
  const setup = { ...newSetup('custom'), name: 'Test build', base: { weight: 2200, front: .52, wheelbase: 96 },
    tune: { hp: 225 } };
  const state = {x:'accelerate', p:{ft:660}, lanes:[{id:'custom', setup, change:{weight:-900, power:20}}]};
  const received = decodeState(encodeState(state));
  assert.equal(received.lanes.length, 1);
  assert.deepEqual(received.lanes[0].setup, setup);
  assert.deepEqual(received.lanes[0].change, {tire:'', weight:-660, cg:0, power:20});
  assert.equal(decodeState(encodeState({...state, lanes:[{id:'custom'}]})), null);
});
