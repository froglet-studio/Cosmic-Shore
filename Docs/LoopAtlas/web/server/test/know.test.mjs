// The dictionary (src/know.js) and its MCP tools (src/mcp.js) through the Worker's route(), with the site's know/
// files served by a fake ASSETS binding. The shard ids below are what Tools/Build/froglet_atlas/know.py writes.
//   node --test Docs/LoopAtlas/web/server/test/
import test from 'node:test';
import assert from 'node:assert/strict';
import { route, rulesOf } from '../src/index.js';
import { memoryDocs, Refusal } from '../src/store.js';
import { fnv1a32, shardOf, resetKnow } from '../src/know.js';

const access = { default: 'none', guest: 'none', steps: { read: 'view' }, people: [{ name: 'Vic', role: 'view', ids: { froglet: 'u_view' } }] };
const TOKENS = { tview: 'u_view', tnew: 'u_new' };

const RECS = {
  'V:Angler': { k: 'vessel', n: 'Angler', d: 'A **fishing** vessel that tames fauna.', p: 'fleet', tg: ['Angler'], r: { games: ['G:LanternRun'], by: ['P:Garrett'] }, c: ['A:Angler/Time'], views: ['fleet'] },
  'A:Angler/Time': { k: 'ability', n: 'Dash to the School', d: 'Dash to the centre of one half of your school.', p: 'V:Angler', views: ['fleet'] },
  'G:LanternRun': { k: 'game', n: 'Lantern Run', d: 'A Time game for the Angler.', p: 'games', views: ['games', 'fleet'] },
  'P:Garrett': { k: 'person', n: 'Garrett', p: 'people', views: ['people'] },
  'term:lens': { k: 'term', n: 'Lens', d: 'Numbers that colour and size any view.', p: 'terms', views: ['terms'] },
};
const files = {
  'know/index.json': { v: 1, built: '2026-12-11T00:00Z', shards: 256, views: { fleet: 'Fleet' },
    rows: Object.entries(RECS).map(([id, r]) => [id, r.n, r.k, r.views[0], r.d || '', (r.tg || []).join(' ')]) },
  'know/terms.json': { v: 1, terms: [{ id: 'lens', term: 'Lens', group: 'Finding your way', is: 'Numbers that colour and size any view.', aka: ['colouring'], see: [], node: 'term:lens' }] },
};
for (const [id, r] of Object.entries(RECS)) ((files[`know/r/${shardOf(id)}.json`] ||= {})[id] = r);

function world() {
  resetKnow();
  const env = {
    STEWARD_SECRET: 'steward-secret-long-enough',
    READER_TOKEN: 'reader-token-long-enough',
    ACCOUNTS: { async fetch(req) {
      const t = (req.headers.get('Authorization') || '').slice(7);
      return TOKENS[t] ? Response.json({ user: { id: TOKENS[t], name: 'x' } }) : Response.json({}, { status: 401 });
    } },
    ASSETS: { async fetch(req) {
      const p = new URL(req.url).pathname.slice(1);
      return files[p] ? Response.json(files[p]) : new Response('nf', { status: 404 });
    } },
  };
  const deps = { docs: memoryDocs(), rules: rulesOf(access) };
  return async (method, path, { token, bearer, body } = {}) => {
    const headers = {};
    if (token) headers.Cookie = 'fa_session=' + token;
    if (bearer) headers.Authorization = 'Bearer ' + bearer;
    try {
      return await route(new Request('https://atlas.test' + path, { method, headers, body: body === undefined ? undefined : JSON.stringify(body) }), env, null, deps);
    } catch (e) {
      if (e instanceof Refusal) return Response.json({ error: e.code }, { status: e.status });
      throw e;
    }
  };
}

test('the shard function matches know.py', () => {
  const py = { 'V:Angler': [4098334850, '82'], 'f:Docs/ABILITY_LOCKUP.md': [1649942389, '75'], 'term:lens': [3336074223, 'ef'],
    'L:verb/Angler/Charge': [1222413517, 'cd'], 'dec:CLAUDE.md#9': [3535480260, 'c4'], 'é ünïcode': [475948317, '1d'] };
  for (const [id, [h, s]] of Object.entries(py)) {
    assert.equal(fnv1a32(id), h, id);
    assert.equal(shardOf(id), s, id);
  }
});

test('find ranks the name first and needs every word', async () => {
  const call = world();
  let r = await (await call('GET', '/api/find?q=angler', { token: 'tview' })).json();
  assert.equal(r.results[0].id, 'V:Angler');
  r = await (await call('GET', '/api/find?q=dash%20school', { token: 'tview' })).json();
  assert.deepEqual(r.results.map((x) => x.id), ['A:Angler/Time']);
  r = await (await call('GET', '/api/find?q=angler%20zebra', { token: 'tview' })).json();
  assert.equal(r.partial, true); // nothing has both words: the best partial matches, marked
  r = await (await call('GET', '/api/find?q=zebra', { token: 'tview' })).json();
  assert.equal(r.total, 0);
  r = await (await call('GET', '/api/find?q=what%20is%20the%20angler', { token: 'tview' })).json();
  assert.equal(r.partial, false); // question words are dropped
  assert.equal(r.results[0].id, 'V:Angler');
  r = await (await call('GET', '/api/find?q=angler&kind=game', { token: 'tview' })).json();
  assert.deepEqual(r.results.map((x) => x.id), ['G:LanternRun']);
});

test('define answers from the glossary, by word or other name', async () => {
  const call = world();
  const r = await (await call('GET', '/api/define/colouring', { token: 'tview' })).json();
  assert.equal(r.exact, true);
  assert.equal(r.terms[0].term, 'Lens');
});

test('node names its parent, children and relations', async () => {
  const call = world();
  const r = await (await call('GET', '/api/node/' + encodeURIComponent('V:Angler'), { token: 'tview' })).json();
  assert.equal(r.name, 'Angler');
  assert.deepEqual(r.children, [{ id: 'A:Angler/Time', name: 'Dash to the School', kind: 'ability' }]);
  assert.equal(r.relations.games[0].name, 'Lantern Run');
  assert.equal((await call('GET', '/api/node/nope', { token: 'tview' })).status, 404);
});

test('the dictionary is roster-only; the reader token opens it and nothing else', async () => {
  const call = world();
  assert.equal((await call('GET', '/api/find?q=angler')).status, 401);
  assert.equal((await call('GET', '/api/find?q=angler', { token: 'tnew' })).status, 403);
  assert.equal((await call('GET', '/api/find?q=angler', { bearer: 'reader-token-long-enough' })).status, 200);
  assert.equal((await call('GET', '/api/db/requests', { bearer: 'reader-token-long-enough' })).status, 403);
  assert.equal((await call('GET', '/index.html', { bearer: 'reader-token-long-enough' })).status, 403);
  assert.equal((await call('GET', '/api/find?q=angler', { bearer: 'steward-secret-long-enough' })).status, 200);
});

test('MCP: initialize, list, call; notifications get 202', async () => {
  const call = world();
  const R = 'reader-token-long-enough';
  const init = await (await call('POST', '/mcp', { bearer: R, body: { jsonrpc: '2.0', id: 1, method: 'initialize', params: { protocolVersion: '2025-03-26' } } })).json();
  assert.equal(init.result.protocolVersion, '2025-03-26');
  assert.ok(init.result.capabilities.tools);
  assert.equal((await call('POST', '/mcp', { bearer: R, body: { jsonrpc: '2.0', method: 'notifications/initialized' } })).status, 202);
  const list = await (await call('POST', '/mcp', { bearer: R, body: { jsonrpc: '2.0', id: 2, method: 'tools/list' } })).json();
  assert.deepEqual(list.result.tools.map((t) => t.name), ['atlas_find', 'atlas_define', 'atlas_node']);
  const res = await (await call('POST', '/mcp', { bearer: R, body: { jsonrpc: '2.0', id: 3, method: 'tools/call', params: { name: 'atlas_node', arguments: { id: 'G:LanternRun' } } } })).json();
  assert.equal(JSON.parse(res.result.content[0].text).name, 'Lantern Run');
  const bad = await (await call('POST', '/mcp', { bearer: R, body: { jsonrpc: '2.0', id: 4, method: 'tools/call', params: { name: 'nope' } } })).json();
  assert.equal(bad.error.code, -32602);
  assert.equal((await call('POST', '/mcp', { body: { jsonrpc: '2.0', id: 5, method: 'tools/list' } })).status, 401);
  assert.equal((await call('POST', '/mcp', { token: 'tnew', body: { jsonrpc: '2.0', id: 5, method: 'tools/list' } })).status, 403);
});
