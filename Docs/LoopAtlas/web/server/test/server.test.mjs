// The atlas's own server (Docs/LoopAtlas/web/server) end to end, without Cloudflare: the Worker's route() with the
// store in memory, tumult-api faked behind the ACCOUNTS binding, and the page provider (runtime/atlas-runtime.js)
// running in a fake window against it, so the calls the atlas pages make are the calls tested here.
//   node --test Docs/LoopAtlas/web/server/test/
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { route, rulesOf } from '../src/index.js';
import { memoryDocs, runQuery, Refusal } from '../src/store.js';
import { AtlasHub } from '../src/hub.js';

const access = {
  default: 'none', guest: 'none',
  steps: { read: 'view', pass: 'view', prefs: 'view', idea: 'propose', note: 'propose', pin: 'propose', rework: 'propose', ask: 'propose',
    test: 'propose', signoff: 'propose', plan: 'plan', verdict: 'plan', decline: 'plan', drop: 'plan', develop: 'initiate', start: 'initiate',
    done: 'initiate', build: 'initiate', task: 'propose', 'task-delete': 'plan', jog: 'plan', triage: 'propose' },
  people: [
    { name: 'Core', role: 'initiate', ids: { froglet: 'u_core' } },
    { name: 'Pat', role: 'plan', ids: { froglet: 'u_plan' } },
    { name: 'Rae', role: 'propose', ids: { froglet: 'u_prop' } },
    { name: 'Vic', role: 'view', ids: { froglet: 'u_view' } },
  ],
};
const TOKENS = { tcore: 'u_core', tplan: 'u_plan', tprop: 'u_prop', tview: 'u_view', tnew: 'u_new' };

function world(extraEnv = {}) {
  const docs = memoryDocs();
  const rules = rulesOf(access);
  const dispatched = [];
  const env = {
    STEWARD_SECRET: 'steward-secret-long-enough',
    ACCOUNTS: {
      async fetch(req) {
        const u = new URL(req.url);
        if (u.pathname === '/auth/me') {
          const t = (req.headers.get('Authorization') || '').slice(7);
          const id = TOKENS[t];
          return id ? Response.json({ user: { id, name: id.slice(2), guest: false } }) : Response.json({ error: 'unauthenticated' }, { status: 401 });
        }
        if (u.pathname === '/api/profiles') return Response.json({ profiles: Object.fromEntries((u.searchParams.get('ids') || '').split(',').map((i) => [i, { name: 'N' + i }])) });
        return new Response('no', { status: 404 });
      },
    },
    ASSETS: { async fetch(req) { const p = new URL(req.url).pathname; return p === '/index.html' || p === '/' ? new Response('<html>atlas</html>', { headers: { 'content-type': 'text/html' } }) : new Response('nf', { status: 404 }); } },
    ...extraEnv,
  };
  const call = async (method, path, { token, bearer, body } = {}) => {
    const headers = {};
    if (token) headers.Cookie = 'fa_session=' + token;
    if (bearer) headers.Authorization = 'Bearer ' + bearer;
    if (body !== undefined) headers['Content-Type'] = 'application/json';
    try {
      return await route(new Request('https://atlas.test' + path, { method, headers, body: body === undefined ? undefined : JSON.stringify(body) }), env, null, { docs, rules });
    } catch (e) {
      if (e instanceof Refusal) return Response.json({ error: e.code, message: e.message }, { status: e.status });
      throw e;
    }
  };
  return { docs, rules, env, call, dispatched };
}

test('files are only for roster people with View: strangers see the roster page, signed-out people go to sign in', async () => {
  const w = world();
  let r = await w.call('GET', '/index.html');
  assert.equal(r.status, 302);
  assert.match(r.headers.get('Location'), /^\/signin\?back=/);
  r = await w.call('GET', '/index.html', { token: 'tnew' });
  assert.equal(r.status, 403);
  assert.match(await r.text(), /Not on the atlas roster/);
  r = await w.call('GET', '/index.html', { token: 'tview' });
  assert.equal(r.status, 200);
  assert.equal(await r.text(), '<html>atlas</html>');
  assert.equal(r.headers.get('X-Robots-Tag'), 'noindex');
});

test('the address opens the website (HOME) for roster people; the classic page stays at /index.html', async () => {
  const w = world({ HOME: '/app/' });
  let r = await w.call('GET', '/');
  assert.equal(r.status, 302);
  assert.match(r.headers.get('Location'), /^\/signin\?back=/);
  r = await w.call('GET', '/', { token: 'tview' });
  assert.equal(r.status, 302);
  assert.equal(r.headers.get('Location'), '/app/');
  r = await w.call('GET', '/index.html', { token: 'tview' });
  assert.equal(r.status, 200);
  r = await world().call('GET', '/', { token: 'tview' });
  assert.equal(r.status, 200);
});

test('sign-in keeps a checked token in an HttpOnly cookie and refuses one tumult-api does not know', async () => {
  const w = world();
  let r = await w.call('POST', '/auth/session', { body: { token: 'nope' } });
  assert.equal(r.status, 401);
  r = await w.call('POST', '/auth/session', { body: { token: 'tcore' } });
  assert.equal(r.status, 200);
  assert.match(r.headers.get('Set-Cookie'), /fa_session=tcore; Path=\/; HttpOnly; Secure; SameSite=Lax/);
  r = await w.call('GET', '/auth/out');
  assert.match(r.headers.get('Set-Cookie'), /Max-Age=0/);
});

test('/api/me gives the atlas role and its steps', async () => {
  const w = world();
  const me = await (await w.call('GET', '/api/me', { token: 'tplan' })).json();
  assert.equal(me.atlasRole, 'plan');
  assert.ok(me.atlasSteps.includes('verdict') && !me.atlasSteps.includes('develop'));
  assert.equal(me.canEdit, true);
});

test('the database follows the roles: propose notes, plan decisions, only initiate enacts, strangers nothing', async () => {
  const w = world();
  let r = await w.call('PUT', '/api/db/notes/n1', { token: 'tprop', body: { data: { loop: 'L', text: 'hi', by: 'forged' } } });
  assert.equal(r.status, 200);
  assert.equal((await r.json()).data.by, 'u_prop', 'by is stamped by the server');
  r = await w.call('PUT', '/api/db/notes/n2', { token: 'tview', body: { data: { text: 'x' } } });
  assert.equal(r.status, 403);
  r = await w.call('PUT', '/api/db/decisions/d1', { token: 'tplan', body: { data: { step: 'develop', target: 'loop:x' } } });
  assert.equal(r.status, 403, 'plan may not enact');
  r = await w.call('PUT', '/api/db/decisions/d1', { token: 'tcore', body: { data: { step: 'develop', target: 'loop:x' } } });
  assert.equal(r.status, 200);
  r = await w.call('GET', '/api/db/notes', { token: 'tnew' });
  assert.equal(r.status, 403);
  const list = await (await w.call('GET', '/api/db/notes', { token: 'tview' })).json();
  assert.deepEqual(list.docs.map((d) => d.id), ['n1']);
});

test('update merges into an existing document and refuses a missing one; delete follows deleteIf', async () => {
  const w = world();
  await w.call('PUT', '/api/db/tasks/t1', { token: 'tprop', body: { data: { title: 'A', status: 'Open' } } });
  let r = await w.call('PATCH', '/api/db/tasks/t1', { token: 'tprop', body: { data: { note: 'more' } } });
  const kept = (await r.json()).data;
  assert.deepEqual([kept.title, kept.status, kept.note, kept.by], ['A', 'Open', 'more', 'u_prop']);
  r = await w.call('PATCH', '/api/db/tasks/none', { token: 'tprop', body: { data: { a: 1 } } });
  assert.equal(r.status, 400);
  r = await w.call('DELETE', '/api/db/tasks/t1', { token: 'tview' });
  assert.equal(r.status, 403);
  r = await w.call('DELETE', '/api/db/tasks/t1', { token: 'tplan' });
  assert.equal(r.status, 200);
});

test('queries: where, orderBy (missing last), limit', () => {
  const rows = [{ id: 'a', data: { n: 3, k: 'x' } }, { id: 'b', data: { n: 1, k: 'y' } }, { id: 'c', data: { k: 'x' } }, { id: 'd', data: { n: 2, k: 'x' } }];
  assert.deepEqual(runQuery(rows, { where: [['k', '==', 'x']], orderBy: ['n', 'desc'], limit: 2 }).map((d) => d.id), ['a', 'd']);
  assert.deepEqual(runQuery(rows, { orderBy: ['n', 'asc'] }).map((d) => d.id), ['b', 'd', 'a', 'c']);
  assert.deepEqual(runQuery(rows, { where: [['k', 'in', ['y']]] }).map((d) => d.id), ['b']);
});

test('the steward reads everything, writes runs and applied, and imports the claude.ai database', async () => {
  const w = world();
  let r = await w.call('POST', '/api/import', { bearer: 'steward-secret-long-enough', body: { rows: [{ path: 'notes/old', data: { text: 'from claude.ai', by: 'u_view' } }, { path: 'bad', data: {} }] } });
  assert.deepEqual(await r.json(), { ok: true, imported: 1 });
  r = await w.call('GET', '/api/db/notes/old', { token: 'tview' });
  assert.equal((await r.json()).data.text, 'from claude.ai');
  r = await w.call('PUT', '/api/db/applied/a1', { token: 'tcore', body: { data: { ok: true } } });
  assert.equal(r.status, 403, 'only the steward writes applied');
  r = await w.call('PUT', '/api/db/applied/a1', { bearer: 'steward-secret-long-enough', body: { data: { ok: true, msg: 'done' } } });
  assert.equal(r.status, 200);
  r = await w.call('POST', '/api/import', { token: 'tcore', body: { rows: [] } });
  assert.equal(r.status, 403);
  r = await w.call('GET', '/api/db/prefs/u_core', { bearer: 'wrong' });
  assert.equal(r.status, 401);
});

test('live runs: only initiate starts one; it is written at once, then dispatched to GitHub or queued', async () => {
  const w = world();
  let r = await w.call('POST', '/api/run', { token: 'tplan', body: { prompt: 'Build it' } });
  assert.equal(r.status, 403);
  r = await w.call('POST', '/api/run', { token: 'tcore', body: { prompt: '# Rework the Urchin\nmore', item: 'rw-urchin-1' } });
  const q = await r.json();
  assert.equal(r.status, 202);
  assert.ok(q.queued, 'no GITHUB_TOKEN: queued');
  const run = (await (await w.call('GET', '/api/db/runs/' + q.run, { token: 'tview' })).json()).data;
  assert.equal(run.stage, 'queued');
  assert.equal(run.title, 'Rework the Urchin');
  assert.equal(run.by, 'u_core');

  const calls = [];
  const realFetch = globalThis.fetch;
  globalThis.fetch = async (url, init) => { calls.push({ url: String(url), body: JSON.parse(init.body) }); return new Response(null, { status: 204 }); };
  try {
    const w2 = world({ GITHUB_TOKEN: 'gh' });
    r = await w2.call('POST', '/api/run', { token: 'tcore', body: { prompt: 'Build', item: 'x' } });
    const ok = await r.json();
    assert.equal(r.status, 200);
    assert.match(calls[0].url, /\/actions\/workflows\/atlas-live-run\.yml\/dispatches$/);
    assert.deepEqual(calls[0].body, { ref: 'bleeding-edge', inputs: { run: ok.run } });
    r = await w2.call('PATCH', '/api/db/runs/' + ok.run, { bearer: 'steward-secret-long-enough', body: { data: { stage: 'built', steps: { built: 'now' } } } });
    const kept = (await r.json()).data;
    assert.equal(kept.stage, 'built');
    assert.ok(kept.steps.pressed && kept.steps.built, 'steps merge');
    r = await w2.call('PATCH', '/api/db/runs/' + ok.run, { token: 'tcore', body: { data: { stage: 'ready' } } });
    assert.equal(r.status, 403, 'only the steward reports a run');
  } finally {
    globalThis.fetch = realFetch;
  }
});

test('the hub tells watchers of a document and of its collection, and keeps presence per room', async () => {
  const socks = [];
  const state = {
    acceptWebSocket(ws) { socks.push(ws); },
    getWebSockets() { return socks; },
  };
  const sock = () => {
    let att = null;
    const got = [];
    return { got, readyState: 1, serializeAttachment(a) { att = JSON.parse(JSON.stringify(a)); }, deserializeAttachment() { return att; }, send(t) { got.push(JSON.parse(t)); }, close() { this.readyState = 3; } };
  };
  const hub = new AtlasHub(state, {});
  const a = sock(), b = sock();
  for (const [s, id] of [[a, 'u_a'], [b, 'u_b']]) { socks.push(s); s.serializeAttachment({ user: { id, name: id }, peer: 'p' + id, watches: {}, rooms: { atlas: null } }); }
  await hub.webSocketMessage(a, JSON.stringify({ op: 'watch', wid: 1, path: 'notes' }));
  await hub.webSocketMessage(b, JSON.stringify({ op: 'watch', wid: 7, path: 'notes/n1' }));
  await hub.fetch(new Request('https://hub/changed', { method: 'POST', body: JSON.stringify({ path: 'notes/n1' }) }));
  assert.deepEqual(a.got.at(-1), { t: 'changed', wid: 1, path: 'notes/n1' });
  assert.deepEqual(b.got.at(-1), { t: 'changed', wid: 7, path: 'notes/n1' });
  await hub.webSocketMessage(a, JSON.stringify({ op: 'presence', room: 'atlas', state: { on: 'loop:x' } }));
  const peers = b.got.at(-1);
  assert.equal(peers.t, 'peers');
  assert.deepEqual(peers.peers.find((p) => p.by === 'u_a'), { peer: 'pu_a', by: 'u_a', state: { on: 'loop:x' } });
  await hub.webSocketMessage(a, JSON.stringify({ op: 'emit', room: 'atlas', topic: 'ping', data: { n: 1 } }));
  const ev = { t: 'event', room: 'atlas', topic: 'ping', data: { n: 1 }, peer: 'pu_a', by: 'u_a' };
  assert.deepEqual(b.got.at(-1), ev);
  assert.deepEqual(a.got.at(-1), ev, 'the sender hears its own moment');
  await hub.webSocketClose(a);
  assert.deepEqual(b.got.at(-1).peers.map((p) => p.by), ['u_b'], 'a closed page leaves the room');
});

test('the page provider serves the artifact database surface against the server (what the atlas pages call)', async () => {
  const w = world();
  const src = readFileSync(new URL('../../runtime/atlas-runtime.js', import.meta.url), 'utf8');
  const sockets = [];
  class FakeWS { constructor() { this.readyState = 0; sockets.push(this); setTimeout(() => { this.readyState = 1; this.onopen && this.onopen(); }, 0); } send() {} close() {} }
  const win = {};
  const fakeFetch = (path, init = {}) => {
    const headers = Object.assign({ Cookie: 'fa_session=tcore' }, init.headers || {});
    return route(new Request('https://atlas.test' + path, { method: init.method || 'GET', headers, body: init.body }), w.env, null, { docs: w.docs, rules: w.rules });
  };
  new Function('window', 'fetch', 'WebSocket', 'location', 'crypto', 'reportError', src)(
    win, fakeFetch, FakeWS, { origin: 'https://atlas.test', pathname: '/', search: '', hash: '', href: '' }, globalThis.crypto, (e) => { throw e; });
  assert.ok(win.__FROGLET_WEB__);
  const db = await win.claude.use('db');
  const user = await win.claude.use('user');
  assert.equal(await user.id(), 'u_core');
  assert.equal(await user.canEdit(), true);
  assert.deepEqual(await user.profiles(['u_view']), { u_view: { id: 'u_view', name: 'Nu_view', avatar: '' } });
  assert.throws(() => db.doc('notes'), TypeError, 'odd segments is a collection');
  const ref = await db.collection('notes').add({ loop: 'L', text: 'one' });
  await db.collection('notes').doc('zz').set({ loop: 'L', text: 'two' });
  const snap = await db.collection('notes').orderBy('text', 'desc').limit(1).get();
  assert.equal(snap.size, 1);
  assert.equal(snap.docs[0].data().text, 'two');
  const got = await ref.get();
  assert.equal(got.exists, true);
  assert.equal(got.data().by, 'u_core');
  const seen = [];
  const stop = db.collection('notes').onSnapshot((s) => seen.push(s.docChanges().map((c) => c.type + ':' + c.doc.id)));
  await new Promise((r) => setTimeout(r, 20));
  assert.equal(seen.length, 1);
  assert.equal(seen[0].length, 2);
  stop();
  assert.equal(await (await win.claude.use('nope')), null);
  const room = await win.claude.use('room');
  const changes = [];
  room.onPeers((c) => changes.push(c));
  await new Promise((r) => setTimeout(r, 5));
  const ws = sockets[0];
  ws.onmessage({ data: JSON.stringify({ t: 'hello', peer: 'me1' }) });
  ws.onmessage({ data: JSON.stringify({ t: 'peers', room: 'atlas', peers: [{ peer: 'me1', by: 'u_core', state: { on: 'x' } }, { peer: 'o1', by: 'u_view', state: null }] }) });
  assert.equal(room.peers().length, 2);
  const mine = room.peers().find((p) => p.sameTab);
  assert.ok(mine.isMe && mine.kind === 'viewer');
  assert.deepEqual(changes.at(-1).joined.map((p) => p.peer), ['me1', 'o1']);
  ws.onmessage({ data: JSON.stringify({ t: 'peers', room: 'atlas', peers: [{ peer: 'me1', by: 'u_core', state: { on: 'x' } }] }) });
  assert.deepEqual(changes.at(-1).left.map((p) => p.peer), ['o1']);
  assert.equal(changes.at(-1).peers[0], mine, 'an unchanged peer is the same object');
  const heard = [];
  room.on('ping', (m) => heard.push(m));
  ws.onmessage({ data: JSON.stringify({ t: 'event', room: 'atlas', topic: 'ping', data: { n: 1 }, peer: 'o1', by: 'u_view' }) });
  assert.deepEqual([heard[0].data, heard[0].isMe, heard[0].sameTab, heard[0].by], [{ n: 1 }, false, false, 'u_view']);
  await room.presence({ on: 'loop:y', gone: null });
  await assert.rejects(room.emit('Bad Topic'), (e) => e.code === 'invalid_argument');
  const g = await room.join('game-1');
  assert.equal(g.name, 'game-1');
  assert.equal(await room.canSendToClaudeSession(), 'off');
  const run = await win.claude.use('run');
  const res = await run.start({ prompt: 'Make it', item: 'x' });
  assert.ok(res.run && res.queued);
});
