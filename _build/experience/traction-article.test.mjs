import assert from 'node:assert/strict';
import test from 'node:test';
import { axleForces, forceComponents, slipForces } from '../../experience/traction-article.mjs';

const near = (actual, expected) => assert.ok(Math.abs(actual - expected) < 1e-9);

test('force projections resolve the braking, cornering and acceleration quadrants', () => {
  for (const [phase, direction, long, lat] of [
    [0, 1, -1000, 0], [90, 1, 0, 1000], [90, -1, 0, -1000], [180, 1, 1000, 0],
  ]) {
    const result = forceComponents(phase, 100, direction);
    near(result.longitudinal, long);
    near(result.lateral, lat);
  }
  for (const [phase, percent, direction] of [[45, 85, 1], [135, 125, -1], [60, 0, -1]]) {
    const { longitudinal, lateral, total } = forceComponents(phase, percent, direction);
    near(Math.hypot(longitudinal, lateral), percent * 10);
    near(total, percent * 10);
  }
});

test('slip envelope holds its peak below the peak and tracks post-peak force loss', () => {
  assert.deepEqual(slipForces(0), { force: 0, retained: 1 });
  assert.deepEqual(slipForces(20), { force: 1, retained: 1 });
  near(slipForces(60).retained, .81);
  near(slipForces(100).retained, .62);
  for (let index = 21; index <= 100; index++) {
    assert.ok(slipForces(index).force < slipForces(index - 1).force);
    near(slipForces(index).force, slipForces(index).retained);
  }
});

test('a concave force curve loses combined grip as load moves outward at fixed axle load', () => {
  let previous = axleForces(0);
  assert.equal(previous.totalGrip, 2000);
  for (let shift = 50; shift <= 900; shift += 50) {
    const result = axleForces(shift);
    assert.equal(result.inside + result.outside, 2000);
    assert.ok(result.outsideGrip > previous.outsideGrip);
    assert.ok(result.insideGrip < previous.insideGrip);
    assert.ok(result.totalGrip < previous.totalGrip);
    previous = result;
  }
});
