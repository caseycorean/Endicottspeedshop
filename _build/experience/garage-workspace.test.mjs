import test from 'node:test';
import assert from 'node:assert/strict';
import { getWorkspace, saveActivity, removeActivity, saveProject, updatePreferences, workspaceHref } from '../../experience/garage-workspace.mjs';

function memory() {
  const data = new Map();
  globalThis.localStorage = {getItem: k => data.get(k) ?? null, setItem: (k,v) => data.set(k,v)};
  return data;
}

test('workspace permits only scoped activities and keeps Garage and active bytes untouched', () => {
  const data = memory();
  data.set('ess.garage.v1','original saved vehicle');
  data.set('ess.active-configuration.v1','current setup untouched');
  assert.ok(saveActivity('replay','Quarter mile',workspaceHref('replay/?given=1#r=abc123')).ok);
  assert.equal(getWorkspace().saved[0].path,'replay/#r=abc123');
  assert.ok(saveActivity('component','Factory components',workspaceHref('experience/#v2/build/abc')).ok);
  assert.equal(getWorkspace().saved[0].path,'experience/?inspect=components#v2/build/abc');
  assert.equal(saveActivity('replay','Unsafe','https://example.test/replay/#r=abc').ok,false);
  assert.equal(saveActivity('replay','Wrong type',workspaceHref('experience/#r=abc')).ok,false);
  assert.equal(saveActivity('question','Script','javascript:alert(1)').ok,false);
  assert.equal(data.get('ess.garage.v1'),'original saved vehicle');
  assert.equal(data.get('ess.active-configuration.v1'),'current setup untouched');
});

test('20 activities are retained and duplicate and explicit removal work at the limit', () => {
  memory();
  for (let i=0;i<20;i++) assert.ok(saveActivity('replay','Demo '+i,workspaceHref('replay/#r=run'+i)).ok);
  const first=getWorkspace().saved.at(-1);
  assert.equal(saveActivity('replay','Extra',workspaceHref('replay/#r=extra')).ok,false);
  assert.ok(saveActivity('replay','Updated',workspaceHref(first.path)).ok);
  assert.equal(getWorkspace().saved[0].id,first.id);
  assert.ok(removeActivity(first.id).ok);
  assert.ok(saveActivity('replay','Extra',workspaceHref('replay/#r=extra')).ok);
});

test('private notes, palette and photo are separate from activity payloads', () => {
  memory();
  assert.ok(saveProject('project-1',{role:'owned',title:'Weekend car',note:'Private objective'}).ok);
  const url=workspaceHref('replay/#r=abc');
  assert.ok(saveActivity('replay','Grip test',url).ok);
  assert.ok(updatePreferences({name:'Weekend',palette:'sage',showRecent:true,photo:'data:image/jpeg;base64,AAAA'}).ok);
  assert.equal(getWorkspace().projects['project-1'].note,'Private objective');
  assert.equal(getWorkspace().palette,'sage');
  assert.equal(getWorkspace().saved[0].path,'replay/#r=abc');
  assert.equal(updatePreferences({name:'Other',palette:'sage',showRecent:true,photo:'data:image/svg+xml,abc'}).ok,false);
  assert.equal(updatePreferences({name:'Other',palette:'sage',showRecent:true,photo:'data:image/jpeg;base64,'+'A'.repeat(150000)}).ok,false);
  assert.equal(getWorkspace().name,'Weekend');
});

test('hide recents pauses history and retains the existing activity and saved question', () => {
  memory();
  const url=workspaceHref('articles/traction-circle/#try-it');
  assert.ok(saveActivity('question','Traction circle',url,true).ok);
  assert.ok(saveActivity('question','Traction circle',url).ok);
  assert.ok(updatePreferences({name:'',palette:'neutral',showRecent:false}).ok);
  assert.ok(saveActivity('question','Hidden update',url,true).ok);
  assert.equal(getWorkspace().recent[0].title,'Traction circle');
  assert.equal(getWorkspace().showRecent,false);
  assert.equal(getWorkspace().saved.length,1);
});

test('storage quota and unreadable workspace return an actionable failure without replacing data', () => {
  const data=memory();
  const url=workspaceHref('replay/#r=abc');
  assert.ok(saveActivity('replay','Original',url).ok);
  const contents=data.get('ess.workspace.v1');
  localStorage.setItem=() => { throw new Error('Quota'); };
  assert.equal(updatePreferences({name:'New name',palette:'neutral',showRecent:true}).ok,false);
  assert.equal(data.get('ess.workspace.v1'),contents);
  data.set('ess.workspace.v1','broken data');
  assert.equal(saveActivity('replay','Original',url).ok,false);
  assert.equal(data.get('ess.workspace.v1'),'broken data');
});
