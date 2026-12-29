# Brief: a new colony species, or a better member part (Big, Giant, Kaiju)

A brief to hand to ONE maker for ONE colony species (or one member part). It was used for the seven species of
2026-12-11; this copy has that day's lessons folded in. Before you send it, fill in the animal, a scratch folder
(`<work>`), and a UTC time to report by.

---

Work in the repo's worktree. DO NOT commit, push, switch branch, or touch a file that is not named under "Your
files". Everything runs locally in a few seconds.


## Why
Garrett: a crystal holds at most 20 prisms. Big fauna have 3 to 10 crystals, Giant 20 to 30, Kaiju 50 to 100 ("bigger
than 3 cells"; a cell is 2,400 u), and a body that loses prisms loses crystals. So a fauna above 20 prisms is a
COLONY of one-crystal MEMBERS, and a species is a generator `layout(c)` that says where every member sits at EVERY
crystal count. His bar: "I want the full blown kaiju that span multiple cells ... the different missing fauna to be
incredible". A stranger must name the animal from the sheet at its top count AND one above its `hurt_to`.

## The kit (one file: `Tools/Build/fauna_kit/ladder/colony.py`; run from the repo root)
```
python3 Tools/Build/fauna_kit/ladder/colony.py check-part <part>             # a member against the laws + its allowances
python3 Tools/Build/fauna_kit/ladder/colony.py sheet-part <part> <png>       # side, above, ahead: LOOK at it
python3 Tools/Build/fauna_kit/ladder/colony.py check <species>               # the colony bars at every crystal count
python3 Tools/Build/fauna_kit/ladder/colony.py sheet <species> <c> <png> [t] # the colony at c crystals; t = moving, at t s
python3 Tools/Build/fauna_kit/ladder/colony.py --all                         # every part and species
python3 Tools/Build/fauna_kit/ladder/colony.py export                        # colony.json for the page
```

## A member part: `ladder/parts/<species>_<part>.py`
Written in the fauna kit's language (read `specs/_kit.py`, and `.claude/skills/spindle/SKILL.md` sections 2 and 3 for
limb designs and `sway`). The crystal is at the member's own origin, it travels +z, and it is the same N times round z.
```python
from _env import K, member, staves, skin      # staves = a barrel wall round a keel; skin = membranes between staves
PART = member("WhaleRib", N, [keel] + wall, prisms, membranes, premise="...", feel="...", rear=19.0, nest=4.6)
```
- `rear`: how far behind its crystal the NEXT member joins (the trunk's end, not a flipper's tip).
- `nest`: how far its front sits INSIDE the member ahead, so the outline runs on with no waist.
- Laws: `celestial.check` runs unedited. A member alone is allowed: no sting; fewer than 3 health prisms (1 at
  least); wire leading its crystal by up to half its length. Each allowance used is printed. Everything else holds:
  3 limbs at least, a root limb starts at the crystal, a child starts on its parent, prisms sit behind the crystal's
  back face (z <= -1.775) on a limb, N-fold symmetry, no Earth-anatomy limb names (leg, eye, head, wing, back ...).
- Member caps: at most 20 prisms; at most 2,000 vertices at scale 1 (raise `step`, lower `across`, choose a lighter
  design: `python3 Tools/Build/fauna_kit/spindle.py --designs`); every limb has `sway`.
- A body needs SURFACE: barrels of `staves` + `skin`, membranes between a leading and a hind edge, barbs. Sticks fail.
- Never edit `celestial.py`, `organic.py`, `elements.py`, `spindle.py`, `body.py`, `specs/_kit.py`, `silhouette.py`.

## A species: `ladder/colonies/<species>.py`
```python
COLONY = {"name", "tier": "Big"|"Giant"|"Kaiju", "crystals": (lo, hi), "hurt_to", "symmetry", "becomes", "premise",
          "science", "motion": {"kind", "frequency_hz", "squeeze_share", ..., "source"}}
def layout(c):      # stations: {"id", "part", "role", "p", "q", "s", "chain", "u"}; one per crystal, for EVERY c from 1 to hi
def motion(c, sts): # optional: {id: {"a": [x,y,z], "lag": cycles, "tilt": rad, "hinge": [x,y,z], "sq": [open, squeezed]}}
```
- Tiers are fixed: Big (3, 10) hurt to 1; Giant (20, 30) hurt to 10; Kaiju (50, 100) hurt to 30.
- Build chains with `CO.chain(items, start, back, side, name, first_at_start)`: items = `[(id, part, role, scale)]`
  head first; `back` may be a function of the index (a curved chain). `CO.tail_point(station)` is where one ends.
- IDS PERSIST. `layout(c - 1)` must be `layout(c)` without exactly ONE id (the member that withers). Decide the
  wither order first, as a list; make a member's scale depend on its PLACE, not on c, so survivors stay put.
- Wither from the outside in, and keep the silhouette's nouns longest (the whale keeps brow, stock and flukes to 3;
  the kraken keeps mantle, fins, crown, arms and clubs to 31). What holds the stings withers last of its chain.
- Kaiju members use `CO.KAIJU` (4.97, the worm colony's own Kaiju scale); the body must be >= 7,200 u at 100 crystals.
- Motion: say the real animal's mechanism, its numbers and the source in the file, mark any number you chose as
  chosen, and return per-station numbers from `motion(c, sts)`; one formula (`colony.MOTION_FORMULA`) then moves any
  colony on the page: `p + a sin(2 pi x)`, tilt `tilt cos(2 pi x)` about `hinge`, across-scale by `sq`, x = f t - lag.
  A chain that sways needs `tilt` = atan(amp * 2 pi / wavelength) or its members come apart: check a `sheet ... t`.
- One station gets ONE sine wave, with tilt a quarter cycle from heave. So a limb cannot paddle out of step with the
  ring it hangs from, and a panel cannot rotate about its root as it heaves: say so in the report, do not fake it.
  `motion["roll_hz"]` turns the whole colony about its travel axis as one rigid body (a Volvox rolls).
- A hanging chain (tentacles, limbs of several reaches) is solved JOINT BY JOINT: choose each station's amplitude
  and lag so its crystal rides the tail point of the station before it, and measure the worst joint gap while moving
  against the gap at rest (a formula shared by all reaches left 68 u gaps on the Lion's mane; solved joint by joint,
  9.9 u, the same as at rest).
- A body that curves (an S, a coil) takes every member's direction from its PLACE along the body, so the curve is
  there at rest and survivors do not move when a member withers (the Dragon).
- A colony changes KIND (kraken to siphonophore to whale) at an EQUAL crystal count, member by member: give your
  species a sensible body at the top count of the tier below (30 for a Kaiju, 10 for a Giant), because that is the
  shape it hands over.

## The bars (`colony.py check <species>` prints each; all must PASS)
C0 tier numbers match; C1 every c from 1 to hi lays out c members with unique ids; C2 <= 20 prisms a member; C3 no
prism of one member inside a prism of another, crystals a heart and its clearance apart; C4 one id withers per
count; C5 a survivor moves <= 1.5 stations between c and c - 1; C6 more prisms at the top than the tier below holds;
C7 (Kaiju) >= 7,200 u long and 1,000 to 2,000 prisms at 100 crystals.

## Three worked examples (read the one nearest your animal before you write)
- `colonies/whale.py` + `parts/whale_*.py` (Big, one straight chain): brow, fin, ribs, ped, fluke. Scales by place
  (`RIBS`), the tail stock scaled to whatever it follows, `nest` hiding every seam. Motion: a wave, heave + pitch.
- `colonies/kraken.py` + `parts/kraken_*.py` (Kaiju, 11 chains off a hub): a mantle set down ahead of the crown, eight
  curved arm chains and two tentacles (`_way`: tilt, spin and lift per reach), an explicit 99-id wither `ORDER`.
  Motion: mantle bands squeeze tip to collar (`sq`, `lag`), arms trail a wave (`a`, `tilt`, `hinge`).
- `colonies/siphonophore.py` + `parts/siph_*.py` (Giant, literal science): float, bells, polyps; each station turned
  from the last (`side=`), counts built one member at a time (`counts(c)`), scales by place.

Also: `colonies/lionsmane.py` (Giant: a dome with a curtain of chains, joints solved one by one), `colonies/volvox.py`
(Big: cells on a sphere that close up as one leaves; it rolls), `colonies/dragon.py` (Kaiju, bonkers: direction from
place), `colonies/leviathan.py` (Kaiju: a wing as a lattice of spar chains, panels turned to lie in the wing's plane).

## Method (do it in this order)
1. Three shapes a child would draw for the animal; which member carries each. 2. One part: `check-part`, then
`sheet-part` and LOOK. 3. `layout(c)` at the top count: `sheet`, LOOK at all three views (a dome, a ring or a wing reads best from ahead); fix proportions before detail. 4. The wither
order; `check`; sheets at `hi`, `lo` and `hurt_to + 1`. 5. Motion; a moving sheet. 6. At least four look-and-improve
rounds: each round write what a stranger would call the picture, and change the body until it is your animal.
Bimodal rule: each choice is true science (stated with its source) or deliberately bonkers. Never "almost real".

Four things the Atlas beetle taught (2026-12-22, made from this brief alone; `colonies/atlas_beetle.py`):
- **What reaches AHEAD of the body is a member set facing the tail** (a horn, a bill): then its prisms trail its own crystal
  as law L1 asks. A limb that reaches ahead of its own crystal carries no prism past that point.
- **A curve made of two members turns about 10 degrees at the joint.** At 32 judges saw jointed arms, at 19 one still did; at 11 it is a horn.
- **A straight split between two halves:** each half is a closed lens turned in by A degrees, its half-width falling by
  sin(A) a unit of length, so the inner edges run parallel; no prisms on those edges.
- **Tune angles, places and scales in `layout` last and freely:** they need no new fit. Changing a PART does (ten
  minutes a part a core), so settle the parts before `/shapeshifter-sync`.

Before you call it done: is the head big enough, does any row of plates read as legs, is there ONE exaggerated
signature, do long limbs cross in any view? (`brief_look.md`, section 1: these caught eight finished Kaiju.)

## Your files
`ladder/parts/<species>_*.py`, `ladder/colonies/<species>.py`, `<work>/sheets/colony_<species>_*.png`, and a
report of at most 25 lines: the three shapes, the wither order, each bar's number, the span in cells, the motion and
its source, what you looked at and judged, what you would still improve.
