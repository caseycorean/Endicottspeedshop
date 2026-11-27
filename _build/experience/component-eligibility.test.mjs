import test from 'node:test';
import assert from 'node:assert/strict';
import { components, eligibleComponent, factoryComponent, gearboxDryDifference, stockEngineFamily } from '../../experience/components.mjs';
import { newSetup, cleanSetup, resolve, setComponent } from '../../experience/models.mjs';
import { example, readFragment, shareFragment } from '../../experience/configuration.mjs';
import { vehicles } from '../../experience/vehicles.mjs';
import { swapMassChange } from '../../engine/resolve.mjs';

test('gearbox weights require a qualified boundary separate from gearing', () => {
  assert.equal(eligibleComponent('transmission', 't56-fbody', 'gearing'), true);
  assert.equal(eligibleComponent('transmission', 't56-fbody', 'known-gearbox-weight'), false);
  assert.equal(eligibleComponent('transmission', 't5-wc-v8', 'known-gearbox-weight'), false);
  assert.equal(gearboxDryDifference('tkx-287-068', 't56-magnum-266'), 36);
  assert.equal(gearboxDryDifference('t5-wc-v8', 't56-magnum-266'), null);
  assert.equal(gearboxDryDifference('ford-c6', 't56-magnum-266'), null);
  assert.equal(swapMassChange({fromFamily:'gm-bbc',toFamily:'gm-ls-gen3'}), null);
});

test('factory lookup distinguishes an exact donor and an ambiguous original', () => {
  const camaro = vehicles['chevrolet-camaro-4th-gen--2002-ss-ls1-m6-coupe'];
  const nova = vehicles['chevrolet-chevy-ii-2nd-gen--1966-nova-ss-l79-m4-sport-coupe'];
  const coyoteId = 'ford-mustang-s550--2018-gt-pp2-5.0-m6-fastback';
  assert.equal(factoryComponent('transmission', camaro).id, 't56-fbody');
  assert.equal(factoryComponent('transmission', nova).candidates.length, 2);
  assert.equal(eligibleComponent('engine', 'hondaK20c1', 'engine-output'), true);
  assert.equal(components.engine.hondaK20c1.mass, null);
  assert.equal(components.engine.hemi426.evidence, 'estimated', 'gross to net is a model estimate');
  assert.equal(stockEngineFamily(coyoteId, vehicles[coyoteId]), null, 'Coyote is not an older Windsor mass family');
});

test('an installed package is counted once and travels through a share', () => {
  const setup = newSetup('camaro');
  setComponent(setup, 'engine', 'ls1gto');
  assert.equal(resolve(setup).weight, 3253);
  const measured = {label:'Measured swap',oldWeight:550,newWeight:490,oldX:8,newX:8,role:'engine'};
  setup.parts.push(measured);
  assert.equal(resolve(setup).weight, 3269);
  assert.equal(resolve({...setup, parts:[measured]}).hp, 350);
  assert.equal(cleanSetup({...setup, parts:[measured, measured]}), null);
  const state = {...example(), a:setup, aMode:'after'};
  assert.deepEqual(readFragment(shareFragment(state, 'compare')).state.a.parts, [measured]);
  setComponent(setup, 'engine', '');
  assert.equal(resolve(setup).weight, 3329);
  assert.deepEqual(setup.parts, []);
});
