# HyperSea: the galaxy, its physics and Tumult, as sources for the canon

Brought into the Froglet Atlas 2026-12-11 (Garrett: "all of this content and artifacts here should be in the froglet
atlas. and its information should be accessible from the atlas and informing it"). This folder holds the work of the
claude.ai project "Galactic maps hypersea explorer" (2026-11-01 to 2026-11-27): every artifact it made, as a repo copy
the atlas and `lore.py` can cite, with the live artifact linked beside it.

What these sources settle went into the canon itself, not beside it:

- **Lore** (`Docs/Lore/world.yaml`): the entries `hypersea`, `cell` and `ark` now carry the scale anchors, and new
  entries hold the rest (`milky-way`, `expansion`, `compression`, `sea-regions`, `light-and-news`, `the-heart`,
  `voyage-chart`, `cell-foam`, `terminal`, `tumult-world`, and the proposals listed below). The Lore view draws them;
  each names its sources here and the artifact it is shown in.
- **Laws** (`Docs/Canon/laws.yaml`): these sources are dated evidence on `law:continuity` (the Ledger),
  `law:dominance-self-limits` (the sea limits every war), `law:element-grammar` (the element meanings),
  `law:sovereign-kit` (the laws are the same in every mode) and `law:change-is-news` (no galactic present).
- **Findings** (`Docs/Canon/findings.yaml`): where these sources disagree with each other or with the game
  (`finding:hypersea-k-stale`, `finding:cell-lattice-answered`, `finding:courses-on-hexagons`,
  `finding:voyage-legs-short`, `finding:hypersea-dimension-stale`, `finding:voyage-board-artifact-behind`,
  `finding:etherion-names`, `finding:hypersea-decisions-open`).

## The sources

| Source | Live artifact | Repo copy | Date | Standing |
|---|---|---|---|---|
| **HyperSea Voyage Board** | https://claude.ai/artifact/25CvRSxBrjcxEUngEiCzEn | `Docs/Voyages/VoyageBoard/` (page, deep zoom, cells, lanes, goldens); doc `Docs/Voyages/VOYAGE_BOARD.md` | 2026-11-01 to 2026-11-27 | Built and ported to Unity; 11 decisions open in VOYAGE_BOARD.md section 5. The repo page is newer than the artifact (the wet foam, PR #2402) |
| **HyperSea Fact Sheet** (Claude Doc) | https://claude.ai/artifact/8bvB2BA3AoUWmkt89wwGB2 | `FACT_SHEET.md` | 2026-11-01, black holes and centre rings 2026-11-06 | Scale anchors: sourced [S] and derived [D]; four assumptions [A] still to confirm |
| **HyperSea Lore Bible** (Claude Doc) | https://claude.ai/artifact/GA2ST3w5QkwWEf4bSqv5Nm | `LORE_BIBLE.md` | 2026-11-07 | The whole setting, 50-question ledger; every [A] waits on its 24 Decisions for Garrett |
| **The Etherion Laws** | https://claude.ai/artifact/GRXLicf4UnhXjQVFqWrEZr | `ETHERION_LAWS.md` (plain spec), `pages/etherion-laws.html` | 2026-11-01 | Proposal: five laws; three calls open (luck, names, exchange rates). Law VI, the Tide, added and adopted 2026-12-19 |
| **The Tide** (Claude Doc) | https://claude.ai/artifact/7qTuAkBTFTfkN5Rts8k8jU | `THE_TIDE.md` | 2026-12-19 | Law VI adopted by Garrett 2026-12-19 (one sea time, the GSO's rest frame; boost stretches Space); decisions 3 and 5 open |
| **Tumult World Model** | https://claude.ai/artifact/HrSTREQuMeRd47r1KaKchS | `TUMULT_WORLD_MODEL.md`, `pages/tumult-world-model.html`, models `tumult/*.py` | 2026-11-01 | Four Notion numbers are canon; the lens and the Keel that follow are proposed (5 decisions) |
| **HyperSea Charts** (first prototype) | https://claude.ai/artifact/VL56ftu3mu8XUvX6SPPoqT | none | 2026-10-29 | Superseded by the Voyage Board; its 2 minutes a cell was "invented for this page" (canon is 1) |
| Shared lore skill (draft) | none | `LORE_SKILL_DRAFT.md` | 2026-11-01 | Draft, not installed; its k is stale |

Repo work already merged from this project: PR #1673, #1678 and #1698 (the board in the Unity Voyage window), #1701 (deep
zoom, lanes), #1716 (the real sky in the game, `HyperSeaSky.cs`), #1820 and #1823 (3D cells, the bottom-edge cut,
VOYAGE_BOARD.md section 4c), #1848 (cells in the game, `HyperSeaCells.cs`). Shombith's wet foam followed (section 4d).

## What is canon, what is planned, what is open

Weighed by the rules in `Docs/Canon/README.md`: an owner's dated decision outranks an older source; a newer source
answers the question it speaks to; Claude's proposals stay proposed.

**Canon** (an owner said so, or a Notion source holds it):
- The HyperSea is our own Milky Way, seen by beings expanded to cosmic scale; not a dimension (Notion Project Brief,
  2026-05; Initial Onboarding, 2026-10). Galaxy 100,000 by 1,000 ly (Notion Timelines, 2026-04).
- A cell is 20 ly across (Notion) and 2,400 game units (membrane radius 1,200, `Docs/ECOSYSTEM.md`), so 1 unit is
  1/120 ly. Nucleus 6.5 ly. About 1.9 billion cells.
- The Ark sails 20 ly a minute, one cell a minute, 100 ly in 5 minutes (Notion Outline Document, Timelines).
- Expansion (Garrett, 2026-11-01): etherion-infused beings and vessels swell into a gaseous crystal climbing out of a
  gravity well and shrink falling into the next. They see the universe squeezed; the hydrogen is unchanged and only
  feels like water from how much of it they sweep through. Set so: compression k = 8.4e7 in open sea (Fact Sheet).
- Light crawls (3.6 m/s as felt); no signal outruns a ship; news crosses the galaxy only as cargo (Garrett,
  2026-10-28).
- The chart is the real Milky Way (Garrett, 2026-11-01: "perfect start, keep it"), real star positions, 4 arms at 13
  degrees plus the Orion Spur, Sol 26,000 ly from the centre.
- Cells pack as a Kelvin foam on a BCC lattice, loosened so no two cells are alike (Shombith, voyages owner,
  2026-11-13). This answers the Lore Bible's decision 2 and VOYAGE_BOARD.md decision 10 (Garrett had said FCC on
  2026-11-06); see `finding:cell-lattice-answered`.
- Tumult: ten times Earth's surface, a one-hour day, 10 g at the pole, 0.1 g at the rim; built by the Terminal to bend
  Earth life toward heavier and lighter worlds (Notion Mutaverse Destinations, Outline Document, Proper nouns).

- Law VI, the Tide (Garrett, 2026-12-19, THE_TIDE.md): the sea keeps one now. An infused body's light runs at
  c_e = k f c (the stretched cone of Law II), measured against the still water, the galactic super-organism's rest
  frame; without etherions physics is ordinary relativity. Every etherion effect runs forward in sea time, so faster
  than light never reaches the past. Faster than light exists only inside a sea. The Manta's boost stretches Space.

**Planned** (agreed and partly built, not finished):
- The sea's thickness: perceived density sets how a region feels, how rich and how rough (spray, froth, water, thick
  water, reef). Drawn on the board and in the Unity Voyage window; "density sets danger" is decision 4.
- Galaxy POI data (2026-11-01): catalogues pulled at build time into self-hosted octree tiles (about 13 levels from
  galaxy to cell, about 1k objects a tile, e.g. on R2), starting round Sol and Tumult; tiers of about 300 lore
  landmarks, 15-20k charted objects and 120k starfield. Pre-cut tiles not made yet.

**Open, pending Garrett** (never quote these as canon):
- Voyage Board decisions 1-9 and 11 (VOYAGE_BOARD.md section 5): Tumult's place, the Heart closed, Sol closed and the
  Hyades, density as danger, the 26,000 ly against Timelines, reefs, voyage lengths, short legs against real cells,
  height lanes by heading (rule A, 20 ly a lane), routing on the 3D cells.
- The Fact Sheet's four assumptions: the game drawn like a chart, the galaxy's size, cells filling the disk like foam,
  time not compressed; and the open law for how k changes with well depth.
- The Etherion Laws' three calls: luck as "microstate shift", the names muton, etherion and petal, exchange rates.
- The Tide's decisions 3 (how far expanded sight reaches before news must sail as cargo) and 5 (three Fact Sheet
  lines the Tide changes): THE_TIDE.md, `finding:tide-signal-reach`, `finding:fact-sheet-before-tide`.
- The Tumult World Model's five decisions: the lens and the Keel, north seeded with prisms, the Terminal's literal
  directive, Lintukoto as the Brow, the band names.
- The Lore Bible's 24 decisions (its last section), the biggest first: the lens and Keel, BCC (answered, above), cells
  varying round 20 ly, not a dimension, every star has a shore, the skill's k, names, redating 2022 beats, Saga Year 1 =
  112,750, Hilma's orbit, Anderson as Harper's last pupil, Time infusion, nine ships and nine peoples, north and south,
  Lintukoto, Tumult 2,300 ly from the centre, the Terminal's literal directive, the Terminal as many beacon minds, Sol
  closed and Luna, kaiju as the sea's antibodies, the sea limits every war, death only when a rescue fails, the names
  set, Kaamos and Ulappa.

## Licences of the sky data (checked 2026-11-02; not legal advice)

The board's real sky (`Docs/Voyages/VoyageBoard/voyage-board.html` embeds it; the game's table is
`Assets/Resources/Voyages/HyperSeaSky.txt`):
- HYG v4.1 star catalogue: CC BY-SA 4.0. The adapted star table stays BY-SA: ship it as a plain data file, no DRM on
  it, with credit. The board carries the attribution line.
- Harris globular clusters: free with credit. NASA Exoplanet Archive: acknowledgement only.
- Hunt and Reffert open clusters: the mirror used is All Rights Reserved; re-pull from CDS/VizieR and read its terms
  before shipping.
- Gaia DR3 is CC BY-NC 3.0 IGO: not usable in a paid game without ESA's terms. The board does not use it.

## Keeping this folder current

- The Claude Docs stay the live sources: re-export them (markdown) over `LORE_BIBLE.md`, `FACT_SHEET.md` and `THE_TIDE.md` when they
  change, keep the header line, and update the lore entries a change touches.
- When Garrett answers a decision, move what it covers from `layer: proposed` to `canon` in `Docs/Lore/world.yaml`,
  and close or edit the finding that tracked it.
- Never hand-edit `voyage-board.html`: edit `Docs/Voyages/VoyageBoard/deepzoom/` and run `assemble.py` (VOYAGE_BOARD.md
  section 4).
- Checks: `python3 Tools/Build/lore.py check`, `python3 Tools/Build/froglet_atlas canon --strict`.
