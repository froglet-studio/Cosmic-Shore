# Roles on the Froglet Atlas: who may do what, and what enforces it

Garrett, 2026-12-10: "shombith will be porting this to our website like we did with tumult ttg. we will want different
accounts to have different permissions. some can view, some can propose, some can plan, and the core team of four can
initiate the work."

The words here (layer, step, propose, plan, enact, build order, request, decision, steward run) are defined in
`GLOSSARY.md`. How work moves between the layers: `PROCESS.md`.

## The four roles

Each role can do everything the roles above it can. Shombith named them on 2026-12-12: **Guest** (View), **Tadpole**
(Propose), **Froglet** (Plan) and **Frog** (Initiate); the ids in the files stay `view`, `propose`, `plan` and
`initiate`. On the website a Frog gives roles on the People page (`web/PORT.md` "Roles"); a role kept in
`model/access.yaml` is changed by a PR to that file.

| Role | Adds these steps | Layer it works on |
| --- | --- | --- |
| **View** (Guest) | Read every view, card and layer (on the website: Onboarding only, for now); copy prompts; take concept tests for your own profile; save views | none (reads) |
| **Propose** (Tadpole) | New ideas and Spark, notes and suggestions on cards, pinned comments, vessel rework proposals, asking for a step, queueing a test, signing off a test scene | Proposed |
| **Plan** (Froglet) | Plan (graduate to Planned), accept or decline a suggestion, decline an ask, drop a proposal | Planned |
| (Tasks page) | Propose: add, edit, assign and comment on tasks, and the calls inbox. Plan: plan a jog, set Critical, remove a task (`TASKS.md`) | none (project management) |
| **Initiate** (Frog) | Enact (graduate toward Current: opens a build order), start, done, drop a build order, the Build action | Current |

Who has which today (`python3 Tools/Build/froglet_atlas access` prints it):

- **Initiate**, the core team: Garrett, Caleb, Shombith, Yash (`CLAUDE.md`, `Docs/TEAM.json` `core`).
- **Propose**: the other collaborators in `Docs/TEAM.json` (Iggy, Andrew, aradia1, dbrutus, studyholic), who could
  already propose and ask before roles.
- **Plan**: nobody yet. Add someone with `role: plan`.
- Jake (call notes into tasks, the Tasks page; `TASKS.md`) has Propose.
- **Not on the roster** and **guests**: View (`default: view`, `guest: view`, Shombith 2026-12-12: "Guest (read only
  onboarding)"). On the website View reads only Onboarding (Garrett 2026-12-12: "the guests are only going to see
  onboarding for now"; `guest.WEB_GUEST_VIEWS`, `web/PORT.md`); Propose and up are members and read everything.
- **The website's guest door** (Shombith, 2026-12-12: "a guest account as well for just read"): anyone with the
  link may press "Look around as a guest" and read as a Guest, writing nothing. It is a setting of the Worker
  (`ATLAS_GUEST`, `ATLAS_GUEST_CODE`; [`web/PORT.md`](web/PORT.md)).

Area owners still apply on top of roles: graduation of an item in an area with an owner (`model/items.yaml`
`areas[].owner`, today ai = Yash and tooling = Shombith) waits for that owner or Garrett, even for an initiator.

Each person's ids: `claude` (the id the claude.ai map writes; the atlas's Profile shows yours), `froglet` (the website
account id, `a_...` since the atlas has its own accounts; the website's `/api/me` shows it) and `github`. An id left empty matches nothing. A roster name
whose claude id is empty counts as Propose at most, because a display name can be chosen and an id cannot.

## What enforces it, and where

A check done in the browser is not enforcement: anyone can open the console and write what the page would not. So the
pages only **show** what your role allows (buttons hidden or turned into "Ask to ...", a line saying your role), and
two other places **enforce** it.

| Where the atlas runs | Who may open it | What enforces the roles |
| --- | --- | --- |
| **claude.ai** (the map artifact today) | Whoever the artifact is shared with (claude.ai sharing) | **The steward run.** Only the steward writes the model (the YAML in the repo), and `loop_atlas.py gather` applies nothing beyond its author's role: an idea from someone with View, a plan from someone with Propose, an enact from someone with Plan all go to the hand list instead (tested in `loop_atlas.py self-test`). The model only changes through a PR, so a refused step changes nothing. |
| **The website** (Shombith's port) | Accounts whose role is at least View | **The Worker.** `web/atlas-rules.js` checks every write against the author's role on the server, stamps `by` and `at` itself, and refuses reads to `none`. The steward run still applies only what roles allow. |

What claude.ai's own database can and cannot hold:

- Its rules know only claude.ai's levels (Viewer, Contributor, Editor) and `{self}` paths, not our roster. So
  `requests`, `notes` and `pins` take writes from any Contributor, and their `by` is whatever the page wrote. The
  steward applies an idea, a rework or a suggestion only when that `by` has Propose or more. To keep someone to View on
  claude.ai, share the map with them as a Viewer.
- `decisions` take writes from Editors only (today Garrett), who name themselves.
- `moves/<your id>` is the signed path for Plan and Initiate: the database lets only you write your own document, so
  its author is its path, not a field. The pages write a person's plan, enact and drop there (an Editor still writes
  `decisions`); the steward checks the author's role from the path. This needs the map's declaration to carry
  `moves` (write admin) and `moves/{self}` (write interact): add both with `declare_capabilities` before publishing
  pages that write moves.
- Accepting or declining a suggestion (`verdicts`) stays with Editors on claude.ai. On the website anyone with Plan
  writes verdicts.
- Builds, test queues and sign-offs: the Build action runs a GitHub workflow, so GitHub's own permissions gate it
  too. The pages' Build, Test and sign-off buttons (PR #2712) should ask `mayDo('build')`, `mayDo('test')` and
  `mayDo('signoff')` like the other buttons when that work meets this branch.

## Website: what the port needs (Shombith)

**Built (2026-12-11):** a separate `froglet-atlas` Worker that reaches tumult-api's accounts through a service binding does all seven steps below; setup and move day are in [`web/PORT.md`](web/PORT.md).

The port builds on the same account system Tumult uses on www.froglet.games: the `tumult-api` Worker's accounts
(`users`, `identities`, `sessions`; sign in with Google, Discord or the Cosmic Shore account; TumultTTG
`docs/reference/ACCOUNTS.md`), and the same kind of path-rule store (`server/src/rules.js` `ruleFor`,
`server/src/store.js`). Nothing new is needed for accounts.

1. **The rules.** `web/atlas-rules.js` is written to drop into that store: `atlasRules({access, refuse})` returns a
   `ruleFor(path, kind, user, env)` in Tumult's shape (`read`, `write`, `owner`, `max`, `validate`, `writeIf`,
   `deleteIf`, `allow`). Delegate the `atlas/` prefix to it from the Worker's own `ruleFor`:
   ```js
   import { atlasRules } from './atlas-rules.js';
   import ACCESS from './access.json' with { type: 'json' };
   let ATLAS;
   export function ruleFor(path, kind, user, env) {
     if (String(path).startsWith('atlas/')) return (ATLAS ||= atlasRules({ access: ACCESS, refuse })).ruleFor(path, kind, user, env);
     // ... Tumult's own paths
   }
   ```
   Tested here with `node --test Docs/LoopAtlas/web/atlas-rules.test.mjs` (CI: Froglet Atlas check), and checked once inside a copy of
   Tumult's real `store.js` (core enact kept, a stranger's write and read refused with 403, a signed move kept).
2. **The roster.** `access.json` is what the atlas build writes to `views/access.json` (`froglet_atlas build`). Bundle
   it with the Worker. For a change that cannot wait for a redeploy, set `ATLAS_ROLES` (`<account id>:<role>,...`) in
   the Worker's variables, as Tumult does with `CANON_LEADS`; then put the same change in `access.yaml`.
3. **Ids.** Each person signs in on the website once and reads their account id from `/api/me`; it goes in their
   `froglet:` id in `access.yaml`. A guest account (no sign-in linked) is never more than View.
4. **`/api/me`.** Add `atlasRules(...).me(env, user)` to its answer (`atlasRole`, `atlasSteps`), so the page shows the
   right buttons.
5. **The atlas's own files.** The views (`views/**`, `index.html`, `loops.html`, `vessels.html`) hold studio data. If
   only accounts with View may read the atlas (`default: none`, as now), serve those files through the Worker behind
   `mayRead(env, user)`, not as public static files on the website.
6. **The page adapter.** The pages talk to `window.claude.use('db' | 'user' | 'room')`. As Tumult did with
   `T.Backend` (`tumult-worker` beside `claude-artifact`), give the atlas a provider that serves the same `db`
   (collection, doc, add, set, get, onSnapshot on `atlas/<collection>`), `user` (`me()` = `{id, name, canEdit: false}`)
   and `room` (presence) from the Worker. With `canEdit: false` every Plan and Initiate step goes through
   `moves/<id>`, which the Worker checks; or let the adapter write `decisions` directly, which the Worker checks too.
7. **The steward.** It needs to read the website's atlas database instead of the artifact's and write `applied`.
   Give it its own secret (like `CS_SYNC_SECRET`), and have the Worker set `user.steward = true` for a request that
   carries it; only the steward writes `applied`.

## Changing roles

1. Edit `model/access.yaml` (a person's `role`, their ids, `default`, `guest`, or a step's least role).
2. `python3 Tools/Build/froglet_atlas self-test` and `python3 Tools/Build/froglet_atlas access <name>`.
3. After it merges: republish the atlas (the pages read `views/access.json`) and redeploy the website Worker.
