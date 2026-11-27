import { resolve } from './models.mjs';
import { setupName } from './matchup.mjs';
import { escape, fmt, vehicleSelector } from './ui.mjs';
import { getWorkspace, workspaceHref } from './garage-workspace.mjs';

const garageNameKey = 'ess.garage-name.v1';

function cleanName(value) {
  return typeof value === 'string' ? value.trim().replace(/\s+/g, ' ').slice(0, 44) : '';
}

export function garageName() {
  try { return cleanName(localStorage.getItem(garageNameKey)); }
  catch { return ''; }
}

export function storeGarageName(value) {
  const name = cleanName(value);
  try {
    if (name) localStorage.setItem(garageNameKey, name);
    else localStorage.removeItem(garageNameKey);
    return true;
  } catch { return false; }
}

const activityNames = {replay:'Experiment', comparison:'Comparison', component:'Component evidence', question:'Engineering question'};
function activities(items, editable = false) {
  return '<ul class="garage-activities">' + items.map(item => `<li><div>
      <span class="quiet">${activityNames[item.kind]}</span><strong>${escape(item.title)}</strong></div>
      <div class="garage-activity-actions"><a href="${escape(workspaceHref(item.path))}">Resume<span class="garage-sr"> ${escape(item.title)}</span></a>
      ${editable && ['replay','comparison'].includes(item.kind) ? `<button type="button" class="button plain" data-share-activity="${item.id}">Share</button>` : ''}
      ${editable ? `<button type="button" class="button plain" data-remove-activity="${item.id}" aria-label="Remove ${escape(item.title)}">Remove</button>` : ''}</div></li>`).join('') + '</ul>';
}

export function garageView(items, active) {
  const name = garageName();
  const workspace = getWorkspace();
  return `<section class="shell workspace garage-page">
    <header class="page-title ess-garage-title">
      <div>${name ? '<p class="eyebrow">My Garage</p>' : ''}<h1>${escape(name || 'My Garage')}</h1>
        <p class="lede">Keep your cars and builds here, then pick one to carry through ESS.</p></div>
      <details class="ess-garage-custom"><summary>Customize</summary>
        <form data-garage-name><label>Garage name<input name="name" maxlength="44" value="${escape(name)}" placeholder="My Garage"></label>
        <button type="submit" class="button secondary">Save name</button>
        <p class="quiet">Saved in this browser. Leave it blank to restore My Garage.</p></form>
      </details>
    </header>
    <section class="panel content-panel garage-current"><h2>${active ? 'Active vehicle' : 'Start with a car'}</h2>
      <p>${active ? escape(setupName(active.setup)) + ' · ' + (active.mode === 'after' ? 'Modified' : 'Original') :
        'Choose a factory configuration or enter a car of your own. You can save its original setup and separate versions as you experiment.'}</p>
      <div class="actions">${vehicleSelector('Garage vehicle', active?.setup.id ?? 'custom', {key:'garage', name:'Choose a vehicle'})}
        ${active ? '<a class="button secondary" href="#build">Edit current build</a>' :
          '<a class="button secondary" href="?custom=1#build">Enter my own vehicle</a>'}</div></section>
    <div class="garage-grid">${items.map(({key,setup,mode}) => {
      const v = resolve(setup, mode === 'after');
      return `<article class="panel content-panel garage-card"><h2>${escape(setupName(setup))}</h2>
        <p>${mode === 'after' ? 'Modified' : 'Original'} · ${fmt(v.weight)} lb · ${fmt(v.hp)} hp</p>
        <div class="actions"><button class="button primary" data-garage-use="${key}">Use this configuration</button>
        <button class="button secondary" data-garage-open="${key}">Open to edit</button>
        <button class="button plain" data-garage-remove="${key}">Remove</button></div>
      </article>`;
    }).join('')}</div>
    ${items.length ? '' : '<p class="quiet">Saved configurations will appear here on this browser.</p>'}
    <section class="panel content-panel"><h2 id="garage-saved" tabindex="-1">Saved activities</h2>
    ${workspace.saved.length ? activities(workspace.saved,true) : '<p>Save a simulation or comparison to pick up where you left off.</p><a href="../replay/">Try a graphical simulation</a>'}</section>
    ${workspace.showRecent && workspace.recent.length ? '<section class="panel content-panel"><h2>Recently explored</h2>' + activities(workspace.recent) + '</section>' : ''}
  </section>`;
}
