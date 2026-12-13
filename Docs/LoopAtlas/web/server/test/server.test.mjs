// The atlas's own server (Docs/LoopAtlas/web/server) end to end, without Cloudflare: the Worker's route() with the
// store and the accounts in memory (accounts.js; no tumult-api since 2026-12-12), and the page provider
// (runtime/atlas-runtime.js) running in a fake window against it, so the calls the atlas pages make are tested here.
//   node --test Docs/LoopAtlas/web/server/test/
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { route, rulesOf } from '../src/index.js';
import { memoryDocs, runQuery, Refusal } from '../src/store.js';
import { AtlasHub } from '../src/hub.js';
import { PAGES } from '../src/analytics.js';
import { memoryAccounts, sha256, signInCosmicShore } from '../src/accounts.js';

const access = {
  default: 'none', guest: 'none',
  steps: { read: 'view', pass: 'view', prefs: 'view', idea: 'propose', note: 'propose', pin: 'propose', rework: 'propose', ask: 'propose',
    test: 'propose', signoff: 'propose', plan: 'plan', verdict: 'plan', decline: 'plan', drop: 'plan', develop: 'initiate', start: 'initiate',
    done: 'initiate', build: 'initiate', task: 'propose', 'task-delete': 'plan', jog: 'plan', triage: 'propose', teach: 'propose' },
  people: [
    { name: 'Core', role: 'initiate', ids: { froglet: 'u_core' } },
    { name: 'Pat', role: 'plan', ids: { froglet: 'u_plan' } },
    { name: 'Rae', role: 'propose', ids: { froglet: 'u_prop' } },
    { name: 'Vic', role: 'view', ids: { froglet: 'u_view' } },
  ],
};
// The site's files the sensitive-content test reads: the full build, and the guest-safe one under _guest/ (guest.py).
const SITE = {
  '/views/atlas.json': { views: [{ id: 'foryou' }, { id: 'team' }] },
  '/views/team/records.json': { 'approval:a1': { n: 'A change' }, 'P:Garrett': { n: 'Garrett' } },
  '/views/foryou/records.json': { 'fy:person/Garrett': { n: 'Garrett today' } },
  '/views/access.json': { people: [] },
  '/views/lenses/approval-queue.json': { values: {} },
  '/views/tasks-data.json': { tasks: [] },
  '/views/flows/f.json': { flow: 1 },
  '/views/onboarding/records.json': { 'learn:prisms': { n: 'Prisms' } },
  '/know/index.json': { rows: [['fy:person/Garrett']] },
  '/code/index.json': { files: 1 },
  '/app/js/core.js': { shell: 1 },
  '/_guest/views/atlas.json': { views: [{ id: 'onboarding' }] },
  '/_guest/views/onboarding/records.json': { 'learn:prisms': { n: 'Prisms' } },
  '/_guest/know/index.json': { rows: [] },
};
const TOKENS = { tcore: 'u_core', tplan: 'u_plan', tprop: 'u_prop', tview: 'u_view', tnew: 'u_new' };

/** Accounts for the people above, each signed in with the session token named in TOKENS. */
async function seedAccounts(accounts, tokens = TOKENS) {
  for (const [token, id] of Object.entries(tokens)) {
    if (!(await accounts.get(id))) await accounts.insert({ id, username: id.slice(2), name: id.slice(2), pass: null, cs: null, role: null, created_at: Date.now(), seen_at: Date.now() });
    await accounts.sessionPut(await sha256(token), id, Date.now() + 864e5);
  }
}

function world(extraEnv = {}, fetcher) {
  const docs = memoryDocs();
  const rules = rulesOf(access);
  const accounts = memoryAccounts();
  const seeded = seedAccounts(accounts);
  const dispatched = [];
  const env = {
    STEWARD_SECRET: 'steward-secret-long-enough',
    ASSETS: { async fetch(req) { const p = new URL(req.url).pathname; return p === '/index.html' || p === '/' ? new Response('<html>atlas</html>', { headers: { 'content-type': 'text/html' } }) : SITE[p] ? Response.json(SITE[p]) : new Response('nf', { status: 404 }); } },
    ...extraEnv,
  };
  const call = async (method, path, { token, bearer, body, cookie, ip, origin } = {}) => {
    const headers = {};
    if (origin) headers.Origin = origin;
    if (token) headers.Cookie = 'fa_session=' + token;
    if (cookie) headers.Cookie = (headers.Cookie ? headers.Cookie + '; ' : '') + cookie;
    if (ip) headers['CF-Connecting-IP'] = ip;
    if (bearer) headers.Authorization = 'Bearer ' + bearer;
    if (body !== undefined) headers['Content-Type'] = 'application/json';
    await seeded;
    try {
      return await route(new Request('https://atlas.test' + path, { method, headers, body: body === undefined ? undefined : JSON.stringify(body) }), env, null, { docs, rules, accounts, fetch: fetcher });
    } catch (e) {
      if (e instanceof Refusal) return Response.json({ error: e.code, message: e.message }, { status: e.status });
      throw e;
    }
  };
  return { docs, rules, env, call, dispatched, accounts };
}

test('files are only for roster people with View: strangers see the roster page, signed-out people go to sign in', async () => {
  const w = world();
  let r = await w.call('GET', '/index.html');
  assert.equal(r.status, 302);
  assert.match(r.headers.get('Location'), /^\/signin\?back=/);
  r = await w.call('GET', '/index.html', { token: 'tnew' });
  assert.equal(r.status, 403);
  assert.match(await r.text(), /Not on the atlas yet/);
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

const sessionOf = (r) => /fa_session=([A-Za-z0-9_-]+);/.exec(r.headers.get('Set-Cookie') || '')?.[1];

test('accounts are the atlas own: sign up, sign in, a session in an HttpOnly cookie, sign out ends it', async () => {
  const w = world();
  let r = await w.call('POST', '/auth/signup', { body: { username: 'Shom', name: 'Shombith', password: 'longer-than-8' } });
  assert.equal(r.status, 200);
  assert.match(r.headers.get('Set-Cookie'), /^fa_session=[A-Za-z0-9_-]{40,}; Path=\/; HttpOnly; Secure; SameSite=Lax; Max-Age=\d+/);
  const a = (await r.json()).user;
  assert.equal(a.username, 'shom');
  assert.equal(a.name, 'Shombith');
  assert.equal(a.role, null);
  assert.ok(!JSON.stringify([...w.accounts.accounts.values()]).includes('longer-than-8'), 'the password is kept only as a hash');
  // a new account is a Guest: it may ask who it is, and (default none here) reads nothing yet
  const me = await (await w.call('GET', '/api/me', { token: sessionOf(r) })).json();
  assert.equal(me.userId, a.id);
  assert.equal(me.roleName, 'Guest');
  assert.equal(me.member, false);
  assert.equal((await w.call('POST', '/auth/signup', { body: { username: 'shom', password: 'another-one' } })).status, 409);
  assert.equal((await w.call('POST', '/auth/signup', { body: { username: 'x', password: 'longer-than-8' } })).status, 400);
  assert.equal((await w.call('POST', '/auth/signup', { body: { username: 'okname', password: 'short' } })).status, 400);
  // sign in
  assert.equal((await w.call('POST', '/auth/signin', { body: { username: 'shom', password: 'wrong-password' } })).status, 401);
  r = await w.call('POST', '/auth/signin', { body: { username: 'SHOM', password: 'longer-than-8' } });
  assert.equal(r.status, 200);
  const token = sessionOf(r);
  assert.equal((await (await w.call('GET', '/api/me', { token })).json()).userId, a.id);
  // sign out ends the session itself, not only the cookie
  r = await w.call('GET', '/auth/out', { token });
  assert.match(r.headers.get('Set-Cookie'), /Max-Age=0/);
  assert.equal((await w.call('GET', '/api/me', { token })).status, 401);
  // eight wrong passwords lock the name for a while, even with the right one
  for (let i = 0; i < 8; i++) await w.call('POST', '/auth/signin', { body: { username: 'shom', password: 'wrong-' + i + '-pass' } });
  assert.equal((await w.call('POST', '/auth/signin', { body: { username: 'shom', password: 'longer-than-8' } })).status, 429);
});

test('the sign-in page posts to this Worker only; Cosmic Shore sign-in shows when the game project is set', async () => {
  const w = world();
  let page = await (await w.call('GET', '/signin')).text();
  assert.match(page, /send\('\/auth\/signin'/);
  assert.match(page, /send\('\/auth\/signup'/);
  assert.doesNotMatch(page, /tumult-api|workers\.dev/);
  assert.doesNotMatch(page, /Cosmic Shore account/);
  assert.doesNotMatch(page, /Look around as a guest/); // the door is closed unless ATLAS_GUEST opens it
  page = await (await world({ UGS_PROJECT_ID: '3030fd69-28ab-433f-b4bd-22b9b93c5118' }).call('GET', '/signin')).text();
  assert.match(page, /Cosmic Shore account/);
  assert.equal((await w.call('POST', '/auth/signin', { body: { cosmicshore: true, username: 'shom', password: 'longer-than-8' } })).status, 404);
});

test('Cosmic Shore sign-in asks Unity Player Authentication in each environment and keeps one account per player', async () => {
  const accounts = memoryAccounts();
  const env = { UGS_PROJECT_ID: '3030fd69-28ab-433f-b4bd-22b9b93c5118', UGS_ENVIRONMENT: 'production, development' };
  const asked = [];
  const fetcher = async (url, opt) => {
    asked.push({ url, env: opt.headers.UnityEnvironment, project: opt.headers.ProjectId });
    const b = JSON.parse(opt.body);
    return b.password === 'game-password' && opt.headers.UnityEnvironment === 'development' ? Response.json({ userId: 'ugs-123' }) : Response.json({}, { status: 401 });
  };
  let r = await signInCosmicShore(accounts, env, { username: 'Pilot', password: 'game-password' }, fetcher);
  assert.equal(r.account.cs, 'ugs-123');
  assert.equal(r.account.username, 'pilot');
  assert.deepEqual(asked.map((x) => x.env), ['production', 'development']);
  assert.ok(asked.every((x) => x.url === 'https://player-auth.services.api.unity.com/v1/authentication/usernamepassword/sign-in' && x.project === env.UGS_PROJECT_ID));
  const again = await signInCosmicShore(accounts, env, { username: 'pilot', password: 'game-password' }, fetcher);
  assert.equal(again.account.id, r.account.id);
  assert.equal(accounts.accounts.size, 1);
  r = await signInCosmicShore(accounts, env, { username: 'pilot', password: 'not-the-one' }, fetcher);
  assert.equal(r.status, 401);
  r = await signInCosmicShore(accounts, {}, { username: 'pilot', password: 'game-password' }, fetcher);
  assert.equal(r.status, 404);
});

test('Google sign-in: off until its keys are set; the state is checked; one atlas account per Google account, no email kept', async () => {
  // off: no button, and /auth/google goes back to the sign-in page
  let w = world();
  assert.doesNotMatch(await (await w.call('GET', '/signin')).text(), /Continue with Google/);
  assert.equal((await w.call('GET', '/auth/google')).headers.get('Location'), '/signin');
  // on
  const b64u = (o) => Buffer.from(JSON.stringify(o)).toString('base64url');
  const asked = [];
  let claims = { iss: 'https://accounts.google.com', aud: 'cid.apps.googleusercontent.com', sub: 'g-42', name: 'Shom B', email: 'someone@example.com', exp: Math.floor(Date.now() / 1000) + 600 };
  const env = { GOOGLE_CLIENT_ID: 'cid.apps.googleusercontent.com', GOOGLE_CLIENT_SECRET: 'google-secret' };
  w = world(env);
  const fetcher = async (url, opt) => {
    asked.push({ url, body: Object.fromEntries(new URLSearchParams(String(opt.body))) });
    return Response.json({ id_token: 'h.' + b64u(claims) + '.sig', access_token: 'x' });
  };
  const go = async (back = '/app/') => {
    const r = await w.call('GET', '/auth/google?back=' + encodeURIComponent(back));
    assert.equal(r.status, 302);
    const to = new URL(r.headers.get('Location'));
    assert.equal(to.origin + to.pathname, 'https://accounts.google.com/o/oauth2/v2/auth');
    assert.equal(to.searchParams.get('redirect_uri'), 'https://atlas.test/auth/google/callback');
    assert.equal(to.searchParams.get('scope'), 'openid profile');
    const cookie = /fa_oauth=[^;]+/.exec(r.headers.get('Set-Cookie'))[0];
    assert.match(r.headers.get('Set-Cookie'), /HttpOnly; Secure; SameSite=Lax; Max-Age=600/);
    return { state: to.searchParams.get('state'), cookie };
  };
  const back = (q, cookie) => route(new Request('https://atlas.test/auth/google/callback?' + new URLSearchParams(q), { headers: cookie ? { Cookie: cookie } : {} }), w.env, null, { docs: w.docs, rules: w.rules, accounts: w.accounts, fetch: fetcher });
  assert.match(await (await w.call('GET', '/signin')).text(), /Continue with Google/);
  let { state, cookie } = await go();
  // a wrong or missing state signs nobody in
  assert.equal((await back({ code: 'c1', state: 'f'.repeat(32) }, cookie)).status, 401);
  assert.equal((await back({ code: 'c1', state })).status, 401);
  let r = await back({ code: 'c1', state }, cookie);
  assert.equal(r.status, 302);
  assert.equal(r.headers.get('Location'), '/app/');
  assert.equal(asked.at(-1).url, 'https://oauth2.googleapis.com/token');
  assert.deepEqual(asked.at(-1).body, { code: 'c1', client_id: env.GOOGLE_CLIENT_ID, client_secret: 'google-secret', redirect_uri: 'https://atlas.test/auth/google/callback', grant_type: 'authorization_code' });
  const token = /fa_session=([A-Za-z0-9_-]+);/.exec(r.headers.get('Set-Cookie'))[1];
  const me = await (await w.call('GET', '/api/me', { token })).json();
  assert.equal(me.name, 'Shom B');
  assert.equal(me.roleName, 'Guest');
  assert.ok(!JSON.stringify([...w.accounts.accounts.values()]).includes('example.com'), 'no email is kept');
  // the same Google account comes back to the same atlas account
  ({ state, cookie } = await go());
  r = await back({ code: 'c2', state }, cookie);
  assert.equal((await (await w.call('GET', '/api/me', { token: /fa_session=([A-Za-z0-9_-]+);/.exec(r.headers.get('Set-Cookie'))[1] })).json()).userId, me.userId);
  // a token for another app, or an old one, is refused
  claims = { ...claims, aud: 'someone-else' };
  ({ state, cookie } = await go());
  assert.equal((await back({ code: 'c3', state }, cookie)).status, 401);
  claims = { ...claims, aud: env.GOOGLE_CLIENT_ID, exp: 1 };
  ({ state, cookie } = await go());
  assert.equal((await back({ code: 'c4', state }, cookie)).status, 401);
  // back never leaves the atlas
  ({ cookie } = await go('https://evil.example/'));
  assert.match(cookie, /\.%2F$/);
});

test('roles: a Frog gives them, the steward\'s secret makes the first Frog, and the last Frog stays one', async () => {
  const w = world({ ATLAS_GUEST: 'open' });
  const signup = async (username) => sessionOf(await w.call('POST', '/auth/signup', { body: { username, password: 'longer-than-8' } }));
  const ann = await signup('ann'), bob = await signup('bob');
  const idOf = async (token) => (await (await w.call('GET', '/api/me', { token })).json()).userId;
  // nobody but a Frog gives roles; a Guest sees no people
  assert.equal((await w.call('GET', '/api/people', { token: ann })).status, 403);
  assert.equal((await w.call('POST', '/api/people/x/role', { token: 'tplan', body: { role: 'plan' } })).status, 403);
  // the first Frog: the steward's secret, once, from an account
  assert.equal((await w.call('POST', '/api/claim-frog', { token: ann, body: { secret: 'nope' } })).status, 401);
  const g = 'fa_guest=' + /fa_guest=([0-9a-f]+)/.exec((await w.call('POST', '/auth/guest', { body: {} })).headers.get('Set-Cookie'))[1];
  assert.equal((await w.call('POST', '/api/claim-frog', { cookie: g, body: { secret: 'steward-secret-long-enough' } })).status, 403);
  let r = await w.call('POST', '/api/claim-frog', { token: ann, body: { secret: 'steward-secret-long-enough' } });
  assert.equal(r.status, 200);
  assert.equal((await r.json()).roleName, 'Frog');
  let me = await (await w.call('GET', '/api/me', { token: ann })).json();
  assert.equal(me.atlasRole, 'initiate');
  assert.equal(me.frog, true);
  assert.equal(me.member, true);
  // the Frog sees everyone and gives Bob Tadpole, then Froglet
  const people = await (await w.call('GET', '/api/people', { token: ann })).json();
  assert.equal(people.canAssign, true);
  assert.deepEqual(people.roles.map((x) => x.name), ['Guest', 'Tadpole', 'Froglet', 'Frog']);
  const bobId = await idOf(bob);
  assert.equal(people.people.find((p) => p.id === bobId).roleName, 'Guest');
  assert.equal((await w.call('POST', `/api/people/${bobId}/role`, { token: ann, body: { role: 'propose' } })).status, 200);
  me = await (await w.call('GET', '/api/me', { token: bob })).json();
  assert.equal(me.roleName, 'Tadpole');
  assert.equal(me.member, true);
  assert.equal(me.frog, false);
  assert.equal((await w.call('POST', `/api/people/${bobId}/role`, { token: bob, body: { role: 'initiate' } })).status, 403, 'a Tadpole gives no roles');
  assert.equal((await w.call('POST', `/api/people/${bobId}/role`, { token: ann, body: { role: 'king' } })).status, 400);
  // the only Frog cannot stop being one; with a second Frog, they can
  const annId = await idOf(ann);
  r = await w.call('POST', `/api/people/${annId}/role`, { token: ann, body: { role: 'plan' } });
  assert.equal(r.status, 409);
  assert.equal((await r.json()).error, 'last_frog');
  assert.equal((await w.call('POST', `/api/people/${bobId}/role`, { token: ann, body: { role: 'initiate' } })).status, 200);
  assert.equal((await w.call('POST', `/api/people/${annId}/role`, { token: bob, body: { role: null } })).status, 200);
  assert.equal((await (await w.call('GET', '/api/me', { token: ann })).json()).roleName, 'Guest');
  // the live line (chat, who is online) opens only from the atlas's own pages
  assert.equal((await w.call('GET', '/api/live', { token: bob, origin: 'https://evil.example' })).status, 403);
  assert.equal((await w.call('GET', '/api/live', { token: bob, origin: 'https://atlas.test' })).status, 503); // no hub bound here
});

test('the guest door: open lets anyone read and write nothing; a code asks for it; off and unset keep it closed', async () => {
  const pass = async (w) => /fa_guest=([0-9a-f]+)/.exec((await w.call('POST', '/auth/guest', { body: {} })).headers.get('Set-Cookie'))?.[1];
  // closed by default
  assert.equal((await world().call('POST', '/auth/guest', { body: {} })).status, 404);
  assert.equal((await world({ ATLAS_GUEST: 'off', ATLAS_GUEST_CODE: 'long-code' }).call('POST', '/auth/guest', { body: { code: 'long-code' } })).status, 404);
  // open: anyone with the link
  const w = world({ ATLAS_GUEST: 'open' });
  assert.match(await (await w.call('GET', '/signin')).text(), /Look around as a guest/);
  const r = await w.call('POST', '/auth/guest', { body: {} });
  assert.equal(r.status, 200);
  const cookies = r.headers.get('Set-Cookie');
  assert.match(cookies, /fa_guest=[0-9a-f]{64}; Path=\/; HttpOnly; Secure; SameSite=Lax/);
  assert.match(cookies, /fa_session=; .*Max-Age=0/); // a guest leaves any account it had
  const g = { cookie: 'fa_guest=' + (await pass(w)) };
  assert.equal((await w.call('GET', '/index.html', g)).status, 200);
  assert.equal((await w.call('GET', '/index.html', { cookie: 'fa_guest=forged' })).status, 302);
  const me = await (await w.call('GET', '/api/me', g)).json();
  assert.equal(me.userId, 'guest');
  assert.equal(me.atlasRole, 'view');
  assert.deepEqual(me.atlasSteps, ['read']);
  assert.equal(me.canEdit, false);
  await w.call('PUT', '/api/db/notes/n1', { token: 'tprop', body: { data: { on: 'x', text: 'hi' } } });
  assert.equal((await (await w.call('GET', '/api/db/notes/n1', g)).json()).data.text, 'hi'); // reads
  for (const [m, path, data] of [['PUT', '/api/db/notes/n2', { on: 'x', text: 'spam' }], ['PUT', '/api/db/passes/guest', { passed: {} }], ['PUT', '/api/db/prefs/guest', { views: [] }], ['DELETE', '/api/db/notes/n1']])
    assert.equal((await w.call(m, path, { ...g, body: data && { data } })).status, 403, m + ' ' + path); // writes nothing
  assert.equal((await w.call('POST', '/api/run', { ...g, body: { kind: 'build' } })).status, 403);
  // a signed-in person keeps their own role over the guest cookie
  assert.equal((await (await w.call('GET', '/api/me', { token: 'tcore', ...g })).json()).atlasRole, 'initiate');
  // a person off the roster is offered the door on the roster page, with their id still shown
  const denied = await (await w.call('GET', '/index.html', { token: 'tnew' })).text();
  assert.match(denied, /u_new/);
  assert.match(denied, /Look around as a guest/);
  // sign-out clears both
  assert.equal((await w.call('GET', '/auth/out', g)).headers.get('Set-Cookie').match(/Max-Age=0/g).length, 2);
  // a code: asked for, checked, and a new code turns old guests away
  const c = world({ ATLAS_GUEST: 'open', ATLAS_GUEST_CODE: 'first-code' });
  assert.match(await (await c.call('GET', '/signin')).text(), /placeholder="Guest code"/);
  assert.equal((await c.call('POST', '/auth/guest', { body: { code: 'wrong' } })).status, 401);
  const ok = await c.call('POST', '/auth/guest', { body: { code: 'first-code' } });
  assert.equal(ok.status, 200);
  const old = { cookie: 'fa_guest=' + /fa_guest=([0-9a-f]+)/.exec(ok.headers.get('Set-Cookie'))[1] };
  assert.equal((await c.call('GET', '/index.html', old)).status, 200);
  assert.equal((await c.call('GET', '/index.html', g)).status, 302); // the open door's pass does not open the coded one
  c.env.ATLAS_GUEST_CODE = 'second-code';
  assert.equal((await c.call('GET', '/index.html', old)).status, 302);
});

test('sensitive content is for members, Tadpole and up (Shombith, 2026-12-12): Guests get only Onboarding, no tasks or calls', async () => {
  const w = world({ ATLAS_GUEST: 'open' });
  const g = 'fa_guest=' + /fa_guest=([0-9a-f]+)/.exec((await w.call('POST', '/auth/guest', { body: {} })).headers.get('Set-Cookie'))[1];
  const below = [{ token: 'tview' }, { cookie: g }];
  const json = async (path, who) => { const r = await w.call('GET', path, who); return [r.status, r.status === 200 ? await r.json() : null]; };
  for (const who of below) {
    const label = JSON.stringify(who);
    // Garrett 2026-12-12: guests see only Onboarding for now; Tadpoles and up see everything
    assert.deepEqual((await json('/views/atlas.json', who))[1].views.map((v) => v.id), ['onboarding'], label);
    assert.deepEqual(Object.keys((await json('/views/onboarding/records.json', who))[1]), ['learn:prisms'], label);
    for (const f of ['/views/team/records.json', '/views/flows/f.json', '/code/index.json', '/views/foryou/records.json', '/views/access.json', '/views/lenses/approval-queue.json', '/views/tasks-data.json'])
      assert.equal((await json(f, who))[0], 404, label + ' ' + f);
    assert.deepEqual((await json('/know/index.json', who))[1].rows, [], label);
    assert.equal((await json('/app/js/core.js', who))[0], 200, label); // the page shell
  }
  // a Tadpole and up reads the full build
  for (const t of ['tprop', 'tplan', 'tcore']) {
    assert.deepEqual((await json('/views/atlas.json', { token: t }))[1].views.map((v) => v.id), ['foryou', 'team'], t);
    for (const f of ['/views/foryou/records.json', '/views/access.json', '/views/tasks-data.json', '/views/team/records.json', '/views/flows/f.json', '/code/index.json'])
      assert.equal((await json(f, { token: t }))[0], 200, t + ' ' + f);
  }
  assert.match((await w.call('GET', '/views/atlas.json', { token: 'tcore' })).headers.get('Vary'), /Cookie/);
  // the Tasks page's collections and the call notes: written as before, read by members only
  assert.equal((await w.call('PUT', '/api/db/tasks/t1', { token: 'tprop', body: { data: { title: 'A', status: 'Open' } } })).status, 200);
  assert.equal((await w.call('PUT', '/api/db/calls/c1', { token: 'tprop', body: { data: { date: '2026-12-11', lines: [] } } })).status, 200);
  for (const c of ['tasks', 'taskcomments', 'calls', 'triage', 'taskmeta']) {
    for (const who of below) {
      const r = await w.call('GET', '/api/db/' + c, who);
      assert.ok(r.status === 403 || (await r.json()).docs.length === 0, c + ' ' + JSON.stringify(who));
    }
    assert.equal((await w.call('GET', '/api/db/' + c, { token: 'tprop' })).status, 200, c);
  }
  assert.equal((await (await w.call('GET', '/api/db/tasks/t1', { token: 'tview' })).json()).exists, false);
  assert.equal((await (await w.call('GET', '/api/db/tasks/t1', { token: 'tcore' })).json()).data.title, 'A');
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

test('Dynamic learns from the team: Tadpoles and up keep their own votes, everyone they let read sums them (FORMS.md)', async () => {
  const w = world();
  const v = { 'fleet|vessel|few|linked|pictures': { branch: [2.25, 20434], bogus: [5, 1] }, ['x'.repeat(200)]: { grid: [1, 1] } };
  let r = await w.call('PUT', '/api/db/viewvotes/u_prop', { token: 'tprop', body: { data: { v } } });
  assert.equal(r.status, 200);
  const kept = (await r.json()).data.v;
  assert.deepEqual(kept, { 'fleet|vessel|few|linked|pictures': { branch: [2.25, 20434] } }, 'known forms only, situations bounded');
  r = await w.call('PUT', '/api/db/viewvotes/u_core', { token: 'tprop', body: { data: { v } } });
  assert.equal(r.status, 403, 'only your own votes');
  r = await w.call('PUT', '/api/db/viewvotes/u_view', { token: 'tview', body: { data: { v } } });
  assert.equal(r.status, 403, 'a Guest learns in the browser only');
  const list = await (await w.call('GET', '/api/db/viewvotes', { token: 'tview' })).json();
  assert.deepEqual(list.docs.map((d) => d.id), ['u_prop']);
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
  // a guest-door visitor is seen in the room but sends no moments and no presence state
  const g = sock();
  socks.push(g);
  g.serializeAttachment({ user: { id: 'guest', name: 'Guest', visitor: true }, peer: 'pg', watches: {}, rooms: { atlas: null } });
  await hub.webSocketMessage(g, JSON.stringify({ op: 'presence', room: 'atlas', state: { on: 'loop:x', say: 'hello' } }));
  assert.deepEqual(b.got.at(-1).peers.find((p) => p.by === 'guest'), { peer: 'pg', by: 'guest', state: null });
  const before = b.got.length;
  await hub.webSocketMessage(g, JSON.stringify({ op: 'emit', room: 'atlas', topic: 'spam', data: { n: 1 } }));
  assert.equal(b.got.length, before);
});

test('the chat: members talk in its rooms, it is kept, and members see who is online (Guests neither)', async () => {
  const socks = [];
  const kept = new Map();
  const state = {
    acceptWebSocket(ws) { socks.push(ws); },
    getWebSockets() { return socks; },
    storage: { get: async (k) => kept.get(k), put: async (k, v) => void kept.set(k, JSON.parse(JSON.stringify(v))) },
  };
  const sock = (user) => {
    let att = null;
    const got = [];
    const s = { got, readyState: 1, serializeAttachment(a) { att = JSON.parse(JSON.stringify(a)); }, deserializeAttachment() { return att; }, send(t) { got.push(JSON.parse(t)); }, close() { this.readyState = 3; } };
    s.serializeAttachment({ user, peer: 'p' + user.id, watches: {}, rooms: { atlas: null } });
    socks.push(s);
    return s;
  };
  const hub = new AtlasHub(state, {});
  const ann = sock({ id: 'a1', name: 'Ann', member: true, role: 'Frog' });
  const bob = sock({ id: 'b1', name: 'Bob', member: true, role: 'Tadpole' });
  const vic = sock({ id: 'v1', name: 'Vic', member: false, role: 'Guest' });
  const guest = sock({ id: 'guest', name: 'Guest', visitor: true, member: false, role: 'Guest' });
  await hub.webSocketMessage(ann, JSON.stringify({ op: 'chat', room: 'general', text: '  hello\u0007 team  ' }));
  const msg = bob.got.at(-1);
  assert.equal(msg.t, 'chat');
  assert.equal(msg.room, 'general');
  assert.deepEqual({ by: msg.msg.by, name: msg.msg.name, role: msg.msg.role, text: msg.msg.text }, { by: 'a1', name: 'Ann', role: 'Frog', text: 'hello team' });
  assert.equal(ann.got.at(-1).t, 'chat', 'the sender sees it too');
  assert.ok(!vic.got.some((m) => m.t === 'chat') && !guest.got.some((m) => m.t === 'chat'), 'a Guest hears no chat');
  await hub.webSocketMessage(vic, JSON.stringify({ op: 'chat', room: 'general', text: 'let me in' }));
  assert.equal(vic.got.at(-1).code, 'permission_denied');
  await hub.webSocketMessage(bob, JSON.stringify({ op: 'chat', room: 'nowhere', text: 'lost' }));
  await hub.webSocketMessage(bob, JSON.stringify({ op: 'chat', room: 'ideas', text: 'x'.repeat(5000) }));
  assert.equal(bob.got.at(-1).msg.text.length, 2000);
  const hist = await (await hub.fetch(new Request('https://hub/chat?room=general'))).json();
  assert.deepEqual(hist.rooms, ['general', 'ideas', 'builds']);
  assert.deepEqual(hist.messages.map((m) => m.text), ['hello team']);
  for (let i = 0; i < 310; i++) await hub.webSocketMessage(ann, JSON.stringify({ op: 'chat', room: 'builds', text: 'm' + i }));
  const builds = (await (await hub.fetch(new Request('https://hub/chat?room=builds'))).json()).messages;
  assert.equal(builds.length, 300);
  assert.equal(builds.at(-1).text, 'm309');
  // who is online: everyone signed in (not the guest door), told to members when someone goes
  const online = (await (await hub.fetch(new Request('https://hub/online'))).json()).online;
  assert.deepEqual(online.map((o) => o.name).sort(), ['Ann', 'Bob', 'Vic']);
  bob.readyState = 3;
  await hub.webSocketClose(bob);
  const told = ann.got.filter((m) => m.t === 'online').at(-1);
  assert.deepEqual(told.online.map((o) => o.name).sort(), ['Ann', 'Vic']);
  assert.ok(!vic.got.some((m) => m.t === 'online'), 'the list goes to members only');
});

test('the page provider serves the artifact database surface against the server (what the atlas pages call)', async () => {
  const w = world();
  await w.call('GET', '/api/health'); // the accounts are in
  const src = readFileSync(new URL('../../runtime/atlas-runtime.js', import.meta.url), 'utf8');
  const sockets = [];
  class FakeWS { constructor() { this.readyState = 0; sockets.push(this); setTimeout(() => { this.readyState = 1; this.onopen && this.onopen(); }, 0); } send() {} close() {} }
  const win = {};
  const fakeFetch = (path, init = {}) => {
    const headers = Object.assign({ Cookie: 'fa_session=tcore' }, init.headers || {});
    return route(new Request('https://atlas.test' + path, { method: init.method || 'GET', headers, body: init.body }), w.env, null, { docs: w.docs, rules: w.rules, accounts: w.accounts });
  };
  new Function('window', 'fetch', 'WebSocket', 'location', 'crypto', 'reportError', src)(
    win, fakeFetch, FakeWS, { origin: 'https://atlas.test', pathname: '/', search: '', hash: '', href: '' }, globalThis.crypto, (e) => { throw e; });
  assert.ok(win.__FROGLET_WEB__);
  const db = await win.claude.use('db');
  const user = await win.claude.use('user');
  assert.equal(await user.id(), 'u_core');
  assert.equal(await user.canEdit(), true);
  assert.deepEqual(await user.profiles(['u_view']), { u_view: { id: 'u_view', name: 'view', avatar: '' } });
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

test('Froglet Analytics: Froglets and Frogs read the VM through the Worker, with its key, totals only', async () => {
  const seen = [];
  const vm = async (url, opt) => {
    seen.push({ url: String(url), auth: opt.headers.Authorization });
    if (String(url).includes('/v1/errors')) return new Response(JSON.stringify({ error: 'boom' }), { status: 500 });
    return Response.json({ page: new URL(url).pathname, q: Object.fromEntries(new URL(url).searchParams) });
  };
  const on = { ANALYTICS_URL: 'https://vm.test/', ANALYTICS_READ_KEY: 'read-key-xyz' };
  const w = world(on, vm);
  // anyone on the roster may ask whether it is on; only Froglets and Frogs see numbers
  assert.deepEqual(await (await w.call('GET', '/api/analytics', { token: 'tview' })).json(), { on: true, mayRead: false });
  assert.deepEqual(await (await w.call('GET', '/api/analytics', { token: 'tplan' })).json(), { on: true, mayRead: true });
  for (const t of ['tview', 'tprop']) assert.equal((await w.call('GET', '/api/analytics/instrumentation', { token: t })).status, 403, t);
  assert.equal(seen.length, 0);
  let r = await w.call('GET', '/api/analytics/instrumentation?build=web&secret=x&days=' + 'x'.repeat(90), { token: 'tplan' });
  assert.equal(r.status, 200);
  const body = await r.json();
  assert.equal(body.page, '/v1/instrumentation');
  assert.deepEqual(body.q, { build: 'web' }); // only the read pages' parameters, and short ones
  assert.equal(seen[0].auth, 'Bearer read-key-xyz');
  assert.equal(seen[0].url.startsWith('https://vm.test/v1/instrumentation'), true);
  assert.equal(JSON.stringify(body).includes('read-key-xyz'), false);
  r = await w.call('GET', '/api/analytics/live?minutes=10&build=editor', { token: 'tcore' });
  assert.deepEqual((await r.json()).q, { minutes: '10', build: 'editor' });
  // player profiles, the schema and SQL are never reachable from the atlas
  for (const p of ['people', 'person', 'segments', 'schema', 'query', 'ask']) {
    assert.equal(PAGES.has(p), false, p);
    assert.equal((await w.call('GET', '/api/analytics/' + p, { token: 'tcore' })).status, 404, p);
  }
  assert.equal(seen.some((s) => /people|person|segments|schema|query/.test(s.url)), false);
  // the VM's own refusals come back as errors, a key problem as 502 (never as the atlas's own 401)
  assert.equal((await w.call('GET', '/api/analytics/errors', { token: 'tplan' })).status, 500);
  const refusing = world(on, async () => new Response(JSON.stringify({ error: 'bad key' }), { status: 401 }));
  assert.equal((await refusing.call('GET', '/api/analytics/health', { token: 'tplan' })).status, 502);
  const down = world(on, async () => { throw new Error('down'); });
  assert.equal((await down.call('GET', '/api/analytics/health', { token: 'tplan' })).status, 502);
  // without the key it says so, and asks nobody
  const off = world({}, vm);
  assert.deepEqual(await (await off.call('GET', '/api/analytics', { token: 'tplan' })).json(), { on: false, mayRead: true });
  assert.equal((await off.call('GET', '/api/analytics/health', { token: 'tplan' })).status, 503);
  // signed-out people never reach it
  assert.notEqual((await w.call('GET', '/api/analytics/health')).status, 200);
});
