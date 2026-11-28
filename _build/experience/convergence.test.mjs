// Integrated candidate checks (Claude, 26 Nov 2026): engine-swap mass in the browser Lab, Candidate A shell on every page.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync, existsSync } from 'node:fs';
import { cleanSetup, newSetup, resolve, engineSwapMass, presets } from '../../experience/models.mjs';
import { swapMassLine } from '../../experience/drivetrain-view.mjs';

const root = new URL('../../', import.meta.url);
const withEngine = (id, engine, tune = {}) => ({ ...newSetup(id), components: { engine }, tune });

test('engine swap changes installed mass and balance when both engines are in the library', () => {
  const stock = resolve(newSetup('firebird'), false);
  const swapped = resolve(withEngine('firebird', 'ls1gto'));
  // Pontiac V8 (625 lb mid-range estimate) → aluminum LS (474 lb published): 151 lb lighter, all of it near the front axle.
  assert.equal(Math.round(stock.weight - swapped.weight), 151);
  assert.ok(swapped.front < stock.front, 'front share falls when a lighter engine goes in');
  assert.equal(swapped.evidence.weight, 'estimated');
  assert.equal(swapped.hp, 350, 'donor rating still applies');
  assert.match(swapMassLine(swapped), /−151 lb modeled/);
});

test('engine swap keeps the stock mass, and says why, when it cannot be estimated', () => {
  const coyote = resolve(withEngine('camaro', 'coyote18'));
  assert.equal(coyote.weight, resolve(newSetup('camaro'), false).weight);
  assert.match(coyote.engineSwap.unchanged, /not in the component library/);
  const fiero = resolve(withEngine('fiero', 'ls1gto'));
  assert.match(fiero.engineSwap.unchanged, /mid- or rear-engine/);
  assert.match(swapMassLine(fiero), /no automatic change/);
});

test('an owner-entered weight wins over the library swap estimate', () => {
  const v = resolve(withEngine('firebird', 'ls1gto', { weight: 3500 }));
  assert.equal(v.weight, 3500);
  assert.match(v.engineSwap.unchanged, /Your own weight/);
});

test('no engine selected → no swap note', () => {
  assert.equal(engineSwapMass(newSetup('camaro')), null);
  assert.equal(swapMassLine(resolve(newSetup('camaro'))), '');
});

test('every vehicle page keeps the guided facts and uses shared Neutral Performance navigation', () => {
  const dir = new URL('vehicles/', root);
  const slugs = readdirSync(dir).filter(s => existsSync(new URL(`${s}/index.html`, dir)));
  assert.ok(slugs.length >= 116);
  for (const s of slugs) {
    const html = readFileSync(new URL(`${s}/index.html`, dir), 'utf8');
    if (!html.includes('id="ess-spec-data"')) continue; // library index and compare page
    assert.match(html, /class="page sg-page"/, s);
    assert.match(html, /logo-horizontal-tight\.png/, s);
    assert.match(html, /<nav class="ess-primary-nav" aria-label="Main navigation">.*?>Home<.*?>Learn<.*?>Build<.*?>My Garage<\/a><\/nav>/s, `${s}: shared sections`);
    assert.match(html, /class="ess-directory-section" data-ess-section="My Garage"[^>]*>.*?My Garage<\/span><\/a>/);
    assert.doesNotMatch(html, /class="ess-garage-link"/);
    assert.match(html, /<script src="\.\.\/\.\.\/assets\/site\.js">/);
    assert.doesNotMatch(html, /data-sg-hero/, `${s}: generic side-view drawing removed`);
  }
});

test('generated pages and the Lab carry the shared skin and approved entrances', () => {
  for (const p of ['index.html', 'tools/index.html', 'articles/traction-circle/index.html', 'experience/index.html']) {
    const html = readFileSync(new URL(p, root), 'utf8');
    assert.match(html, /data-ess-tone="neutral"/, p);
    assert.match(html, /assets\/ess-neutral\.css/, p);
    assert.match(html, /logo-horizontal-tight\.png/, p);
    assert.equal((html.match(/id="ess-site-directory"/g) ?? []).length, 1, p);
    assert.match(html, /data-directory-close aria-label="Close menu"/, p);
  }
  const home = readFileSync(new URL('index.html', root), 'utf8');
  // Owner 28 Nov (Learn / Build): two whole-card entrances plus My Garage; nothing else competes on the homepage.
  assert.equal((home.match(/class="ess-path"/g) ?? []).length, 2);
  assert.match(home, /href="learn\/" class="ess-path">.*?<strong>Learn<\/strong>.*?href="build\/" class="ess-path">.*?<strong>Build<\/strong>/s);
  assert.match(home, /class="ess-path-garage"/);
  assert.doesNotMatch(home, /data-showcase=|class="ess-intent"/);
  // Menu: Learn and Build headings link to their landings; a separate chevron expands each section.
  assert.match(home, /class="ess-directory-section" data-ess-section="Learn" href="learn\/".*?data-directory-expand.*?id="directory-learn"/s);
  assert.match(home, /class="ess-directory-section" data-ess-section="Build" href="build\/".*?data-directory-expand.*?id="directory-build".*?replay\/\?mode=single/s);
  const buildLanding = readFileSync(new URL('build/index.html', root), 'utf8');
  assert.match(buildLanding, /<h1>Build<\/h1>/);
  for (const to of ['experience/?custom=1#build', 'vehicles/', 'experience/#build', 'replay/?mode=single', 'experience/#compare', 'plan/', 'learn/how-ess-measures/'])
    assert.ok(buildLanding.includes(`href="../${to}"`), to);
  assert.match(readFileSync(new URL('learn/how-ess-measures/index.html', root), 'utf8'), /How ESS measures/);
  assert.match(readFileSync(new URL('learn/index.html', root), 'utf8'), /class="ess-crossover" href="\.\.\/build\/"/);
  assert.doesNotMatch(home, /home-index-search/);
  const improve = readFileSync(new URL("improve/index.html", root), "utf8");
  assert.match(improve, /<h1>Simulators<\/h1>/);
  for (const mode of ["accelerate", "brake", "corner", "entry", "exit", "sequence"]) {
    assert.match(improve, new RegExp('replay/[^"]*#' + mode));
  }
  assert.match(readFileSync(new URL('experience/index.html', root), 'utf8'), /href="#performance" data-view="performance"/);
});

test('legacy driveline changes remain readable without advertising an owner-specific preset', () => {
  const setup = { ...newSetup('firebird'), parts: [
    { label: 'Existing swap record', preset: 'driveline', oldWeight: 650, newWeight: 590, oldX: 18, newX: 18 },
  ] };
  assert.equal(presets.driveline, undefined);
  const restored = cleanSetup(setup);
  assert.equal(restored.parts[0].preset, 'driveline');
  assert.equal(Math.round(resolve(restored).weight - resolve(newSetup('firebird')).weight), -60);
});
