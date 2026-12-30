# Track Forge and the Froglet Atlas: a plan to decide from

Asked by Yash, 2026-12-30: build Track Forge inside the Froglet Atlas, so any team member can change a track there and
have "the Claude inside the atlas" build it in Unity; or just share the artifact? This is a plan only. Nothing was
built, published or changed. Everything below was read from the repo on `Ys-work` (2026-12-30).

## Short answer

Yes, it can be done, and it is a good idea in one form: **one Track Forge page, kept in one place in the repo, shown
inside the atlas as a lab, with the recipe sent through the atlas's propose, plan and enact.** Rebuilding it as a
second page in the atlas (a full workbench copy) is the costly form and is not recommended. Only sharing the artifact
is the cheapest, but it leaves the team's tracks in a private store with no approval and no history.

## 1. What is true today

**Track Forge.** One page (`Docs/Studios/TrackForge/index.html`, 62 KB) plus the generator (`track.js`, 80 KB) and
checks (`check.cjs`). Confirm writes `tracks/<vessel>` in Yash's own artifact store (`index.html:819`): one document
per vessel, the last write wins, no history. The game reads none of that. The game reads a **file in the repo**:
`Tools/Build/track_forge/scarab_rally_recipe.json` (the line, `confirmed`), from which
`author_scarab_rally_track_forge_assets.py` writes `ScarabRallyTrackForgeData.cs`. So the recipe already has two
homes, and the repo file is the one that ships. Track Forge is on `Ys-work`, **not on `bleeding-edge`** yet; the
atlas is built and republished from `bleeding-edge`.

**How an atlas workbench works** (`Docs/LoopAtlas/CONTRIBUTING.md` "Add a workbench", `PROCESS.md`, `ACCESS.md`):

- It edits the **model** (YAML under `Docs/LoopAtlas/`), never the game (`CONTRIBUTING.md` rule 1).
- The page may write only `requests` (Propose) and a plan or enact as `decisions` (Editors of the artifact; today
  Garrett) or the author's signed `moves/<id>`. No new collection, no new database rule (rule 2). The atlas's store
  has no `tracks` collection (`.claude/skills/loop-atlas/SKILL.md` step 7 lists the rules).
- Who may press: Propose role and up propose; Plan role (nobody yet) plans; Initiate (Garrett, Caleb, Shombith,
  Yash) enacts. The page only hides buttons; the steward run enforces roles (`ACCESS.md`).
- An enacted change becomes an intro plus **work orders**, one per area, each naming a skill, written to
  `Docs/LoopAtlas/<things>/<id>.md`; "Copy the prompts" puts the same text on the clipboard.
- `plan`, `enact` and `done` refuse `--by Claude` (`PROCESS.md`). They are a person's decisions.
- There is also a cheap kind: a **form workbench**, one entry in `model/workbenches.yaml`, that shows a form on a
  card, writes one `requests` row and carries a prompt (`VIEWS.md` 5.2). No new page.

**Is there a Claude inside the atlas that builds?** Partly (`Docs/LoopAtlas/LIVE_RUNS.md`):

- A press on Enact can fire a scheduled task that starts a **Claude Code cloud session** in the presser's own
  account. That session attaches the repo, checks the atlas's record that an Initiate person enacted it, applies the
  change to the model, does the work order, pushes, opens a **draft PR** and reports to the atlas's Builds list.
- Today a press starts a run only when the presser is an **Editor** of the atlas artifact; anyone else's press files
  an ask and fires nothing ("Pressing Start is the enact"). Each initiator also needs a fast-path task made once in
  their own Claude project. Otherwise the daily steward run takes at most one queued build order, or a person pastes
  the copied prompts into their own session.
- The card's **Ask** box is the viewer's own Claude answering from the card. It changes nothing.
- **No session runs Unity.** No Unity runner is in CI (`CLAUDE.md` Testing). The cloud session can run the author
  script, its `--check`, `unity_refcompile` and the ship gates. A person flies the track in the editor and signs off.

**The atlas already shows labs.** `Docs/LoopAtlas/labs/labs.yaml` lists 65 labs; 24 have their page in the repo
(`home: repo`, `source: Docs/Studios/...`) and the build copies each to `labs/<id>.html` beside the atlas
(`Tools/Build/froglet_atlas/labs.py`). The glossary says a **studio** is the source of truth for what it tunes and a
workbench edits the model and sends work. By the atlas's own words Track Forge is a lab or studio, not a workbench.

## 2. The options

| | (a) Share the artifact | (b) A Track Forge workbench page in the atlas | (c) One page, shown in the atlas; recipe through the atlas |
|---|---|---|---|
| What it is | Yash shares the artifact; people confirm there; a session runs the author script | A new `page/tracks.template.html` holding the tool, with Propose, Plan, Enact, a steward step and work orders | Track Forge listed in `labs.yaml` with its repo source (the atlas publishes that same file); a form workbench on each Time-game card takes the recipe line and sends it through propose, plan, enact |
| Source of truth for a recipe | Two: the artifact store and the repo file. They can disagree | Three places hold it in turn (atlas `requests`, the model YAML, the repo file) unless the YAML points at the repo file | One: the repo file per game. The atlas row is only the request to change it |
| Who may change a shipped track | Anyone the artifact is shared with as a contributor; no roles | Atlas roles; only an Initiate person enacts | The same atlas roles, with no new page |
| Two people on one track | Last write wins, silently | Each proposal is its own row; a person picks one | The same as (b); and the PR shows the diff of the line |
| History and approval | None | Ledger, PR, `approvals.py` | Ledger, PR, `approvals.py` |
| Build it in Unity | A person starts a session by hand | Enact, then a live run or copied prompt runs the author script; draft PR; a person flies it | The same as (b) |
| Upkeep | One page | A second copy of a 142 KB tool inside a template other sessions edit; drift between the two copies changes tracks | One page. `track.js` stays the one generator the author script hashes |
| Atlas rules | None touched | Bends "edit the model, not the game" unless recipes become model fields; needs steward code | Fits: a lab entry and a form entry are both existing patterns |
| Cost | Minutes | Large: a page, `write_html`, the tab, a steward step, tests, a republish; Garrett's lane throughout | Small: two manifest entries, one small change to the page's Confirm, one author script per game as each is built |
| Main risk | Tracks decided where nobody reviews them | Drift, page weight, collisions on `froglet.template.html` | The page must behave in two hosts (below) |

Points that hold for every option:

- **Drift.** `ScarabRallyTrackForgeData.cs` carries a hash of `track.js`. A copy of the generator in an atlas page
  that differs by one number shows a track the game will not build. Only one `track.js` may exist.
- **Two hosts for one page (c).** Inside the atlas the page cannot write `tracks/<vessel>`. Confirm there must become
  "Propose this recipe" (a `requests` row) or "Copy the line". The lab build copies one file, and `index.html` loads
  `track.js` beside it (`index.html:169`), so the build must also copy or inline `track.js`.
- **Owners.** `Docs/TEAM.json` `owners` names only two areas (activation, backend); no game has an owner there.
  `who_works_where.py` shows Yash on Scarab Rally and Track Forge. This checkout had only `Ys-work`, so other
  people's in-flight branches on the six games were not checked. The atlas lane (`loop-atlas`) is Garrett's.
- **Canon.** Track Forge holds vessel and game names, circuit outlines and tuning numbers, no story. The atlas is
  shared with the team; website guests read Onboarding only (`ACCESS.md`). Keep the lab out of guest views. No
  conflict with the first rule was found.
- **Honest wording.** "Build it in Unity" means: the author script writes the laps as C# data, the checks that run
  in the cloud pass, a draft PR opens, and the Unity test goes in `Docs/UNITY_VERIFICATION_CHECKLIST.md`. A person
  flies it before it merges.

## 3. Recommendation

**Option (c).** It gives what was asked (the same Track Forge, opened inside the atlas, a change sent from the atlas,
built by a session the atlas starts) with one page, one generator and one recipe file per game. It adds roles,
history and a named person on every shipped track, which the artifact store cannot give. Option (b) pays for a second
copy to get the same result. Option (a) can stay as Yash's private bench for drafts; it stops being where a track is
confirmed.

The repo file becomes the only confirmed recipe. The artifact store's `tracks/<vessel>` is then a draft at most.

### Steps, smallest first

1. **Decide** (questions below). No build until Yash and Garrett answer 1 to 3.
2. **Get Track Forge onto `bleeding-edge`** (it is only on `Ys-work`). The atlas cannot show it before that.
3. **List it as a lab:** one entry in `labs/labs.yaml` (`source: Docs/Studios/TrackForge/index.html`, `for:` the six
   game ids), and have the lab build carry `track.js`. Track Forge then opens from the Labs view and from each
   Time game's card. This alone answers "inside the atlas" for reading and trying.
4. **Add the form workbench** "Track recipe" in `model/workbenches.yaml` for the Time-game cards: one field (the
   line), a prompt that names the game's author script with `--line "<line>" --confirmed`, then `--check`, the
   verify rule and the checklist entry. Change the page's Confirm so that in the atlas it fills that form.
5. **One generic author script** when the second game is built, so each new game adds a recipe file and an exporter,
   not a new copy of the Scarab script.
6. **Live runs for the team** only if Garrett wants presses by people other than him to start a build.

Steps 3 and 4 are atlas work in Garrett's lane: they go through `/froglet-atlas`, `approvals.py check` and his yes.

## 4. Decisions

For Yash:

1. Is the repo file per game the one confirmed recipe, with the artifact store kept only for drafts?
2. Keep the private artifact as your own bench, or retire it once the atlas shows the lab?
3. Who may enact a track change for a game: any of the core four, or only the person who built that game?
4. Should a recipe that fails one of the page's checks be sendable at all, or only with a note?

For Garrett (the atlas lane):

5. May Track Forge be listed in the atlas as a lab with a form workbench on the Time-game cards (option c)?
6. If a full workbench page is wanted later (option b), is a second workbench page acceptable in the atlas?
7. Should Initiate people other than you be able to start a live run from a press (they would need to be Editors of
   the atlas artifact, or the page must accept a signed move), or is "Copy the prompts" enough for now?
8. Should the six Time games get owners in `Docs/TEAM.json`, so an enacted track waits for that owner?
