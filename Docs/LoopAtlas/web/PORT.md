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
| Static assets (`ASSETS`, `run_worker_first`) | The whole atlas build as plain files. Every request goes through the Worker: signed out goes to `/signin`. A Guest reads the guest-safe copy under `_guest/` (below); a Tadpole and up reads the full build. |
| The atlas's own accounts ([`server/src/accounts.js`](server/src/accounts.js), D1 tables from `migrations/0002_accounts.sql`) | Shombith, 2026-12-12: the atlas is "a universal thing" and gets its own server, not tumult-api. A Froglet account is a username and password (PBKDF2-SHA256, 100k rounds; eight wrong passwords lock the name for ten minutes). A Cosmic Shore account signs in with the game's own username and password, checked by Unity Player Authentication (`UGS_PROJECT_ID`, `UGS_ENVIRONMENT` in `wrangler.toml`), and keeps one atlas account per player. A Google account signs in through Google (`/auth/google`, the OAuth code flow; only the Google id is kept, no email) once its two keys are set (below). The session is a random token in an HttpOnly cookie, kept in D1 only as its hash. Nothing goes to tumult-api. |
| Roles ([`model/access.yaml`](../model/access.yaml)) | Guest, Tadpole, Froglet, Frog (below). A Frog gives roles on the website's People page (`/api/people/<id>/role`); the first Frogs claim the role once with the steward's secret (`/api/claim-frog`). |
| The guest door, `/auth/guest` | Read only, for anyone with the link (Shombith, 2026-12-12), and open (`ATLAS_GUEST = "open"`). A guest reads the guest-safe copy and writes nothing: no notes, passes, saved views, moments, presence or chat. The GitHub variable `ATLAS_GUEST` (`open` or `off`) overrides it, and the secret `ATLAS_GUEST_CODE` makes it ask for a code (a new code turns old guests away). |
| The chat and who is online | Rooms `general`, `ideas` and `builds` in the hub (the last 300 messages each), and the list of who has the atlas open, for Tadpoles and up (website: Chat and People). |
| D1 `froglet-atlas` | The atlas database (`requests`, `decisions`, `runs`, `tasks`, ...), checked by [`atlas-rules.js`](atlas-rules.js) on every read and write. |
| Durable Object `AtlasHub` | Live updates, presence, rooms, the chat and who is online, over one WebSocket (only from the atlas's own pages). |
| `/api/find`, `/api/define`, `/api/node`, `/mcp` | The dictionary: search every record, the glossary, one record, and the same as MCP tools for Claude Code and the Amoebius agent ([`KNOW.md`](KNOW.md)). |
| `/api/run` | Start pressed by someone with Initiate: writes `runs/<id>` and starts the GitHub workflow `atlas-live-run.yml`, which builds on bleeding-edge and reports each stage back to the run. |

The website draws every map in the four views ([`FORMS.md`](FORMS.md); Dynamic learns through `atlas/viewvotes/<user>`, step `teach`). The pages are unchanged. [`runtime/atlas-runtime.js`](runtime/atlas-runtime.js) is injected into every page by the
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

## Roles (Shombith, 2026-12-12)

"Roles should be: Guest (read only onboarding), tadpole (read everything excluding credentials and API keys or
passwords, edit anywhere but only suggest maybe in the form of sticky notes), froglets (everything of tadpole +
planning which is some feature that is finalized and will be done) and last frogs they have all the permissions
including enacting them. Enacting should be the following - planning as artifact -> building in amoebius -> building in
unity for batch tests automated or manual. There are only 4 frogs as of now and they can assign roles."

| Role (id) | Reads | Writes |
| --- | --- | --- |
| Guest (`view`) | The guest-safe copy: the onboarding maps, no For you, roster, approval queues, tasks or call notes | Nothing |
| Tadpole (`propose`) | Everything (the atlas holds no credentials, keys or passwords; secrets live only in GitHub and Cloudflare) | Suggestions anywhere: sticky notes on any card (`pins`), notes, ideas, the chat |
| Froglet (`plan`) | Everything | A Tadpole's, plus planning: a decided feature that will be built |
| Frog (`initiate`) | Everything | Everything, enacting included (plan as an artifact, then Amoebius, then Unity batch tests), and gives roles |

A new account is a Guest until a Frog gives it a role. Who is what lives in D1 (`accounts.role`); `ATLAS_ROLES` and
the `froglet:` ids in `model/access.yaml` still work for ids set there. Still to build: the website's Plan and Enact
buttons (the classic page's propose, plan and develop steps already follow these roles).

## Going live (Shombith, 2026-12-12: "auto deploy when pushed in or twice every day")

`atlas-site.yml` builds and deploys on every push to bleeding-edge that touches the atlas, twice a day (05:20 and
17:20 UTC) and by hand. The deploy sets itself up: it finds or makes the D1 database `froglet-atlas` and puts its id in
that run's `wrangler.toml`, applies the migrations (the accounts tables too), deploys, then pushes the Worker's
secrets from the GitHub environment. Nothing is pasted into the repo. The address opens the website (`HOME =
"/app/"`, web/WEBSITE.md); the classic atlas page stays at `/index.html`. Live since 2026-12-12 at
`https://froglet-atlas.<your subdomain>.workers.dev`.

1. Merge the PR into bleeding-edge. The next deploy adds the accounts tables; nobody needs tumult-api any more.
2. Open the address and **Create account** (or sign in with your Cosmic Shore account). You start as a Guest.
3. Open **People** in the left rail, then "Are you one of the Frogs?", and enter `ATLAS_STEWARD_SECRET` (the GitHub
   environment `atlas` secret you made). You are a Frog.
4. The other Frogs do the same, or you give them Frog on the People page. Then give everyone else their role there.

**Google sign-in** (Shombith, 2026-12-12: "Let google login be there"), once:

1. Google Cloud console > APIs & Services > Credentials > Create credentials > OAuth client ID > Web application
   (Tumult's client can be reused). Authorized redirect URI: `https://froglet-atlas.<your subdomain>.workers.dev/auth/google/callback`.
   The consent screen needs only the `openid` and `profile` scopes.
2. GitHub, Cosmic-Shore > Settings > Environments > `atlas`: add the secrets `ATLAS_GOOGLE_CLIENT_ID` and
   `ATLAS_GOOGLE_CLIENT_SECRET`.
3. Actions > Atlas site > Run workflow. The sign-in page then shows "Continue with Google".

The first time (done 2026-12-12): a Cloudflare token with Workers and D1 Edit, and the GitHub environment `atlas` with
`CLOUDFLARE_ATLAS_TOKEN`, `CLOUDFLARE_ACCOUNT_ID`, `ATLAS_STEWARD_SECRET` and `ATLAS_READER_TOKEN` (two long random
strings, `openssl rand -hex 32`); for the Start button and live runs, also `ATLAS_GITHUB_TOKEN` (fine-grained,
Cosmic-Shore only, Actions: read and write), `ANTHROPIC_API_KEY` and the variable `ATLAS_URL` (the address).

To try it on your own machine first: `python3 Tools/Build/froglet_atlas build --web site`, then `npx wrangler dev` in
`server/`.

## Move day

1. **People.** Each person makes an atlas account; a Frog gives them their role on the People page. To keep a role
   in the repo as well, their account id (`/api/me`) goes in their `froglet:` id in `model/access.yaml`.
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

## Sensitive content is for members (Garrett, 2026-12-11; Shombith, 2026-12-12)

Garrett: "this sensitive content must remain behind the highest level of permissions". Sensitive means the team's
internal working material: the Tasks snapshot `views/tasks-data.json` and the database's `tasks`, `taskcomments`,
`calls`, `triage` and `taskmeta` (Jake's call notes and their triage), the For you view (`views/foryou/**`, what each
named person owes today), the Team view's per-person approval queues and hand-offs, and the roster `views/access.json`.

Shombith (2026-12-12) set the line at Tadpole: a Tadpole "reads everything excluding credentials and API keys or
passwords", and a Guest reads the onboarding only. So:

- **On the website** a Guest (the guest door, or an account with no role) reads `_guest/`, the copy `froglet_atlas
  build --web` writes beside the full build with `guest.py`'s strip (no For you, no roster, no per-person queues, no
  Tasks snapshot), and the dictionary built from it; the build fails if any of it leaks. The sensitive collections
  are read by Tadpoles and up (`SENSITIVE` in `atlas-rules.js`). Tested in `server/test/server.test.mjs`. Garrett has
  an approval entry for the move from the top role to Tadpole.
- **On claude.ai** the map is reachable only through Garrett's limited pool of invites and is published from
  `froglet_atlas build --guest`. The Tasks snapshot and call notes are on that map because Garrett chose so
  (2026-12-11).

## Guests see only Onboarding (Garrett, 2026-12-12; hand-off to Shombith)

Garrett, 2026-12-12: "the guests are only going to see onboarding for now and we will increase what they can inspect
over time. right now tadpoles or higher permission level should get access." Then: "hand this off for SHombith to take
of. just make sure he has everything he need." Tadpole is the `propose` role, Guest is `view` (`model/access.yaml`).

**The gap to close on the website.** `write_web_guest` (`Tools/Build/froglet_atlas/__main__.py`) writes `_guest/` as
the guest map: every view except For you, the roster and the per-person queues. Under Garrett's rule `_guest/` must hold
the Onboarding view only, so a Guest (the guest door, or an account below Tadpole) reads Onboarding and nothing else:

1. Build `_guest/views/` from the Onboarding view alone. A working recipe (tried 2026-12-12, 1.2 MB, clean in the
   artifact viewer): `froglet_atlas build --only onboarding --guest --html DIR --out SCRATCH`, then keep only
   `index.html`, `start.js`, `icons*.json`, `views/onboarding/**` and a `views/atlas.json` pruned to the onboarding view:
   `views` and `lenses` filtered to it, `xref` filtered to it, `shelves` cut to the shelf that holds it with no
   `pages`, `find` removed (the Find index lists every view), and the tour steps `views` and `insights` removed. Write
   `packs.json` as `{"v":1,"packs":{}}`. Leave out `views/scenes.json` (test-scene checks), `views/workbenches.json`,
   `code/**`, `flows.html`, `vessels.html`, `tasks.html`, `labs/**` and the dictionary (`know/`) built from anything
   but Onboarding. The page asks for `views/workbenches.json`, `views/access.json` and `code/index.json` and copes
   with a 404 on each. A copy of that page is in the project files: `atlas-guest/onboarding-only/`.
2. Make `guest.leaks` fail the build if `_guest/` holds any view but Onboarding, and add a test in
   `server/test/server.test.mjs` that a Guest gets 403 or the guest copy (never the full file) for another view's
   `records.json`, for `views/figma/**`, and for every sensitive file above.
3. The Onboarding view's tests write `passes/{self}`; a Guest's pass may stay in their own browser, as it does now.
4. Widen `_guest/` view by view later, as Garrett decides ("we will increase what they can inspect over time").

**The Figma history is Tadpole and up.** PR 2883 (`claude/atlas-figma-api-crawl`) brings the full Figma history into
the Figma view: 17 files, 2,643 events and 1,088 internal design comment texts (3,039 records). It is never in
`_guest/` and never on a guest-open page.

**claude.ai until the move.** Garrett chose to wait for the website rather than split the claude.ai map. The map
stays as it is (`--guest` build, last published 2026-12-12 as 1797043973-fa65) and gets nothing new that is Tadpole
only: PR 2883's Figma history is held off it.

**Refreshing the Figma history.** `python3 Tools/Build/froglet_atlas/fetch_figma.py --api --team 1020769194444025341`
needs a read-only Figma token in `FIGMA_TOKEN` or `FigmaToken` (the project environment uses `FigmaToken`) and
api.figma.com reachable. The current token has no `projects:read`, so it finds the team's library files plus every
file already in `files.json`; a token with `projects:read` lists every team file. The account is a viewer seat, so
Figma allows only a few whole-file reads a month: the script skips them when a page list is known and keeps earlier
data when Figma refuses. Never put the token in a file, log or page.

## The analytics hook-up that goes with the move

Garrett asked (2026-12-09) for every loop to be measurable. 16 Current loops wait on an event the game does not send;
14 events would cover them (a 15th measures inside Brood Rush), ranked by value, each with the method it fires in:
the table is `Docs/Analytics/ANALYTICS_HANDOFF.md` section 10 (source: `Docs/LoopAtlas/instrumentation-plan.yaml`; in the atlas:
Data view > Blind spots, and the `measurable` lens). Nine more loops need no code: they are `game_completed` split by
`game_mode`, or the D1/D7 KPIs.

## Checks

- `node --test Docs/LoopAtlas/web/server/test/*.test.mjs`: files behind roles, accounts (sign up, sign in, lock-out,
  Cosmic Shore sign-in against a fake Unity), roles and claiming Frog, the guest door and the guest-safe copy,
  `/api/me`, the database rules, queries, steward import, live runs, the hub, the chat and who is online, and the
  page runtime against the claude.ai contract. Also run by the Froglet Atlas check workflow.
- `python3 Tools/Build/froglet_atlas build --web site`, then `npx wrangler dev` in `server/` to click through it.
- `npx wrangler@4 deploy --dry-run` validates the config and bundles the Worker (run 2026-12-12). The deploy step's
  set-up logic was run against stubbed `curl` and `wrangler`.
- Run for real since 2026-12-12: the deploy. Not yet: a real Cosmic Shore sign-in against Unity and a live run dispatch.
