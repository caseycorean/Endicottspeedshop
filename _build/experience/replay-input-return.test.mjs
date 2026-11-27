import test from 'node:test';
import assert from 'node:assert/strict';
import { newSetup } from '../../experience/models.mjs';
import { shareFragment } from '../../experience/configuration.mjs';
import { decodeState, readReplayInput, replayInputSuffix, replayWithInputs } from '../../experience/replay/share-state.mjs';

const buick = 'buick-regal-g-body--1987-grand-national-lc2-a4-coupe';
const original = newSetup(buick);
const candidate = newSetup('camaro');
const build = shareFragment({a: original, b: candidate, aMode: 'before', bMode: 'before', focus: 'a'}, 'build');
const complete = {...original, base: {weight: 3500}};

test('input completion restores the exact maneuver, distinct lane and Plan return', () => {
  const state = {x:'accelerate', p:{ft: 660}, lanes:[{id:'camaro'}, {id:buick, change:{power: 15}}]};
  const context = readReplayInput(build + replayInputSuffix(state, 1, 'plan-1'));
  assert.equal(context.build, build);
  assert.equal(context.plan, 'plan-1');
  assert.equal(context.selected, 1);
  const result = decodeState(replayWithInputs(context, complete));
  assert.deepEqual(result.p, {ft: 660});
  assert.deepEqual(result.lanes[0], context.experiment.lanes[0]);
  assert.equal(result.lanes[1].setup.base.weight, 3500);
  assert.equal(result.lanes[1].change.power, 15);
  assert.equal(replayWithInputs(context, candidate), null);
});

test('input completion applies to both lanes of a shared baseline and rejects malformed contexts', () => {
  const baseline = {x:'entry', p:{mph: 65, radius: 100}, lanes:[{id:buick, technique:'trail'}, {id:buick, technique:'straight'}]};
  const suffix = replayInputSuffix(baseline, 0);
  const context = readReplayInput(build + suffix);
  const result = decodeState(replayWithInputs(context, complete));
  assert.deepEqual(result.lanes.map(lane => lane.setup.base.weight), [3500, 3500]);
  assert.deepEqual(result.lanes.map(lane => lane.technique), ['trail', 'straight']);
  assert.equal(readReplayInput(build + suffix + '&plan=https://other.test'), null);
  assert.equal(readReplayInput(build + suffix.replace('lane=0', 'lane=2')), null);
  assert.equal(replayInputSuffix({...baseline, lanes:[...baseline.lanes, {id:'custom'}]}, 0), '');
});
