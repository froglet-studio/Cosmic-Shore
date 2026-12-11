---
name: cardart
description: Use to make or refresh an arcade/arena card's BACKGROUND image - the picture behind a mode's card in the Arcade and Arena grids - by rendering that mode's own intensity-2 arena OFFLINE (no editor) from the shipped generators, courses and spawn profiles. Run it as the card-art step of every /arcadegame or /arenagame mode, and whenever an arena generator, a course generator, a cell config's EnvironmentPrefab or spawn profile, or the domain palette changes. Trigger on SO_ArcadeGame.CardBackground, Assets/_Graphics/ARCADE/CardBackgrounds/**, Tools/Build/render_card_backgrounds.py, Tools/Build/card_art_harness/**, or "card image / card background / card art / thumbnail for a mode".
---

# Card Art — render a mode's card background from its own arena

A card's backdrop is `SO_ArcadeGame.CardBackground` (`GameCard.UpdateCardView`). The obvious way
to make one - fly the mode at intensity 2 and press **0** - needs the running editor, per mode,
forever. It is unnecessary: **an arena is data.** The environment generators emit prism poses,
the course generators emit gates, the spawn profile says what grows where. So the card is made
the way the mode preview's scale model is made (`CellMiniatureBuilder`,
`ModePreviewPlantingModel`), offline, by RUNNING that data - and it is re-made, byte-identically,
whenever the data moves. This is the `/asset-surgery` doctrine applied to pictures: the harness
guarantees STRUCTURE (the geometry is the shipped geometry), the human judges MEANING (does it
read as the mode?).

## 0. The whole loop

```
python3 Tools/Build/render_card_backgrounds.py --report          # what each card is built from
CARD_SHEET=<scratch>/sheet.png \
python3 Tools/Build/render_card_backgrounds.py --check --sheet   # render to temp + contact sheet
#   ... Read the sheet (judge at CARD size), tune the recipe, repeat ...
python3 Tools/Build/render_card_backgrounds.py                    # write PNGs, import, rewire
python3 Tools/Build/render_card_backgrounds.py --check            # must pass (byte-identical)
python3 Tools/Build/author_card_backgrounds.py --strict           # every live card wired
python3 Tools/Build/colour_grade.py                               # a NEW card is a new UI texture: record it
```

**A new card PNG is a new texture the colour grade must record** (`Docs/VesselModels/colour_grade.json`, Garrett's
LOCKED colour-set rule): without the re-run, `/ship`'s `colour_grade` gate goes red with "colour_grade.json is stale"
(Glasshouse, 2026-11-11). Only the record changes; the grade tables do not.

`--check --sheet` is the iteration loop: it renders everything into a temp dir, writes a contact
sheet in roster order at half size, and touches nothing in `Assets/`. Commit the PNGs, their
`.meta`, the rewired `ArcadeGame<Mode>.asset` and `Tools/Build/card_backgrounds_manifest.json`.
Needs a dotnet 8 SDK (`~/.dotnet`; a per-user install takes ~40 s, see `/asset-surgery` §4). The
whole roster renders in ~35 s.

## 1. The four tiers — every card states which one it is

| tier | source | a new mode gets it when |
|---|---|---|
| **RUN** | the shipped generator compiled + run in `Tools/Build/card_art_harness/` with every field read off the prefab the intensity-2 cell config's `EnvironmentPrefab` (or the preview's `TrackSpawnablesByIntensity[1]`) names | automatically, if its generator is in `SOURCES` |
| **COURSE** | a shipped pure course generator (`SwitchbackCourse`, `HeadlongCircuit`, `RedlineCourse`, `RegattaCourse`, `BreakwaterCourse` + `BreakwaterStationBuilder`) at intensity 2, on the card's fixed seed, with the shell/gate count mirrored from the mode's `RaceCourseSource` (`SwitchbackCourseSource` etc.) | a branch in `recipe()` |
| **MODEL** | what only exists at runtime (a grown forest, a controller-built court): the planting measured as `ModePreviewPlantingModel` measures it, each plant a species GLYPH; a court read off the controller's own settings asset | a branch in `recipe()` |
| **MONTAGE** | a meta-mode with no arena (Maelstrom): slanted strips of the cards it can draw | — |

**Never hand-paint a card.** `--check` re-renders and byte-compares, so a hand edit reads as a
stale card. The one sanctioned opt-out for a real screenshot is `HAND_CAPTURED` in the renderer.

## 2. Adding a new mode's card (the /arcadegame and /arenagame step)

1. **`--report`.** The roster is READ off `ArcadeGames.asset` + `ArenaGames.asset`, the arena off
   the mode's own scene (`Cell.CellConfigs`, IntensityWise → index 1) with the preview definition
   as fallback. A mode whose intensity-2 config names an `EnvironmentPrefab` is RUN-tier with no
   code at all — if its generator is compiled into the harness.
2. **Is the generator compiled?** Add its `.cs` (and any pure course file it calls) to `SOURCES`
   and run. Compile errors are shims to add in `UnityShim.cs` / `PlatformShim.cs`. Two rules:
   **geometry shims are FAITHFUL** (a rotation that is merely non-throwing photographs a world of
   axis-aligned prisms), and **every lay-path stand-in is LOUD** (`Debug.LogError` → the run
   refuses to photograph). A generator that lays in `Spawn()` rather than `GenerateTrailData`
   must be read through a public PREVIEW API (`SpawnableWaypointTrack.GetPreviewBlocks` is the
   worked example) — never by letting the harness reach a lay.
3. **Prove fidelity by COUNT.** Compare the harness's prism count against the number the mode's
   own doc or budget tool states. Shipped: Cleave's Swell **14,277**, Hijack's Switchyard **3,978**,
   Scurry's shells **24,966** all reproduce to the prism. A count that disagrees is a shim bug,
   not a tuning question.
4. **No generator?** Add a `recipe()` branch — a COURSE mirror, or a MODEL read off the
   controller's settings asset. Unknown stems RAISE, so a new card cannot silently ship blank.
5. **Frame + stage.** A row in `CAMERAS` (azimuth, elevation, distance × framed radius, fov), and
   in `accents()` the mode's **signature act** — something the mode actually SCORES on (a Dolphin
   cone into a forest, a bloom, a tracer, a creature in a cage, a crystal for a crystal race).
   Cards that share an arena (the cactus forest ×3, the Boneyard ×3, the cages ×2) are told apart
   by camera and act, never by forking the arena.
6. **Judge the sheet at card size** (`Read` it). The plate is 313×208 behind a title, an avatar
   row, a star and a genre petal; a card reads first as a colour and a silhouette. Then write,
   `--check`, `--strict`, commit.

## 3. Traps already paid for (each one shipped a wrong picture first)

- **A `CapsuleMembrane`'s radius is a FIELD (`radius: 1200`), its transform scale is 1** — reading
  `Cell.MembraneRadius` as the root scale modelled every forest inside a one-unit cell.
- **Unity writes a primitive ARRAY as one hex blob** (`bandDomains: 03000000...`). `int()` drops the
  leading zero and mangles it; the driver keeps raw tokens and the harness decodes by the C#
  field's own type.
- **The nucleus is GLASS**, not a ball: drawn opaque it swallowed Joust's whole arena. It (and the
  membrane) are analytic fresnel shells, depth-aware, and near-invisible from inside.
- **Frame the MASS, not the bounds.** One outlier or one long rail makes the bounds diagonal the
  whole cell; the camera frames the samples' centroid at a percentile radius, and a sparse arena
  (Hijack's rails, a gate race) is shot close where the mass is.
- **A controller mutates the arena at runtime** (Wrecking Ball and Scramble resize the nucleus into
  the court): read the controller's settings asset, not the cell config's nucleus prefab.
- **A course generator needs the controller's inputs** (`InnerRadius`/`OuterRadius` from
  `ResolveShell`, gate count from `EndConditionOverrides`, per-lap split): `Generate` with bare
  `ForIntensity` settings returns null.
- **A merge of the base branch can stale a card you never touched.** The card is a pure function
  of shipped generators, courses and assets, so ANY upstream edit to one of them moves it: merging
  `bleeding-edge` into this skill's own branch staled Headlong's card because a parallel branch had
  retuned `HeadlongCircuit.cs`. Run `--check` after every merge (not only after your own edits),
  re-render just the named card, and LOOK at it before committing - a re-render is a new picture.
- **Seeds are int32.** Mask derived seeds to non-negative 31 bits on both sides of the boundary.

- **The harness is a second compile of shipped files, so an upstream edit can break it without touching a card.**
  `SwitchbackCourse.cs` began naming `SwitchbackFunType` (2026-10-28; the enum was removed later) and the harness stopped compiling (CS0246) until
  the enum joined `SOURCES` (2026-10-31, rendering Serpent Gulag). `audit_prism_clipping.py` had fixed the same break
  in its own source list: when one harness breaks on a new type, grep the others' source lists for it.
- **The harness breaks again on every merge that teaches a compiled Spawnable a new type, and three tools fall with
  it.** `audit_prism_clipping.py` and `bake_prism_layouts.py` compile `rcb.SOURCES` and the platform shim too, so the
  Regatta merge `f7231d035c` (new `RegattaCourseFeatures`, `RegattaLifeformSites`, `ICellFaunaCorridorSource`,
  `PreparesPlantingSites`, `Trail.TrailList`) stopped card art, the bake AND the clip audit at once (fixed 2026-11-09,
  `b2e1e3a4b0`; REFACTOR_BACKLOG S112; the Flatline branch `claude/great-rubin-rur3xs` made the same fix the same day). Skipping the broken Spawnable in one tool's glob does not help: the others pull it
  in through `SOURCES`. Add the new files to `SOURCES` and the missing members to `PlatformShim.cs`, then run all three.
- **The shim has no `Vector4`** (nor much else of UnityEngine's surface). A new Spawnable's PUBLIC API that returns one
  fails only here; a small `readonly struct` of its own (Jackstraw's `Clearing`) costs nothing and avoids widening a
  shim every harness shares.
- **A MODEL tier can come from a parity-held Python mirror** (Hood, 2026-11-09): a controller-laid arena has no
  `EnvironmentPrefab` to RUN, so the recipe imports the mode's mirror (`serpent_hood_budget.py`, whose `--parity`
  compares it to the compiled C#) and emits a `prisms` layer; Waystation's tower mirror is the same shape.
- **A new card's pure arena helper goes in `SOURCES` beside its Spawnable** (Flatline's `FlatlinePanes`, 2026-11-09):
  the bake, clip-audit and card harnesses share that list, so an unlisted helper fails all three with CS0246.
- **A named run (`render_card_backgrounds.py <Stem>`) writes the PNG but not `card_backgrounds_manifest.json`**, so a
  card rendered while the full roster cannot run (S95) is missing from the manifest until the next full run.

## 4. What this is NOT

It is not the game's renderer and does not claim to be: it draws the SAME geometry in the SAME
palette (`PhoticColorSetSO` — base face lerped to rim by fresnel, the prism shader's defining
read, `Docs/PALETTE.md` §2) with ACES and a bloom. A MODEL-tier plant is a glyph and a staged
pilot is staging — say so when showing a card. What stays editor-only is whether it LOOKS right
in the grid beside the others; that is the one playtest this needs.


## Round status and what each gate still owes (2026-11-07, measured for Docs/SKILL_TRAINING_PLAN.md 3.7)

**Rounds so far:** the card backgrounds of the arcade and arena cards rendered from each mode's own arena (PR #911,
2026-09-26, 22 of 25 cards had shared four legacy images); re-renders recorded per mode in the checklist (Slingshot
10-08, Thresher Time 10-13, Wrasse Run 10-20, Switchback 10-26, Lantern Run 11-01). **Today's state on this
branch:** `render_card_backgrounds.py --check` reports `STALE ['Headlong']` and `author_card_backgrounds.py` stops on
`BurrowRun: no recipe` (REFACTOR_BACKLOG S87, S95, S99: half fixed). **Next unit proposed:** the BurrowRun recipe and
the Headlong re-render, then the Tandava pair (Shombith's). No declared owner for the kit: ask Shombith (tooling).

**Gates and their negative controls:**

| Gate | Script | Negative control today |
|---|---|---|
| every committed card re-renders byte-equal | `render_card_backgrounds.py --check` | owed |
| every live card wears its own render | `author_card_backgrounds.py --strict` | owed |
| an unknown card RAISES (section 2.4) | `render_card_backgrounds.py` | owed: never asserted |
| every lay-path stand-in is LOUD (section 2.2) | `card_art_harness/UnityShim.cs` | owed |
| fidelity by prism COUNT (section 2.3) | `render_card_backgrounds.py` + `Program.cs` | owed |
| the card-wiring rules a mode generator must keep | `arcade_mode_lib.py --self-test` | yes: 14/14 |

**The sheet today:** a transient contact sheet and a hand count, nothing committed. The look sheet adds the card as
the Arcade grid draws it.

**To promote to A:** a `--self-test` on `render_card_backgrounds.py` that plants one stale render, one unknown stem
and one count mismatch and asserts each fails; a references/LESSONS.md seeded from section 3's traps (each one
shipped a wrong picture first); the round table above kept per card.
