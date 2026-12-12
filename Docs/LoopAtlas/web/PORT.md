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
| Static assets (`ASSETS`, `run_worker_first`) | The whole atlas build as plain files. Every request goes through the Worker: signed out goes to `/signin`, off the roster gets a 403 page. The guest door (below) is the one way to read without the roster. |
| `ACCOUNTS` service binding to `tumult-api` | The same accounts as Tumult and Cosmic Shore (Google, Discord, Cosmic Shore). No new account system. The sign-in page calls the Worker, which passes `/auth/start/<google\|discord>` and `/auth/cosmicshore` on to tumult-api, so the browser never needs CORS from it. The session lives in an HttpOnly cookie on the atlas origin. |
| The guest door, `/auth/guest` | Read only, for anyone with the link (Shombith, 2026-12-12). A guest reads every view as View and writes nothing: no notes, passes, saved views, moments or presence. `ATLAS_GUEST` in `wrangler.toml` is `"off"` until guests are kept out of the sensitive material below, then `"open"`; the GitHub variable `ATLAS_GUEST` (`open` or `off`) overrides it, and the secret `ATLAS_GUEST_CODE` makes it ask for a code (a new code turns old guests away). |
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

## Going live (Shombith, 2026-12-12: "auto deploy when pushed in or twice every day")

`atlas-site.yml` builds and deploys on every push to bleeding-edge that touches the atlas, twice a day (05:20 and
17:20 UTC) and by hand. The deploy sets itself up: it finds or makes the D1 database `froglet-atlas` and puts its id in
that run's `wrangler.toml`, finds tumult-api's address (`tumult-api.<your subdomain>.workers.dev`, or the
`ATLAS_ACCOUNTS_URL` variable), applies the migrations, deploys, then pushes the Worker's secrets from the GitHub
environment. Nothing is pasted into the repo. The address opens the website (`HOME = "/app/"`, web/WEBSITE.md); the
classic atlas page stays at `/index.html`.

1. Merge PR 2861 into bleeding-edge (a schedule only runs from the default branch).
2. Cloudflare, the account tumult-api lives on: My Profile > API Tokens > Create Token > "Edit Cloudflare Workers",
   and add Account > D1 > Edit. Keep the token and the Account ID (Workers & Pages overview).
3. GitHub, Cosmic-Shore > Settings > Environments > New environment `atlas`. Secrets: `CLOUDFLARE_ATLAS_TOKEN`,
   `CLOUDFLARE_ACCOUNT_ID`, `ATLAS_STEWARD_SECRET` and `ATLAS_READER_TOKEN` (two long random strings, `openssl rand
   -hex 32`). For the Start button and live runs, also `ATLAS_GITHUB_TOKEN` (fine-grained, Cosmic-Shore only, Actions:
   read and write) and `ANTHROPIC_API_KEY`.
4. For Google and Discord only: tumult-api sends people back only to addresses in its `ALLOWED_ORIGIN`, so add
   `https://froglet-atlas.<your subdomain>.workers.dev` there (Tumult's `server/wrangler.toml`, which deploys from
   Tumult's `main`; for today, also in Cloudflare: Workers & Pages > tumult-api > Settings > Variables). Cosmic
   Shore sign-in and the guest door need nothing from tumult-api: the atlas passes them on itself.
5. Actions > Atlas site > Run workflow on bleeding-edge. The run's summary gives the address and its health.
6. Let yourself in: open the address, sign in, open `/api/me` and copy your `userId`. Add the environment variable
   `ATLAS_ROLES` = `<your id>:initiate` (comma-separated for more people) and run the workflow again. The lasting
   roster is each person's `froglet:` id in `model/access.yaml`.
7. Add the environment variable `ATLAS_URL` (the address) for live runs.

To try it on your own machine first: `python3 Tools/Build/froglet_atlas build --web site`, then `npx wrangler dev` in
`server/`.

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
- `npx wrangler@4 deploy --dry-run` validates the config and bundles the Worker (run 2026-12-12). The deploy step's
  set-up logic was run against stubbed `curl` and `wrangler`.
- Not yet run: a real deploy, real sign-in through tumult-api, and a real workflow dispatch. Those need steps 2 to 5.
