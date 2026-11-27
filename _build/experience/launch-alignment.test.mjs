import test from 'node:test';
import assert from 'node:assert/strict';
import { newSetup, resolve } from '../../experience/models.mjs';
import { straightLine, quarterMile, tireGrip } from '../../engine/acceleration.mjs';
import { perfDefaults, perfModel } from '../../experience/performance-view.mjs';
import { EXPERIMENTS, NO_CHANGE, runLane } from '../../experience/replay/runs.mjs';
import { baseline, crossEffects } from '../../experience/plan/effects.mjs';
import { compareLoop, predictionFrom, signature } from '../../experience/plan/outcomes.mjs';

const w72 = 'pontiac-firebird-2nd-gen--1977-trans-am-w72-400-m4-coupe';

test('guided spec, Test, Replay and Plan use the same quarter-mile clock on an exact reference', () => {
  for (const id of [w72, 'firebird', 'miata', 'corvette', 'camaro']) {
    const vehicle = resolve(newSetup(id));
    const stock = quarterMile(straightLine(vehicle));
    assert.ok(stock.fromRest > stock.et);
    assert.equal(perfModel(newSetup(id), perfDefaults()).accel.et, stock.et);
    assert.equal(runLane('accelerate', EXPERIMENTS.accelerate.params, {id, change:NO_CHANGE}).quarter.et, stock.et);
    assert.equal(baseline({id}).runs.accelerate.value, stock.et);
    for (const tire of ['radial70s', 'perf80s', 'uhp', 'extreme', 'track200']) {
      const expected = quarterMile(straightLine(vehicle, {mu:tireGrip[tire].mu})).et;
      const plan = crossEffects({id}, {...NO_CHANGE,tire}).rows.find(row => row.key === 'accelerate');
      const replay = runLane('accelerate', EXPERIMENTS.accelerate.params, {id,change:{...NO_CHANGE,tire}});
      assert.ok(Math.abs(plan.after - expected) < 1e-7, id + ' ' + tire);
      assert.equal(replay.quarter.et, plan.after);
    }
  }
});

test('a saved from-rest prediction and a new timeslip prediction keep their own measurement basis', () => {
  const vehicle = {id:w72};
  const sig = signature(vehicle);
  const change = {...NO_CHANGE, weight:-200};
  const prediction = predictionFrom('weight', vehicle, change, crossEffects(vehicle,change),
    {vname:'1977 Pontiac Firebird W72',label:'200 lb lighter',on:'2026-11-27'});
  assert.equal(prediction.clock, 'timeslip');
  const measurement = {metric:'accelerate',before:16.6,after:16.4,method:'timeslip',
    sameConditions:true,sameChange:true,sameConfig:true,sig};
  assert.equal(compareLoop({prediction,measurement},sig).measured.kind,'compare');
  const old = {...prediction,clock:undefined};
  assert.deepEqual(compareLoop({prediction:old,measurement},sig).measured.reasons,['timing']);
  assert.equal(compareLoop({prediction:old,measurement:{...measurement,method:'standstill'}},sig).measured.kind,'compare');
});
