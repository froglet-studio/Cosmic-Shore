---
name: ship-deep
description: The thorough lane of the ship protocol - for a large branch, a LOCKED system (ecology, party/presence, threading, scoring, prism animation, elemental abilities), hand-authored asset YAML/JSON, or the end of a long session. Runs everything /ship does, then adds an adversarial re-read of the diff, a blast-radius sweep over every changed public surface, a semantic-merge duplicate scan, an asset-integrity pass, a doc-drift sweep, and a mechanical refactor-opportunity sweep. Use for "ship it properly", "full review before the PR", "deep check", or any branch you would be uncomfortable defending line by line.
---
<!-- Shared from froglet-studio/froglet-tools (.claude/skills/ship-deep). Edit it there: tools/froglet_sync.py overwrites this copy. In a game other than Cosmic Shore, read .froglet/RULES.md section 3 first: this game's trunk, checks and team come from .froglet/game.json. -->


# Ship Deep — assume the diff is wrong until each part survives a check

**Read `.claude/skills/ship/SKILL.md` first and run all of it.** This file adds passes;
it replaces nothing. Run them after §2 and before the §4 go/no-go.

**§0.05 (the verify rule) applies here in full, and depth does not buy an exception.** Every
pass below is a READING and GREP discipline on top of it — none of it needs `bash Tools/Build/verify_unity.sh`
(not required by the verify rule), an extra `Tools/Build/check_*.py` run, or a green CI build, and "deep" must not
be read as licence to go install one. Depth here means more eyes on the diff, not a
manufactured compile. D5's matrix carries "not compiled" as a first-class row value.

The premise: on a branch this size, "I read it and it looked right" has a known failure
rate, and every check below exists because a specific class of defect survived exactly
that reading. Each pass produces EVIDENCE — a command and its output — not an impression.

## D0. Read every trap, not the triage's pick

`/ship` §0.0's triage picks the traps that match a branch's file kinds; deep mode does not trust the pick. Read all of
`.claude/skills/ship/references/REVIEW_TRAPS.md`, all of `MERGE_TRAPS.md` when anything merged, and
`REFACTOR_PASS.md` for D8. Still run the triage first: its trial merge, merge-base count and LAB / COMPUTE / CODEX lines
are measurements, not a reading plan.

## D1. Adversarial re-read

Walk the diff hunk by hunk and, for each, answer out loud: *what input makes this
wrong?* Not "is this correct" — you already believe it is, which is why the pass is
adversarial. Concretely, per changed file:

- What does this assume about state set up elsewhere (init order, spawn timing, a
  NetworkVariable that has not replicated yet, a field still empty during a spawn chain)?
- Which of its early-outs can fire silently, and what does the caller see when it does?
- Which branch of it did you never trace? Trace it now.

Anything you cannot answer is a finding, not a note.

## D2. Blast radius, mechanically

Do not eyeball this — grep it.

```sh
# every public member the branch renamed, deleted or re-signed
git diff <merge-base>..HEAD -- '*.cs' | grep -E '^-\s*(public|protected|internal)' 
# then, per member:
grep -rn '\.<Member>\b' Assets --include=*.cs
```

- Every caller migrated? A member that still appears outside historical docs is a finding.
- Deleted or renamed an asset? Sweep its **GUID** across `Assets/**` (`.unity`,
  `.prefab`, `.asset`, `.meta`, `.shadergraph`) — a dangling GUID is usually
  project-wide, not local (`/asset-surgery` §5).
- Deleted a system? Grep its NAME across code AND docs and rewrite the comments that
  still describe it as live. Harder case: the system SURVIVED but its ROLE changed —
  grep the retired tier's name for *fallback / falls back / legacy path / degrades to*
  and re-read each hit against what the code now does.

## D3. Semantic-merge scan (after any merge of sibling branches)

Zero conflict markers is not evidence the merge is correct. Two branches adding the same
member at different offsets auto-merge into a `CS0102` that only Unity will find.

1. Narrow to the files the merge genuinely combined (changed relative to BOTH parents) —
   the recipe is in `/asset-surgery` § "a clean merge can still be a semantic conflict".
2. Scan those for repeated member names; verify the enclosing class before calling one a
   defect.
3. Same trap in docs: two branches both claiming `§4.6` merges clean and produces a
   document with two of them. Renumber yours and fix every inbound reference.
4. **A set-wide edit misses members the base added.** If the branch applied one change to
   every member of a set ("every vessel HUD canvas", "every mode scene"), re-run the sweep
   that found the set after the merge. The new member merges with no conflict and no
   compile error, because nothing in it touches your files. One branch moved nine vessel
   `ShipHUDContainer` canvases to Expand for the iPad; the base meanwhile added the Stoat, so
   after the merge it was the one vessel HUD still losing a quarter of its width at 4:3.
   Re-sweep with the same query (`m_ScreenMatchMode: 0` with match 1), not a re-read of the
   list in your commit message.

## D4. Asset integrity (any branch that touched serialized assets)

- Every new asset has a `.meta`; no orphan `.meta`; every new GUID appears exactly once
  across `Assets/**/*.meta`.
- Hand-authored MonoBehaviour/SO YAML: diff its top-level keys against the C# class's
  `[SerializeField]`/public field names **and its base classes**, both directions. A key
  you misspelled is silently dropped; a field you omitted silently takes its initializer.
- No `Missing (Mono Script)` rows: every `m_Script` GUID in a changed prefab/scene
  resolves to a file that still exists. **That sweep needs a BASE-BRANCH CONTROL or it is
  unreadable**: a fresh clone has no `Library/PackageCache`, so every TextMeshPro, UGUI and
  Netcode script GUID resolves to nothing and the raw sweep reports dozens of "missing" scripts.
  Re-ask each unresolved GUID against the base branch (`git grep "guid: $g" <base> -- Assets`) —
  a GUID already referenced there is a package script and not your problem; what is left is
  yours. One run split 28 hits into 25 package scripts and **3 real dangling references**, all
  three in one asset: a graph left over from a class rename, which survived because the renames
  were `git mv`s so its other GUIDs still resolved, and which therefore loaded as a live typed
  asset with three permanently broken nodes in it.
  **And distrust a uniform result.** The first attempt at that control reported 28 of 28 absent,
  which was not a finding — it was `git grep -qs` erroring out on a flag that does not exist, on
  every iteration. A probe that answers the same way for every input has usually not run; prove
  it discriminates by feeding it a case you KNOW lands on each side before reading its output.
  Pick that known-good case from the BASE branch, not from the branch under test — the first
  control chosen here was a file the branch itself had added, so "not found" was correct and
  looked like the probe was still broken.
- Shader/graph edits: the property you rely on is actually referenced in the graph text
  (`Material.HasProperty` cannot see an unexposed property — `/asset-surgery` §5).

### D4.1 An enum member is half a feature; the other half is in an asset, and it fails silently

Any `enum` + config-asset pair (a toast situation, an objective icon, a scoring metric, a
log channel) has a resolver that **early-returns when the asset has no row for your new
member** — `GameToastController.Show` does exactly this. So the code path runs, the call
succeeds, and nothing appears. Two announcements shipped this way in one session behind
perfectly correct C#.

When the branch adds an enum member that anything renders, author its asset row in the
same pass, then grep the resolver for the early-return and confirm your member cannot
take it. And check the row's key set **both directions** against the C# class (D4) — the
existing rows are not a safe template, because a field added to the class after they were
serialized is absent from all of them.

## D5. Verification matrix, written down

A table, not a paragraph: one row per changed system, columns = *verified how* (edit-mode
test / offline sim / read-and-grep / in-editor play by the human / not verified). **There is
no compiler here (§0.05), so no row may say "compiles" — "compiles by inspection" and "not
compiled, human must build" are the legitimate values.** Leaving a row blank is not. This table becomes the
PR's verification section verbatim, and it is where an honest NO usually announces itself.

**Name the TOPOLOGY the verification runs on, not just the method — MPPM is not two
machines.** MPPM virtual players share one process and, crucially, **one `GameDataSO`**, so
a SOAP raise reaches all of them. **A SOAP raise is LOCAL; it does not cross the wire.**
Anything that travels between real machines is an RPC or a `NetworkVariable`, so a code path
reached through a SOAP event **runs on every MPPM peer and on NO remote client**. One session
found `SceneLoader`'s three "defer to the server" guards are in exactly that class: they exist
for MPPM, and what blacks out a shipped client's screen is a ClientRpc somewhere else
entirely. A fix armed only at the SOAP site would have demoed perfectly in the editor and
protected nobody in a build.

Two consequences for this table: a row verified "in MPPM" has **not** been verified for the
separate-machine case, and should say so; and when a branch fixes a client-side path, find
where that path is entered on real hardware before deciding where the fix goes. The tell is
a handler whose trigger is a local event doing work that only a remote peer needs.

## D6. Doc-drift sweep

Beyond §3's "update what you touched": grep the docs for claims this branch made false.

- Every `Docs/**/*.md` and `CLAUDE.md` sentence naming a system you changed — still true?
- Key-files tables, status tables and per-vessel/per-mode matrices: still accurate?
- Menu paths you moved (`FrogletTools/...`), skills you added, invariants you extended.

## D7. §2.5, held to the deep standard

The base gate asks whether a WRITER tool's output landed. Here, also:

- Read the tool's write path and enumerate WHICH assets it can touch, then confirm the
  committed diff is consistent with that set — output in files the tool cannot write is
  someone else's change riding along; files it should have written and didn't are a
  half-run.
- If the tool is idempotent, say so and say how you know (it re-reads before writing / it
  guards on an already-applied marker). A non-idempotent tool that stays in the repo is a
  loaded gun; retire it or make it idempotent.

## D8. §3.6 as a SWEEP, not a judgement

The base skill's refactor-opportunity pass asks you to write down what you noticed. At this
depth, D2 and D6 have already produced most of the raw material mechanically, so the
opportunities get *enumerated* rather than recalled. Same output contract as §3.6: **rows
with evidence, never an edit to this branch.**

- **D2's removed/re-signed member list is a vestige worklist.** For every member the branch
  did NOT delete, count its callers now: `grep -rn '\.<Member>\b' Assets --include=*.cs`.
  One caller is a row (is the indirection still earning its keep?); zero callers outside
  docs is a deletion PROPOSAL — and a proposal, not a deletion, because "referenced by
  nothing" is a statement about what you searched (`/refactor` §3.3: a guid sweep sees
  neither `Resources.Load` by name nor a C# type reference).
- **D6's doc hits you SOFTENED are rows.** Every sentence you hedged rather than deleted
  because you were not certain the old behaviour was gone is a claim the next reader will
  take as evidence. Name the file, the line and the question that would settle it.
- **Scoped grep for `/refactor` §3's shapes — over the branch's touched files only**, so the
  pass cannot cry wolf:

  ```sh
  F=$(git diff --name-only <merge-base>..HEAD -- '*.cs')
  grep -n 'fallback\|falls back\|legacy path\|degrades to\|kept for\|for now\|historical' $F
  grep -n 'TODO\|HACK\|XXX' $F
  grep -nE '\b(Clamp|Max|Min)\(' $F        # a silent clamp inside a setter (§3.7)
  ```

  Each hit is read, not reported. What goes in a row is the ones where the comment and the
  code now disagree.
- **A serialized field the branch left behind is the expensive one.** Deleting it is a data
  migration (`/refactor` §3.4 — an absent YAML key ships the C# initializer), so it can
  never be a tidy-up inside a feature branch. If the branch orphaned one, the row says which
  assets carry it and what their authored values are *today*, because that measurement is
  destroyed the moment anybody rewrites those assets.

## D9. Labs, audited against what they claim to read

If `/ship` §3.55's detect step hits, run §3.55 in full and then add three checks:

- **The SHIPPED block against the assets.** Every constant in a lab's `SHIPPED` block names
  its source (`/labmaker` §2.1). Re-read each named asset field and compare. A mismatch is
  either a lab that has gone stale (fix the page, or make it say on screen that it differs) or
  a lab number that leaked into the game without being labelled a proposal. Both are §2
  findings. Tabulate them. Do not eyeball.
- **Every number the lab's write-up quotes, re-run.** Use the lab's own headless batch through
  its `window.__lab` / `window.__<name>Studio` hooks, or the research rig's result files.
  Never re-quote the commit message (`/labmaker` L-NCA-5).
- **The verifier's own negative control.** `node .claude/skills/labmaker/verify_lab.cjs --self-test`.
  If the branch extended the verifier, its new check needs a planted defect that it names.

## Then

Return to `/ship` §3.5 (skill capture — a branch this size almost always taught
something), §3.55 (lab capture, fed by D9), §3.6 (refactor opportunities, now fed by D8), §4 (go/no-go), §5 (PR), §5.5 (fire CI once), §5.6 (refresh the Fleet Codex), §5.7 (merge into bleeding-edge on the GO), then §6 (report), §6.5 (hand-off) and §6.6 (suggest archiving the thread once everything is done). The PR body carries D5's matrix and D2's sweep
results; the report carries every pass's verdict, including the ones that found nothing —
"D3 found no duplicate members across the 2 genuinely-merged files" is a result. D8's rows
go in the report as rows, with where each one lives; a row that turned into a diff hunk on
this branch is a §4 finding against the branch, not a bonus.
