# The Froglet Atlas on our own servers: the hand-off (Shombith)

Garrett, 2026-12-11: "lets get this thing prepared for shombith to move it to our own servers like we did with
tumult", and "we do not want to be limited here at all". This folder is that move, built and tested. What is left is
the one-time Cloudflare setup below, which needs the Froglet Cloudflare account.

Roles and what each step needs: [`ACCESS.md`](../ACCESS.md) (PR 2730). Live runs and routes:
[`LIVE_RUNS.md`](../LIVE_RUNS.md) (PR 2753). The analytics hookup, also part of this move:
[`views-in/analytics/README.md`](../views-in/analytics/README.md) "Hook it up with the froglet.games hosting move"
(PR 2749).

## What it is

One Cloudflare Worker, `froglet-atlas` ([`server/`](server/)), the same shape as Tumult's `tumult-api`:

| Piece | What it does |
| --- | --- |
| Static assets (`ASSETS`, `run_worker_first`) | The whole atlas build as plain files. Every request goes through the Worker: signed out goes to `/signin`, off the roster gets a 403 page, nothing is public even by URL. |
| `ACCOUNTS` service binding to `tumult-api` | The same accounts as Tumult and Cosmic Shore (Google, Discord, Cosmic Shore). No new account system. The session lives in an HttpOnly cookie on the atlas origin. |
| D1 `froglet-atlas` | The atlas database (`requests`, `decisions`, `runs`, `tasks`, ...), checked by [`atlas-rules.js`](atlas-rules.js) on every read and write. |
| Durable Object `AtlasHub` | Live updates, presence and rooms over one WebSocket. |
| `/api/find`, `/api/define`, `/api/node`, `/mcp` | The dictionary: search every record, the glossary, one record, and the same as MCP tools for Claude Code and the Amoebius agent ([`KNOW.md`](KNOW.md)). |
| `/api/run` | Start pressed by someone with Initiate: writes `runs/<id>` and starts the GitHub workflow `atlas-live-run.yml`, which builds on bleeding-edge and reports each stage back to the run. |

The pages are unchanged. [`runtime/atlas-runtime.js`](runtime/atlas-runtime.js) is injected into every page by the
web build and provides the same `window.claude.use('db' | 'user' | 'room')` the pages already call on claude.ai, plus
`use('run')`. On claude.ai the runtime does nothing, so one set of templates serves both.

## What is no longer limited

| On claude.ai | Here |
| --- | --- |
| 512 files, 256 MiB, so pictures shrink to 200 px and ride in bundles of 80 | About 100k files per version and 25 MiB per file (Workers Static Assets, paid plan). Pictures, models and full-size pilot scenes are plain files at full size. Today's build: about 2,400 files, 260 MB. |
| The Code Atlas, History explorer and Labs are separate artifacts or left out | All in the one site (`code/`, `history/`, `labs/`). |
| Start fires a scheduled task in a Claude project | Start dispatches a GitHub workflow at once; nothing to set up per person. |
| The steward session reads the artifact database | Anything with the steward secret reads and writes the same database over HTTPS. |
| Republishing by hand, merging live files | Every push to bleeding-edge that touches the atlas rebuilds and deploys (`atlas-site.yml`). |

## One-time setup (Froglet Cloudflare account)

1. `cd Docs/LoopAtlas/web/server && npm install`
2. `npx wrangler d1 create froglet-atlas`, then paste the printed id into `wrangler.toml` (`database_id`).
3. In `wrangler.toml`, set `ACCOUNTS_URL` to tumult-api's public address. Add the atlas Worker's address
   (`https://froglet-atlas.<account>.workers.dev`, since froglet.games DNS is not on Cloudflare) to tumult-api's
   `ALLOWED_ORIGIN`. tumult-api's `/auth/start/<provider>` must accept the atlas's `/auth/done` as its `return`.
4. Secrets: `npx wrangler secret put STEWARD_SECRET` (any long random string), `GITHUB_TOKEN` (fine-grained,
   Cosmic-Shore only, Actions: read and write) and `READER_TOKEN` (another long random string: agents use it to call
   the dictionary and `/mcp`, and it opens nothing else; [`KNOW.md`](KNOW.md)).
5. GitHub, environment `atlas` on Cosmic-Shore. Secrets: `CLOUDFLARE_ATLAS_TOKEN` (Workers and D1 edit),
   `CLOUDFLARE_ACCOUNT_ID`, `ATLAS_STEWARD_SECRET` (the same string as step 4), `ANTHROPIC_API_KEY`. Variable:
   `ATLAS_URL` (the Worker's address).
6. Run the workflow "Atlas site" by hand once. It builds, applies the D1 migration and deploys. Until step 5 is
   done it builds and tests, then skips the deploy and says so.

## Move day

1. **People.** Each roster person signs in once and reads their account id from `/api/me`. It goes in their
   `froglet:` id in `model/access.yaml`. Until then they get the 403 page (Garrett's rule: viewing is roster-only).
2. **The data.** Re-export the live artifact database on the day: `db_list` each collection from the map
   (https://claude.ai/artifact/8XkvFKuTFeEpRoLfp8QQpw) into `{rows: [{path, data}]}`. An export from 2026-12-11
   (23 documents) is in the project files, `atlas-port/atlas-db-export-2026-12-11.json`, to test the import. Then:
   ```
   ATLAS_STEWARD_SECRET=... node server/tools/import-artifact-db.mjs export.json --url https://<atlas> --dry-run
   ```
   It maps each person's claude.ai id to their froglet id through `access.yaml` (every `by`, person-keyed docs such
   as `passes/<id>`) and lists the ids it could not map. Drop `--dry-run` once that list is empty.
3. **Labs.** `Docs/LoopAtlas/labs/labs.yaml` lists every lab and where its page lives; the build writes the 35 pages
   kept in the repo (studio pages under `Docs/Studios/`, and the research pages kept in `Docs/LoopAtlas/labs/`) beside
   the site as `labs/<id>.html`, byte for byte the artifact's copies. Six pages (62 MB) exist only on the artifact:
   `eco-emotion`, `eco-living-cell`, `eco-builders`, `eco-hierarchy`, `nca-arms`, `nca-viewer` (`python3
   Tools/Build/froglet_atlas labs` lists them). Their generators were on deleted branches and they are too big for git
   without LFS: copy them from the artifact into R2 (or the site by hand) before cut-over.
4. **The steward and live runs.** Point the daily steward at `https://<atlas>/api/db/...` with
   `Authorization: Bearer <STEWARD_SECRET>`. Start on the website needs nothing more: it starts `atlas-live-run.yml`.
   The claude.ai scheduled tasks in `LIVE_RUNS.md` keep serving the artifact until it is retired.
5. **Cut over.** Tell the team the new address, then stop republishing the artifact. The artifact can stay up,
   read-only, as the old copy.

## Sensitive content stays behind the highest permission level (Garrett, 2026-12-11)

Garrett: "this sensitive content must remain behind the highest level of permissions". Sensitive means the team's
internal working material: the Tasks snapshot `views/tasks-data.json` and the database's `tasks`, `taskcomments`,
`calls` and `triage` (Jake's call notes and their triage), the For you view (`views/foryou/**`, what each named person
owes today), the Team view's per-person approval queues and hand-offs, and the roster `views/access.json`.

- **On claude.ai** the map is reachable only through Garrett's limited pool of invites. That invite list is the
  permission level today. It also admits outside guests, so the map is published from `froglet_atlas build --guest`
  (no For you, no roster, no per-person queues). The Tasks snapshot and call notes are on the guest map because
  Garrett chose so (2026-12-11).
- **On the website** the same material must not be readable by everyone who may view: gate those files and
  collections at the highest role in `model/access.yaml`, not at `read`. Keep `--web` the full build, and add a test
  in `server/test/` that a View or Propose account gets 403 on each of them before cut-over.

## The analytics hook-up that goes with the move

Garrett asked (2026-12-09) for every loop to be measurable. 16 Current loops wait on an event the game does not send;
14 events would cover them (a 15th measures inside Brood Rush), ranked by value, each with the method it fires in:
the table is `Docs/Analytics/ANALYTICS_HANDOFF.md` section 10 (source: `Docs/LoopAtlas/instrumentation-plan.yaml`; in the atlas:
Data view > Blind spots, and the `measurable` lens). Nine more loops need no code: they are `game_completed` split by
`game_mode`, or the D1/D7 KPIs.

## Checks

- `node --test Docs/LoopAtlas/web/server/test/*.test.mjs`: files behind roles, sign-in, `/api/me`, the database
  rules, queries, steward import, live runs, the hub, and the page runtime against the claude.ai contract. Also run
  by the Froglet Atlas check workflow.
- `python3 Tools/Build/froglet_atlas build --web site`, then `npx wrangler dev` in `server/` to click through it.
- Not yet run: a real deploy, real sign-in through tumult-api, and a real workflow dispatch. Those need step 5.
