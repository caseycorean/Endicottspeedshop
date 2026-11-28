// Claude, 28 Nov 2026. The 0–60 draft quotes model figures for the exact 1990 Miata configuration. These checks keep the
// draft, its clock toggle and the picker's "1990 Mazda Miata" on the same run, so a later data or model change that moves
// the numbers fails here instead of leaving the article stale.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { newSetup, resolve, straightLine } from '../../experience/models.mjs';
import { stock } from '../../experience/vehicles.mjs';

const FULL = 'mazda-mx5-na--1990-base-1.6-m5-soft-top';
const article = readFileSync(new URL('../content/why-0-60-times-disagree.html', import.meta.url), 'utf8');
const toggle = readFileSync(new URL('../../experience/editorial-examples.mjs', import.meta.url), 'utf8');
const run = straightLine(resolve(newSetup(FULL)));
const s = x => `${x.toFixed(2)} s`;

test('picker Miata and the article Miata run on identical model inputs', () => {
  const a = stock('miata'), b = stock(FULL);
  for (const key of Object.keys(a).filter(k => !['tire', 'frontTire'].includes(k)))
    assert.deepEqual(a[key], b[key], key);
  assert.equal(b.diameter, 22.74, 'factory 185/60R14');
});

test('0–60 draft figures match the model run', () => {
  const firstMotion = s(run.zeroTo60), rollout = s(run.magazine.zeroTo60), oneFoot = s(run.zeroTo60 - run.magazine.zeroTo60);
  assert.ok(article.includes(`reaches 60 mph in ${firstMotion} from first motion`), firstMotion);
  assert.ok(article.includes(`arrival reads ${rollout}`), rollout);
  assert.ok(article.includes(`one foot at about ${oneFoot}`), oneFoot);
  assert.ok(article.includes(`about ${s(run.magazine.et)} for the quarter mile`), s(run.magazine.et));
  assert.ok(toggle.includes(`'${rollout}' : '${firstMotion}'`), 'clock toggle');
});
