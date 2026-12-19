# The Froglet Atlas as the one hub: plan (draft for discussion)

**Status: DRAFT, 2026-12-19, raised by Yash. Nothing here is decided.** It records what exists, what Yash wants, where
the two differ, and the questions for Garrett and Shombith. Owners: Shombith heads tooling, Amoebius, the Hub and Koto,
and anything posted to a live backend goes through him; Garrett owns the Atlas model (lane `loop-atlas`), canon and the
four games' direction.

This repository is public. Details of the Hub and of Froglet's private repositories are left out on purpose: they are
in the Hub's own documentation (`froglet-studio/froglet-tools`, private).

## 1. The short version

- **Most of the vision is already built or in flight**, by Shombith and Garrett, between 2026-12-11 and 2026-12-18. The
  desktop app is called the **Froglet Hub**; the **Froglet Atlas** is the map and website inside it.
- The pipeline Yash describes is already Shombith's wording for Cosmic Shore (2026-12-12): "planning as artifact ->
  building in amoebius -> building in unity for batch tests".
- **The largest gap is the one Yash cares about most: "simulates exactly like the game" is not proven.** Amoebius's
  parity scoreboard shows 0 of 33 subsystems proven against Unity; the last run against Unity recordings was 2026-10-07.
- Three smaller gaps: join a teammate's running game from the people list, discipline groups (developer, designer,
  tester), and one testing system that holds play tests, feedback and results.
- No single written plan covers all four games' pipelines. The pieces are spread over the documents in section 12.
- **Yash's additions, 2026-12-19 (section 11), build on the Hub's own direction:** keep the Hub live on the web, add a
  phone layout, and let a device install only the piece a test needs and offer to remove it afterwards.

## 2. What exists today

| Piece | What it is | Where |
|---|---|---|
| Froglet Atlas (map) | One page of many views (loops, fleet, code, lore, tasks, tests, people) with lenses, layers and workbenches | Here: `Docs/LoopAtlas/`, `Tools/Build/froglet_atlas/`. Moving to the private repo `froglet-studio/froglet-tools` (`atlas/`); cut-over PRs froglet-studio/Cosmic-Shore#2889 and #2890 are open |
| Atlas website and server | A Cloudflare Worker with its own accounts, the roles Guest, Tadpole, Froglet, Frog, chat rooms, who is online, sticky notes, a dictionary over MCP. Live since 2026-12-12 | `Docs/LoopAtlas/web/PORT.md`, `WEBSITE.md` |
| Live runs | Press Enact on a card, a Claude session builds it, the map shows each stage, then lists an Amoebius scene per check and takes a sign-off (Feels right / Something is off / Broken) | `Docs/LoopAtlas/LIVE_RUNS.md` |
| Froglet Hub | A Windows desktop app around the live Atlas (Shombith, December 2026). It installs Amoebius, plays an Amoebius scene in place over an Atlas circle, and lists Koto's builds (Play, Install, Open editor). It also covers communication, setting up a new PC and changing a feature with Claude beside the game | Its own documentation (private). Named here in `Port/docs/LAUNCHER.md`, `.github/workflows/amoebius-release.yml`, and in Before the Sky's `docs/koto/TEST-LOOP.md` |
| Amoebius | Froglet's own .NET engine that compiles and runs Cosmic Shore's game code without Unity, plus the launcher. `amoebius://play/<Mode>?i=2&p=3` opens one scene; the Hub plays a scene in place over an Atlas circle | `Port/`, `Port/docs/LAUNCHER.md` |
| Amoebius online | Its own implementation of the Netcode model over its own UDP transport, UGS Relay and UGS Lobby; network simulator, stats, faults. The live UGS check "waits for the owner" | `Port/docs/MULTIPLAYER.md` section 7 |
| Koto | Froglet's own engine for **Before the Sky** (Shombith, 2026-12-13): a standalone Windows editor with Claude built in, a deterministic sim, a Together button for multiplayer on one PC. Every pull request is a playable build the Hub lists | `froglet-studio/before-the-sky`: `engine/`, `docs/koto/` |
| Unity side | The Froglet Atlas editor window | `Assets/_Scripts/Editor/Atlas/` |
| Vessel workbench | Edit a vessel's ability matrix on the Atlas and propose, plan or enact a rework | `Docs/LoopAtlas/page/vessels.template.html`, `Tools/Build/vessel_rework.py` |

## 3. Corrections to the picture

- **The fourth game is Slipstream**, not Slipstring: the other tabletop game (`Docs/LoopAtlas/web/WEBSITE.md`).
- **Koto is Before the Sky's engine, not Windrift's.** Windrift (the Tumult tabletop game under its new name) is a web
  game with its own deterministic JavaScript engine. It runs in a browser, so the Atlas plays it directly. No
  go-between engine was found, written or planned, for Windrift or Slipstream.
- **Only Cosmic Shore ships on Unity.** Koto is where Before the Sky ships ("Unity and Unreal are out", Koto
  `DECISIONS.md`), so "go-between, then Unity for the visual pass" is Cosmic Shore's pipeline only.

| Game | Where it is built and tested fast | Where it ships |
|---|---|---|
| Cosmic Shore | Amoebius | Unity |
| Before the Sky | Koto | Koto |
| Windrift | its own JS engine, in the browser | the web |
| Slipstream | no go-between engine found | its own repository (private) |

- **A standing decision says the opposite of "one tool".** `Docs/TOOLING_DECISIONS.md` section 6, 2026-10-19, Shombith:
  "One tool that builds every Froglet game? No." The Hub (2026-12-13) has since become that tool in practice. The
  decision record should say so, in Shombith's words.

## 4. The vision against what exists

| Yash's item | State | Gap |
|---|---|---|
| Atlas, then go-between engine, then Unity | Built for Cosmic Shore up to Amoebius: a card or live run opens its Amoebius scene | Nothing opens the Unity editor from the Hub. Small: one Hub command |
| The go-between simulates exactly like the game | Game code is the same code (all `Assets/_Scripts` compile unmodified). The engine under it is not proven equal | Section 5. The largest gap |
| Mechanics and multiplayer tests faster than Unity | Engine tests run in about 70 s with no GPU; headless players; network simulator | Whether an Amoebius client and a Unity client can share one session is not stated in the docs read |
| Members panel, who is online | Built: People and who is online on the Atlas website (`WEBSITE.md`); the Hub adds more | Groups are permission roles only. No developer / designer / tester groups |
| Who is working where | Exists in the repo: `/swimlanes`, `who_works_where.py`, the Atlas's People and Team views | Not joined to the live people list |
| Join someone's Amoebius session | Parts exist: START ONLINE through UGS Lobby, scene links with seats | No "join this person's game" from the people list |
| Open Amoebius on demand | Built: `amoebius://`, `play_amoebius`, in place over the map | None |
| Chat, voice, presence | Chat rooms and who is online are on the Atlas website; calls are in the Hub | None found |
| Testing built in | Parts: live-run sign-offs, scene sign-offs, the Tests view, the Bug Ledger, the QA backlog | No single place for a play test, its feedback and its result |
| A new intern learns alone | Parts: Onboarding (the only view a Guest sees), the Hub's Setup tab, changing a feature with Claude beside the game | Never measured with a real newcomer |
| "We need nothing more" | Git, CI, Notion, Figma and Drive are read into the Atlas as snapshots | Out of reach for now; not a goal for this plan |

## 5. How mechanics stay exactly equal to Unity

Facts (`Port/docs/PARITY.md`, `Port/docs/ROADMAP.md`):

- Amoebius compiles and runs the game's own scripts unmodified, so vessel, scoring and mode logic are the same code.
- What can differ is underneath: the player loop and execution order, physics queries and contacts, `Random`
  sequences, input devices, animation, and the network stack (Amoebius does not use Netcode for GameObjects' code).
- The scoreboard: 0 subsystems Faithful, 28 Approximate, 5 Missing. Faithful means within tolerance of a Unity
  recording. The last run against Unity recordings was 2026-10-07, on three scenarios. Input replay is Missing.
- The roadmap's M1 (playing in Amoebius is indistinguishable from Unity) targets Q2 2027.

So today a result in Amoebius is a strong hint and not a proof. Proposal, for Shombith to accept, change or refuse:

1. **A mechanics-exact tier ahead of M1.** Only the sim channels (transforms, state, events, random), no rendering,
   first for the games of the six Beta vessels.
2. **Unity records, Amoebius replays.** One input recording per test scene, flown in Unity to make the golden, then
   replayed in Amoebius and compared. This needs the input replay that the scoreboard lists as Missing.
3. **The Atlas shows the proof.** Each Amoebius test scene carries a badge: Proven (with the date of the golden) or
   Unproven. A sign-off on an Unproven scene is a feel check; the mechanic is confirmed in Unity.
4. **A stale golden is a failed check**, so a change to a vessel's flight re-records it.

## 6. Target architecture

1. **The Hub is the shell.** One place, signed in once, that holds the Atlas, people and calls, engines, setup and
   tests. It is a desktop app whose pages are already served live on the web; section 11 adds to that.
2. **The Atlas is the map of the work.** Every game joins through its own manifest (planned by the Atlas's
   owners); a card is the place to read, change, play and sign off one thing.
3. **Each game names its fast engine and its ship target** (the table in section 3). The Hub opens either from a card.
4. **People.** Roles stay as permissions. Groups are added as labels a Frog edits. The people list shows each
   person's lane and, when they are in a game, a Join button.
5. **Tests.** One view: a play test is a scene, the people in it, their feedback and the result, kept with the card.
6. **Claude.** Unchanged: the person's own Claude Code beside the game (FOCUS, Koto's panel, the Hub's change flow).

## 7. Phases

| Phase | What | Owner to ask |
|---|---|---|
| 0 | Agree this plan. Yash installs the Hub and gets a role. Record that the Hub supersedes the 2026-10-19 "no one tool" row. Retire the Vessel Studio artifact (section 8) | Yash, Shombith |
| 1 | Cosmic Shore end to end for one real change, the Stoat's black hole (section 10): card, Open in Amoebius on its branch, sign-off, Open in Unity. Then the same for the Beta six | Shombith (Hub, launcher), Yash |
| 2 | The mechanics-exact tier and the Proven badge (section 5), for the six vessels' games | Shombith (engine), Yash (Unity recordings) |
| 3 | Join a teammate's Amoebius game from the people list; two-machine multiplayer tests started from a card | Yash (multiplayer), Shombith (Hub, UGS) |
| 4 | Groups, and lanes on the people list | Shombith, Garrett |
| 5 | The testing view | Yash proposes, Garrett and Shombith agree |
| 6 | The intern test: one newcomer goes from installer to a merged change alone; fix what stops them | Shombith, Caleb (onboarding) |
| 7 | The other three games join through their manifests | Garrett |

Phases 2 and 3 serve co-op and the elemental loop directly (faster, trusted mechanics and multiplayer tests). The rest
is tooling.

## 8. Retiring the Vessel Studio artifact

The artifact (https://claude.ai/artifact/3igBJJbNvJjsfJoBJnAMPa) is Yash's own, public, last published 2026-11-03.
`Docs/TOOLING_DECISIONS.md` section 6 left its future with the team, with Yash driving it. Yash, 2026-12-19: it is far
out of sync and not needed.

Deleting the artifact is the small part. About 200 files name the studio. What retirement touches:

| Kind | Files |
|---|---|
| Rules | `CLAUDE.md` ("Amoebius and the Vessel Studio"), `Docs/claude/AMOEBIUS_AND_VESSEL_STUDIO.md`, `Docs/TOOLING_DECISIONS.md` section 6 |
| Skills | `/vessel-studio` (with `build_artifact.py`, `check_studio.cjs`, `parity_gate.py`, `sync_job.py`), `/artifact-to-unity`; mentions in `/vessel`, `/vessel-ai`, `/labmaker`, `/fleet-codex` |
| Hook | `.claude/hooks/vessel_studio_nudge.py`, registered in `.claude/settings.json` |
| Tools | `Tools/Build/studio_to_unity.py` (the drift gate) and about 13 more under `Tools/Build/` |
| Pages | `Docs/Studios/VesselStudio/**` and the other studio pages (71 files). The Atlas site also serves these as labs |
| Unity | 44 scripts under `Assets/_Scripts` name it, including FrogletTools > Vessels > Vessel Studio |
| Amoebius | 11 files under `Port/src`: the VESSEL STUDIO page and its backend |

Proposed scope, least first:

1. **Now, on Yash's yes:** delete the artifact; rewrite the rule ("the artifact is the one source of truth, Unity is
   its clone" ends; Unity's assets are the truth); mark the two skills retired; switch the hook off; add a row to the
   decision record. Entries in `Docs/Approvals/` for Shombith (tooling, his decision row) and Garrett (his sessions
   added studios, and "artifact to vessel selector in toybox" is his stated workflow, which `/labmaker` keeps).
2. **Kept:** the studio pages in `Docs/Studios/` stay as labs, which the Atlas already serves.
3. **Later, each its own change:** the Unity window, the Amoebius page (Shombith's), the drift gate and tools.

## 9. Open questions

**For Garrett**
1. Is there one written plan for the four games' pipelines? This search found only the pieces listed below.
2. For Cosmic Shore, is the order card, Amoebius, Unity, with Unity as the visual pass only? Or are mechanics still
   signed off in Unity?
3. Windrift and Slipstream need no go-between engine. Agreed?
4. The Atlas lives in a private repo and this one is public. Where should this plan live once agreed?

**For Shombith**
1. Is "Froglet Hub" the name of the app and "Froglet Atlas" the map inside it, and is the Hub the one tool now?
2. Is a mechanics-exact tier ahead of M1 worth its cost, and who records the Unity goldens?
3. Can an Amoebius client and a Unity client share one session? Has the live UGS check been run?
4. Join a teammate's game from the people list: is a lobby code inside an `amoebius://` link the right shape?
5. Groups beside roles: wanted?
6. Who may add to the Hub's code, and how should Yash's sessions work there without colliding with yours?

**For Yash**
1. Delete the Vessel Studio artifact, at the scope in section 8 step 1?
2. Which phases are yours? Recommended: 2 and 3, the proof of exact mechanics and multiplayer from the Hub.

## 10. Worked example: the Stoat's black hole (the first real case; Yash, 2026-12-19)

The change: the Stoat's hole as a real black hole (froglet-studio/Cosmic-Shore#2911, branch
`claude/stoat-hole-lensing`). Its look was agreed in a lab page, `Docs/Studios/BlackHoleLookLab.html`, on that branch.
A separate session is making the Stoat flyable in Amoebius there and will leave `Docs/Stoat/AMOEBIUS_STOAT.md` (not
on the branch yet when this was written).

### What works from the Atlas today

1. **Read.** Open the Stoat's card (Fleet view; the model is `Docs/LoopAtlas/model/fleet/Stoat.yaml`): its abilities,
   its games (Time: Slingshot, Charge: Shockfront, Space: Fulmen) and its reworks.
2. **Change.** Three ways start a Claude session on it: Enact and start on the card (a live run), the vessel
   workbench for an ability rework, or the Hub's change flow. Each starts from `bleeding-edge` on a new branch of its
   own.
3. **Fly in Amoebius.** The card lists the Stoat's test scenes, for example
   `amoebius://play/Slingshot?i=2&p=2&seed=7&scene=Slingshot/I2` (Slingshot and Shockfront, I1 to I4). One click
   opens the scene in Amoebius.
4. **Sign off.** Feels right, Something is off or Broken, under the scene on the card.

### Where it stops today

- **A link cannot name a branch.** A scene plays on whatever branch Amoebius's workspace holds (`LAUNCHER.md`, "Test
  scene links"). For the black hole, open Amoebius first, pick `claude/stoat-hole-lensing` on its PLAY page and press
  START; the links then play that branch.
- **A link cannot name a vessel.** Its keys are the mode, `i`, `p`, `seed` and `scene` (`TestSceneLink.cs`). Nothing
  puts you in the Stoat, and there is no link for the Toybox with a vessel picked. Fulmen has no test scene.
- **A session started from the Atlas cannot continue an open pull request.** It always starts a new branch.
- **Nothing opens Unity.** Open the editor on the branch by hand and fly the Stoat from the Toybox's Vessel Changer.
  The other direction exists: FrogletTools > Amoebius > Launch Amoebius opens Amoebius on Unity's branch.
- **The look is Unity's to judge.** The black hole is mostly shader work (horizon, photon ring, lensing, camera warp).
  Amoebius translates only part of the game's shaders (`Port/docs/ROADMAP.md`), so Amoebius answers "does the hole
  pull, capture and warp as designed" and Unity answers "does it look right".

### What has to be built

| # | What | Where | Size | Who to ask |
|---|---|---|---|---|
| 1 | A link names a branch: `...&branch=<name>`, checked against a strict pattern, refused when the workspace has unsaved changes | Amoebius launcher (`TestSceneLink.cs`, `LauncherJobs.cs`) | Small | Shombith |
| 2 | A link names a vessel: `...&vessel=Stoat` seats you in it, and a Toybox link for a vessel with no game for the feature | Amoebius launcher and player | Small | Shombith |
| 3 | **Open in Amoebius** on a vessel card and on a pull request or run: builds the link from 1 and 2 | The Atlas's pages | Small | Garrett, Shombith |
| 4 | **Open in Unity**: finds the editor for the project's version, opens the checkout on that branch (never a second editor on one project), lands in the Toybox with the vessel picked | The Hub, plus one editor script under `FrogletTools/` here | Medium | Shombith; the editor script can be Yash's |
| 5 | Start from the Atlas on an open pull request's branch | The Atlas's live run | Medium | Garrett |
| 6 | The Proven or Unproven mark on each scene (section 5) | Engine and Atlas | Large | Shombith, Yash |

With 1 to 4 built, the black hole's path is: Stoat card, Open in Amoebius on `claude/stoat-hole-lensing` (fly the
hole, sign off the mechanics), Open in Unity (judge the look, sign off), merge.

## 11. Additions to the Hub's own next steps: the Hub from the web (Yash, 2026-12-19; not decided)

This section adds to what Shombith and Garrett are already building. It reorganises nothing of theirs. Yash's aim:
people can develop from a phone. They type or speak, and they see the result on their screen. A device installs only
the piece a test needs (a Windows program, an Android APK, an iOS build), or the hardware comes from the cloud, and
after the test a prompt asks whether to keep the build or remove it.

### What is already there, and what this adds

| Already built or planned by its owners | The addition |
|---|---|
| The Atlas site already serves the Hub's page to a browser, behind sign-in (Shombith's direction: the Hub stays live, with nothing to download again) | A layout of that page made for a phone |
| The Hub plays one Koto build of a pull request without installing the engine (`docs/koto/TEST-LOOP.md` in Before the Sky's repository) | The same for a Cosmic Shore build, and for an Android build |
| Builds downloaded and launched from the Hub are among the Hub's own next steps | A keep-or-remove prompt after a test, and a list per device of the test builds still installed |
| Live runs: press Enact on a card, a cloud session builds it, the card shows each stage and takes a sign-off (`Docs/LoopAtlas/LIVE_RUNS.md`) | A cloud run of the game that puts a clip and numbers on the same card |
| The Atlas's Docs view shows every document under `Docs/` | This plan, where each card takes sticky notes |

### The few places that change someone else's work

Each is small, keeps what exists working, and goes in as its own pull request for its owner to review.

| # | Place | Change | Owner |
|---|---|---|---|
| 1 | The Hub's page, where an action needs the desktop app | In a browser, offer the web way instead (a web build, a cloud run) | Shombith |
| 2 | Amoebius test scene links (section 10, rows 1 and 2) | Two new keys, a branch and a vessel. Existing links keep working | Shombith |
| 3 | The Hub's page on the Froglet website | An "Open in browser" link beside the download. The download stays | Shombith, Caleb |
| 4 | `Docs/TOOLING_DECISIONS.md` section 6, "One tool that builds every Froglet game? No" | Reworded by Shombith, in his words, when he chooses | Shombith |

### Where a test runs: the lowest rung that answers the question

| Rung | For | State (sources in this repository) |
|---|---|---|
| 1. In the page | A game with a web build | Parts exist. Windrift is a web game. Cosmic Shore's web Toybox is uploaded by hand, last on 2026-10-22 (`Docs/LAUNCH/READINESS.md` section 5). To add: a web build per branch, linked from the card |
| 2. A cloud run that returns a result | "Does the mechanic work?", answered by a clip, pictures and numbers | Parts exist. Amoebius runs headless on a Linux runner and writes a session report (`Port/docs/ARCHITECTURE.md`, `Port/CLAUDE.md`). To add: starting it from a card and showing the result there |
| 3. A cloud machine you play on | Flying it from a phone with no install | Not built. Streaming costs money per hour. Amoebius in the browser (WebAssembly) is a future item with no date (`Port/docs/ROADMAP.md`, open gap 13) |
| 4. On your own device | What only real hardware shows: touch, heat, frame rate, a real network | Parts exist. Windows and Android builds can be made; Amoebius's APK has not run on a device yet (`Port/docs/ROADMAP.md`). To add: install from a card, and keep or remove |

### Keep or remove, by platform

| Device | Test piece | What Remove does |
|---|---|---|
| Browser | A web build | Nothing to remove |
| Windows | The player for one branch | A small helper deletes the folder |
| Android | An APK of that branch | The build asks Android to uninstall it; Android shows its own confirmation |
| iOS | A TestFlight build | An iOS app cannot remove itself. The Hub shows a reminder; TestFlight builds expire after 90 days |

### What this cannot promise

- The Unity editor does not run on a phone or in a browser. Unity's checks can move to the cloud; the editor cannot.
- Amoebius is not yet proven equal to Unity (section 5), so a cloud run in Amoebius is a hint and Unity confirms.
- Streamed play costs money, and Froglet Compute is paused (Shombith, 2026-11-06). Nothing here restarts it.
- iOS builds need a Mac and TestFlight.
- The desktop Hub stays, for everyone who runs Amoebius, Koto or Unity on a PC.

### Order of the additions

Each is useful alone and none waits on a decision, except 4. The first real case for each is the Stoat's black hole
(section 10).

| Step | What a person can do when it is done | Reviewed by |
|---|---|---|
| 1 | From a phone: sign in, read the map, chat, ask Claude for a change, sign off | Shombith, Garrett |
| 2 | Run in the cloud from a card and get a clip and numbers back; open a branch's web build | Shombith |
| 3 | Install one test piece on Windows or Android from a card; keep or remove; iOS through TestFlight | Shombith |
| 4 | Play a branch from a phone with no install, only if the cost is approved | Garrett, Shombith |
| 5 | Windrift, Slipstream and Before the Sky use the same card, test and sign-off flow | Garrett |
| 6 | Unity's tests and builds run in the cloud and report on the card | Shombith |

### What still needs an answer

Only these. Everything else arrives as a pull request, and the review is the answer.

1. **Shombith:** does any of the four places above clash with work in flight?
2. **Shombith:** should a test on a real phone use the Unity build until Amoebius has run on an Android device?
3. **Garrett:** will Froglet pay for cloud machines so a game can be played from a browser (step 4)?
4. **Garrett:** the six repositories under the Hub are the four games, the shared tools and the website. Correct?

## 12. Sources

- Garrett, 2026-12-11: "the atlas should be a new paradigm for rapid development, testing, design, definition, in a
  loop" (`Docs/LoopAtlas/LIVE_RUNS.md`); 2026-12-12: the Atlas moves to a shared repo that reads all four games
  (froglet-studio/Cosmic-Shore#2889); 2026-12-13: Before the Sky's direction (`Docs/BeforeTheSky/README.md`; `docs/VISION.md`
  and `docs/ENGINE.md` in its repo); 2026-12-14: a tight loop driven from the Atlas (`docs/koto/TEST-LOOP.md` there).
- Shombith, 2026-12-12: roles and the enact order (`Docs/LoopAtlas/web/PORT.md`); 2026-12-13: the Hub and Koto;
  2026-12-15: FOCUS (`Port/CLAUDE.md`).
- `Docs/TOOLING_DECISIONS.md`, `Docs/claude/AMOEBIUS_AND_VESSEL_STUDIO.md`, `Port/docs/PARITY.md`,
  `Port/docs/ROADMAP.md`, `Port/docs/MULTIPLAYER.md`, `Port/docs/LAUNCHER.md`, `Port/docs/ARCHITECTURE.md`,
  `Docs/LAUNCH/READINESS.md` (the web Toybox).
