/* ============================================================================
   FROGLET ATLAS SERVER — THE WORKER (froglet-atlas). Docs/LoopAtlas/web/PORT.md
   The whole atlas on our own servers, with none of the artifact's limits: every page, view, picture, model and the
   Code Atlas as plain files (the build `froglet_atlas build --web`), its database, live updates and presence, and
   live runs the server starts itself.

     /signin, /auth/done, /auth/session, /auth/out    sign-in with the website's accounts (auth.js, pages.js)
     /auth/start/<google|discord>, /auth/cosmicshore  passed on to tumult-api, so the page needs no CORS (auth.js)
     /auth/guest                                      the guest door: read only, when ATLAS_GUEST opens it (auth.js)
     /api/me                                          who I am, my atlas role and the steps it allows
     /api/profiles?ids=a,b                            names and avatars (from tumult-api)
     /api/db/<path>                                   the atlas database (store.js; rules: ../../atlas-rules.js)
     /api/live                                        WebSocket: changes, rooms, presence, moments (hub.js)
     /api/run                                         start a live run (run.js)
     /api/import                                      the steward loads the claude.ai map's database once
     /api/find, /api/define/<w>, /api/node/<id>       the dictionary: search, glossary, one record (know.js, web/KNOW.md)
     /mcp                                             the same lookups as MCP tools, for Claude Code and Amoebius (mcp.js)
     /api/health                                      is it up
     everything else                                  the atlas's files, only for roster people with View

   Files go through this Worker first (run_worker_first), so nothing of the studio's is public, even by URL.
   ========================================================================== */
import { atlasRules } from '../../atlas-rules.js';
import ACCESS from '../access.json' with { type: 'json' };
import { authenticate, accounts, accountOf, forward, guestMode, guestPass, same, sessionCookie, clearCookie, guestCookie, clearGuestCookie } from './auth.js';
import { d1Docs, memoryDocs, getDoc, setDoc, deleteDoc, listDocs, importDocs, refuse, Refusal } from './store.js';
import { startRun } from './run.js';
import { knowRoute } from './know.js';
import { mcpRoute } from './mcp.js';
import { signinPage, donePage, deniedPage, safeBack } from './pages.js';
export { AtlasHub } from './hub.js';

export const VERSION = '1.0.0';
let RULES = null;
let MEMORY = null;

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

  if (path === '/api/health') return json({ ok: true, version: VERSION, store: !!env.DB, hub: !!env.HUB, runs: !!env.GITHUB_TOKEN });

  /* ───── sign-in ───── */
  if (path === '/signin') return html(signinPage(env, safeBack(url.searchParams.get('back')), guestMode(env)));
  if (path === '/auth/done') return html(donePage(safeBack(url.searchParams.get('back'))));
  if (path === '/auth/session' && m === 'POST') {
    const { token } = await bodyOf(request);
    const user = await accountOf(env, String(token || ''));
    if (!user) return json({ error: 'unauthenticated' }, 401);
    return json({ ok: true, user: { id: user.userId, name: user.name } }, 200, { 'Set-Cookie': sessionCookie(token) });
  }
  if (/^\/auth\/start\/(google|discord)$/.test(path) && m === 'POST') return forward(request, env, path);
  if (path === '/auth/cosmicshore' && m === 'POST') return forward(request, env, path);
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
    const headers = new Headers({ Location: '/signin' });
    headers.append('Set-Cookie', clearCookie());
    headers.append('Set-Cookie', clearGuestCookie());
    return new Response(null, { status: 303, headers });
  }

  const user = await authenticate(request, env);

  /* ───── the dictionary for agents: a read-only token opens the lookups and nothing else ───── */
  if (user && user.reader && !(path === '/mcp' || /^\/api\/(find|define\/|node\/|know$)/.test(path)))
    return json({ error: 'permission-denied', message: 'the reader token opens the dictionary only' }, 403);
  if (path === '/mcp') {
    if (!user) return json({ jsonrpc: '2.0', id: null, error: { code: -32001, message: 'unauthenticated: send Authorization: Bearer <token>' } }, 401);
    if (!user.reader && !rules.mayRead(env, user)) return json({ jsonrpc: '2.0', id: null, error: { code: -32003, message: 'not on the atlas roster' } }, 403);
    return mcpRoute(request, env);
  }

  /* ───── the API ───── */
  if (path.startsWith('/api/')) {
    if (path === '/api/me') {
      if (!user) return json({ error: 'unauthenticated' }, 401);
      const me = rules.me(env, user);
      return json({ userId: user.userId, name: user.name, guest: !!user.guest, steward: !!user.steward, ...me, canEdit: rules.may(env, user, 'plan') });
    }
    if (!user) return json({ error: 'unauthenticated' }, 401);
    if (!user.reader && !rules.mayRead(env, user)) return json({ error: 'permission-denied', message: 'not on the atlas roster' }, 403);

    const k = await knowRoute(url, env);
    if (k) return json(k[1], k[0]);
    if (path === '/api/profiles') {
      const ids = (url.searchParams.get('ids') || '').split(',').filter((x) => /^[A-Za-z0-9_-]{1,64}$/.test(x)).slice(0, 100);
      try {
        const r = await accounts(env, '/api/profiles?ids=' + ids.join(','));
        return json(r.ok ? await r.json() : { profiles: {} });
      } catch (e) {
        return json({ profiles: {} });
      }
    }
    if (path === '/api/live') {
      const hub = hubOf(env);
      if (!hub) return json({ error: 'unavailable', message: 'no live hub bound' }, 503);
      const headers = new Headers(request.headers);
      headers.set('x-atlas-user', JSON.stringify(user)); // only this Worker reaches the hub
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
  const res = await env.ASSETS.fetch(request);
  const out = new Response(res.body, res);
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
