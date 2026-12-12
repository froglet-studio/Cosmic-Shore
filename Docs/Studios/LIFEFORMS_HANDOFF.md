# Lifeforms: handoff (2026-12-12)

For whoever picks up Cosmic Shore lifeform work next, in a new project or a new session. It needs nothing but this
repository and the links below. Written by a Claude session working for Garrett; the facts are from the branch
`claude/fauna-members-motion-1796966753` at the commit this file arrives in.

## 1. Where things stand, in five lines

1. Three lab works exist and are published: **Mesh genomes** (one wire skin, 2,880 vertices, fitted to every fauna),
   the **Fauna ladder** (a body for every prism count 1 to 20, colonies up to kaiju longer than 3 cells), and
   **Shapeshifters** (the two joined: one fauna that can be any of 136 forms).
2. The shapeshifter is now **in the game's code and assets**, with a **Shapeshifters cell** in the Cell Selector: six
   free shapeshifters of each element and one random kaiju circling the cell. It is in **PR #2853, open, not merged**.
3. **Nothing has been opened in Unity.** The game code compiles in the reference compile (0 errors in changed files)
   and passes an 11-bar headless harness; its 12 edit-mode tests have never run.
4. Two skills keep it going: **`/shapeshifter`** (work on the class) and **`/shapeshifter-sync`** (make the class hold
   every fauna form as fauna are added, reshaped or retired; one command, `sync.py run`).
5. Several design decisions are waiting on Garrett (section 7). None was made for him.

## 2. Pull requests

| PR | State | What |
|---|---|---|
| [#2737](https://github.com/froglet-studio/Cosmic-Shore/pull/2737) | merged | eigen, neural and mesh-genome research tools (`fauna_kit/eigen/`) |
| [#2738](https://github.com/froglet-studio/Cosmic-Shore/pull/2738) | merged | spindles grow from shards and decay into them (Unity code, **never seen in the editor**) |
| [#2746](https://github.com/froglet-studio/Cosmic-Shore/pull/2746) | merged | worm colony as members, prisms and crystal as negative space, motion by form, curation |
| [#2853](https://github.com/froglet-studio/Cosmic-Shore/pull/2853) | **open** | the fauna ladder, the shapeshifter lab, the shapeshifter in the game, the cell, the skills, this note |

PR #2853 is the only thing unmerged. Merging it is Garrett's call (`/ship`).

## 3. Pages (claude.ai artifacts, Garrett's account)

| Page | Link | Rebuild from |
|---|---|---|
| Shapeshifters | https://claude.ai/artifact/PxRMdiMBCvCnuEeByNbL3D | `fauna_kit/shapeshifter/` (`ss_export.py`, `build.js`) |
| Fauna ladder | https://claude.ai/artifact/5Ddx7LDuXr5fceWhnNvvCF | `fauna_kit/ladder/` (`export.py`, `build.js`) |
| Mesh genomes | https://claude.ai/artifact/KZHAsPsaFfHvC272CZwRtU | `fauna_kit/eigen/` (`genome_build.js`) |
| Neural lifeforms (rejected direction: it made dust) | https://claude.ai/artifact/CtgWH9ujBbPH3wUizavvmt | `fauna_kit/eigen/neural.py` |

Republish a page to the SAME artifact, never a new one.

## 4. Where the code is (all under this repository)

| What | Where | Read first |
|---|---|---|
| The shapeshifter in the game | `Assets/_Scripts/Controller/Environment/FloraAndFauna/Shapeshifter/` (nine files) | `/shapeshifter`, `Docs/ECOSYSTEM.md` section 71 |
| Its library of forms (binary) | `Assets/_SO_Assets/Shapeshifters/ShapeshifterLibrary.bytes` (format SSL1, version 2) | `fauna_kit/shapeshifter/unity_export.py` |
| Its prefabs, configs and the cell | written by `Tools/Build/author_shapeshifter_cell.py` (46 files; never edit them by hand) | the generator's own header |
| Its tests | `Assets/_Scripts/Tests/Editor/ShapeshifterTests.cs` (12), `Tools/Build/shapeshifter_harness/` (11 bars, .NET, no Unity) | `Docs/UNITY_VERIFICATION_CHECKLIST.md`, top entry |
| The fitted genomes | `Tools/Build/fauna_kit/shapeshifter/corpus/` (136 fits, lines, pace, body fingerprints) | `corpus.py` |
| Keeping it current | `Tools/Build/fauna_kit/shapeshifter/sync.py` (`status`, `run`, `--check`) | `/shapeshifter-sync` |
| The shapeshifter lab | `Tools/Build/fauna_kit/shapeshifter/` | its `README.md`, `Docs/Studios/SHAPESHIFTERS.md` |
| The fauna ladder | `Tools/Build/fauna_kit/ladder/`, 17 species in `fauna_kit/specs/` | `/fauna-ladder`, `Docs/Studios/FAUNA_LADDER.md` |
| The mesh genome | `Tools/Build/fauna_kit/eigen/` | `genome.py`, `basis.py` |

The laws (`celestial.py`, `organic.py`, `elements.py`, `spindle.py`, `silhouette.py`, `_kit.py`) are Garrett's. No
session edited them, and none should without his word.

## 5. The everyday commands

```bash
python3 Tools/Build/fauna_kit/shapeshifter/sync.py status      # which fauna are forms, which are new, reshaped or gone
python3 Tools/Build/fauna_kit/shapeshifter/sync.py run 2       # fit what is new (about 10 minutes a body a core), rebuild library, cell, harness
python3 Tools/Build/fauna_kit/shapeshifter/sync.py --check     # the gate: every fauna is a form and the game's files are current
python3 Tools/Build/author_shapeshifter_cell.py --check        # the cell's 46 files are what the generator makes (in ship_gates)
bash Tools/Build/shapeshifter_harness/run.sh                   # 11 bars against the Python reference
bash Tools/Build/unity_refcompile/run.sh                       # player compile; add --config editor for the tests
```

A new fauna species becomes a form with `sync.py run` and nothing else: no C#, no prefab work.

## 6. What is not finished

Checked here, and not passing or not run:

- **Unity has not seen any of it.** Eleven hand tests are the top entry of `Docs/UNITY_VERIFICATION_CHECKLIST.md`.
  The 12 edit-mode tests compile and have never run.
- **The ship gates ran only in part.** `.claude/skills/ship/gates.sh` needs a full checkout; in the partial checkout
  used, 146 of 177 gates failed, on files that checkout does not hold (and one finding that is already on trunk).
  The gates that read this change passed.
- `check_agent_first.py` fails on six files already past their baseline on trunk (`Fauna.cs` among them; this work
  adds 5 lines to it). `colour_trace.py --check` could not run in the partial checkout; the work adds no colour.

Designed and not built (each is written down, none is started):

- **A trigger for conversion.** `ShapeshifterFauna.TryConvert()` works in code; no vessel, artifact or mission calls
  it. Extinction and restoration are a written proposal (`SHAPESHIFTERS.md` section 6).
- **The swarm that fuses into a giant** (tadpoles to whale, a neural cellular automaton) is on the lab page only. The
  Volvox automaton misses its own speed bars (it forms in about 250 steps against a bar of 96).
- **Galaxy rarity** (common at the rim, rare toward the centre) is `galaxy.py` in the lab; no cell reads it.
- **Shapeshifters in any other cell.** Only with `/ecology`: it changes that cell's collider budget and ladder.
- **Multiplayer.** The class is not replicated.
- **The ladder's weak spots:** two changes cross at the crystal as a starburst (Seahorse to Eurypterid,
  Rhamphorhynchus to Seahorse); the samara and the tardigrade were not named by blind judges; the learned automaton
  for single bodies fails its prism-count bar on all 20 rungs.
- **The ladder's 19 new bodies are lab bodies.** They are forms of the shapeshifter in the game, and are not
  themselves normal fauna in Unity or in the Fauna Lab.

## 7. What only Garrett can do

Each has what it is, why it is his, and where to go.

| What | Why it is yours | Where |
|---|---|---|
| Open the Shapeshifters cell in Unity and run the 11 hand tests | no session can run Unity; whether it is beautiful and plays well is a judgment | [the checklist's top entry](https://github.com/froglet-studio/Cosmic-Shore/blob/claude/fauna-members-motion-1796966753/Docs/UNITY_VERIFICATION_CHECKLIST.md) |
| Decide whether PR #2853 merges | a merge into `bleeding-edge` needs a person's go | [PR #2853](https://github.com/froglet-studio/Cosmic-Shore/pull/2853) |
| Confirm or change the seven readings chosen for the game | they are design, and each was a guess at your meaning (the kaiju circles outside the membrane; conversion has no trigger; a conversion leaves a loose heart; Space is sized, not thinned; a kaiju is not sized by element; free shapeshifters neither breed nor starve; skills live in the repository) | [SHAPESHIFTERS.md, section 12](https://github.com/froglet-studio/Cosmic-Shore/blob/claude/fauna-members-motion-1796966753/Docs/Studios/SHAPESHIFTERS.md) |
| Confirm what a shapeshifter IS, and the galaxy's two numbers | the reading (a crystal, prisms and a genome skin that walks the ladder) was never confirmed; the rarity curve's two constants were chosen, not measured | [SHAPESHIFTERS.md, section 8](https://github.com/froglet-studio/Cosmic-Shore/blob/claude/fauna-members-motion-1796966753/Docs/Studios/SHAPESHIFTERS.md), [the page](https://claude.ai/artifact/PxRMdiMBCvCnuEeByNbL3D) |
| Design extinction and restoration (vessels, artifacts, missions) | it is a new mechanic and a canon matter | [SHAPESHIFTERS.md, section 6](https://github.com/froglet-studio/Cosmic-Shore/blob/claude/fauna-members-motion-1796966753/Docs/Studios/SHAPESHIFTERS.md) |
| Rule on the ladder's law questions | the laws are yours: larvae against law L4; 12 new bodies under the outline bar; rung leaders 7, 10 and 17 (bee, shark, manta) that no blind judge named | [FAUNA_LADDER.md](https://github.com/froglet-studio/Cosmic-Shore/blob/claude/fauna-members-motion-1796966753/Docs/Studios/FAUNA_LADDER.md), [the page](https://claude.ai/artifact/5Ddx7LDuXr5fceWhnNvvCF) |
| Say whether the ladder's new bodies become normal fauna in Unity and the Fauna Lab | it adds 19 species to the game's roster | `/fauna-maker`, "Into Unity" |
| Look at shard spindles in the editor (PR #2738, merged) | it merged without ever being seen running | [PR #2738](https://github.com/froglet-studio/Cosmic-Shore/pull/2738) |

## 8. Skills

In this repository (`.claude/skills/`), available to every session here: `/shapeshifter`, `/shapeshifter-sync`,
`/fauna-ladder`, and pointers added to `/fauna`, `/fauna-maker`.

Shown to Garrett as proposals for his own account on 2026-12-11: `fauna-ladder` (new) and an improvement to
`ambitious-research-projects`. Whether he saved them is not known here. Do not propose them again.

## 9. Files kept outside the repository

The first project kept large and scratch files in its own shared folder (`/mnt/project-files/` of the Tumult project
on claude.ai). A new project will not see that folder. What matters from it is already here:

- the 136 fitted genomes are `fauna_kit/shapeshifter/corpus/`;
- the documents are `Docs/Studios/SHAPESHIFTERS.md` and `FAUNA_LADDER.md`.

What is only there, and would have to be made again (each has its command in the tool's README):

- the swarm automaton's trained weights (`shapeshifters/swarm/`; `swarm_nca.py` trains them, hours on a CPU);
- the ladder's automaton checkpoint and the blind-test pictures (`fauna-ladder/`);
- the neural-lifeforms model (`neural-lifeforms/`, 62 MB; a rejected direction, keep only for the record);
- the older genome fits `mesh-genomes/fits_v3`, `fits_v4` (superseded by the corpus).

## 10. Lessons worth keeping

- Recognition first: an outline number is reported, never chased. A body that passes every check and is not the animal
  is a failure.
- The genome's straight blend crumples limbs (29% of lines viable). The turning line (lengths lerp, directions slerp)
  makes 96% viable.
- A gate that reads tracked files must be run once after the commit too: the cell gate passed before its files were
  committed and failed after (fixed in this branch).
- `unity_refcompile/run.sh` does not compile `Editor/` tests; `--config editor` does. Plant an error to prove a file
  is read.
- Fits take about 10 minutes a body a core. Keep a long run inside one turn, and checkpoint, or the machine is
  reclaimed.
- Froglet Compute is paused: everything here ran on the session's own machine.
