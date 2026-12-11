# The atlas as the studio's dictionary (Shombith, 2026-12-11)

Garrett wants the Froglet Atlas to become the team's main knowledge base, the place people and agents look things up
instead of asking Claude to re-read the repo, with Amoebius as the way agents reach it. This is the first layer of
that: the website's lookup API and the same lookups as MCP tools. The words: `GLOSSARY.md` (dictionary, record,
canonical id).

## What it answers

| Call | Answers |
| --- | --- |
| `GET /api/find?q=&kind=&view=&limit=` | The records that match, best first: `{q, total, partial, results: [{id, name, kind, view, gist}]}`. Every word must match somewhere (name, id, description, tags, path); question words are dropped. When nothing has every word, the best partial matches come back with `partial: true`. |
| `GET /api/define/<word>` | The glossary entry for a word, by term, id or other name, plus the five records that match it. |
| `GET /api/node/<id>` | One record by canonical id: description, body, fields, status, path or url, parent, children and every relation, each with its name and kind, and `open` (the atlas link). |
| `GET /api/know` | When it was built, how many records and terms, records per kind. |
| `POST /mcp` | The same as MCP tools, `atlas_find`, `atlas_define`, `atlas_node`, over MCP's Streamable HTTP transport (plain JSON answers). |

Today's build holds 40,206 records from 33 views and 103 terms. In the Worker a search over all of them takes about
30 ms, and the first call in a fresh isolate loads the index (8 MB) in about 150 ms.

## Who may ask

- A signed-in roster person with View (`ACCESS.md`), as for every other file and call.
- The steward (`STEWARD_SECRET`).
- An agent with `Authorization: Bearer <READER_TOKEN>`: a Worker secret that opens the dictionary and `/mcp` and
  nothing else (no database, no pages). Set it with `npx wrangler secret put READER_TOKEN`.

Connect a Claude Code session:

```
claude mcp add --transport http froglet-atlas https://<atlas>/mcp --header "Authorization: Bearer <READER_TOKEN>"
```

The Amoebius agent connects the same server (next step: an `atlas_lookup` tool in `Port/src/CosmicShore.Mcp` that
calls it, so the engine's agent and milestone sessions look things up in the atlas first).

## How it is built

`Tools/Build/froglet_atlas/know.py` runs at the end of `froglet_atlas build --web DIR` (or alone:
`froglet_atlas know DIR` on a built site) and writes `DIR/know/`:

- `index.json`: one row per record, `[id, name, kind, home view, gist (180 characters), other words]`.
- `r/<nn>.json`: the whole record, merged across the views that hold it, sharded by `fnv1a32(id) % 256` (the Worker's
  `shardOf` matches; `test/know.test.mjs` checks both against the same ids).
- `terms.json`: the glossary from `glossary.yaml`.

Server: `server/src/know.js` (search, define, node) and `server/src/mcp.js`; tests `server/test/know.test.mjs`.

## Next

1. `atlas_lookup` in Amoebius's MCP server, and the Amoebius agent told to ask the atlas first.
2. `/api/ask`: a question answered in prose from the records `find` and `node` return, with the ids it used, through
   the Claude API (the `ANTHROPIC_API_KEY` the `atlas` environment already holds).
3. A Dictionary box on the page that calls `/api/find` on the website, so Find reaches records of views not loaded yet.
