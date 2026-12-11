// The atlas's website rules (atlas-rules.js) against the roster the atlas build writes (views/access.json), through a
// store that does what Tumult's server/src/store.js does with a rule (setDoc, deleteDoc, listDocs).
//   node --test Docs/LoopAtlas/web/atlas-rules.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { atlasRules } from './atlas-rules.js';

class Refusal extends Error {
  constructor(status, code, message) { super(message || code); this.status = status; this.code = code; }
}
const refuse = (status, code, message) => { throw new Refusal(status, code, message); };

const access = {
  roles: ['view', 'propose', 'plan', 'initiate'].map((id) => ({ id, name: id })),
  default: 'none', guest: 'none',
  steps: { read: 'view', pass: 'view', prefs: 'view', idea: 'propose', note: 'propose', pin: 'propose', rework: 'propose', ask: 'propose',
    test: 'propose', signoff: 'propose', plan: 'plan', verdict: 'plan', decline: 'plan', drop: 'plan', develop: 'initiate', start: 'initiate',
    done: 'initiate', 'drop-build': 'initiate', build: 'initiate', task: 'propose', triage: 'propose', jog: 'plan', 'task-delete': 'plan' },
  people: [
    { name: 'Garrett', role: 'initiate', core: true, ids: { froglet: 'u_core' } },
    { name: 'Pat', role: 'plan', ids: { froglet: 'u_plan' } },
    { name: 'Rae', role: 'propose', ids: { froglet: 'u_prop' } },
    { name: 'Vic', role: 'view', ids: { froglet: 'u_view' } },
  ],
};
const R = atlasRules({ access, refuse });
const env = {};
const who = (userId, extra = {}) => ({ userId, guest: false, name: userId, ...extra });
const core = who('u_core'), plan = who('u_plan'), prop = who('u_prop'), view = who('u_view'), stranger = who('u_new');

function store() {
  const m = new Map();
  return {
    m,
    async set(path, data, user) {
      const r = R.ruleFor(path, 'doc', user, env);
      if (!r.write) refuse(user ? 403 : 401, 'permission-denied');
      if (JSON.stringify(data).length > r.max) refuse(413, 'too-large');
      const before = m.has(path) ? m.get(path) : null;
      if (r.writeIf && !r.writeIf(before)) refuse(403, 'permission-denied', "that is someone else's");
      const kept = r.validate(data);
      if (r.allow) r.allow(before, kept);
      m.set(path, kept);
      return kept;
    },
    async del(path, user) {
      const r = R.ruleFor(path, 'doc', user, env);
      if (r.deleteIf) { if (!r.deleteIf(m.get(path) || null)) refuse(403, 'permission-denied'); } else if (!r.write) refuse(403, 'permission-denied');
      m.delete(path);
    },
    get(path, user) {
      if (!R.ruleFor(path, 'doc', user, env).read) refuse(403, 'permission-denied');
      return m.get(path);
    },
  };
}
const refused = (p, code = 'permission-denied') => assert.rejects(p, (e) => e.code === code);

test('roles come from the roster, ATLAS_ROLES, or default; a guest account is never more than view', () => {
  assert.equal(R.roleOf(env, core), 'initiate');
  assert.equal(R.roleOf(env, stranger), 'none');
  assert.equal(R.roleOf(env, null), 'none');
  assert.equal(R.roleOf({ ATLAS_ROLES: 'u_new:plan, u_x:initiate' }, stranger), 'plan');
  assert.equal(R.roleOf({ ATLAS_ROLES: 'u_new:initiate' }, who('u_new', { guest: true })), 'view');
  assert.equal(R.roleOf(env, who('u_core', { guest: true })), 'none');
});

test('read needs view: strangers and guests read nothing, not even the lists', () => {
  assert.equal(R.ruleFor('atlas/notes', 'list', stranger, env).read, false);
  assert.equal(R.ruleFor('atlas/notes', 'list', null, env).read, false);
  assert.equal(R.ruleFor('atlas/notes', 'list', view, env).read, true);
  assert.equal(R.mayRead(env, view), true);
  assert.throws(() => R.ruleFor('atlas/prefs', 'list', core, env), (e) => e.code === 'not-found');
  assert.throws(() => R.ruleFor('heroes/u_core', 'doc', core, env), (e) => e.code === 'invalid-argument');
});

test('View reads; Propose adds ideas, notes and pins, stamped with the real author', async () => {
  const s = store();
  await refused(s.set('atlas/requests/r1', { step: 'idea', target: 'a', name: 'A', by: 'u_core' }, view));
  const kept = await s.set('atlas/requests/r1', { step: 'idea', target: 'a', name: 'A', by: 'u_core', at: '1999' }, prop);
  assert.equal(kept.by, 'u_prop');
  assert.notEqual(kept.at, '1999');
  await s.set('atlas/pins/p1', { on: 'x', view: 'loops', text: 'hi' }, prop);
  await s.set('atlas/notes/n1', { loop: 'x', text: 'idea' }, prop);
  await refused(s.set('atlas/notes/n1', { loop: 'x', text: 'mine now' }, who('u_prop2', {})));
});

test('asking needs Propose; a request cannot smuggle a step its author lacks', async () => {
  const s = store();
  await s.set('atlas/requests/a1', { step: 'develop', target: 'loop.x' }, prop); // an ask to enact
  await refused(s.set('atlas/requests/a2', { step: 'develop', target: 'loop.x' }, view));
  await refused(s.set('atlas/requests/a3', { step: 'nuke', target: 'loop.x' }, core), 'invalid-argument');
  const rw = await s.set('atlas/requests/w1', { step: 'rework', vessel: 'Stoat', changes: { Charge: { ability: 'Neck Bite', x: { deep: 1 } }, 'bad key!': { a: 1 } } }, prop);
  assert.deepEqual(rw.changes, { Charge: { ability: 'Neck Bite', x: '[object Object]' } });
});

test('Plan plans, drops and gives verdicts; only Initiate enacts', async () => {
  const s = store();
  await refused(s.set('atlas/decisions/d1', { step: 'plan', target: 'loop.x' }, prop));
  assert.equal((await s.set('atlas/decisions/d1', { step: 'plan', target: 'loop.x', by: 'u_core' }, plan)).by, 'u_plan');
  await refused(s.set('atlas/decisions/d2', { step: 'develop', target: 'loop.x' }, plan));
  await s.set('atlas/decisions/d2', { step: 'develop', target: 'loop.x' }, core);
  await refused(s.set('atlas/decisions/d2', { step: 'drop', target: 'loop.x' }, core)); // a decision is never rewritten
  await refused(s.set('atlas/verdicts/n1', { s: 'accepted' }, prop));
  await s.set('atlas/verdicts/n1', { s: 'accepted' }, plan);
  await refused(s.del('atlas/decisions/d2', plan));
});

test('moves/<me>: only you write yours, earlier steps stay as they were, each new step is checked', async () => {
  const s = store();
  await refused(s.set('atlas/moves/u_core', { list: [{ id: 'm1', step: 'plan', target: 'x' }] }, plan));
  await s.set('atlas/moves/u_plan', { list: [{ id: 'm1', step: 'plan', target: 'x' }] }, plan);
  await refused(s.set('atlas/moves/u_plan', { list: [{ id: 'm1', step: 'plan', target: 'x' }, { id: 'm2', step: 'develop', target: 'x' }] }, plan));
  const kept = await s.set('atlas/moves/u_plan', { list: [{ id: 'm1', step: 'develop', target: 'y' }, { id: 'm3', step: 'drop', target: 'x' }] }, plan);
  assert.deepEqual(kept.list.map((m) => [m.id, m.step, m.target]), [['m1', 'plan', 'x'], ['m3', 'drop', 'x']]);
  await refused(s.set('atlas/moves/u_prop', { list: [{ id: 'm1', step: 'plan', target: 'x' }] }, prop));
});

test('applied is the steward\'s; passes and prefs are each person\'s own', async () => {
  const s = store();
  await refused(s.set('atlas/applied/d1', { ok: true }, core));
  await s.set('atlas/applied/d1', { ok: true, pr: '#1' }, who('steward', { steward: true }));
  await s.set('atlas/passes/u_view', { passed: { 'learn:prism': '2026-12-10' } }, view);
  await refused(s.set('atlas/passes/u_view', { passed: {} }, core));
  await refused(s.set('atlas/passes/u_new', { passed: {} }, stranger));
  await s.set('atlas/prefs/u_view', { views: [{ name: 'mine' }] }, view);
  assert.throws(() => s.get('atlas/prefs/u_view', core), (e) => e.code === 'permission-denied');
});

test('pins and notes: the author or Plan may delete; Propose may not delete another\'s', async () => {
  const s = store();
  await s.set('atlas/pins/p1', { on: 'x', text: 'hi' }, prop);
  await refused(s.del('atlas/pins/p1', who('u_other')));
  await s.del('atlas/pins/p1', plan);
});

test('/api/me carries the atlas role and the steps it allows', () => {
  assert.deepEqual(R.me(env, plan).atlasRole, 'plan');
  assert.ok(R.me(env, plan).atlasSteps.includes('plan'));
  assert.ok(!R.me(env, plan).atlasSteps.includes('develop'));
  assert.deepEqual(R.me(env, stranger).atlasSteps, []);
});

test('tasks: Propose adds and edits; planning a jog, Critical and removing need Plan', async () => {
  const s = store();
  const t = await s.set('atlas/tasks/T-1', { title: 'Fix the lobby exit', status: 'Open', who: ['Caleb'] }, prop);
  assert.equal(t.title, 'Fix the lobby exit');
  assert.equal(t.by, 'u_prop');
  await s.set('atlas/tasks/T-1', { title: 'Fix the lobby exit', status: 'In Frogress', who: ['Caleb'] }, prop);
  await refused(s.set('atlas/tasks/T-1', { title: 'Fix the lobby exit', jog: 'Q4J4' }, prop));
  await refused(s.set('atlas/tasks/T-1', { title: 'Fix the lobby exit', priority: '0 - Critical' }, prop));
  await s.set('atlas/tasks/T-1', { title: 'Fix the lobby exit', jog: 'Q4J4', priority: '0 - Critical' }, plan);
  await refused(s.set('atlas/tasks/T-2', { title: 'x' }, view));
  await refused(s.del('atlas/tasks/T-1', prop));
  await s.del('atlas/tasks/T-1', plan);
  await s.set('atlas/calls/c-2026-12-11', { date: '2026-12-11', title: 'Standup', lines: [{ t: 'Caleb: test it', m: 'task' }] }, prop);
  await refused(s.set('atlas/calls/c-2026-12-12', { date: '2026-12-12', lines: [] }, view));
});
