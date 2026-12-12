/* ============================================================================
   FROGLET ATLAS SERVER — THE DICTIONARY AS MCP TOOLS (web/KNOW.md).
   POST /mcp speaks MCP's Streamable HTTP transport with plain JSON answers (no stream needed: every tool answers at
   once), so a Claude Code session or the Amoebius agent asks the atlas instead of re-reading the repo:

     claude mcp add --transport http froglet-atlas https://<atlas>/mcp --header "Authorization: Bearer <READER_TOKEN>"

   Tools: atlas_find (search every record), atlas_define (a glossary word), atlas_node (one record, its relations).
   Who may call it is decided in index.js (a roster account with View, the steward, or the reader token).
   ========================================================================== */
import { knowOf, find, define, node, stats } from './know.js';

const VERSIONS = ['2025-06-18', '2025-03-26', '2024-11-05'];
const SERVER = { name: 'froglet-atlas', version: '1.0.0' };
const INSTRUCTIONS =
  'The Froglet Atlas: every loop, vessel, system, file, doc, decision, person, task and term of Cosmic Shore as a record ' +
  'with a canonical id. Use atlas_define for a studio word, atlas_find to locate a thing, then atlas_node with its id ' +
  'for the whole record and what it links to. Prefer these to reading the repo for "what is X", "who owns X", "where is X".';

export const TOOLS = [
  {
    name: 'atlas_find',
    description: 'Search every record of the Froglet Atlas (loops, vessels, abilities, games, systems, code files, docs, decisions, people, tasks, terms) by name, id, tag and description. Returns the best matches with their ids.',
    inputSchema: {
      type: 'object',
      properties: {
        q: { type: 'string', description: 'What to look for, e.g. "Angler dash" or "elemental loop".' },
        kind: { type: 'string', description: 'Only this kind, e.g. vessel, ability, game, md, decision, person, task, term.' },
        view: { type: 'string', description: 'Only records whose home view is this, e.g. fleet, loops, docs, decisions.' },
        limit: { type: 'integer', minimum: 1, maximum: 50, description: 'How many (default 10).' },
      },
      required: ['q'],
    },
  },
  {
    name: 'atlas_define',
    description: "What a studio word means, from the atlas's glossary (view, lens, layer, build order, steward, crew vessel, ...), with the records that match it.",
    inputSchema: { type: 'object', properties: { word: { type: 'string' } }, required: ['word'] },
  },
  {
    name: 'atlas_node',
    description: 'One atlas record by its canonical id (from atlas_find): its description, body, fields, status, path or url, parent, children and every relation, each named.',
    inputSchema: { type: 'object', properties: { id: { type: 'string', description: 'A canonical id, e.g. "V:Angler", "f:Docs/ABILITY_LOCKUP.md", "term:lens".' } }, required: ['id'] },
  },
];

const ok = (id, result) => ({ jsonrpc: '2.0', id, result });
const fail = (id, code, message) => ({ jsonrpc: '2.0', id, error: { code, message } });
const text = (obj, isError = false) => ({ content: [{ type: 'text', text: typeof obj === 'string' ? obj : JSON.stringify(obj, null, 1) }], isError });

export async function callTool(env, name, args = {}) {
  const know = await knowOf(env);
  if (!know) return text('The atlas was built without its dictionary (froglet_atlas know).', true);
  if (name === 'atlas_find') {
    if (!args.q) return text('q is required', true);
    return text(find(know, args));
  }
  if (name === 'atlas_define') {
    if (!args.word) return text('word is required', true);
    return text(define(know, args.word));
  }
  if (name === 'atlas_node') {
    const rec = await node(know, env, args.id);
    return rec ? text(rec) : text(`No record "${args.id}". Find its id with atlas_find.`, true);
  }
  return null;
}

async function handle(env, msg) {
  const { id, method, params = {} } = msg || {};
  if (!method || typeof method !== 'string') return fail(id ?? null, -32600, 'invalid request');
  if (id === undefined || id === null) return null; // a notification (notifications/initialized, cancelled): no answer
  if (method === 'initialize') {
    const asked = params.protocolVersion;
    return ok(id, {
      protocolVersion: VERSIONS.includes(asked) ? asked : VERSIONS[0],
      capabilities: { tools: { listChanged: false } },
      serverInfo: SERVER,
      instructions: INSTRUCTIONS,
    });
  }
  if (method === 'ping') return ok(id, {});
  if (method === 'tools/list') return ok(id, { tools: TOOLS });
  if (method === 'tools/call') {
    const r = await callTool(env, params.name, params.arguments || {});
    return r ? ok(id, r) : fail(id, -32602, `unknown tool ${params.name}`);
  }
  if (method === 'resources/list') return ok(id, { resources: [] });
  if (method === 'prompts/list') return ok(id, { prompts: [] });
  return fail(id, -32601, `method not found: ${method}`);
}

export async function mcpRoute(request, env) {
  const hdr = { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' };
  if (request.method === 'GET') return new Response(null, { status: 405, headers: { Allow: 'POST' } }); // no server stream
  if (request.method === 'DELETE') return new Response(null, { status: 204 });
  if (request.method !== 'POST') return new Response(null, { status: 405, headers: { Allow: 'POST' } });
  let body;
  try {
    body = await request.json();
  } catch (e) {
    return new Response(JSON.stringify(fail(null, -32700, 'parse error')), { status: 400, headers: hdr });
  }
  if (Array.isArray(body)) {
    const out = (await Promise.all(body.map((m) => handle(env, m)))).filter(Boolean);
    return out.length ? new Response(JSON.stringify(out), { headers: hdr }) : new Response(null, { status: 202 });
  }
  const out = await handle(env, body);
  return out ? new Response(JSON.stringify(out), { headers: hdr }) : new Response(null, { status: 202 });
}

export { stats };
