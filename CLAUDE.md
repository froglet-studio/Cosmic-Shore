# CLAUDE.md — Cosmic Shore / Froglet Inc.

## Prime Directive

You are expected to work autonomously and persistently. Complete the entire task before stopping. Do not pause to ask for confirmation, approval, or clarification unless you are genuinely blocked on ambiguous requirements. If you encounter an error, debug and fix it yourself — attempt at least 3 different approaches before reporting the issue. Do not checkpoint, summarize progress, or ask "should I continue?" mid-task. Continue until all steps are done or you hit a hard wall.

When a task spans multiple files or systems, complete ALL of them in a single pass. Do not stop after the first file and ask if you should proceed to the next.

## TOP PRIORITY: the elemental vessel loop (Garrett, 2026-11-12)

"Pushing every vessel through this plan in a systematic way remains the highest priority for anyone who has any
cycles." When a person has no task for you, or asks what to work on, start here: **`/elemental-loop`**, or
`python3 Tools/Build/elemental_loop.py next`. The loop, per vessel and element: 0 a game kit (a Time, a Charge and a
Mass or Space arcade game), 1 fun (abilities and game together, one intensity), 2 the I1-I4 ladder (intro, fun,
challenging, very hard), 3 one AI on all four rungs; then per arena game (Regatta for Time, Broadside for Charge,
Brood Rush for Mass and Space together, balanced on net control of space): 4 an environment creator trained against
the fixed AI pool, 5 the plateau's vessel imbalance tuned and sent back to steps 2-4 until no step 5 is needed. Each
loop needs fewer people. **2026-11-17: each vessel's Mass and Space games merge into one Mass-Space game (team play, up to 9
vessels, 3 per team); games that teach no element are Party** ([`Docs/ArcadeRestructure/PLAN.md`](Docs/ArcadeRestructure/PLAN.md)). Process: [`Docs/ElementalLoop/PLAYBOOK.md`](Docs/ElementalLoop/PLAYBOOK.md); board:
`Docs/ElementalLoop/STATUS.md` (generated); sign-offs: `loop.json`, written by `elemental_loop.py set`.

## Where everything else lives (read the topic file before touching its area)

This file holds only the rules every session needs, in short. **Every passage that used to be here is kept word for
word in a topic file under `Docs/claude/`** (moved 2026-12-03 to cut what each session reads on every turn); the full
index, with each file's description and section list, is [`Docs/claude/INDEX.md`](Docs/claude/INDEX.md). To find a
passage quoted from the old CLAUDE.md: `grep -rn '<phrase>' CLAUDE.md Docs/claude/`.

The full text of this file's own sections: [`TEAM_WORKFLOW.md`](Docs/claude/TEAM_WORKFLOW.md),
[`AMOEBIUS_AND_VESSEL_STUDIO.md`](Docs/claude/AMOEBIUS_AND_VESSEL_STUDIO.md),
[`LOCKED_RULES.md`](Docs/claude/LOCKED_RULES.md), [`TESTING_AND_CI.md`](Docs/claude/TESTING_AND_CI.md),
[`EDITOR_TOOLING_AND_PREFABS.md`](Docs/claude/EDITOR_TOOLING_AND_PREFABS.md), [`NEVER_DO.md`](Docs/claude/NEVER_DO.md),
[`SESSION_HABITS.md`](Docs/claude/SESSION_HABITS.md).

Read the file before touching its area:

| Area | Read |
|---|---|
| What to work on; the elemental loop | `Docs/ElementalLoop/PLAYBOOK.md`, `/elemental-loop` |
| Lanes, hand-offs, approvals, red trunk | `/swimlanes`, `/approve`, `/trunk-doctor`, `Docs/TEAM.md` |
| Project, structure, modes, key systems | `Docs/claude/ABOUT_PROJECT.md`, `PROJECT_STRUCTURE.md`, `GAME_MODES_AND_CONTROLLERS.md`, `KEY_SYSTEMS_AND_CONVENTIONS.md`, `DOCUMENTATION_INDEX.md` |
| Architecture (SOAP, DI, bootstrap, input) | `Docs/claude/ARCHITECTURE_CORE.md` |
| Writing or reviewing C# | `Docs/claude/ANTI_PATTERNS.md`, `AGENT_FIRST_ARCHITECTURE.md`, `NEVER_DO.md` |
| Designing gameplay | `Docs/claude/DESIGN_PHILOSOPHY_EMERGENCE.md`, `DESIGN_BRIEF.md`, `PRINCIPLES.md` |
| Ecology, fauna, flora, HyperSea | `Docs/claude/ECOSYSTEM_DESIGN_PRINCIPLES.md` (LOCKED), `/ecology` |
| Impacts, PvP, audio (FMOD) | `Docs/claude/IMPACT_EFFECTS_AND_AUDIO.md` |
| Multiplayer, party, friends | `Docs/MULTIPLAYER_START_HERE.md` first, then `Docs/claude/MULTIPLAYER_AND_SOCIAL.md` |
| AI (any) | `Docs/AI_SYSTEM/README.md`, `Docs/AI_SYSTEM/AI_PLAN.md`, `Docs/claude/FTUE_DIALOGUE_AI.md` |
| FTUE, dialogue | `Docs/claude/FTUE_DIALOGUE_AI.md` |
| Menus, UI, HUD | `Docs/UI_STYLE_GUIDE.md`, `Docs/MENU_REDESIGN_B.md` (Frogma), `Docs/claude/MENU_AND_LAVA_LAMP.md`, `VESSEL_HUD_AND_ELEMENTS.md` |
| Vessel models, icons, pilot art | `Docs/VesselModels/README.md`, `Docs/Icons/ABILITY_ICON_SKILL_PLAN.md`, `Docs/Pilots/PORTRAITS.md` |
| Vessel Studio, test range | `Docs/Studios/VESSEL_STUDIO_PLAN.md`, `VESSEL_STUDIO_VISION.md`, `VESSEL_TEST_RANGE_PLAN.md` |
| Voyages | `Docs/Voyages/HANDOFF.md`, `Docs/Voyages/DEPTH.md` |
| Shaders, orthographic views, performance | `Docs/claude/SHADERS_AND_PERFORMANCE.md`, `Docs/ProvenWin/PLAYBOOK.md` |
| Launch, stores, live ops | `Docs/LAUNCH/READINESS.md` |
| Compute (paused) | `Docs/Compute/README.md` |
| Plugins, connectors, session deck, videos | `Docs/claude/PLUGINS_AND_CONNECTORS.md`, `SESSION_DECK.md`, `VIDEOS_AND_PREVIEWS.md` |
| Skills to train next; tooling decisions | `Docs/SKILL_TRAINING_PLAN.md`, `Docs/TOOLING_DECISIONS.md` |

## Team: know who works where, and build on each other's work (read before working)

Built by **Garrett, Caleb, Shombith and Yash** (the core four, equal weight) plus collaborators, almost all through
Claude sessions. Full text: `Docs/claude/TEAM_WORKFLOW.md`; rules: `Docs/TEAM.md`. **Every session:**
- **Find your lane: `/swimlanes`.** Anything bigger than a couple of prompts and one PR gets a lane. An OCCUPIED lane
  (someone's unmerged work pushed in the last 7 days) is a heads-up: tell your person.
- **Only a swim lane collision waits.** Before committing: `python3 Tools/Build/approvals.py check --me <person>`.
  Exit 2 = collision: stop and tell your person. Otherwise it goes through, and every person whose work it replaces,
  retires, renames or re-tunes gets an entry: `approvals.py add --to <them> ...`, committed with the change.
- **Look before you touch:** `git fetch origin`, then `python3 Tools/Build/who_works_where.py query <paths>`. Say who
  else works there, read their work and build on it. Look for what exists before building anything new.
- **Claim shared numbers** (enum values, `GameModes` ids, Netcode hashes, GUIDs) only after checking `bleeding-edge`
  AND the in-flight branches.
- **Leave a trail:** "Affects: <person>'s <area>" in the commit or PR.
- **`/ship` merges on a GO** into `bleeding-edge` with a merge commit; "PR only" stops at the PR.
- **Reports** on an area or person come from `python3 Tools/Build/team_report.py`, never from memory.
- **Hand-offs** go on the swim lanes board, only once your person says yes, and are never assignments. Editor tests
  your work leaves go in `Docs/UNITY_VERIFICATION_CHECKLIST.md`.
- **Owners:** `Docs/TEAM.json`. Shombith heads tooling (Amoebius, editor tools, skills, hooks). Anything POSTED to the
  live backend goes through Shombith first. Shombith leads activation; Caleb heads FTUE with him.

## Amoebius and the Vessel Studio (DECIDED 2026-10-19, `Docs/TOOLING_DECISIONS.md` §6)

Amoebius stays (Shombith drives it; Unity is what ships). The Vessel Studio is an artifact, never engine work: keep
studio work out of `Port/`. Do not ask whether either helped. For vessel work, offer the Vessel Studio in one line
(https://claude.ai/artifact/3igBJJbNvJjsfJoBJnAMPa, `/vessel-studio`); the artifact is the source of truth and
`/artifact-to-unity` clones it into the game ("bring it to Unity" = flyable from the Toybox's Vessel Changer). Never
build a Unity tuning window that re-draws studio parameters. Full text:
`Docs/claude/AMOEBIUS_AND_VESSEL_STUDIO.md`.

## Rules locked by their owners

Each rule's full text, its owner's words and why are in `Docs/claude/LOCKED_RULES.md`.

- AI learning is automatic (LOCKED, Yash, 2026-10-26): never ask a person to run a learner, report or test command.
  AIs train in each vessel's own minigames, never in Regatta.
- AI training serves one plan (LOCKED, Garrett, 2026-11-02): read `Docs/AI_SYSTEM/AI_PLAN.md`; every AI commit says
  `Plan step: <id>`. Froglet Compute is PAUSED (Shombith, 2026-11-06): queue no job, send no run.
- A game mode never changes the vessel (LOCKED, Shombith, 2026-10-31): a mode changes track, environment and AI only.
- Performance never changes the design (LOCKED, Yash, 2026-11-27): fewer prisms, trails, creatures or effects needs a
  person's yes and `Design-approved-by:` in the commit; run `python3 Tools/Build/check_perf_design.py`.
- Every colour comes from the colour set (LOCKED, Garrett, 2026-11-10): `python3 Tools/Build/colour_trace.py --check`.
- Also LOCKED, in their topic files: PvP is petals only and every sound is an exposed field
  (`IMPACT_EFFECTS_AND_AUDIO.md`), the four-icon ability row (`VESSEL_HUD_AND_ELEMENTS.md`), the ecosystem principles,
  the guided-path rule (`FTUE_DIALOGUE_AI.md`), nothing in the world looks flat and world facts shown in 3D
  (`SHADERS_AND_PERFORMANCE.md`), prism movement (`DESIGN_PHILOSOPHY_EMERGENCE.md`).

## Testing

Edit-mode tests (Unity Test Framework, NUnit) live under `Editor/` folders, mainly `Assets/_Scripts/Tests/Editor/`.
**No Unity runner is attached to CI**: the bleeding-edge guard runs `Tools/Build/unity_refcompile`, which catches
`error CS` but is not a Unity compile. Workflows, test locations and the Unity CLI: `Docs/claude/TESTING_AND_CI.md`.

**The verify rule (LOCKED, Shombith, 2026-10-29): every C# commit passes `bash Tools/Build/unity_refcompile/run.sh`
plus `bash .claude/skills/ship/gates.sh`.** With an editor open, also use the `unity` CLI, or headless
`bash Tools/Build/verify_unity.sh --project <worktree>`. If neither real check ran, say so in the commit or PR and add
an entry to `Docs/UNITY_VERIFICATION_CHECKLIST.md`. Never claim a verification that did not run. Never run `eval` in a
loop against the open editor. Never weaken `UnityPipelineReleaseGuard`.

## Editor Tooling (a locked convention: read `Docs/TOOLING.md` before adding any `[MenuItem]`)

Every first-party editor tool lives under the one menu root `FrogletTools/` (discovered automatically; tag it with
`[FrogletTool]`), draws through `FrogletEditorPalette`, keeps its config in a ScriptableObject, and, if it writes
assets, records them with `FrogletToolChangeLedger` and draws `FrogletToolShipPanel` (its output is the deliverable;
`/ship` §2.5). Full text: `Docs/claude/EDITOR_TOOLING_AND_PREFABS.md`.

## Shared prefabs are single sources of truth (see `Docs/GAMECANVAS.md`)

A scene override beats the prefab, so a change meant for every mode is applied to the prefab. An override that NULLS a
reference fails silently: audit for `objectReference: {fileID: 0}`. Use a variant, never a copy. Per-mode values go in
config or code. Never bind a UnityEvent to a concrete controller subclass. Validate with Game Mode Prefab Kit before
committing a scene. Full text: `Docs/claude/EDITOR_TOOLING_AND_PREFABS.md`.

## Show the change, cheaply (read `Docs/claude/VIDEOS_AND_PREVIEWS.md`)

A change to how something LOOKS or MOVES is shown (a still, or a clip of 60 s max at 15 fps) instead of asking a person
to go and check. Read at most 3-4 frames, send with `SendUserFile`, never commit it, and say what only the Unity editor
can judge. A clip never replaces the verify rule.

## Spend few tokens (recommended to every collaborator, Yash, 2026-11-15)

- **Start a new session for a new task**; brief it in a few lines or point it at a hand-over note.
- **Leave a short hand-over note** when a task is parked.
- **No workflows or subagent fan-outs unless the person asks.** One session, one task.
- **Search before reading, and read the part you need.** Do not paste large output into the chat.
- **Prefer something the person runs for free** over a session doing it by hand each time.

## Code Style

- Clean, maintainable C# — favor readability over cleverness
- Use `[Header("Section Name")]` and `[Tooltip("...")]` attributes generously on serialized fields
- Use `[SerializeField]` with private fields, not public fields
- Pattern match where it improves clarity: `effects is { Length: > 0 }`
- Use `TryGetComponent` over `GetComponent` + null check
- Prefer expression-bodied members for simple accessors: `public Transform Transform => transform;`
- Anti-spam / cooldown patterns belong in the SO config, not hardcoded
- Always assign static numeric values to enum members to prevent Unity serialization drift
- **All player-facing text has a human-facing control (LOCKED rule, every branch).** Every word the
  player can read is a serialized field on an SO, prefab or component, or in an authored table. A
  human can add, edit, blank or delete it in the inspector (or an authoring window) without touching
  code. This is the text twin of the FMOD rule ("every sound is an exposed `EventReference`"). The
  rule in practice:
  - **Never** put a C# string literal that reaches a `TMP_Text`, toast, dialogue or button label.
  - Text whose facts are computed is an **authored template with tokens** (`Hold {glyph:Time} to
    boost`). Code fills the tokens; a human owns the sentence. `TemplateText.Fill(template, "token", value, ...)`
    (`Assets/_Scripts/Data/TemplateText.cs`) is the one filler; it returns empty for an empty template.
  - An empty field shows nothing. That is how a line is deleted, so never fall back to a hardcoded
    default.
  - **Excluded:** logs, dev/diagnostic overlays and editor-tool UI.
  - Existing literal-built strings are the **legacy shape**. Move them to authored fields when you
    touch them. Worked example: `Docs/ModePreview/TRAINING_PLAN.md` §4.2.1.
- Commit messages follow conventional commits: `type(scope): summary` (see `GIT_RULES.md`)

## Debugging Methodology

When investigating issues, follow this systematic approach:

1. Reproduce the issue consistently
2. Add `ProfilerMarker`s to isolate the hot path
3. Check the call stack in Timeline view for self-time
4. Narrow to the specific derived class (base class profiling often hides the real culprit)
5. Fix, profile again, confirm improvement with data

Do not guess at performance problems. Profile first.

## Communication Preferences

- Be direct and technical. Skip preamble and motivational framing.
- When presenting solutions, lead with the code, then explain if needed.
- If you need to make a judgment call between two valid approaches, pick the one that's simpler to maintain and mention the tradeoff briefly.
- When refactoring, preserve the existing naming conventions and folder structure unless explicitly asked to reorganize.
- For shader work: always specify which render pipeline stage and what Shader Graph node types are involved.
- Don't repeat back what I just told you. Acknowledge briefly and move to the solution.

## What Claude Code Should Never Do

Each rule's full text and the incident behind it: `Docs/claude/NEVER_DO.md`.
- Stop to ask "would you like me to continue?" after completing one of several related files
- Introduce new packages or dependencies without flagging it first
- Restructure folder organization or namespaces without explicit instruction
- Use `Debug.Log` as a fix — it's a diagnostic tool, not a solution
- Write a lookup whose only form reports a miss as an error: give it a quiet `reportMissing: false` / `Has…` form for probes
- Leave bring-up telemetry on `CSDebug.Log` or raw `Debug.Log`: use a `CSLogChannel` (`LogVerbose`), log nothing per-frame or per-contact, no rich text in logs; gate `python3 Tools/Build/check_console_logging.py`
- Use `#if UNITY_EDITOR` / `#if DEVELOPMENT_BUILD` in tooling without reading `Docs/CONDITIONAL_COMPILATION.md` and running `python3 Tools/Build/check_conditional_compilation.py`
- Leave TODO comments as a substitute for completing the work
- Generate code that compiles but ignores the established architecture patterns
- Add if-null guards on SOAP ScriptableEvent serialized fields — fail loud
- Plug a placeholder FMOD event in by hand or hardcode an event path: ship the `[SerializeField] EventReference` empty (listed placeholders in `Docs/AudioSystem/sound_placeholders.json` excepted)
- Leave a spent one-shot `assert` above a generator's validation: a spent one-shot stands down, it does not abort
- Use `renderer.material` when `renderer.sharedMaterial` + MaterialPropertyBlock works

## Code is designed for the session that writes it (Yash, 2026-11-10; proposed to the other three)

Read [`Docs/claude/AGENT_FIRST_ARCHITECTURE.md`](Docs/claude/AGENT_FIRST_ARCHITECTURE.md) before designing or
restructuring code. **Before committing C#, run `python3 Tools/Build/check_agent_first.py`**: it fails on a new file
over 1,500 lines, an asset-bound script whose file names no type, and a new string-named lookup.

## Keep this file short

Every session reads this file on every turn. A new rule goes in its topic file under `Docs/claude/`, with at most one
line here. `python3 Tools/Build/check_claude_md_size.py` fails when this file grows past its budget.
