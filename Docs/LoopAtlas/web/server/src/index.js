/* ============================================================================
   FROGLET ATLAS SERVER — THE WORKER (froglet-atlas). Docs/LoopAtlas/web/PORT.md
   The whole atlas on our own servers, with none of the artifact's limits: every page, view, picture, model and the
   Code Atlas as plain files (the build `froglet_atlas build --web`), its database, live updates and presence, and
   live runs the server starts itself.

     /signin, /auth/signin, /auth/signup, /auth/out   the atlas's own Froglet accounts (accounts.js, auth.js, pages.js):
     /auth/google, /auth/google/callback              sign in with Google, when GOOGLE_CLIENT_ID and _SECRET are set:
                                                      a username and password, or the Cosmic Shore account
     /auth/guest                                      the guest door: read only, when ATLAS_GUEST opens it (auth.js)
     /api/me                                          who I am, my role (Guest, Tadpole, Froglet, Frog) and its steps
     /api/profiles?ids=a,b                            names
     /api/people, /api/people/<id>/role               everyone and who is online; a Frog gives roles
     /api/claim-frog                                  the first Frog, with the steward's secret (PORT.md)
     /api/chat?room=<room>                            the chat room's recent messages (members; hub.js)
     /api/db/<path>                                   the atlas database (store.js; rules: ../../atlas-rules.js)
     /api/live                                        WebSocket: changes, rooms, presence, moments (hub.js)
     /api/run                                         start a live run (run.js)
     /api/import                                      the steward loads the claude.ai map's database once
     /api/find, /api/define/<w>, /api/node/<id>       the dictionary: search, glossary, one record (know.js, web/KNOW.md)
     /mcp                                             the same lookups as MCP tools, for Claude Code and Amoebius (mcp.js)
     /api/analytics, /api/analytics/<page>            Froglet Analytics' read pages, Froglets and Frogs (analytics.js)
     /api/health                                      is it up
     everything else                                  the atlas's files; below Tadpole only the page shell and _guest/ (Onboarding)

   Files go through this Worker first (run_worker_first), so nothing of the studio's is public, even by URL.
   ========================================================================== */
import { atlasRules } from '../../atlas-rules.js';
import ACCESS from '../access.json' with { type: 'json' };
import { authenticate, cookieOf, guestMode, guestPass, same, sessionCookie, clearCookie, guestCookie, clearGuestCookie } from './auth.js';
import { d1Accounts, memoryAccounts, signUp, signIn, signInCosmicShore, googleOn, googleStart, signInGoogle, newSession, endSession, publicAccount, setRole } from './accounts.js';
import { d1Docs, memoryDocs, getDoc, setDoc, deleteDoc, listDocs, importDocs, refuse, Refusal } from './store.js';
import { startRun } from './run.js';
import { knowRoute } from './know.js';
import { mcpRoute } from './mcp.js';
import { analyticsRoute } from './analytics.js';
import { signinPage, deniedPage, safeBack } from './pages.js';
export { AtlasHub } from './hub.js';

export const VERSION = '1.0.0';
let RULES = null;
let MEMORY = null;
let MEMORY_ACCOUNTS = null;
export const ROLE_NAMES = { view: 'Guest', propose: 'Tadpole', plan: 'Froglet', initiate: 'Frog' };

/** The atlas's rules, with the steward reading everything (it exports the database for the daily run). */
export function rulesOf(access = ACCESS) {
  const r = atlasRules({ access, refuse });
  return {
    ...r,
    ruleFor(path, kind, user, env) {
      const rule = r.ruleFor(path, kind, user, env);
      return user && user.steward ? { ...rule, read: true } : rule;
    },
    mayRead: (env, user) => !!(user && user.steward) || r.mayRead(env, user),
  };
}

const json = (body, status = 200, headers = {}) =>
  new Response(JSON.stringify(body), { status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', ...headers } });
const html = (text, status = 200, headers = {}) =>
  new Response(text, { status, headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store', ...headers } });

function docsOf(env) {
  if (env.DB) return d1Docs(env.DB);
  return (MEMORY ||= memoryDocs()); // `wrangler dev` without a database, and the tests
}
function accountsOf(env) {
  if (env.DB) return d1Accounts(env.DB);
  return (MEMORY_ACCOUNTS ||= memoryAccounts());
}
function hubOf(env) {
  return env.HUB ? env.HUB.get(env.HUB.idFromName('atlas')) : null;
}
async function changed(env, ctx, path) {
  const hub = hubOf(env);
  if (!hub) return;
  const p = hub.fetch(new Request('https://hub/changed', { method: 'POST', body: JSON.stringify({ path }) }));
  if (ctx && ctx.waitUntil) ctx.waitUntil(p);
  else await p;
}
/* PORT.md "Sensitive content" (Garrett 2026-12-11; Shombith 2026-12-12: a Guest reads the onboarding atlas, a Tadpole
   everything): a Guest's views and dictionary come from the guest-safe build the site carries in _guest/
   (froglet_atlas build --web; guest.py): no For you, no roster, no approval queues or hand-offs, no Tasks snapshot.
   Members, the steward and the agents' reader token read the full build. */
const GUEST_ASSETS = new WeakMap();
function guestSafe(env) {
  if (!env.ASSETS) return env;
  let a = GUEST_ASSETS.get(env.ASSETS);
  if (!a) {
    const full = env.ASSETS;
    a = { fetch: (req) => { const u = new URL(req.url); u.pathname = '/_guest' + u.pathname; return full.fetch(new Request(u, req)); } };
    GUEST_ASSETS.set(full, a);
  }
  return { ...env, ASSETS: a };
}
// Below Tadpole only the page shell comes from the full site; every other file (views, dictionary, code atlas, labs,
// pictures, the other pages) comes from _guest/, which holds only Onboarding (Garrett 2026-12-12: "the guests are only
// going to see onboarding for now ... tadpoles or higher permission level should get access"; guest.py WEB_GUEST_VIEWS).
const GUEST_SHELL = /^\/(|index\.html|start\.js|atlas-runtime\.js|icons(-\d+)?\.json|app\/.*)$/;
const fullFor = (env, user, rules) => !!(user && (user.steward || user.reader || rules.isMember(env, user)));
const isFrog = (env, user, rules) => !!(user && !user.guest && !user.steward && !user.reader && rules.roleOf(env, user) === 'initiate');
// What the sign-in page shows before anyone is signed in: art only, never data.
const PUBLIC_ART = /^\/app\/assets\/(scene\.webp|froglet-logo\.svg|sea\/[0-4]\.webp|scenes\/\d{1,2}\.webp)$/;
async function hubJson(env, path) {
  const hub = hubOf(env);
  if (!hub) return null;
  try {
    const r = await hub.fetch(new Request('https://hub' + path));
    return r.ok ? await r.json() : null;
  } catch (e) {
    return null;
  }
}
function signedIn(token, body) {
  return json({ ok: true, ...body }, 200, { 'Set-Cookie': sessionCookie(token) });
}

async function bodyOf(request) {
  try {
    return await request.json();
  } catch (e) {
    return {};
  }
}

export async function route(request, env, ctx, deps = {}) {
  const url = new URL(request.url);
  const path = url.pathname;
  const m = request.method;
  const rules = deps.rules || (RULES ||= rulesOf());
  const docs = deps.docs || docsOf(env);
  const store = deps.accounts || accountsOf(env);

  if (path === '/api/health') return json({ ok: true, version: VERSION, store: !!env.DB, hub: !!env.HUB, runs: !!env.GITHUB_TOKEN });

  /* ───── sign-in ───── */
  if (path === '/signin') return html(signinPage(env, safeBack(url.searchParams.get('back')), guestMode(env)));
  /* ───── Google (Shombith, 2026-12-12: "Let google login be there"); the state rides in a short cookie ───── */
  if (path === '/auth/google' && m === 'GET') {
    if (!googleOn(env)) return new Response(null, { status: 302, headers: { Location: '/signin' } });
    const state = Array.from(crypto.getRandomValues(new Uint8Array(16)), (b) => b.toString(16).padStart(2, '0')).join('');
    const back = safeBack(url.searchParams.get('back'));
    const headers = new Headers({ Location: googleStart(env, url.origin + '/auth/google/callback', state), 'Cache-Control': 'no-store' });
    headers.append('Set-Cookie', `fa_oauth=${state}.${encodeURIComponent(back)}; Path=/auth/google; HttpOnly; Secure; SameSite=Lax; Max-Age=600`);
    return new Response(null, { status: 302, headers });
  }
  if (path === '/auth/google/callback' && m === 'GET') {
    const kept = /(?:^|;\s*)fa_oauth=([0-9a-f]{32})\.([^;]*)/.exec(request.headers.get('Cookie') || '');
    const back = kept ? safeBack(decodeURIComponent(kept[2])) : '/';
    const fail = (msg) => html(signinPage(env, back, guestMode(env), msg), 401);
    if (!kept || !same(String(url.searchParams.get('state') || ''), kept[1])) return fail('That Google sign-in timed out. Try again.');
    if (url.searchParams.get('error')) return fail('Google sign-in was cancelled.');
    const r = await signInGoogle(store, env, { code: url.searchParams.get('code'), redirect: url.origin + '/auth/google/callback' }, deps.fetch || fetch);
    if (!r.account) return fail(r.message);
    const headers = new Headers({ Location: back, 'Cache-Control': 'no-store' });
    headers.append('Set-Cookie', sessionCookie(await newSession(store, r.account.id)));
    headers.append('Set-Cookie', 'fa_oauth=; Path=/auth/google; HttpOnly; Secure; SameSite=Lax; Max-Age=0');
    headers.append('Set-Cookie', clearGuestCookie());
    return new Response(null, { status: 302, headers });
  }
  if (path === '/auth/signup' && m === 'POST') {
    const r = await signUp(store, await bodyOf(request));
    if (!r.account) return json({ error: r.error, message: r.message }, r.status);
    return signedIn(await newSession(store, r.account.id), { user: publicAccount(r.account) });
  }
  if (path === '/auth/signin' && m === 'POST') {
    const b = await bodyOf(request);
    const r = b.cosmicshore ? await signInCosmicShore(store, env, b) : await signIn(store, b);
    if (!r.account) return json({ error: r.error, message: r.message }, r.status);
    return signedIn(await newSession(store, r.account.id), { user: publicAccount(r.account) });
  }
  if (PUBLIC_ART.test(path) && m === 'GET' && env.ASSETS) return env.ASSETS.fetch(request);
  if (path === '/auth/guest' && m === 'POST') {
    const mode = guestMode(env);
    if (!mode) return json({ error: 'not_offered', message: 'The atlas has no guest door.' }, 404);
    if (mode === 'code' && !same(String((await bodyOf(request)).code || ''), env.ATLAS_GUEST_CODE)) {
      await new Promise((r) => setTimeout(r, 400)); // a guessed code costs time
      return json({ error: 'wrong_code', message: "That guest code isn't right." }, 401);
    }
    const headers = new Headers({ 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' });
    headers.append('Set-Cookie', guestCookie(await guestPass(env)));
    headers.append('Set-Cookie', clearCookie()); // a guest leaves any account it was signed in with (it reads first)
    return new Response(JSON.stringify({ ok: true }), { headers });
  }
  if (path === '/auth/out') {
    await endSession(store, cookieOf(request));
    const headers = new Headers({ Location: '/signin' });
    headers.append('Set-Cookie', clearCookie());
    headers.append('Set-Cookie', clearGuestCookie());
    return new Response(null, { status: 303, headers });
  }

  const user = await authenticate(request, env, store);

  /* ───── the dictionary for agents: a read-only token opens the lookups and nothing else ───── */
  if (user && user.reader && !(path === '/mcp' || /^\/api\/(find|define\/|node\/|know$)/.test(path)))
    return json({ error: 'permission-denied', message: 'the reader token opens the dictionary only' }, 403);
  if (path === '/mcp') {
    if (!user) return json({ jsonrpc: '2.0', id: null, error: { code: -32001, message: 'unauthenticated: send Authorization: Bearer <token>' } }, 401);
    if (!user.reader && !rules.mayRead(env, user)) return json({ jsonrpc: '2.0', id: null, error: { code: -32003, message: 'not on the atlas roster' } }, 403);
    return mcpRoute(request, fullFor(env, user, rules) ? env : guestSafe(env));
  }

  /* ───── the API ───── */
  if (path.startsWith('/api/')) {
    if (path === '/api/me') {
      if (!user) return json({ error: 'unauthenticated' }, 401);
      const me = rules.me(env, user);
      return json({ userId: user.userId, name: user.name, username: user.username || '', guest: !!user.guest, steward: !!user.steward, ...me,
        roleName: ROLE_NAMES[me.atlasRole] || 'Guest', member: rules.isMember(env, user), frog: isFrog(env, user, rules), canEdit: rules.may(env, user, 'plan') });
    }
    if (!user) return json({ error: 'unauthenticated' }, 401);
    // before the roster check: an account off the roster can still be one of the first Frogs
    if (path === '/api/claim-frog' && m === 'POST') {
      // The first Frog: whoever holds the steward's secret (the GitHub environment's ATLAS_STEWARD_SECRET) says so once.
      if (user.guest || user.steward || user.reader) return json({ error: 'permission-denied', message: 'sign in with an account first' }, 403);
      if (!env.STEWARD_SECRET || !same(String((await bodyOf(request)).secret || ''), env.STEWARD_SECRET)) {
        await new Promise((r) => setTimeout(r, 400));
        return json({ error: 'wrong_secret', message: "That isn't the steward's secret." }, 401);
      }
      await store.update(user.userId, { role: 'initiate', role_by: user.userId, role_at: Date.now() });
      return json({ ok: true, role: 'initiate', roleName: ROLE_NAMES.initiate });
    }
    if (!user.reader && !rules.mayRead(env, user)) return json({ error: 'permission-denied', message: 'not on the atlas roster' }, 403);

    const k = await knowRoute(url, fullFor(env, user, rules) ? env : guestSafe(env));
    if (k) return json(k[1], k[0]);
    // Froglet Analytics, read through this Worker with its own key: the studio's numbers are for Froglets and Frogs
    if (path.startsWith('/api/analytics') && m === 'GET') {
      const an = await analyticsRoute(url, env, !user.guest && !user.reader && rules.may(env, user, 'plan'), deps.fetch || fetch);
      if (an) return an;
    }
    if (path === '/api/profiles') {
      const ids = (url.searchParams.get('ids') || '').split(',').filter((x) => /^[A-Za-z0-9_-]{1,64}$/.test(x)).slice(0, 100);
      const profiles = {};
      for (const id of ids) {
        const a = await store.get(id);
        if (a) profiles[id] = { name: a.name };
      }
      return json({ profiles });
    }

    /* ───── people and roles (Shombith, 2026-12-12: "only 4 frogs as of now and they can assign roles") ───── */
    if (path === '/api/people' && m === 'GET') {
      if (!fullFor(env, user, rules)) return json({ error: 'permission-denied', message: 'people are for Tadpoles and up' }, 403);
      const online = new Set(((await hubJson(env, '/online')) || { online: [] }).online.map((o) => o.id));
      const people = (await store.list()).map((a) => {
        const p = publicAccount(a);
        const role = rules.roleOf(env, { userId: a.id, role: p.role });
        return { ...p, role, roleName: ROLE_NAMES[role] || 'Guest', online: online.has(a.id) };
      });
      return json({ people, roles: Object.entries(ROLE_NAMES).map(([id, name]) => ({ id, name })), canAssign: isFrog(env, user, rules) });
    }
    const roleOfPerson = path.match(/^\/api\/people\/([A-Za-z0-9_-]{1,64})\/role$/);
    if (roleOfPerson && m === 'POST') {
      if (!isFrog(env, user, rules)) return json({ error: 'permission-denied', message: 'only a Frog gives roles' }, 403);
      const { role } = await bodyOf(request);
      const r = await setRole(store, user, roleOfPerson[1], role === 'view' || !role ? null : role);
      if (!r.account) return json({ error: r.error, message: r.message }, r.status);
      return json({ ok: true, person: publicAccount(r.account) });
    }
    if (path === '/api/chat' && m === 'GET') {
      if (!fullFor(env, user, rules)) return json({ error: 'permission-denied', message: 'the chat is for Tadpoles and up' }, 403);
      const room = /^[a-z0-9-]{1,30}$/.test(url.searchParams.get('room') || '') ? url.searchParams.get('room') : 'general';
      return json((await hubJson(env, '/chat?room=' + room)) || { room, messages: [] });
    }

    if (path === '/api/live') {
      // a socket opened from another site would ride this person's cookie: only the atlas's own pages may open one
      const origin = request.headers.get('Origin');
      if (origin && origin !== url.origin) return json({ error: 'permission-denied', message: 'not from the atlas' }, 403);
      const hub = hubOf(env);
      if (!hub) return json({ error: 'unavailable', message: 'no live hub bound' }, 503);
      const headers = new Headers(request.headers);
      const role = rules.roleOf(env, user);
      // only this Worker reaches the hub: who it is, and whether the chat and the online list are theirs
      headers.set('x-atlas-user', JSON.stringify({ ...user, role, roleName: ROLE_NAMES[role] || 'Guest', member: fullFor(env, user, rules) }));
      return hub.fetch(new Request(url, { headers, method: 'GET' }));
    }
    if (path === '/api/run' && m === 'POST') {
      const r = await startRun({ docs, rules, user, env, body: await bodyOf(request), changed: (p) => changed(env, ctx, p) });
      return json(r.body, r.status);
    }
    if (path === '/api/import' && m === 'POST') {
      if (!user.steward) return json({ error: 'permission-denied' }, 403);
      const { rows } = await bodyOf(request);
      return json({ ok: true, imported: await importDocs(docs, Array.isArray(rows) ? rows : []) });
    }
    const db = path.match(/^\/api\/db\/(.+)$/);
    if (db) {
      const p = decodeURIComponent(db[1]).replace(/^\/+|\/+$/g, '');
      const n = p.split('/').length;
      if (n % 2 === 1) {
        if (m !== 'GET') return json({ error: 'invalid-argument', message: 'a collection is only read' }, 400);
        let q = null;
        try {
          q = url.searchParams.get('q') ? JSON.parse(url.searchParams.get('q')) : null;
        } catch (e) {
          return json({ error: 'invalid-argument', message: 'q is not JSON' }, 400);
        }
        return json({ docs: await listDocs(docs, rules, p, user, env, q) });
      }
      if (m === 'GET') return json(await getDoc(docs, rules, p, user, env));
      if (m === 'PUT' || m === 'PATCH') {
        const { data } = await bodyOf(request);
        const kept = await setDoc(docs, rules, p, data, user, env, { patch: m === 'PATCH' });
        await changed(env, ctx, p);
        return json({ ok: true, data: kept });
      }
      if (m === 'DELETE') {
        await deleteDoc(docs, rules, p, user, env);
        await changed(env, ctx, p);
        return json({ ok: true });
      }
    }
    return json({ error: 'not-found' }, 404);
  }

  /* ───── the atlas's files ───── */
  if (!user) return new Response(null, { status: 302, headers: { Location: '/signin?back=' + encodeURIComponent(path + url.search) } });
  if (!rules.mayRead(env, user)) return html(deniedPage(user, guestMode(env)), 403);
  if (!env.ASSETS) return json({ error: 'not-found', message: 'no site bound (froglet_atlas build --web)' }, 404);
  // The front door (Shombith, 2026-12-12): the address opens HOME (the website, /app/); the classic page stays at /index.html.
  if (path === '/' && /^\/[A-Za-z0-9/_-]*$/.test(String(env.HOME || ''))) return new Response(null, { status: 302, headers: { Location: env.HOME + url.search } });
  const full = fullFor(env, user, rules);
  const res = await (full || GUEST_SHELL.test(path) ? env.ASSETS : guestSafe(env).ASSETS).fetch(request);
  const out = new Response(res.body, res);
  out.headers.append('Vary', 'Cookie'); // the same address answers differently by role
  out.headers.set('Cache-Control', /\.html?$|\/$|atlas\.json$|access\.json$/.test(path) ? 'private, no-cache' : 'private, max-age=3600');
  out.headers.set('X-Robots-Tag', 'noindex');
  return out;
}

export default {
  async fetch(request, env, ctx) {
    try {
      return await route(request, env, ctx);
    } catch (e) {
      if (e instanceof Refusal) return json({ error: e.code, message: e.message }, e.status);
      console.error(e && e.stack);
      return json({ error: 'internal' }, 500);
    }
  },
};
