---
name: flora
description: Use for ANY work on a PLANT — adding a flora species, changing how one grows, poses its spindles, shapes or orients its prisms, expresses its four elements, reproduces, or plants itself; wiring a FloraConfigurationSO or a FloraVariantTuning; or answering "why does this plant look messy / grow in disconnected lumps / have branches pointing nowhere / look the same on all four elements". Loads the growth law (a flora grows the way it withers, run backwards), the limb contract, the elegance rules for a tiling, the element-expression contract, and the traps that cost real time. Trigger when editing Assets/_Scripts/Controller/Environment/FloraAndFauna/{Flora,BranchingFlora,PhyllotacticFlora,AssembledFlora,BorromeanFlora,FloraHeartRegistry}.cs, any Assets/_Prefabs/FloraAndFauna/*Flora.prefab or Spindles/*.prefab, any `* Flora *` config asset, Tools/Build/*flora*/*borromean*/*gyroid*/*schwarz*/*quasi*, or Docs/ECOSYSTEM.md §§32-38, 40, 42-43, 47-49.
---

# Flora: the per-plant contract

`/ecology` owns the **system** — populations, caps, diets, phase ladders, the locked
invariants, the collider budget. **This skill owns the PLANT**: how one grows, what its
limbs are for, what makes its prisms read as a form rather than as confetti, and what its
element is supposed to say.

**Run `/ecology` first for anything that changes the SYSTEM** (seed floors, caps,
reproduction rates, phase thresholds, what a cell plants). The invariants it loads are
LOCKED and this skill assumes them rather than restating them.

`/fauna` is the sibling for creatures. A plant and a creature share `LifeForm`, the heart
rule and the wither, and share almost nothing else.

**The worked example this skill was written from is `Docs/ECOSYSTEM.md §49`** — a species
whose SHAPE was right and whose PLANT was wrong through four passes: the growth order, the
tiling, the zero-overlap fit, the element contract, and finally its adoption into four
cells. Every rule below that cites a measured number cites one of those passes. §32 (the
gyroid octagon colony), §34 (the lattice family) and §48 (Garland, a cell composed for a
CAMERA) are the other three records worth reading before adding a species.

---

## 1. The roster, measured

Measured off the shipped prefabs (`m_Script` guid → class, `spindle` guid → prefab), not
remembered:

| prefab | class | spindle prefab |
|---|---|---|
| Branching, Cacti, Pine, Nerve, SecondaryNerve | `BranchingFlora` | `Branch` |
| Arbor, Coral, Frond, Lantern, Reed, Rosette, Spire, Tendril | `PhyllotacticFlora` | `Branch` |
| Peacock, Thistledown, Anemone, Quill, Fiddlehead, Snowflake, Lotus, Conifer, Radiolarian, Diatom, Navicula, Frogspawn | `PhyllotacticFlora` with `shootLayout` Fan (shoots side by side in one plane, blooms flat in it), Ball (over a whole sphere), Dome (over its cap; `layoutStretch` makes either longer than wide) and Cone; leaves in pairs (`leafArrangement`), a coiling stem (`curlDegrees`), and `holdsForm`: one figure, finished, regrowing only what was eaten (`Tools/Build/author_drawn_flora_assets.py`; watch one grow, be bitten and mend with `Tools/Build/check_flora_live_growth.py`) | `Branch` |
| LanternCap, GreatCap, LatticeCage, Morel, Trumpet, DevilsFingers, Pagoda, GhostBells, ShelfStair, Earthstar, VenusBasket, TwinHelix, Aurora, SeaFan, Rose, BrainCoral, Marram, Welwitschia, TubeWorm, LeafSpray, Wisteria, Willow, Ivy, GlowThreads, CaveFlower | `FigureFlora`: one form drawn prism by prism and grown ring by ring from the crystal; one drawing gives all four elements (`Docs/ECOSYSTEM.md` §73). Use it when a stem-and-leaf rule cannot make the form: draw it in a function like those in `Tools/Build/fungi_figures.py` or `bloom_figures.py` (garden size) or `subject_figures.py` (the subject of a cell), add it to `Tools/Build/author_figure_flora_assets.py`, no C# | `Branch` |
| Gyroid | `AssembledFlora` (+`GyroidAssembler`) | `GyroidBranch` |
| SchwarzP | `AssembledFlora` (+`SchwarzPAssembler`) | `AssemblyBranch` |
| Quasicrystal | `AssembledFlora` (+`QuasicrystalAssembler`) | `QuasicrystalBranch` |
| Borromean | `BorromeanFlora` | `Branch` |
| Breathing Crystal | `BreathingCrystalFlora` (a cursor on its element's baked table; one cage kind and one state per element; buds whole crystals, `Docs/ECOSYSTEM.md` 37.15-37.16) | none: struts and one heart |
| Quasicrystal, breathing colony | the shipped `AssembledFlora` quasicrystal with `Variant.QuasicrystalCageBreath` (cage states by element, plants hop four struts across a dodecahedron and back; `QuasicrystalCageBreath`, `QuasicrystalCages`, `Docs/ECOSYSTEM.md` 37.17). `Variant.QuasicrystalPackedBirths` fills the colony in from its founder | as the quasicrystal; only the prism hops, the limb stays home |
| NestedGyroid | `NestedGyroidFlora` — a 3D STACK of gyroid sheets + fibers whose every sheet is the GYROID flora's own tiling (`NestedGyroidTemplate`, measured) carried along ∇G. A plant is ONE octagon tile through the stack, every prism on a limb off its crystal; the species is a COLONY of tiles in one periodic frame (`NestedGyroidColony`, the gyroid's §32.7 model). The only flora that is a `Volume` prismscape and an `ILayeredPrismscape` (`Docs/ECOSYSTEM.md` §58) | `Branch` |
| MandelbulbFlora, CoralBloomFlora, WatershedFlora, ApolloniaFlora | `MandelbulbFlora` — **all four**, measured; there is no `CoralBloomFlora` class, the species differ only in their authored `GrowthRules` (`Docs/ECOSYSTEM.md` §50, §52, §53, §54, §55, §56) | `Branch` |
| **Seaweed** | **`SegmentSpawner` — NOT a `Flora` at all** | (n/a) |

The last row is the reason a roster is MEASURED: it sits in the flora folder with a `*Flora` name
and carries a component that is not a `Flora` at all, so "every prefab named `*Flora`" is not the
species list. (`oldWallFlora`, a `GyroidAssembler` prefab, was the second such row until it was
deleted as unreferenced on 2026-10-14; the `Wall` species, whose leaf was the Serpent's own
`WallBlock Variant`, retired on 2026-10-28 so the Serpent's wall stays a vessel's.) Resolve `m_Script`'s guid to a `.cs.meta` instead.

---

## 2. THE GROWTH LAW — a flora grows the way it withers, RUN BACKWARDS

> **First comes the CRYSTAL. Then SPINDLES grow from the crystal. Then spindles and/or
> PRISMS grow from spindles. Spindles can grow from prisms. The process loops. New crystals
> are planted as flora REPRODUCE, which makes new flora.**

Two properties follow, and both are testable rather than aspirational:

**(a) The plant is ONE CONNECTED OBJECT at every tick.** It expands outward from the
crystal. It does not start several patches that meet up and seal later — that reads as
parts appearing in mid-air, which is the continuity-of-existence law failing at the level
of the whole organism rather than of a prism.

**(b) Every prism hangs off something that already exists.** Whatever growth order a
species uses, a prism's PARENT must already be laid. In a table-driven species make the
parent index part of the table and assert `parent[i] < i`; in a frontier-driven species
(branching, phyllotactic, lattice) the frontier already guarantees it.

**How to prove (a) rather than claim it.** Walk the growth order in the increments the
species actually lays (one orbit, one frontier batch, one prism), union-find the laid set
plus the heart, and assert one component every time.
`borromean_surface.connected_prefixes` is the worked example; its negative control is the
ordering it replaced (orbits sorted by RADIUS), which measured **up to 3 components**.

**(c) AND A BOND HAS TO BE A BOND — connectivity alone cannot see a WIRE.** Give every
curve or patch the heart as its parent with no connector between them and both properties
above still hold: the plant is a formally connected STAR whose limbs each span most of it.
So measure the bond LENGTH too, priced in the species' own stride (its walk step, its ring
chord, its lane gap), and gate the worst. On the Mandelbulb family that row is what caught
a gasket ring stemming from its parent disc's CENTRE while the prism it hung off sat on
that disc's RIM — 15.2 strides against a shipped worst of 4.7 (`Docs/ECOSYSTEM.md` §55.2).

**Two more traps the same family paid for, both of which outlive it:**

- **A GREEDY PICK OVER A SYMMETRIC POINT SET IS DECIDED BY FLOAT WIDTH.** If the growth
  order comes from a spanning tree, a nearest-neighbour search or any other greedy choice,
  a symmetric surface puts candidates at distances equal to the LAST BIT — measured, four
  of one bulb's saddles sat at exactly 0.847114625 — and the shipped float32 and the
  offline float64 model then grow visibly DIFFERENT plants from one seed while every
  statistical gate stays green. Use a tolerant compare plus an INDEX tie-break, and make
  every ordering a TOTAL key (`Docs/ECOSYSTEM.md` §54, §55.2).
- **WHEN A CURVE GAINS A PROLOGUE, EVERY GATE THAT SAYS "THE CURVE'S FIRST" ANSWERS ABOUT
  THE PROLOGUE.** Adding connectors broke six gates at once that had nothing to do with
  connectors: an arm census keyed on a curve's first prism, lane shares that counted every
  prism's lane, and every Fall statistic that separated free space from surface with a
  field test. Hand the consumer a CONNECTOR flag out of the growth rule (beside the parent
  — neither belongs in the address, or the pose stops being a pure function of one row),
  and put it on the wire so the verifier PROVES the split instead of trusting a label.

**What NOT to do.** Do not order a table by distance from the centre and call it "outward
from the heart". On any surface that wraps — and a compact or periodic one always does —
a radius shell is several disconnected rings. Order by HOP DISTANCE over the species' own
neighbour graph instead.

---

## 3. THE LIMB CONTRACT — a spindle is a BOND, not a marker

A spindle is a **limb**: it exists to make the plant read as connected, so it has to lie
ALONG the gap between a prism and whatever that prism grew from. Two poses work and one
does not:

| species | spindle posed | branch geometry | result |
|---|---|---|---|
| `BranchingFlora` | at the **PARENT**, rotation = the growth heading; the child is placed `branchingScaleFactor` forward | `Branch`: one arm along local **+z** from the origin | the limb IS the bond ✅ |
| `PhyllotacticFlora` | at the **NEW prism**, rotation = its heading | `Branch` | the limb points at the next node ✅ |
| `AssembledFlora` / gyroid | at the **prism**, wearing the prism's rotation | `GyroidBranch`: a **MIRRORED PAIR** of half-branches meeting at the prism (`Docs/ECOSYSTEM.md` §34.12) | covers the bond in BOTH directions ✅ |
| `AssembledFlora` / quasicrystal | at the prism, prism's rotation | `QuasicrystalBranch`: mirrored pair along ±x | the strut ✅ |
| `AssembledFlora` / **Schwarz P** | at the prism, prism's rotation | `AssemblyBranch`: a **SINGLE off-centre arm** along local −y (0.5 → 6.7 units) | points wherever that prism's −y happens to face ⚠ **known weak case — do not copy it** |
| `BorromeanFlora` | at the **PARENT**, aimed at the child, stretched to the bond | `Branch` | the limb IS the bond ✅ |
| the **Mandelbulb family** (4 species) | at the nearest **STANDING ancestor**, aimed at the prism, stretched to the bond | `Branch` | the limb IS the bond ✅ — and the ancestor WALK is the part to copy: a species whose claim can refuse a prism cannot hang the next one off a parent that was never laid (`Docs/ECOSYSTEM.md` §55) |

**Rules that come out of that table.**

1. **A limb must be aimed at something.** Either root it at the parent and `LookRotation`
   it at the child, or pose it at the prism and give it geometry that reaches out
   symmetrically. Posing it at the prism with a ONE-SIDED branch is the Schwarz P case: it
   is aimed by a rotation that describes the SURFACE, not the bond.
2. **On a surface species, the prism's rotation is a frame OF the membrane.** Its +z is the
   surface NORMAL. A spindle wearing it stands perpendicular to the plant and skewers its
   own plate.
3. **Stretch the limb to its bond** when bond lengths vary, and scale the spindle's
   **CHILDREN**, never the root — a prism parents to the root, so a scaled root multiplies
   the authored `leafSize` and the config stops describing the prism
   (`AssembledFlora.ScaleSpindleToLattice` records this; `BorromeanFlora.StretchToBond`
   follows it). Scale the child's LOCAL **z**: on every spindle prefab in the project that
   is the branch's length axis.
4. **Measure the branch's reach, don't author it.** Compose the prefab's mesh bounds through
   its transform chain into spindle-root space and take the furthest +z. A constant copied
   out of an asset is true only on the day it is copied, and a prefab swap silently invalidates it.
5. **Keep the limb when its prism is eaten, and re-use it when the prism regrows.** A branch
   whose leaf was grazed is still a branch — and re-use is also what stops regrowth minting
   a second spindle on one bond. Track limb-per-site and clear the slot in `RemoveSpindle`.
6. **A limb must know its PARENT limb.** `Spindle.CheckForLife` keeps a limb only while it
   carries a prism OR a child spindle, and the child link comes from the transform hierarchy
   unless you set it. A species that poses its limbs as flat siblings under the plant root
   (Borromean, Mandelbulb) must call `limb.AttachToParent(parentLimb)` — otherwise grazing an
   inner prism evaporates its limb while every limb beyond it stands on, cut off from the
   crystal. **Every standing spindle and prism has a path of standing spindles to its crystal**
   — in growth, under grazing and through every death, the crystal joust's heart-outward unravel
   being the one sanctioned exception (`Docs/ECOSYSTEM.md` §26.10).

---

## 4. THE TILING — why prisms read as messy, and the fix

A plant made of many identical plates is judged as a TILING, not as a set of plates. Three
things decide whether it reads as a form:

**(a) The orientation field must be COMBED.** This is the one that has actually shipped
broken. Where each site picks from several equally-valid axes independently — e.g. a
minimal surface's **two asymptotic directions**, which are orthogonal and interchangeable —
the per-site choice comes out of the sign of an eigenvector in an arbitrary local basis,
i.e. effectively at random. Every plate is individually correct and the tiling is noise.
Measured on the Borromean surface before combing: neighbouring plates' long axes **56.6°
apart**, with **49% of edges more than 60° apart**. After combing (iterated conditional
modes over the neighbour graph, seeded restarts, the choice made per SYMMETRY ORBIT so it
cannot break the symmetry): **25.9°**, 11.5%.

> **General rule: a per-site choice among equally-valid options is NOISE unless something
> makes neighbouring sites choose together.** If your species picks an axis, a handedness, a
> phase or a variant per prism, comb it — and measure the before/after, because the "after"
> number is the whole claim.

**(b) The plate has to LIE on the surface.** On a minimal surface the principal curvatures
are equal and opposite, so normal curvature vanishes along the two directions bisecting
them AND those two are orthogonal — a property minimal surfaces alone have, and the reason
a flat rectangle can sit flush on a saddle at all. Put the plate's in-plane axes there.
Measure it as **corner lift as a fraction of the plate's own thickness** (Borromean Time:
0.56; a long Space plate: 0.86 — reported, because that is what a high aspect ratio costs).

**(c) NO PRISM MAY INTERPENETRATE ANOTHER — so a plate's SIZE is FITTED, not authored.**
Two plates of conserved mass passing through each other is a defect, not a density dial.
What an element authors is the SHAPE of its plate; the size is fitted offline to the largest
that clears its own neighbours (exact OBB separating-axis test, inflated by a small margin
so the shipped gap is real rather than a float epsilon). Spindles are exempt — a LIMB may
pass through a plate, which is what lets a limb span a bond instead of stopping short of it.

Three facts follow, all measured on the Borromean surface and none of them specific to it:

* **The FOOTPRINT costs clearance and the THICKNESS does not.** A plate's neighbours lie in
  the surface beside it, so growing it along the surface runs into them and growing it along
  the NORMAL runs into nothing: 0.1 → 0.8 of its own width in thickness cost **1.3%** of the
  footprint and bought **7.7×** the volume. **This is the axis to spend**, and it is what
  lets the element contract in §5 survive the zero-overlap rule.
* **Coverage is a property of the TILING, not of the COUNT.** Every plate is fitted against
  its own neighbours, so a looser tessellation covers the same surface with FEWER, BIGGER
  pieces (the fitted long axis stayed 0.73–0.93 of the mean site spacing from 24 to 60
  orbits). So the site count is a free choice — and the one rule on it is **the more ROOM PER
  SITE, the bigger the body it carries**, which is why each Borromean element tiles at its own
  spacing.
* **An element buys room TWO ways: by cutting the surface into fewer pieces, or by growing
  the SURFACE.** State the ladder in ROOM PER SITE, never in site count — the two are the
  same thing only while every element shares one surface, and the moment one does not, a
  count-based rule reads backwards (Borromean SPACE has a FINER cut than Mass or Charge and
  the most room of the four). Growing the surface is a **SIMILARITY**, the one transform that
  maps a clearing arrangement onto a clearing arrangement exactly, so it costs the no-overlap
  proof nothing to re-derive — and if the element's contract holds its plate's VOLUME, a `k×`
  surface pays for itself: the fit hands it a `k×` footprint and the volume target drives the
  thickness down by `k²`. Same plant volume, same prism count, `k×` the span, `k²` thinner
  struts, from ONE dial.
* **A bisection converges onto its own boundary**, so a verifier must prove the PROPERTY and
  not the solver's stopping condition: fit to a 3% margin, assert a 2% gap and that 10%
  bigger collides. Asserting the margin itself asserts the fit's tolerance, and rounding the
  shipped table to five decimals was enough to tip 2 of 24 pairs over it.

The lap is therefore **retired as a dial**: it was a look call made by rendering candidates
(at 1.40× the site spacing the Borromean plates lapped 61% and read as one smooth blob; at
0.85 they lapped not at all and read as perforated), and removing it costs real coverage —
that plant's anchor volume fell 7,499 → 3,279 and its Space element now reads as a frame of
struts rather than a skin (9.2% of its membrane covered). What survives is the ASPECT, which is still a look call, and the
rule for making one: **judge a candidate at the size it will be judged**
(`Docs/PALETTE.md §4.3`).

---

## 5. THE ELEMENT CONTRACT — a plant is its species and its ELEMENT

`Docs/ECOSYSTEM.md §40`: a lifeform is its species and its element and nothing else. There
is no level, no acquired growth, no per-individual history. So everything an element says
about itself it says exactly ONCE, in that element's own config.

**Author one ANCHOR and three PERTURBATIONS of it**, so "what does this element do to the
plant" is one comparison rather than four independent fits:

| element | says | how |
|---|---|---|
| **TIME** | the optimum | the plate tuned by rendering it. Everything else is measured against this. |
| **MASS** | ARMOURED; its SHIELD carries its volume | the anchor's SHAPE at **x0.64** on every axis (`FloraElementalForm.MassAxisScale`), shielded (4.5x the box, so it shows 1.18x the anchor), the plant spread only until its shields and its heart's swing clear - and **always less than Space** (`Docs/ECOSYSTEM.md §65`). Borromean: plate `3.00 × 1.77 × 0.45`, membrane ×1.925, radius 107 against Space's 111. It was the CHUNKIEST plate (8.00×) until 2026-10-28, then for a few hours the anchor ×1.28 grown ×3.8. |
| **SPACE** | more ASPECT, and more ROOM | longer and narrower **at the same volume**, so the element reads as SHAPE rather than as size — and, where the species can scale its own surface, a bigger surface too. Borromean: **2× the membrane**, 8.50:1 against the anchor's 1.69:1, volume 1.00×, span 222 against 111. |
| **CHARGE** | DANGER | the anchor's own plate; every prism it lays is a danger prism and it never shields (a shield clears danger). It was the armoured element until 2026-10-28. |

**There is no chunky plate any more** (Garrett, 2026-10-28: "we are going to loose the 'chunky' prisms now that we
have these scaled up versions of mass"). Mass says HEAVY through size - the same shape, bigger, on a bigger plant -
never through a cube-ward plate. If a fit hands you a squarer Mass plate than the anchor's, the fit is wrong.

**MASS is a different geometry problem and must be FITTED, never scaled by eye.** Mass armours its mass by law
(`ElementalArmour`, `Flora.ResolveShieldPeriod`), and a shield swaps the plate for its **CIRCUMSCRIBING octahedron**,
which reaches **1.5 × leafSize** from the prism centre — 3× the plate's own reach, 4.5× its volume. Two rules from
Garrett bound the fit, and together they set the one number: **"space should always have greater span"** and **"the
shielding should increase the volume of mass"** (then: "fit Mass under Space"). On a flush tiling a plate k × the
anchor's needs the plant spread 3k for its shields to clear and shows 4.5k³ the anchor's volume; Space's narrowest span
is 2× (the Borromean membrane, the quasicrystal lattice), so k = 2 / (3 × 1.03) → **0.64**: shielded 1.18× the anchor,
box 0.26×. So: the plate is the anchor's × 0.64 and NEVER grows; the PLANT spreads (`LatticeScale`, the membrane - a
similarity, the one transform that maps a clearing arrangement onto a clearing one) until its shields clear (10% for
lattices, 3% on the Borromean) and then its heart's full swing, **12.44 u** (`ElementalArmour.HeartSwingClearance`),
clears - and a fitter FAILS a Mass spread at or past Space's. Where spreading cannot clear the heart, SEAT it (the
quasicrystal's `HeartSeatInset`, 22 u). Fitters: `fit_shield_clearance.py` (gyroid, Schwarz P),
`fit_quasicrystal_strut_sizes.py`, `measure_borromean_minimal_surface.py`; shared numbers in `Tools/Build/mass_armour_lib.py`.

* **On a flush tiling the spread is a closed form**: a flush anchor's shields touch at s = 1/3, so a ×0.64 plate clears
  on a plant spread 3 × 0.64 = **×1.92** - exactly the Borromean result. A non-flush tiling (the gyroid's) clears its
  shields sooner and spreads further only for the heart.
* **A family whose prisms meet BY DESIGN cannot be fitted, and is not.** A phyllotactic stalk is overlapping segments,
  a whorl is dense around its node: an octahedron 3× the box fuses wherever two boxes touch, and clearing it would cut
  the stalk into beads. Those families never had a Charge fit either; their Mass plant is the Time plant × 0.64, wearing
  the armour unfitted, and they keep the HEART clear by rule (§5.1 below).
* **The cost is stated, never hidden**: Mass left the four-element volume average (Charge, Time and Space keep theirs),
  so a Mass plant is light food and a cell's prism-volume ladder reads less of it. A generator that sized something by
  Mass's old volume (Tandava's meal was "most of the chunky Mass Borromean") has to be re-stated in the new terms.

### 5.1 Every heart is seated clear of its own body

The plant grows outward from its crystal, and the crystal must not be swallowed: an ARMOURED heart keeps its swing
(12.44 u) clear of every octahedron, every other heart keeps the crystal's seat (2.55 u,
`ElementalArmour.HeartSeatClearance`) clear of every box. A lattice states it in its fit; a GROWTH-RULE family holds
it by rule:
- **start the body off the heart** - the phyllotactic collar stands `Flora.HeartSeatDistance` up its axis, on a stalk
  limb from the heart stretched to the seat (`Flora.StretchFreshLimb`, the collar's limb `AttachToParent`s to it);
- **refuse a prism that curls back into it** where the family decides one (`Flora.IntrudesOnHeart`, measured to the box
  of `ElementalArmour.PrismReach` half-extents, which contains the shield).

Gate: `measure_flora_heart_clearance.py --check`, the shipped `TryPreviewGrowth` on every canonical config inside
Amoebius's content runtime. Every phyllotactic collar sat ON its crystal (clear 0 on all 32 configs) for as long as the
family existed and nothing looked, because no gate asked. **A new growth-rule family joins that gate's `GATED` list.**

**THE REACH — §51's other clause, and the one most likely to be declined by mistake.** A
Space plant reaches `volume^(-1/3)` = ×1.35 and a Mass plant is the neutral plant scaled ×0.64 (§65 - it drew in to
×0.82 while Mass was the chunky element), on whatever field carries the species' EXTENT. Space always out-spans Mass. `Flora.ElementalReachScale` returns 1 for a species exempt
from the leaf law on the stated grounds that *a family whose leaf IS its strut needs nothing,
because the anisotropy already lengthened it* — **that is true of the STRUT and false of the
PLANT.** The Mandelbulb family inherited the exemption and grew four plants of the same size
for its whole life (8% extent spread, against the Borromean's 2×). Before you accept the
exemption, ask which of the two the clause was written about.

Taking it is not free where extent and leaf are the SAME dial, and three ways to pay fail
instructively (`Docs/ECOSYSTEM.md §56`): scaling the shell alone is a SIMILARITY that
equalises every element's plant volume; scaling POSITIONS alone DASHES the long-reaching
element and FUSES the compact one, because a prism's length IS the walk's step; and paying
UNIFORMLY on both cross axes — which is volume-exact and looks obviously right — made **MASS
LESS CUBIC**, because a compact element's shrink lands on the axis that was already its
smallest while the pay grows the one that was already largest. What works is paying on the
**THINNEST** cross axis, where the heavy element's growth pulls the axes together and the
light one's shrink drives them apart: one rule, each element more itself, volume exact.
**When a pay can land on any of several free axes, the axis is not a detail.**
(Since §65 Mass pays nothing - it is the neutral plant scaled, so its reach and its leaf agree and there is no
volume to hand back - and the thinnest-axis pay is Space's alone.)

**Where the per-element plate LIVES depends on whether it is a preference or a
measurement.** Ordinarily it goes in each config's `FloraVariantTuning.LeafSize`, which
`Flora.ApplyVariantTuning` reads BEFORE `Initialize`, so the prefab's own seed prism gets it
too — and `PrismSizeFixedByGrowthRule` does NOT block it (that guard is about a per-CELL
scale, `SpawnProfileSO.FloraPrismScale`, resizing the leaf out from under a measured bond
table). **But where the plate is FITTED rather than chosen — §4(c) — the species must take
it from its own table instead, through the protected `Flora.LeafSize` setter**, because a
guarantee any asset edit can break is not a guarantee and no config field can know the size
that clears. That is `Flora.ResolveShieldPeriod`'s argument one field over. The element then
has to be resolved from the plant's own crystal at the TOP of `Initialize`, before
`base.Initialize` binds and stamps the prefab's authored prisms — otherwise the SEED prism
wears another element's plate (`BorromeanFlora.ResolveElement`; the ordering
`Flora.ApplyCellPrismScale` already records). Author the config's `LeafSize` to the same
number anyway, so the asset is not silent about the plant it describes.

---

## 6. REPRODUCTION — there are TWO paths and tuning one is dead tuning on the other

**Which path a species is on is decided by whether its FORM is bounded.** A periodic
surface (gyroid, Schwarz P, quasilattice) tiles indefinitely, so its growth rule has an
opinion about where the next PLANT belongs and it reproduces as a COLONY. A **compact**
form — one that closes on itself and is FINISHED, like the Borromean membrane — does not:
it completes and funds an ordinary per-plant offspring out of its growth quota.

That is also the answer to *how much machinery does a new species need*. A compact species
deliberately has **none** of the lattice apparatus — no frontier, no claim book, no
mate-snap tolerance, no `LatticeScale` family of absolute distances (`Docs/ECOSYSTEM.md
§34.8`), no misalignment gate — and inheriting them "for symmetry with the other computed
species" is inheriting a family of coherence tolerances written in world units against a
lattice that does not exist here. *A species whose form is bounded does not need them.*
What it does keep is `PrismSizeFixedByGrowthRule`, because its offsets are still a measured
table in absolute units; it resizes through its own surface scale, which moves the sites and
the leaf together.

A species is on exactly one path and the config gives no hint which:

* **Per-plant growth QUOTA** — `FloraConfigurationSO.GrowthPerOffspring`, spent in
  `Flora.TryReproduce`, earned by `NotifyGrew`. Branching, phyllotactic, Borromean.
* **Colony CYCLE** — a lattice species births ONE plant for the whole population per
  `Cell.CurrentFaunaSpawnPeriod` (`AssembledFlora`, `Docs/ECOSYSTEM.md §32.7`).

`author_flora_populations.py` writes `GrowthPerOffspring` on every config, including the
lattice ones where it is **inert** — the asset says 22, the tests pass, and nothing reports
that the number is never read. Measured: of 102 flora configs, 50 reproduce at all, and
**34 of those 50 are lattice** (including every asset literally named "…Flora Time"). Split
the list by `FloraPrefab` before touching either. Colony cadence keys on the **CONFIG's**
authored element, never the ticking plant's — a colony is mixed-element by construction.

Note the **TIME law** (`Docs/ECOSYSTEM.md §38`): a Time plant reproduces at 1.25× the fleet
rate and Charge/Mass/Space at 0.8×, applied at spawn by `Flora.ResolveGrowthPerOffspring`
and by `AssembledFlora.ColonyCyclePeriod`. It cannot be authored per config; do not try.

---

**A colony's birth gate must not be the PLANTING BAND.** The band (`plantRadiusCellFraction`,
`ClampToPlantingBand`) says where a SEED lands; a colony wanders through its lattice from there.
`NestedGyroidFlora`'s first colony cut refused every tile whose crystal fell outside the band and
DISCARDED it from the frontier — and every Spawn Matrix station sits outside the membrane, so all
four neighbours of the founder were refused on the first cycle and the population never grew past
one plant, while the gyroid colony beside it (no gate at all) kept spreading. Reported from play;
the harness reproduces it (`nested_gyroid_harness`, "retired planting-band gate" control). Refuse
only what is permanently forbidden (a control-zone nucleus), let the CAP bound the colony, and copy
the gyroid's population numbers (1 / 4 / 42) rather than inventing a smaller cap — a cap of 12 on a
colony species reads as "it stopped growing" (`Docs/ECOSYSTEM.md` §58.9).

**Maturity is "every prism has STOOD once", not "is standing now"** — a colony plant that contributes
its frontier only while whole never contributes once grazing starts.

## 7. BUDGETS — what a flora species costs

State all three when you add or resize one:

1. **Always-on heart colliders = `MaxLivePopulation` × elements deployed.** One per LIVE
   plant, culled by no phase. This is the ceiling that matters; the Lattice cell's 1,080 is
   the shipped high-water mark.
2. **LOD-cullable prisms** = plants × per-plant budget. Bounded by the cell's own
   `FrenzyEnter` COUNT backstop (Frenzy freezes planting AND growth).
3. **Volume**, because volume is the spine. A species whose prisms are not nominal (16)
   makes its cell's `PhaseThresholds` wrong. Per-family exponent:
   `BranchingFlora` lays `leafSize` on all three axes (**s³**); `PhyllotacticFlora` reads
   only `leafSize.x/y` as a CROSS-SECTION (**s²**); a species whose leaf is a measured
   TABLE is exempt via `PrismSizeFixedByGrowthRule`, and its exponent is **0** — the
   per-cell scalar (`SpawnProfileSO.FloraPrismScale`) does not reach it AT ALL, because
   `Flora.ApplyCellPrismScale` returns early. That is a statement about the code, not a
   rounding, and a cell's prism axis will then move some of its species and not others.

**To give a cell more FOOD without more plants or colliders, grow each plant WHOLE**:
Borromean's `FloraVariantTuning.LatticeScale` and the phyllotactic family's `PlantScale`
(2026-10-27) both scale a plant's offsets AND its prisms by s, so its shape, prism count and
collider count are unchanged and its volume is x s³ (`Docs/ECOSYSTEM.md` §64.5-64.6;
Tandava's reef is the worked example, s = 1.855 from its creature's egg ratio).

A species in **no SpawnProfile** (the worm colony) costs a cell nothing until somebody
adopts it. Say so — and re-prove it by grepping the config GUIDs, because *an "it is wired
nowhere" claim is true only on the date it was written*.

---

## 7.1 ADOPTING a species into a cell

**A cell may be a COLLECTION rather than a forest**, and then the population IS the design:
the Arboretum holds `MaxLivePopulation 1` on each of twenty configs — five species in four
elements — which is a cap and
never a cull: the plant keeps its authored growth quota, cannot spend it while it is the
only one of its kind alive, and the seeder's whole remaining job is extinction recovery. Two
rules for any such cell (`Docs/ECOSYSTEM.md §57`): **quote the per-plant budget, never
re-author it** (on a lattice or a surface species a budget is GEOMETRY, so cutting it ships a
truncated specimen — the Lattice cell may cut a lattice plant to 30 prisms only because a
lattice plant is a TILE), and **read every other per-element field verbatim off the canonical
`_SO_Assets/Lifeforms` asset**, because those are the element palette and a fork is two
sources of truth for one plant's shape.

**And if the species already has a per-cell DEPLOYMENT table, use it rather than authoring a
second copy.** The Borromean four in that cell are not authored by the cell's generator at
all: `author_borromean_flora_assets.py` owns that species' configs in every cell that grows
it, so its `DEPLOYMENTS` row says only *seed, cap, band* and the cell's generator READS the
four it wrote — GUIDs off their own `.meta`, budget and plate through that tool's own table
reader. Two owners for one asset is the trap §2 is about; a cell that quotes instead is a
cell a leaf refit cannot leave stale. **Check the handoff rather than assuming it**: a
`SupportedFloras` entry pointing at a GUID nothing owns resolves to no config at all and grows
nothing, SILENTLY — so fail by name, and say which tool closes it.

**The ORDER is species generator → heart sizer → cell generator, and the middle step is easy to
skip.** (Since 2026-10-26 the heart sizer's output is read by nothing in the game — every heart is
`ElementalCrystalSetSO.CrystalWorldScale`, `Docs/ECOSYSTEM.md` §64 — so skipping it only fails
its CI `--check`; it no longer changes what the plant drops.) A species generator reads an existing heart back rather than inventing one, so a config
it has just CREATED gets `HeartWorldScale: 0` — the sentinel that falls through to
`ElementalCrystalSet.defaultHeartWorldScale` and silently stops tracking body size, which is
exactly the non-monotone defect `author_lifeform_heart_sizes.py` exists to fail the build on.
That tool finds the new configs on its own (it resolves a cell-config variant by prefab GUID),
so the fix is one `--write` — but nothing prompts you, and the species generator's own `--check`
goes green either way because it is quoting the zero faithfully.

Two traps from authoring one, both about IDENTITY:

* **A species key with a SPACE in it can never match a de-spaced name.**
  `author_lifeform_heart_sizes.py` resolves a cell-config variant by prefab GUID and a
  canonical one by asset NAME through `species_of`, which strips spaces — so `"Coral Bloom"`,
  its only two-word key, missed, and those four canonical assets had never been sized by the
  tool that owns their heart. *When one script resolves the same identity two ways, the two
  will disagree, and the name-based half fails silently.*
* **`EnvironmentPrefab == null` is how a world is BUILT, never what it CONTAINS.** Most
  environment-free configs grow a whole world (Lattice, Arboretum, every Rampage, Tollway and
  Wrecking Ball cell). Ask `Cell.IsBareCanvas` instead — §36.10's rule, now on its third
  reader.

The cheap-looking half is the `SupportedFloras` entry. Four things are not cheap, and each
has cost a real pass:

* **A species with per-element geometry is adopted as N configs, not one.** A
  `FloraConfigurationSO` carries ONE `Variant` block, so a rolled config can author one
  leaf, one budget and one **heart size** for elements that may be nothing alike (the
  Borromean four span 180–360 prisms, 804–15,739 plant volume and 108–222 units across).
  `author_lifeform_heart_sizes.py` would then be sizing an average rather than a lifeform.
  Roll only where the elements really are variations of one plant.
* **The cell's volume ladder moves, and the AUTHORED half must not follow it.** A
  play-tested `*EnterVolume` pair is a number a human reached by playing the arena: hold it
  and let the MARGIN absorb the new mass, then state the new margin. A generator that pins
  a `REFERENCE_FOREST_VOLUME` is pinning it for exactly this moment — re-anchor it
  deliberately rather than letting four ladders slide and calling that "unchanged". The
  COUNT half is derived and legitimately moves.
* **One model row for N configs needs an assert.** Density scalars round half UP **per
  config**, and that does not commute with a sum: two seeds × four configs at 3.67 is 28
  plants, eight seeds once is 29. Scale per config, and assert the row divides evenly.
  *A row that prices a forest the game does not grow is worse than no row* — worst on the
  CAP, which is the always-on crystal collider line.
* **Who OWNS the new config.** A species whose budget is a measured table is owned by its
  own generator, not by `author_flora_populations.py` — and that script's `OWNED_ELSEWHERE`
  matching is a **prefix**, which is correct for a CELL-named family and wrong for a
  SPECIES-named one, because a per-cell config is named for the cell first (`Rampage
  Borromean Flora Mass Config Data`). Check which kind you are adding. And if the adopting
  cell's own generator already FORKS its donor's configs, let it fork yours too — two
  owners for one forest is the same defect as two fitters for one asset.

---

## 8. THE TOOL CHAIN

A species whose form is computed gets an offline chain, and the split is deliberate:

```
measure_<species>.py  --write   # derives the table from the definition; slow; emits the C#
verify_<species>_tables.py      # re-proves the SHIPPED table from the points alone; CI gate
author_<species>_assets.py      # prefab + 4 configs + registry wiring; --check
author_lifeform_heart_sizes.py  # owns HeartWorldScale for the whole fleet
author_flora_populations.py     # owns the population numbers (unless OWNED_ELSEWHERE)
author_<cell>_cell.py           # a cell built FROM a species; grows it to size its ladder
```

* **The ORDER matters and is not obvious**: `author_lifeform_heart_sizes.py` writes both the
  canonical `Lifeforms` assets AND every copy under `Cell Configs`, while a cell generator
  READS the canonical heart back. Run the heart sizer first, then the species generator, then
  the cell's — and re-run all three `--check`s, because a cell that copies a stale heart makes
  the disagreement visible for the first time rather than causing it.
  Since 2026-12-30 "every copy under `Cell Configs`" means every LISTED cell's: a cell that waits
  to be listed is kept in `Parked/`, outside `Assets/` (`Parked/README.md`), and no tool that
  sweeps `Assets/_SO_Assets/Cell Configs` reaches it. After a canonical species changes,
  `cell.py --check <key>` names the waiting cells that grow it and `cell.py write <key>` rewrites them.

* **`--check` must read the DISK.** A `--check` that re-runs the in-memory validation and
  prints "no files written" passes whatever the assets actually say.
* **A slow measurement needs a CACHE keyed on the SOLVER only**, not on the whole library,
  or every edit to an unrelated helper costs the full solve. Key it on the source of the
  functions that can change the result (`inspect.getsource`), and say so.
* **Two fitters must not own one asset.** `author_lifeform_heart_sizes.py` owns
  `HeartWorldScale`; a species generator READS it back rather than authoring it, or the two
  undo each other forever with both `--check`s green.
  **Resizing a plant therefore RE-PRICES its heart**, because that tool sizes every heart as
  `K · bodyDiameter^0.5` — growing the Borromean Space membrane 2× took its heart 2.661 →
  3.379 — and a heart's world scale is read AS GAMEPLAY by the collect reward (a second
  reader, the live domain fauna buff, was removed — `Docs/ECOSYSTEM.md` §15), so a body-size
  change is a balance change. Its **monotonicity**
  check (a bigger lifeform may never carry a smaller heart) is the one place a body-size bug
  surfaces; re-run it after any geometry change, not just after a heart edit.
* **Register the species in `author_flora_populations.py`'s `OWNED_ELSEWHERE`** if its own
  generator authors the populations, so the fleet tool stands down by name instead of
  silently disagreeing.
* **Every verifier check needs a NEGATIVE CONTROL** under `--self-test`. A check nobody has
  watched fail is a check nobody should trust — and a control has to break the thing the
  check is about, not something correlated with it (sorting an already-sorted table by
  radius is a no-op, so it proves nothing).
* **A check on the WRONG invariant is worse than no check.** The Borromean chain shipped a
  green *"the blocks' radii are non-decreasing"* — true, cheap, negative-controllable, and
  asserting the very property that made the plant grow in disconnected patches. It was
  RETIRED, and its retirement is worth as much as the checks that replaced it. When a check
  passes on a plant that is visibly wrong, the check is a suspect.
* **A solver can fail by being slightly WRONG rather than by failing.** 1,200 Jacobi sweeps
  on a cotangent Laplacian were still 3% above what five sparse solves reach in under a
  second — an inflated membrane that passes every structural check. So assert a property of
  the SURFACE (its AREA) rather than the solver's stopping condition, and prefer a direct
  solve to an iteration you then have to bound.
* **A `ROOT` one `dirname` too shallow writes the whole asset tree into the wrong place —
  and a verifier that shares the bug reads it back and PASSES.** *Consistent wrongness reads
  exactly like correctness.* The path constant carries an `assert` that `Assets/` is under
  it; put the same assert in anything that resolves a repo root.
* **A generated C# constructor's ARITY is a contract several readers parse.** Adding one
  field to the emitted table broke the verifier's regex and
  `author_flora_populations.py`'s, both of which count the ctor's floats — neither failed
  loudly, and one of them is a fleet-wide tool. Grep for every reader of the generated file
  before you widen its signature.

---

## 9. Traps, each of which cost real time

* **A radius sort is not a growth order.** §2.
* **A per-site choice among equal options is noise.** §4(a).
* **`AssemblyBranch` is not a model to copy.** §3.
* **A prism wears its leaf as `localScale`, so NOTHING may be parented under one** — a
  non-uniform scale above a rotated child is a SHEAR, and that is how every lattice species
  grew skewed slivers from its first reseed (`Docs/ECOSYSTEM.md §37.9`). Parent a prism to
  its SPINDLE.
* **`PrismScaleAnimator` clamps a target scale per axis inside the setter, silently**
  (`[0.5, 10]` on 363 of 404 prefabs). Anything that STATES a size calls
  `Prism.AdmitTargetScale(size)` first — `Flora.AddHealthBlock` does. A fitted size that
  does not read on screen means the engine stored something else.
* **A planting band is measured from the CELL CENTRE, not the crystal**
  (`Flora.ResolvePlantCenter`), and it is a volume-uniform BAND, not a shell — a
  uniform-in-radius draw crowds the inner edge because a shell's area grows as r².
* **`FloraVariantTuning` sentinels are `0` (LeafSize) and `-1` (counts), and they mean KEEP
  WHAT YOU HAVE.** A measurement layer that reads a sentinel as a value is measuring the
  wrong plant; a `\d+` regex that skips `-1` by accident rather than by rule is the same bug
  waiting.
* **A `FloraPrefab` reference's component fileID differs by FAMILY** (`PhyllotacticFlora`
  and `BranchingFlora` share `7514956980722975813`; `AssembledFlora` uses
  `8186157953239024492`). Copy it per species from a shipped asset of the same family — a
  wrong one resolves to no component and grows nothing, silently.
* **A flora prefab holds exactly ONE prism** (the seed), because a plant is a growth RULE.
  Anything that photographs or measures a flora must run the rule
  (`Flora.TryPreviewGrowth`), never harvest the prefab's meshes.
* **A spindle's renderer is not yours to write once the limb is posed.** `SpindleLodSystem` owns its
  mesh, material and `enabled` flag while the limb is registered (`Docs/SPINDLE_LOD.md`): a far limb's
  renderer is OFF and the limb is drawn instanced. Pose and stretch a spindle BEFORE its `Start` (every
  species already does), and change a limb's look through its material asset or `Spindle`, never by
  writing `sharedMaterial`/`enabled`/`sharedMesh` on the renderer. A new spindle MESH gets no LOD until
  `Tools/Build/author_spindle_lod_meshes.py` measures it; a spindle renderer whose mesh is not the braid
  (a creature's own model) is taken as a BODY and wears a depth material instead (§8 of that doc).
* **"Strength" is not the whole effect - know which amplitude you are tuning.** The overt spindle
  look has six visible parts, and the strength knobs (`chargeStrength`, `otherStrength`,
  `switchRingStrength`) scale only ONE of them, how far the strands MOVE. The pulse on the wave
  (`pulseGlow`), the lace closing into thread shading, the width hold and the far glow-up
  (`threadGlow`) follow the ramp's openness, not the strength. Three rounds halved "the amplitude"
  while the part Garrett was looking at stayed the same (`Docs/SPINDLE_LOD.md` §7.2e has the table).
  When asked to change "how strong it is", name which part you are changing.
* **On an UNLIT spindle graph, a surface shaded between two bright colours washes flat.** The first
  synthetic switch ring used the signal colour and that colour toward white, and in Unity the facets,
  twist and strands vanished into one bright band. Use a dark body and the bright colour on the facets
  (the prism rings' own `dark = rim x 0.22`), and give the facets the full range
  (`switchRingShadeBase` 0 / `switchRingShadeFacet` 1).
* **`Flora.TryPreviewGrowth` must not touch `UnityEngine.Random`** — it is a pure preview and
  must not advance a sequence the simulation is drawing from. Seed a `System.Random`.

---

* **A fleet generator's DEFAULT mode writes.** `author_flora_populations.py` with no flag rewrites
  every config it models; run with `--check` (or `--help`) when you only meant to look. One probe
  rewrote three unrelated configs' populations and they rode into a commit via `git add -A` — stage
  by explicit path after running any generator.
* **Ownership on a surface is GEODESIC.** Cutting a periodic tiling into per-plant tiles by
  Euclidean nearest centre gave 17 of the nested gyroid's 24 tiles a disconnected fragment (a site
  across a channel is near in space, far along the surface); multi-source Dijkstra over the bond
  graph gave none. Same rule as §2's "order by hop distance", one step earlier.
* **A pinned position does not pin the ATTITUDE.** `BorromeanFlora.Plant` honours `SetPlantPositionOverride` and
  then sets `transform.rotation = Random.rotationUniform` (one shape, many faces), overriding the rotation
  `CellLifeSpawnerBase.SpawnFlora` was handed. A mode that planted a Borromean guard "grown along a ring's axis" got a
  random attitude, a different one per peer. Only the HEART (the plant's origin) is where you put it; build on that.
  (Serpentine, `claude/dazzling-ride-dpyvkx`, 2026-10-31.)
* **Run the shipped bookkeeping, not a transcription.** A population book that only touches
  `UnityEngine.Random`, `Time.time` and `Object`'s bool conversion compiles into a headless harness
  against a ~40-line stub file (`nested_gyroid_harness/ColonyStubs.cs`) — so the colony gates test
  `NestedGyroidColony.cs` itself, seeded, rather than a model that can drift from it.

## 9.5 Drawing a figure plant that reads (nine made in one round, 2026-12-24)

Each of these was wrong in the first picture and right after the change named.

* **Draw with a heading, not with points.** `wild_figures.walk(start, heading, steps, step)` follows a direction that turns with t; a
  blade, a whip, a curl or a horn is one line for its heading. `strap` then lays the walk as a leaf, one or more plates wide.
* **A leaf is its veins.** A leaf of square tiles reads as paving. Pairs of plates leaving the rib forward and outward, closing up
  toward the tip, read as a leaf at eleven prisms (`wild_figures.leaf`). Four pairs or more: with three it falls apart.
* **Even spokes read as an octopus.** Welwitschia's straps sprang from all round and read as tentacles. Two bundles that leave
  side by side, whole at first and torn further out, read as two leaves. Where parts START together says what they are.
* **A plume needs tips that stand out.** Closed petals made a tulip on a pole; ranks that each lean out of the one below made a feather.
* **Split a petal into fibres and give each its own curl.** One wide strap was a banana skin; four that part company were a flower.
* **Uneven on purpose, never at random**: lengths and turns from `math.sin(a * k + b)` with a different a for each part.
* **A heart is two broad lobes in a V, not veins and not a fan.** Veins made the clover a fern and a fan made it a daisy. Whole plates, two
  lobes 40 degrees apart that touch nowhere, read as a heart at eight prisms.
* **Spend fewer, bigger prisms on a plant seen from afar.** The dragon tree, protea, monstera and bird of paradise came right in one or two tries at
  265 to 479 prisms: name the outline first (an umbrella, a crown, slotted hearts, a crane's head), then draw only what makes it.
* **Round solids do not come out of flat prisms.** Living stones (split pebbles) were drawn four ways, as domes, courses, slats and pots, and
  never read as pebbles. Pick subjects made of lines, blades, rings and fringes; drop one after three honest tries.
* **A vessel is a round solid that does work.** The pitcher plant's jug came right first time where the pebbles never did: seven plates a row following a
  profile (belly, waist, mouth), rows offset by half a plate, then a ribbed rim and a lid. The rim and the lid name it, not the roundness.
* **Wide flat petals need curves that slabs cannot give.** A moth orchid was drawn three ways (six flowers, three, then very large) and stayed a row of
  boards. Fringed, toothed, tubed and boat-shaped flowers work; broad round ones do not.
* **Teeth, joints and rims are cheap and carry the name.** A flytrap is its teeth (one thin rod each, leaning across the gap) and bamboo is its joints (one square
  plate at each). One leaf spray a joint, not two, took the bamboo from 849 prisms to 542 and it read better.
* **Two plates that meet along a pleat clip each other, and the shrinker frays the cloth.** The titan arum's skirt came out in shreds with a pair of plates a
  pleat (all 102 plates kept, many shrunk where they met). One stave a pleat, every other one turned the other way, closed it with 56.
* **The crystal clears a ball round itself.** A ring that starts nearer than about 9 u is cut away and what stood on it loses its footing ("out of the body's
  reach"). Start the first ring at 9.4 u, and start a central spike at 11 u up, held by the ring round it.
* **Leaves that clip each other are shrunk without a word.** When leaves come out small and ragged, there are too many: halve them and
  make each bigger. Put every stem in before any leaf, because in a clash the later prism yields.
* **Count the parts it prints.** The foxglove's first bells were 19 on one side at 4.3 u apart: 261 plates of 270 were left and most had shrunk to crumbs.
  Fourteen bells in two files, each with a clear gap under the last, read at once. When a part repeats, give it its own room before its shape.
* **A field of small things wants fewer of them.** Fifteen stems of cotton grass with thin tufts were a tangle; nine, spaced wider, each tuft of fat threads
  blown one way, were cotton grass. One shared direction (the wind) ties separate stems into one plant.
* **A tapering point is one line of plates**, each narrower than the last on the same axis. The gentian's points came apart while each plate had its own angle.
* **A flat subject is allowed to be flat.** The traveller's palm is one fan with nearly nothing edge-on, and that is what names it. Cup the leaves off the plane a little.
* **A globe is spokes, not a surface.** The allium came right first time: even points on a ball (`polar(sqrt(1-y*y), i * GOLDEN)`), one thin spoke to each, and
  three crossed blades for a star. The gaps make it round; a skin of plates would have made it a lump.
* **A net is two families of lines winding opposite ways**, one a little further out than the other. The strangler fig's roots at half a turn each stood like
  a fence; at nearly two radians each they crossed and read as a net.
* **Three thin fingers on a square palm are a hand**, whatever the plant. The elkhorn's antlers waved until the last palm spread five short uneven tips
  along its whole rim and the slats fanned from its foot.
* **A stem beside the crystal leans away before it leans back.** Bent inward at the foot it passes through the crystal's room and is cut there, and all
  that stood on it goes ("out of the body's reach").
* **A hanging plant** is drawn along +y and named in its file's `HANGS`, so its picture is upside down as it is met.
* **The spin about `up` is random in the game.** A form with one right way round (a vine up a trunk) cannot be a figure plant yet.
* **A small sign is an outline, not a fill.** Hearts stacked from rows of plates were stairs at every size; five slanted bars a side, round an open middle, were hearts
  at the first look. Fewer and larger too: five to a stem, where eight were a fringe.
* **A wound sheet is a surface first.** Write the point of the sheet at (round, up), then cut it: each plate takes its length and width from the points beside it. The calla's
  lip came out whole that way, and in loose squares when each stave was walked on its own.
* **A lean is the cheapest signature there is.** Two trunks that lean out and stand up were a palm before the crown was drawn.
* **Crowded middles eat their neighbours.** `settle` shrinks the LATER of two clipping prisms, so a leaf's first lobe stayed whole and the other four came out as chips. Put
  one wide palm at the middle and start each lobe where its neighbours are already clear (a vine leaf: palm 0.60 R square, lobes from 0.36 R, no wider than the gap there).
* **A spiral shows when each row turns by LESS than the gap between arms.** Five arms with 0.46 radians a row were a daisy; at 0.21 a row, with leaves long enough to lap the
  next, the same five arms turned like a galaxy.
* **An arm needs daylight.** A cactus arm that rose one trunk's width away vanished into the trunk. Out by two trunk widths, then up in a clear elbow, and it was a saguaro.
* **One part repeated in rows is the surest subject of all.** Pineapple scales, a torch lily's tubes, a boojum's twigs and maize leaves each came right on the first
  drawing: one part, a profile for the row, half a step's turn between rows. Then one odd thing on top (a tuft, a tassel, a droop) names it.
* **A hanging bell is seen from beside, so it needs length.** The snowdrop's splayed petals were banana skins until each went straight down and closed at the tip, a third
  longer and half as wide again, six flowers instead of eight.
* **One hero, not three equals.** Three pumpkins of like size read as loose balls; one great globe beside a small one read as a pumpkin at once. The
  same went for the fuchsia: ten big flowers read, eighteen small ones were lace.
* **A ribbed globe is bars with grooves between, not a tiled ball.** One thick bar to a rib (0.6 of its share of the girth, 0.3 of the radius deep),
  flat overall and dimpled at both ends. Join a globe to the plant with its own runner, or `finish` finds it out of the body's reach.
* **A dome of florets closes when each petal is a third of the dome's radius** (hydrangea: 1.65 florets a unit of radius). At a quarter it was a
  sieve, and the threads inside were what you saw. Draw a thread to one floret in four, no more.
* **A climber with nothing to climb needs air in the middle.** Two bines half a turn apart, two turns in 98 units, 13 units out at the foot and 8 at
  the top, read as hops. Three turns at half that width was a clogged post. Hang the cones from arms that leave at other heights than the leaves.
* **A forking cactus forks in threes, wide.** Each new joint goes 0.95 out to 0.55 along; at less the crown closes into one lump. One long spine at a
  knob beats a star of short ones, for a third of the prisms.
* **Turn the flower so its signature is in the outline.** A columbine that faced out hid its five spurs behind its own petals through two drawings. Nodding,
  as the wild one does, the spurs stand up over it like a crown, and it reads from every side. The same goes for a trumpet: some face you, some stand in profile.
* **Count the thing the plant is named for, then halve it.** Honesty had 66 panes at 5 units and was a thicket; 27 at 9 units are panes. Lily of the valley had 40
  bells 3 units wide and was moss; 15 at more than twice the size hang apart and ring. Prisms fell by half each time and the plant got clearer.
* **A swollen trunk is a barrel of long folds, and it wants few, great flowers.** Eleven staves to a row, each row turned a hair from the last, made the
  desert rose's bottle on the first drawing. Fifteen flowers at 8 units on its five arms were rubble; three at 16 units on three arms were flowers.
* **A ball of twigs needs its last twigs countable.** Mistletoe forked three times had 72 ends and was static; forked twice, with leaves two
  thirds longer, it shows its forks, its paired leaves and its berries. Turn each fork a quarter turn from the last so the ball fills on every side.
* **`f.plate(at, NORMAL, GO, (wide, thick, long))`: the second argument is the plate's face, not its width.** Hearts, pods and petals given the
  sideways direction stood on edge and looked like fins with gaps. If a leaf is a row of slats in the first picture, check this before its shape.
* **Look the name up before drawing.** Search `author_spawn_matrix_roster.py` for the plant and its other names. A second Fiddlehead was drawn, overwrote the
  first one's files and passed every check; `author_figure_flora_assets.py` now refuses a name that another tool made.
* **A ring of bells needs air between the bells.** Sixteen bells on three stems, each as wide as its gap, closed into skirts; ten on two stems, a quarter
  narrower and held out on longer hooks, are bells. A flat flower that lies face up is a mat from the side: turn it outward, square to the pilot's line.
* **A thin ruffled sheet is not for flat prisms.** Lettuce coral was drawn as closed rings, deeper rings and separate fans, and stayed a tiled basket each time. Dropped.
* **Its row carries the player's words** (third entry), so a new `*_figures.py` file joins every list by itself.
* **Something round and soft is many small tufts on a ball, never four big lumps.** Cotton's bolls were crates at four locks of three plates; rings of 6, 7, 5 and 1
  small plates that each face outward read as a ball at once, for the same volume.
* **A crown of single arching boughs is a palm.** For any other tall tree let each bough climb, fork in two and end level, with flat hands of leaves only past the fork.
* **Spines hide whatever grows among them.** The barrel cactus's flowers vanished until the two top rows of spines went and each petal gained an outer half that
  opens past the ball. Give the flower its own clear air, and thin the spines before you enlarge the flower.
* **A big body beside the crystal needs a root to it.** The drawing tool says "out of the body's reach" for every prism when nothing stands within 12 units: run a
  short `stalk` from beside the crystal to under the body.
* **Flowers do not show on a textured barrel.** A cycadeoid (star flowers set into a trunk of leaf bases) was a brick pot with small flowers and a heap of boxes with
  large ones. Put flowers on stems, on a crown or on a smooth surface; a tiled trunk is a pattern of its own and wants nothing on it.
* **On a packed spire, four flowers to a ring and a gap between rings.** A hyacinth with 54 stars was a corn cob; with 16, each a third larger and held off the stem on
  its tube, it was a hyacinth. Two-lipped mouths (a snapdragon) never read at any size: a flower on a spire must be a star, a bell, a cup or a hanging petal.
* **A curl needs short prisms.** Wind a line round its direction (`wind` in `bed_figures.py`) with at least ten prisms to a turn; at six the hazel was a zigzag.
* **A heart leaf or a round one wants a middle.** Two curved lobes alone draw a hoop; lay a wide tapering strap between them.
* **Three big fruits beat five small ones.** A chestnut with five boughs, fifteen fans of leaves and five burrs was a bush of noise at 793 prisms; three boughs, a fan at
  each end and three burrs a third larger were a chestnut at 542. When a plant tangles, cut the count and grow the part that names it.
* **Lay the part that names it first, or beside the rest.** `finish` drops a prism that overlaps an earlier one. Bladderwrack's bubbles, drawn on its straps after the straps,
  were all gone without a word; read the `parts` count the drawing prints. Set on the edges of the strap they stayed.
* **Fan flat fronds wide and draw three.** Four upright fans of forked straps stood as the walls of a box; three leaning out at about 40 degrees were a seaweed.
* **One broad blade with three points beats three narrow blades.** A sea holly's ruff of eighteen thin blades was a sunflower's blur at 845 prisms; eight broad blades, each ending in
  three separate points, were a ruff at 559. Give a band of bark the same care: shorten the drum under it, or the band overlaps and is dropped.
* **Structure reads, contents do not.** A tent of stilts and an umbrella made of umbrellas were right on the first drawing; peas inside a pod, twice redrawn, stayed a grey slab.
  Choose plants whose outline is the idea, and leave the ones whose idea is inside something.
* **Small things made large are the richest seam.** A liverwort, a ladder lichen and a nodding moss all read on the first drawing, because a small plant is
  mostly one bold shape. Look at the forest floor and through a hand lens before drawing another tree. Search the whole
  roster for the common name first: the game already had a PixieCup and a Haircap from the alpine set.
* **Open work needs room to be open.** A whisk of bowed wires 1.5 units from its stalk was a knot; at 3.9 units, and half as many, it was an egg-beater.
  Dropped the same day: a Stemonitis, which came out as a second Bottlebrush. Compare with the nearest plant already in the game before polishing.
* **Legs that meet delete each other.** Two of a tree's three roots vanished below the joint because they ran into one another. Stop them a
  prism short, start the trunk above them, and compare the printed count of the part with the count you drew.
* **Whorls up a stem are a Christmas tree.** A waterwheel plant was drawn twice, as three stems and as one, and was a tangle and then a tree. The parachute flower that replaced it
  (vase, thin neck, umbrella on posts) read at once: look for a plant with one wide part held away from another by something thin.
* **Mark the first prism of every separate limb.** "Prisms are out of the body's reach" means nothing ties that limb to the crystal: pass `True` as `plate`'s last argument for the first
  prism of each root, shell plate or stem. `t` from `walk` is not zero on the first step, so count with `enumerate`.
* **Turn one flower toward the side view.** A flat flower that faces outward is a line from the side; give one stem in the set an angle that shows its face, or the picture (and the player) sees only wires.
* **Leaves go above or away, never beside.** A hooded lily with a leaf next to each flower was a heap; one leaf on a taller stem, over the top of both flowers, was a parasol and the flowers read.
* **Few and big beats many and small.** Doll's eyes with 75 small berries was a bottlebrush; with 38 berries half as big again, each with its dark spot, it was looking at you. Take prisms out of the count and put them into the one thing the plant is known for.
* **Toes need daylight.** A kangaroo paw of five fat tubes was a bouquet; four thinner tubes set 35 degrees apart, with claws thrown wide at the mouths, was a paw. If a part has to be counted, leave a gap as wide as the part.
* **A big plain surface is a rest.** The elephant's ear is the calmest plant in the set and the easiest to find in a crowded cell: five leaves, each one shape, hung so that they face outward.
* **A crumpled ribbon is a twig.** Witch hazel was tried twice, with 23 flowers and with 10, and dropped: a narrow strip that zigzags looks the same as the branch it sits on. A flower needs one surface wider than its stem.
* **Hang a nodding flower on a long arm.** Turk's cap lilies on arms of 4 or 5 prisms piled up round the stem; at 7 or 8, and four flowers instead of five, every rolled petal and every stamen showed.
* **List the plants before drawing, not after.** A traveller's palm was drawn a second time because the list was read too late: `ls Assets/_Prefabs/FloraAndFauna | grep Flora.prefab`.
* **A round body is a lathe.** `lathe()` in `pod_figures.py` turns a list of (height, radius) into staves: a balloon, an acorn in its cup and a gourd with a waist each came right on the first drawing. Nine to eleven staves a storey read as round. Import it instead of placing plates by hand.
* **Hang heavy fruit from an arch, not a pole.** Let the stem rise for its first quarter, then bend it over to one side: the fruit hangs clear of the stem, of the ground and of the crystal. The first fruit goes at about 45 percent of the stem's length, never lower.
* **A spire of cups is a brush.** Bells of Ireland was tried with 60 cups and with 24, and dropped: cups that face outward all round a stem hide one another. Three big things on one arch beat a ring of them.
* **A dish is three rings, not two.** With two, each plate has to be so wide that wedges of sky open between them at the rim; three rings of 6, 9 and 13 plates, each lifted a little more than the last, close up into a bowl. Three columns with a dish 17 units in radius read at once; five columns with smaller ones were a thicket.
* **A stem can be the path.** Spiral ginger is a corkscrew 9 units in radius with one leaf to a step, 220 prisms in all, and a pilot can fly up the stairwell. Before adding parts, ask what the stem itself could do.
* **Every node carries one thing or nothing.** Sargassum with a leaf or a float at every node was moss; float, leaf, bare, float, leaf, bare let every float be seen.
* **A cone is open because its scales point different ways.** With every scale at one angle and as many as fit, a pine cone was a beehive. Seven to a row in seven rows, the top ones hanging, the last ones straight out, and each tip a thick lip turned back up, reads as a cone from any side.
* **Crowded balloons need a rule for the crowd.** Bubble coral shrinks each new balloon until it touches its neighbours and drops it when it gets too small, so nothing passes through anything and no two are one size.
* **Grow round the crystal, not beside it.** A hollow trunk of staves at 15.6 units (the crystal needs 12 clear), with a doorway left out of three of them, puts the light inside the plant. The same goes for a ring of stumps. Each stave starts its own limb from the crystal.
* **Small round fruit is one stout block, not a cage.** Jaboticaba berries built of twelve staves each were a tangle of 1,100 prisms. One cube a berry, each turned its own way, five to a storey and in five sizes, reads as crowded fruit at 410.
* **A sign that hangs out of a cup needs its own way out.** The crocus's three saffron threads rise between two petals and bend over the rim, so they are seen from every side; inside the cup nobody would see them.
* **A round floor is three planks, not six wedges.** Wedges meet at the middle, overlap, and the clip pass takes half of them away. A middle plank and two shorter ones beside it, each floor turned half a radian from the last and every second one drawn in a little, made the stromatolite solid layered stone with 170 prisms in place of 390.
* **Drops, dew and beads need a second colour, and a plant has one.** The bleeding tooth's red drops were only blocks on a rim. Leave out a plant whose sign is a colour.
* **Fewer and larger, twice more (2026-12-26).** A silversword's column with 78 small daisies was a rough pipe; 44 daisies half as large again read as flowers. A bramble with something at every joint of its canes was a hedge; leaves and berries at every second joint let the arch show, and the arch is what names it. Before adding a part, look at whether the line under it can still be seen.
* **A fork that forks is the cheapest intricate plant (2026-12-26).** The reindeer lichen is one rule applied five times: go on, then split in three, each piece shorter (0.86, 0.80, 0.74, 0.62) and thinner (0.70), turned by about a radian so no two splits line up. Fifteen lines of code, 950 prisms, and it reads as itself from every side. Let the clip pass thin the crowded middle.
* **Let one part curl round the crystal.** A wall laid along a line in plan (`plan(u, t)`: an arc with waves in it, wider at the top) gives the crested cactus a room with the crystal in it and one way in.
* **Hair hangs close and starts at the top.** Loose locks standing off a column read as wire. Eighty locks that leave
  the wall a little and then fall straight down it, most of them near the crown, read as a beard (`OldManCactus`).
* **Fans that all face the crystal make a bowl.** Nine of them merged into one basket. Five, each turned its own way and
  set at two distances, read as five fans (`Padina`).
* **A name search does not find a twin.** A second Chinese lantern plant got as far as a commit because the first is
  called `PaperLantern`, and a second reindeer lichen was only renamed when the name was taken: a taken name means a taken plant. List `Lifeforms/Figures/*.bytes` and read every name before drawing, and search the drawings'
  docstrings for the plant's common names.
* **Lace is the cheapest big form there is.** Long lines one way, short bars across them, and nothing in the holes: a
  corkscrew 93 units tall took 690 prisms (`Archimedes`), and all three lace bodies read on the first drawing. What it
  needs is a heavier outline than filling (rim 2.6, ribs 1.9, cross bars 1.0 to 1.4) and one surface function
  `at(i, u)` that every bar takes both its ends from, so the holes stay four-sided however the sheet bends.
* **Look before you name the drawing file, too.** `lace_figures.py` was already four shipped plants when a new file of
  that name was written over it. The roster check caught it ("species with no description"); `ls Tools/Build/*_figures.py` first is cheaper.
* **Cuts show in one sheet, not in two.** A notched star (`Micrasterias`) with a front face and a back face was a fan:
  each face filled the other's gaps. One thick sheet, with arms that fork (`limb()` calling itself), was the star at once.
* **Fewer, larger discs.** Twenty-four wheels on a globe were a crust; fourteen of the same total area, each dished to the
  globe and set over and under its neighbours, were wheels (`Coccolith`).
* **A vase needs a closed rim and a thin foot.** Dinobryon's vases with eight separate lip plates were flowers, and with fat feet they were one knobbly branch.
  One ring of short plates round the top and a foot a quarter as wide as the belly made every one a vase.
* **What is inside must be wider than what holds it.** Spirogyra's ribbon was lost among the rings of its own walls. Half the rings, thin edges and a ribbon
  one and a half times as wide, and the thread is glass.
* **Parts that meet in the middle need something drawn there.** Asterionella's rods with bare inner ends were a scatter of planks. A seam winding up the
  hub, and a ring at both ends of every rod, made them one stair.
* **Turn a square plate an eighth of a turn and the bark is diamonds.** Lepidodendron's pole is one plate shape, each on its corner, every row half a step round.
  Nothing else was needed to make it the scale tree.
* **A petal needs an unbroken edge more than it needs a fold.** Gloriosa's petals with every plate folded the other way were chopped spikes. A smooth ripple (a sine
  along the edge) and one continuous rim of thin bars, and they were fire.
* **Fewer knots make a clearer net.** The pollen grain with 84 knots was a burr; with 52, thinner strands and one spike a knot, the net, the spikes and the windows all read. Widen the ball before adding detail.
* **One turn for everything.** Every tail on the clematis ball bends the same way round the stalk; from above that is a whirl, and a ball of random tails is only fluff.
* **Split every stretch at ten units.** A prism grows from a neighbour within twelve units, measured from centre to
  centre. Let the stalk helper cut its own line into pieces of ten or less, and "out of reach" never comes back.
* **A spring needs five turns.** Three and a half turns of a wound stalk read as a wavy root; five or more of the same
  width read as a spring, and the bell on it as something that could be gone in an instant.
* **Look for the plant's secret at the foot (2026-12-26).** Mandrake, peanut and veiled lady were each known at once by a
  part that is usually out of sight: a root with legs, pods on pegs, a net skirt round the stalk. A plant that is only
  leaves and a flower on top competes with two hundred others. Lift it out of the ground if the ground hides it.
* **A gap between two leaf rows says feather.** The mandrake's first leaves were rows of plates laid across the vein, and
  one judge in two said ginseng, "leaves like a fern". The same leaf in strips laid ALONG the vein, an inner strip and an
  outer one turned up in a wave, touching end to end, is a broad leaf, and two of two then said mandrake.
* **A net is diamonds on a widening ring.** Two bars down from every knot to the two knots below it, sixteen knots a row,
  the rows further apart as the skirt widens, and a hem that sags between knots. It holds in all four elements.
* **Pick the plant with one impossible fact, and hang the drawing on it** (`Cashew`: the nut outside its apple; `Nutmeg`: a seed in
  lace; both named by two of two, sure). A ball with leaves has no such fact: `kohlrabi` was read as a cycad, a kelp, a beet and a
  radish over three drawings, and dropped.
* **Long staves do not join.** A trunk in steps over 12 units is out of its own reach. Resample a bent stem to steps of 8 or 9
  (`market_figures.bent`) before `lathe`.
* **Let the crystal be a part of the plant.** An avocado cut open with the crystal where its stone was: both judges named it, and the
  crystal explains the hollow. Look for the seed, the pearl or the eye before placing a crystal above a flower.
* **A sprig is not a small tree.** Holly on a straight trunk with its berries held up on stalks was a coconut palm to one judge. On a thin
  bent twig, with three leaves and the berries tucked down where they meet, both said holly. A scalloped edge is three rows a tooth, the
  middle one full width and the others two thirds, with a short peg on the full one.
* **Few wide leaves in a ring are petals.** A snake plant of seven broad leaves flaring from a neck was a tulip to both judges. Nine leaves half as
  wide, of very different heights, nearly straight up from a wider foot, and both said snake plant. Solid narrow leaves also beat banded open ones.
* **A cut fruit reads by its gaps.** The lemon's wedges showed once each was one plate wide with a clear line of skin between; three thin drops a wedge
  was a wheel. End a fruit's nipple in a point: a tube with a flat end is a pomegranate's crown.
* **A shell that is not round needs even staves.** Step along the LENGTH of the outline, not its angle, or the neck of a fig stretches past the 12-unit reach.
* **A great flower with no gaps is a dish.** The hollyhock's first saucer was a satellite dish; five petals parted by a clear line, each with a round end, made it a
  flower. Leave a flower's width of bare stem between flowers up a spire.
* **A disc with spokes is a wheel.** A slice of kiwi was drawn with solid seeds and then with dark slots for seeds; fresh judges saw a turbine or a pineapple ring. A cut
  fruit needs an outline no wheel has: the lemon's pointed end, the fig's neck.
* **Fruit is named by how it hangs.** Plain round globes were "tomatoes on the vine" at the first look because of the zigzag stem, the knuckles and the star on each; keep
  the star broad and flat on the shoulders, for thin curled points are insect legs. Leave rows out at the foot of a closed fruit that holds the crystal.
* **The greengrocer's shelf reads best of all.** Radishes, garlic, pears, a sweet pepper, broccoli, apples, leek, hazelnuts, fennel, ginger and persimmons were each named at the first
  drawing, most with full confidence. `bowl_figures.rind()` turns any outline into an even skin, with lobes and a door at the back for the crystal. Turn a groove toward the camera, or a
  pepper is an apple.
* **Even stalks in an even ring are tentacles.** Ten equal celery stalks with tufts at the tips were a soft coral and a stalked jellyfish. Uneven heights, tall ones inside
  short ones, and side shoots below the tips made it celery at full confidence.
* **A window belongs at the back and at the widest part.** Doors that ran down to the foot of a fruit were read as a bite or a fault from below.
* **A real leaf is an outline cut from rows.** Fans of plates along each vein left gaps and read as a feather. One closed outline of (across, along) points, filled in rows of 7 to 8
  units with each row's plates sized to end exactly on it, was a maple at full confidence (`leafmould_figures.maple`). One big leaf beats two half-size ones.
* **A cut fruit is its walls, not its filling.** The onion is four rings standing on edge with nothing between them, and both judges were sure. Fillings made of many small round things
  (mangosteen segments, cauliflower curds) turn to rubble: at this prism size a knob needs at least ten units across and room round it.
* **Whole small trees and dry things are the best subjects yet.** A papaya, a bonsai, poppy heads, chanterelles, a wheat sheaf, a ponytail palm, porcini and an old stump were each named by
  both judges at the first drawing, five of them at full confidence. They have one outline no other plant has, and open air round it. Flowers with broad petals (amaryllis, pansy) and spices
  known by a small detail (clove, pistachio) failed in the same week.
* **A plant in use reads at once.** A rose arch, a holly wreath, topiary, a fairy ring and an orange tree with its fruit were named by both judges at the first drawing: people know the
  arrangement as well as the plant. An arch, a ring or a hollow log also gives the vessel something to fly through.
* **A hollow thing needs its far side open.** A carved pumpkin's grin showed the shell behind it, in the same colour, and looked filled in. With the back cut away the same face read at once, and a vessel can get in.
* **Do not let a bent trunk turn over.** `root_figures.lathe` picks a fresh frame at each step and flips where the axis passes about 60 degrees from upright, which tears a ring or a lying trunk. Use
  `holdfast_figures.lathe`, which carries its frame along.
* **Check the name in the plural and the singular.** Fiddleheads was drawn, judged and tested before anybody saw that Fiddlehead was already in the game. List every `*Flora.prefab` and read it first.
* **Look a plant up under its other names too.** A lily of the valley was drawn, judged and put in before anybody saw that Muguet, its French name, was already in the game. Search the one-line descriptions in `Tools/Build/*_figures.py` for the shape ("round bells"), not only the names.
* **A thing people know, with a plant in it, is named at once.** Teapot, boot, barrow, bicycle, boat, well and jar all passed first time, sure 3 of 3: draw the thing plainly and let the flowers be few and tall. Draw glass as thin staves and hoops, so the inside shows.
* **A thing with a tail must lean.** A comet drawn level, with its bow close to the stone, was a jellyfish. Falling at a slant, with the bow swept wide and one thin straight tail beside the broad one, it was a comet.
* **Too close is as bad as too far.** A piece that overlaps an earlier one is dropped without a word, so strips drawn closer than their own width come out as every other strip. Space them at their width and count the pieces: fewer strips make the fuller surface.
* **A fountain has a basin, a geyser has bare ground.** Neat terraces made it garden furniture. Cracked ground, one ragged column and steam blown to one side made it wild.
* **Put the crystal inside the smallest round thing.** The drop over the splash hung in clear air and nothing could reach it. Drawn round the crystal it had a reason to be there, and the body reached it.
* **A lone cone is a robe and a low dome is a heap.** A mountain, a banded desert rock and an empty turtle shell all failed in one colour. A galaxy and a splash passed at once: thin, open and known by their outline.
* **Search for a double in the game's own words, creatures too.** A floating island, a feather and a double helix were drawn and passed before SkyIsle, Quill and TwinHelix turned up, and a mermaid's purse landed beside a creature that is one. Read the names and one-line descriptions of every plant and creature, not only the drawing files.
* **Flat faces suit prisms.** Quartz points, all planes and straight edges, came out right at the first drawing. Look for subjects that are already made of flat pieces.
* **Small things on a thread look like legs.** Wasps drawn below a nest turned it into a bird. Put flyers beside the body, level with it.
* **Straight uprights are a building.** Basalt columns were drawn three ways and read as a city, a city and a temple.
* **The sky is full of thin open things.** A solar system, a constellation and a black hole each passed at the first drawing, every judge sure. Lines and rings carry a subject better than a filled surface, with a third of the prisms.
* **Shapes from mathematics read at once.** An atom, a Moebius band, a cube in a cube, a trefoil knot and a Klein bottle each passed at the first try, every judge sure. Each has a hollow the crystal belongs in.
* **Cut a window where the odd thing happens inside.** The Klein bottle's near wall is left open so its neck can be seen going down to the floor.
* **Turn a pyramid's flat face to the viewer.** Edge-on, a Sierpinski pyramid is a leaning sliver; face-on, both judges named it.
* **One prism an edge.** A lattice drawn with two short blocks an edge looked like rubble; one long thin one an edge drew the triangles.
* **Diagrams everybody has seen are subjects too.** The Lorenz butterfly, a magnet's field lines, a gravity well and a pulsar each passed, every judge sure. Draw the picture from the textbook, at the angle the textbook uses.
* **A loop facing the viewer is a stripe.** Turn a set of loops so a gap faces front and all of them share the same planes; staggered, they hid the bar in the middle.
* **Tie a net at its crossings.** Two sets of long cords laid over one another lose a piece at every crossing. A small block at each crossing with the cords cut to fit between leaves no holes.
* **Put the crystal where the drawing is balanced, not where the story starts.** The robber star hung off one side of its frame with the crystal in the disc; moved into the stream between the two stars, the whole of it fits and there is something to thread.
* **A cut shell needs real walls.** Its rooms drawn as flat blocks facing the viewer read as beads. The same walls set square to the cut, from side to side, were named at once.
* **Read the number of rings in the draw print-out: it is how many steps the plant grows from its first piece to its last.** At 97 the twister's Space form took over a quarter of an hour and failed the growth check. Past about 60, start the figure from a piece in its middle (`root=`): from 0.78 of the way up it took 53.
* **A hollow thing needs only the skins a pilot can see.** The cut planet drew three whole balls one inside another, 1,959 prisms. The crust and the cut faces alone look the same with about 850.
* **Step layers, or they are one surface.** With the layers flush, both judges said the inside showed none. One layer standing proud and a bigger core draws the diagram.
* **Look for the double in the shape, not only in the name.** A hurricane from above was named a spiral galaxy by both judges, and there was one already.
* **A frame names the thing.** A flower of overlapping circles inside a double ring was a cathedral window to both judges. The same circles without the ring were named at once, sure 3 of 3.
* **Check which way is up before the judges do.** Orion was drawn head down at first: `np.cross(F, X)` points down when X is the right hand and F faces the viewer. Use `np.cross(X, F)`.
* When both judges are sure of something else, draw that: a stroke of forked lightning was a nerve cell to both at sure 3, and with a beaded line added it was one.
* A cage of hoops reads as a soap bubble only in a cluster of different sizes with the hoops cut away where two meet.
* **Cover the label for real.** A judge read half a cropped name off the picture and said so, and that round did not count. Blank the whole strip across each view and ask the judge whether any words gave it away.
* **Draw the edge first.** Overlapping pieces are dropped in the order they come, so an outline drawn after its net comes out ragged. The saddle's rim was fixed by moving it up.
* **Lay crossing sets a few units apart.** Two sets of rings at the same height lose a piece at every crossing. Four units of height between them kept every ring whole.
* **Take the ornaments off.** Beads at the crossings of the ripples and spokes round the crater hid the shape; both were named at once without them.
* **Cut landscape as a block.** A canyon drawn as two loose walls was a folded sheet, sure 1 of 3. The same canyon through a square block of land with its rock beds showing on the cut ends was sure 3 of 3 with both judges.
* **Mirror halves with the same random seed.** The two lungs use the same throws, so one side mirrors the other and neither comes out bare.
* **Use the real curve.** The planet's loops drawn by eye did not leave the poles. The true field line (r = L sin squared) did, and both judges said magnetosphere, sure 3 of 3.
* **Judge only pictures you have opened.** Two judges were once sent to files that had not been written, and rightly gave no guess.
* **Pick subjects with one famous picture.** A fault, a nanotube, salt and the inner ear were all named at sure 3 of 3 by both judges, first drawing or second. If a schoolbook has one agreed picture of a thing, draw that picture.
* **Tip flat land toward the viewer.** Seen from beneath it reads as a machine part. Stand a few trees on it: if they hang down in the side view, you are looking at the underside.
* **Give a pattern on the ground a size.** A river across bare squares was named interlocking teeth; a dozen pines beside it made it a river.
* **Clear what stands behind the detail.** A thread inside a tiled shell vanished against the tiles. Keep the cut edge solid, make the far side a few thin hoops, and the inside can be seen.
* **Draw a section as ribbons on edge.** A smooth closed line, with plates standing on edge along it two or three deep, gives a cut mitochondrion, a cut tooth or a cut shell at once (`primer_figures.ribbon`, `smooth`). One row deep for whatever is inside.
* **Outline what is behind, fill what is in front.** The half flower's far petals hid its stamens until only their edges and tips were laid.
* **Fill the shape whose outline is the point, and draw its surroundings as lines.** The Mandelbrot set drawn as an outline read as a brooch and a space station; filled with tiles, big inside and small at the edge, with three contour rings, both judges named it at once.
* **Draw the icon, not the thing.** An antibody made of true round lobes looked like a toy; as four smooth tubes in a Y, the way books draw it, both judges named it at once.
* **Two of a thing must look like two.** The two cells of a leaf's pore, joined top and bottom, read as a flower's middle; with blunt ends that only touch, both judges named the pore, sure 3.
* **Give a lattice air.** With short rods and large balls the ice was a heap; longer rods and smaller balls opened the six-sided tunnels.
* **Draw the moment, not only the parts.** The nerve gap shows one bubble opening and its grains halfway across; both judges told the whole story back, sure 3.
* **A net needs one piece to a mesh, not two.** The short cut through space went from 1,188 pieces to 652 and looked better.
* **A net bag is a net bag.** The history of the universe, drawn as the observatories' bell, was named a fishing net and a glass sponge; its small spirals could not be seen against the mesh.
* **A process has a picture too.** The moment of coming apart (the ladder unzipping, a cell sharing out, noise piling up behind a dart) is as well known as the thing at rest, and leaves a gap for the crystal.
* **A fine line wants one thin layer.** The Koch curve at two layers deep was a rope with bumps; one thin layer, a little larger, and every small point stood out.
* **Say what the thing sits in.** Five whirls between straight rails read as rollers in a machine; the same whirls with the stream bulging round each one were named at once.
* **Let the picture point at the crystal.** Rays that meet at one place, with the crystal hung there, make the thing worth taking the middle of the drawing.
* **The body has a wiring diagram for every organ.** One pipe from start to end, laid flat with its two or three odd turns (the nephron), reads better than the organ it is in.
* **The same on both sides reads as made or alive.** Curls in matching pairs were a wrought-iron gate, and paths thrown back evenly were a spider's legs. Lopsided, as the real thing is, both were named at once.
* **A diagram may leave out the body.** A raindrop drawn as a hoop was still named at once, because the path of the light was right to the degree. Get the one line that carries the idea exactly right, and spend nothing on the rest.
* **Before drawing, run `python3 Tools/Build/figure_index.py "<word>|<word>"`, then read the whole list.** The names are riddles (GreenCoins is a chloroplast), so a search of names misses a double: a synapse, a caffeine molecule, a tesseract and six others were each drawn twice before this list existed.
* **Then ask the index with a whole sentence: `python3 Tools/Build/figure_index.py --like "why the wind at the shore turns round at night"`.** A word search finds only the word you thought of. Eight things were drawn twice that way (`breeze` missed a plant that says `the wind on a coast`), and six had to be taken out again. Above 0.4 it is the same thing: stop. `--twins` lists the pairs that are most alike; run it before a pull request.
* **Make a slice uneven and it reads as grown.** A lotus root with eight equal round holes was taken for the inside of a cell; with six big drops, two smaller ones and a slightly lumpy rim, two fresh judges named it at once.
* **Look a new subject up in every list, not one.** A lotus was drawn, judged and queued before the author script refused it: the game already had one from another tool. `figure_index.py` now reads the Spawn Matrix's descriptions as well as the drawing functions.
* **Food that has been picked, eaten or bitten makes its own room for the crystal.** The hole a core left, the waist teeth made and a bite out of a straight edge are all places a person expects to be empty, and they say what the thing is. Dark spots (seeds) do not read as holes, because the far wall shines through: stand them out of the face instead.
* **Cut a print right through its slab.** Every prism of a plant has one colour, so a sunk floor vanishes into the stone round it. With no floor the print is dark sky with a bright edge, and both judges named it at once. In the same way, bones over an empty hollow read far better than bones on a stone face.
* **A silhouette is a hole.** An animal cut out of a big bright round moon is named at sight from one simple outline, where the same animal built in blocks takes many tries. Keep the moon's rim whole even where the hill reaches it, follow the outline with a wall of thin plates so it stays crisp, and make no part of the shape narrower than about 12 units. A small bat with scalloped wings came out as a ragged tear.
* **Slice the foot of a disc into bars and it is a low sun over water.** Leave out every other row of its face and let the rim hold the ends. Leave no island: a piece of sun shut in between an animal's legs and dark ground has nothing to hold on to, so let the sun go on below the feet.
* **Let the frame and the hole say one thing together.** A leaf with a butterfly eaten out of it and an acorn with its oak cut out were both named whole, frame and hole, with no doubt. Put nothing round the rim: loose rays about a disc made both judges say virus. Watch what a cut-out wide-winged shape with two horns turns into (a manta became a film hero's badge), and drop it.
* **A mountain needs two peaks.** With one peak and a bump the slab read as a tent, a sail or a wedge of cheese; a real second peak with a notch between them settles it. Leave out surface lines such as a snow line: at this prism size they are only clutter.
* **Cut out compact animals, not ones known by a thin curve.** In the same fir a fox read as a perched bird and a squirrel as a swan, because the tail was a thin crescent beside the body; a hare with two straight ears was named at once. Your own certainty is no test: the author was sure of the squirrel and both judges missed it.
* **Stripes in a cut-out are strips left standing**: give the body as separate holes, one per dark band (`room_of_one` in at_home_figures.py).
* **Close every outline** you pass to `face`: the first point again at the end, or the rim runs off as a stray bar.
* **The animal names its frame.** A plain slope is a sail or a shark's fin until a camel is cut out of it; then both judges say dune. Put a vague frame round a plain animal, never two vague things together.
* **Cut a vegetable the way the book does.** A beetroot is its rings: leave dark sky between them and put nothing behind.
* **A plant has one colour, so nothing may lie on top of its own background.** Start the next part outside the last one, with sky between.
* **One flower, face on, with its stem and one pair of leaves** is the surest plant there is: dog rose, honeysuckle and bee orchid were each named by both judges. The crystal sits in its throat. The leaves decide between near relations (leaves in fives made it a rose, not a cinquefoil).
* **A round body needs a skin under its fur.** The bee orchid's lip was a hollow pouch until solid tiles stood under the hairs.
* **A plain five-petalled flower is nobody's flower.** The frangipani was named flax, cranesbill and wild rose. Choose a plant with one odd part (gum nuts, upright larch cones, a bowed ear) and draw a sprig that shows two such parts at once.
* **One ear, not a sheaf.** A whole hill of rice reads as a fountain or a willow; three stems, each with its ear against dark sky, was rice to both judges.
* **Two telling parts in one sprig.** Needles in a comb AND open cups, feathers AND puffs, a rough trunk AND hanging bunches: six right first guesses out of six. Give each part its own dark sky.
* **Whole and cut, side by side**, names a fruit: okra and lychee were each settled by the slice. The cut needs dark sky behind it, so leave the back of the shell open.
* **The stalk names the fruit too.** Lychees on long bent stalks were cherries; bunched tight on short ones they were lychees.
* **Draw what is dark as sky.** Gooseberries made only of their stripes were sure 5 to both judges, where solid balls would have been cherries.
* **A flower needs its odd part in the outline.** The vanilla's lip hidden in the middle made it a star flower; hung below as a frilled trumpet it was an orchid.
* **Search the common name AND the trade name, then list the files.** Five plants were drawn before the index showed the game had them (Cocoa, Bramble, CenturyPlant, PassionFlower, BellPepper). Run figure_index.py with every name the plant goes by, and `ls Tools/Build/*_figures.py` before you name a module: copying one in overwrites without a word.
* **Petals need a third of their width in sky between them.** The game draws prisms fatter than the offline picture, so petals that nearly touch there become one blue sheet (the dog rose, seen with figure_in_game.py). Fruit drawn as open stripes, cut slices and thick single parts came through best.
* **A leaf known by its veins is solid wedges with dark lines between them, never spokes in a ring.** The nasturtium's leaves were wheels until every wedge was filled and the veins became the gaps.
* **A coloured bract is one sheet, a leaf is two halves.** Leave the midrib out of anything that is not a green leaf (bougainvillea), or a trio of bracts reads as poison ivy.
* **A cut fruit sells itself with its slice standing apart.** Slice in front of fruit was a jet engine; fruit above, slice below, was a cucumber at once.
* **Show the plant from the side that carries its odd part.** A trillium from the side was a sprig of basil; face on it was three and three, and both judges had it.
* **Search the name written as one word too.** `cobra lily` found nothing; the game's plant is `CobraLily`. Run figure_index.py with `cobra ?lily`, read every line it prints, and `ls Assets/_Prefabs/FloraAndFauna` before drawing.
* **A root crop is drawn with the ground cut open:** a thin uneven strip of soil with a few stones hanging under it, the leaves above, the crop below. Taro and sweet potato were named at once. It fails when the leaves are narrow fingers round one point: cassava was a dahlia, twice, because the hands read as flowers.
* **If both judges make the same wrong guess, look whether that is what you drew.** Four flat petals in a cone is a panicle hydrangea, not a lilac, whose florets are far smaller. It kept its drawing and got its right name.
* **A food needs its outline as well as its cut.** A mango scored into cubes was a sunflower head, a slice of horned melon a cactus flower: an oval with a studded middle or an empty middle is a flower to everybody. Three tries each, dropped.
* **See all the drawn plants at once:** `python3 Tools/Build/figure_sheets.py OUT_DIR` puts every one on contact sheets in seconds. Use it to find the crude ones and to see what a new idea would look like beside its neighbours. It shows one view: draw a suspect properly before you judge it (six of ten suspects were fine).
* **A crude old plant is redrawn at its OLD size:** same reach, same height, volume within a fifth, so the cells that hold it keep their look. What made three of them read again: more and smaller pieces on the outline that names the plant (flat shelves, whole paddles, rows of a bell), and air between the parts.
* **Draw what HAPPENS to a plant.** When the well-known plants are taken, an event still has one agreed picture: a tree a beaver has gnawed, a nurse log with firs astride it, a puffball going off, a pine that split a boulder, a tree and its reflection. Of eighteen tried, judges named all but one, most at the first drawing. A flower that passes for an animal (flying duck orchid, egret flower) is as sure.
* **Search for a double by its LOOKS too.** Three were drawn and thrown away because the names and words were riddles: `buttress` misses the kapok on its `walls of root`, `bird's nest` misses `NestCup`, `windswept` misses `gone downwind`. Give `figure_index.py` three or four plain words for the shape itself (`wall|root|column`).
* **A line of ground turns a reflection into roots.** Judges read a tree above and a tree below a grassy line as a root ball. A small island with round waves going out from it settled it.
* **Animals' homes read at once:** a lodge, a warren cut open, weaver nests, a bower with its hoard. The home gives the crystal its room. The animal beside it stays small and must stand clear of everything else, or it reads as a lump.
* **An animal at what it is known for** (`waterside_figures.py`, `leafy_figures.py`, `kinfolk_figures.py`, `habit_figures.py`): a frog on its pad, a bear at the falls, a giraffe at an acacia. Twelve of twelve were named by both judges at first sight, because the place names the animal and the animal names the place. Draw one side of it, large, with one thing it is doing.
* **Cut a face right through the head.** A hole in the front of a closed head shows the lit back of it and vanishes. Skip the same prisms front AND back, so the sky shows through; then set the nose, or a small eye, in the opening as one plate of its own. Two holes and a nose are a face from 250 units.
* **Turn the animal the way everybody knows it.** A sea otter seen from above, held upright, read as an owl on a branch; the same otter side on, afloat, read as an otter.
* **Give a four-legged body a chest, a waist and hips.** A diving fox drawn as one even tube was read as a weasel, then as a wasp. A hip shell, a thinner middle and a deeper chest shell, with the brush narrow where it joins and whole inside the picture, was read as a fox by both judges.
* **A face is cut along the line it is looked at from.** The holes go right through the head, so a head turned to one side shows no sky through them. Keep the face square to NEAR and turn the body instead.
* **Give a scene two or three roots.** `nursery_figures.lit` picks up to three prisms well round from one another. In Amoebius one hit on a single root took a whole scene from 334 prisms to 1; with three the most that hangs on one root is commonly a half to two thirds.
* **A shell worn by something is a flat coil seen side on.** A hermit crab under a pointed whelk read as a lump of bricks, and with a coil of separate ribs as a dung beetle and its ball. A close-tiled coil, both eyes on stalks apart against the sky, and a claw with open air between its fingers was named by both judges.
* **Turn a flat tail to face the viewer.** A beaver's paddle seen edge on read as a rat's tail.
* **A muzzle is as deep as half the head.** A polar bear with a tapering one read as an anteater; a square one 13 units in radius on a head of 16 did not.
* **An eye hole or a nest hole goes through BOTH walls**, else the lit back wall shows in it and there is no hole.
* **Stripes are cut in a face, not in a body.** Stripes cut through a round trunk vanish, because the lit far wall shows in every slot. A tiger's face on a shallow curved shield one tile thick, with nothing behind it, keeps every stripe, both eyes and the mouth dark from any side.
* **A fish is built along its length.** One tiled like a ball read as a flower at the end of a bill, and made a kingfisher a hummingbird. Lofted from nose to tail with a wide fork and a hole for the eye, both judges saw a fish.
* **Leave the ground open under a small thing.** A mouse on tiles is one more lump of tiles.
* **The maker has to be as big as the thing it made.** A small pufferfish at the rim of its ring was a spider in a web. Three times the size, side on, clear above the ring, both judges knew fish and ring at once.
* **Rings on a tail are fat and thin, not there and not there.** A tail with rings left out falls into loose lumps.
* **Cut the scene open for the half that is under water.** Taking away the near half of the ice shows the whole narwhal; a head through a hole was a seed.
* **A mark in one thin sheet beats a mark on a body.** A cobra's hood one tile thick, with two rings cut through it, was named at once by both judges, species and all.
* **Several small things held together need air between them.** Fish in a puffin's bill in one clump were a tentacle beard; five fish, each a tile clear of the next, were fish.
* **A hollow face is a helmet.** A pale cheek cut out of a head leaves a dark hole. Keep the head whole and cut only the eye and its line.
* **Nothing curved behind a bird.** The arch of a burrow at its back became its tail.
* **An ear on a head of the same tile is not there.** Leave a dark ring in the head round the ear, a tile wide, and turn the ear to the side it is seen from: edge-on it vanishes.
* **One act beats one posture.** An eagle bent over its chick was a stork, then a robin. The same bird lifting a fish off rings of water was a fishing raptor to both judges.
* **Rings of tiles wind into a snail.** Small discs built in rows read as spirals and shells. Give a lily pad one solid middle tile and straight wedges round it.
* **Keep the sword out of the crystal's room.** Whatever crosses the heart is cleared away without a word: move the whole scene until the one telling part is clear of it.
* **Two of the same, face to face, with the thing between them.** Hares boxing, stags with locked antlers, a bat over a moth: every one named at first sight by both judges. The pose of the pair says the species.
* **A whale needs its fin and its slant.** Standing straight up it was a tower. Tipped over with the tall fin on its back it was an orca.
* **A flying part must be joined by something that belongs there**: drops, dust, scales, bubbles. The tie is part of the story and holds the plant together.
* **What two animals touch with must be in clear sky.** The beetles' horns crossed among the legs and one judge saw aphids. With the legs swept back and the horn alone against the dark, both saw the fight.
* **Buds, leaves and twigs beside a figure pull the eye.** The three leaves near the beetles were guessed before the beetles were. Take away whatever is not the story.
* **Set the animal beside the one thing only it has.** A round bird with a long bill could be five birds. With an egg a third its size it is a kiwi, certain at first sight.
* **Ribs that hang straight are legs.** Both judges first saw a caterpillar under the vulture. A rib bows back, then hooks forward, and stops short of the ground.
* **An animal upside down hides its face behind its arms**: the skunk on its hands failed three times and was dropped.
* **One part nobody else has.** Frill, quills, bill and paddle, ringed tail, casque, tusks, scales: nine animals chosen for that part alone, all named, most at certainty 5. Ask first what only this animal has, and draw that largest.
* **A flat animal is drawn from above, over ground seen from the side.** The axolotl face on was a boulder among ferns. From above, with its plumes and finned tail in clear sky, it was itself.
* **Do not lend an animal another's prop.** The pangolin at a termite hill was an anteater to both judges. Without the hill it was a pangolin.
* **Look in the scene list first.** A moose in a pond and a pelican with a fish were drawn a second time before anybody looked. `figure_index.py` reads every scene.
* **A perch in the same colour swallows the climber.** The gecko was lost on bark, then its legs ran on into the vines. On nothing at all, toes against the sky, it was certain. Give a climber no wall.
* **Turn a pair until both show.** Two sabres seen side on were one trunk. With the head turned to the viewer there were two, and it was a sabre-toothed cat.
* **Whatever stands behind an eye fills it.** The tarsier's stem showed through its eye. Move it between the eyes and thin it behind the head.
* **A fan in front of the body hides its stripes.** Start the lionfish's side fin low and send it down and back, so the banded flank stays in view.
* **Stripes on one colour are strips left out, on both sides.** The hoopoe's wing bars vanished against its body until the body behind them was cut away too.
* **Young stand clear of the parent's feet.** Three chicks in a heap were a tangle. Two ahead and one behind, each against the sky or bare ground, read at once.
* **Two flat blades held open are a pair of tongs.** The spoonbill was sure as soon as its bill was one blade with one round end. Close a mouth that is known for its outline.
* **An animal and what it left behind name each other.** The cicada's wide head said fly. Its split, empty skin below said cicada to both judges.
* **A shell is known by its notches.** The horseshoe crab was a leaf until the two horns ran back past a clear gap and the spined plate sat between them.
* **Close the flank before you add the spines.** Spines over a gappy body are a brush pile. Fewer spines over a shut dome are an echidna.
* **Stripes need one wall, not two.** The far flank showed through every gap and filled the zebra's stripes. With the far flank left out they were dark, from both sides.
* **Two striped bodies overlapping are a tangle.** Two zebras nose to tail lost every stripe. One was certain at once.
* **An odd part goes beside the body, never in line with its head.** The rattle behind the snake's head was a post. On the other side of the coils it was a rattle.
* **A claw is one thick piece with a gap.** Two thin fingers were a hare's ears. Fat fingers that taper, held level over the body, were a fiddler crab.
* **Leave a dark place behind a head that stands before a fan.** The turkey's head was lost on its own tail until the lower feathers behind it were left out.
* **Rings tell the ground.** Water needs no tiles: rings where the feet touch are enough.
* **Whatever stands under a floating animal is its legs.** Weed below a cuttlefish made it a tapir. Open water and a few small fry made it a cuttlefish.
* **Bank a flier so both its wings show.** Level, the flying fish's wings were an edge. Rolled about forty degrees toward the eye there were four, and it was certain.
* **A long low animal is drawn from above.** From the side the gharial was a plank with a stick. Tip the whole scene toward the eye by turning UP and NEAR once, at the top of its function.
* **Tusks curl in the plane of the picture.** Sticking out sideways they were hidden or were horns.
* **The unlikely true thing is sure.** Three goats standing in a tree were named at once by both judges, tree and country too.
* **A face known for its stripes is a mask.** A round badger's head hid its own cheeks and showed its far side through the stripes. A mask bowed only a little, tipped so the top of the head is seen, with nothing behind it, was a badger to both judges.
* **A climber is drawn from behind, legs wide.** Beside its trunk the coconut crab was a tangle. In front of it, back to the eye, legs splayed past both edges, it was named.
* **Give a stripe one thickness of wall.** On the okapi the near flank is barred and the far one left open, so the bars are dark sky.
* **Coils need a dark line between them.** Three thick turns of python were a basket. Two thinner ones with sky between, seen from above, with five eggs, were a mother on her clutch.
* **A leap wants room.** Lift the fish until the whole tail clears the splash.
* **Nothing lies under a holed skin.** Leaves beneath the salamander filled its blotches, and a leaf at a foot was a bigger foot. A few leaves well clear of it, and both judges had it.
* **One finger can name an animal.** Ears and eyes said bushbaby, the wire of a finger said aye-aye. Hold the odd part out against the sky.
* **What a beak holds is thinner than the beak and bends where it leaves it.** A worm as thick as the bill was an elephant's trunk, then a curlew.
* **A larder needs three different catches.** Hopper, beetle and lizard on thorns made a hook-beaked bird a shrike, certain for both.
* **A rider sits up.** A baby baboon flat on its mother is a hump. Upright, like a jockey, both were named.
* **A caravan goes round a bend.** Five shrews in a straight line were one caterpillar. On a circle, from above, each was seen whole and both judges had the shrews.
* **A wall behind animals takes their outline.** Macaws on a wide clay bank were lumps on bricks. On a narrow stack, clinging to its sides with their tails against the sky, they were macaws.
* **A life cycle is one picture.** Four stages in a ring with bent arrows were named at once, the surest thing in the set. Other cycles are worth drawing.
* **The young stands clear of the mother.** A lamb in front of its ewe was a second pair of legs. Half a body behind her, only its head under her, it was a lamb drinking.
* **A habit nobody else has settles the kind.** A plain white whale is any whale. With a bubble ring before its lips it is a beluga.
* **Every whole life was named.** Nine life cycles in a ring, eighteen first guesses, all right. One stage nobody could name alone is carried by the other three.
* **One stage gives the kind away: draw it largest.** The spotted beetle, the hooked jaw, the coiled frond. Put it on the left, where the ring ends.
* **An arrowhead is solid.** Two bent strokes were loose tiles to every judge. Three bars, each shorter than the last, are an arrow.
* **A chart is one helper.** `Wall` (lifetimes_figures.py) gives the leaning plane, the ring of arrows and a leaf. A new cycle is only its stages.
* **A line of descent is one picture.** Three or four beasts under each other with arrows between. Both judges named the very kinds: Pakicetus, Tiktaalik, Archaeopteryx.
* **Three stages with sky between beat four that touch.** Four feathered hunters were one tangled totem. Three were named at once.
* **Compare by the one part that differs.** Four feet, four beaks, four arms, each cut off from its animal, are named by what they do.
* **An arrow pointing down needs a tall head.** The camera looks down on it and squashes it: a flat head was a sword, then a candlestick. Seven units to a step, a short stout shaft.
* **Search by the story too.** The water cycle was drawn again because its riddle name (RoundAgain) was not looked for. Grep /cycle|round/ and what the thing does.
* **Four of a kind that differ in one thing need no arrows.** Four wings, four horns, two snouts: both judges said what the chart was for, not only what was on it.
* **In a crowded scene take one animal out.** The sea from top to bottom was a food web with five beasts and a squid. Without the squid, and the whale level, every animal was named.
* **Two rows of waves out of step are a double helix.** Keep the rows in step.
* **A picture cut in a slab needs a straight edge.** A bumpy edge was a postage stamp, then a jigsaw piece.
* **Wings drawn on a grid want tiles under six units.** At seven they were steps.
* **A head in profile is a flat outline with a bulge.** Two faces of square tiles cut to an outline, a dark ring round the eye, the mouth a notch (`profile` in sensing_figures.py). A head built of rings along a line was a barrel; the outline was named at once.
* **A leaf needs a rim that follows its edge.** Square tiles alone make steps. Fill with small tiles, then run thin plates along the outline (`blade` in parted_figures.py). Ribs are left open.
* **A pupil is a hole in a round rim.** A cat's slit, a goat's bar and a cuttlefish's W are named by the hole alone.
* **Trees with a half dome for a crown are mushrooms.** Three or four round lumps closed below, on a thin trunk, are trees.
* **Four things stacked in a corner become one.** Snake over giraffe was a bent arm. Three with sky between were named by both judges.
* **The other three name the fourth.** A beaver's tail alone was a fish. Beside a whale's, a scorpion's and a peacock's, with two webbed feet, it was a beaver.
* **From above, against the sky, an insect cannot fail.** An ant beside a spider, head up, every leg on dark sky: named with full certainty, down to the number of legs.
* **A toad is a boulder.** Drawn twice, round and in profile, and its face never showed. Choose animals whose outline has something sticking out.
* **A running cat needs spots, a muzzle and ears.** With a smooth body and a ball for a head it was a man crawling.
* **The moon wants a thin rim all round.** The dark part is then a dark moon and not a missing one, and the new moon is seen at all.
* **What crawls on bright ground is lost.** Three small turtles vanished on their beach. On open sky, with their tracks behind them, they were turtles.
* **A size chart needs one scale and one ruler.** Animals side by side are a museum; over a line with strokes they are a comparison, and every judge says so.
* **A bill, a horn or a crest is a hose, not a cut shape.** Tiles in rows make its curve a staircase; the same line as a tapering tube was named at once.
* **A night side is thin lines, not an empty half.** Hoops left standing off a globe read as the rings of a ringed planet; keep them on its surface and draw every row.
* **In Amoebius, look at the prism count before blaming the drawing.** Three of six charts had lost up to half their prisms to creatures standing beside them; the three left alone stood exactly as drawn.
* **Rows of plates that touch are dropped, and an arrowhead becomes a bar.** Pitch the rows a little wider than each is long, and start the first one clear of the shaft; judges had been reading past the old heads for forty charts.
* **Little four-pointed stars in the empty middle say 'space'.** Without them a sun, a giant and a ring were a virus, a cell and a nucleus to one judge in two.
* **A frame is the best caption.** Six insects alone are six insects; in a deep wooden case they are a collection, named at once.
* **A solid with flat faces: tile the face, and lay one bright bar along every edge.** Cubes, points, an octahedron and a twelve-faced ball all held in all four elements.
* **A tiled shape with a bar along every side of its outline has a clean edge**, and holds a kangaroo, a camel or a shark's tooth at sixty units long; without the bars the same outline is a staircase.
* **Stand small plants on a strip of ground.** Moss shoots with loose rootlets were pine cones, bagworms and jellyfish to a judge; on a low cushion of earth both named the moss at once.
* **One thing touching the next makes one thing of two.** A fang's drop that hung just over an elephant's tooth was a horn dripping on a brush; clear sky between them gave both back.
* **Two empty rooms are welcome.** A comb with every cell full is a pattern; with two left open it is a home, and a way through.
* **Two that people mix up, side by side, are the surest chart of all.** Twelve pairs were drawn and two judges named eleven at once: one of each pair explains the other. Draw the one difference big: the waist, the hump, the brow in two bumps.
* **A bar along a rump that stands off the body is a tail.** An ape drawn so was a baboon to one judge; carry the tiles right up to the bar (a smaller step, a smaller margin). Sitting still with no tail it was a macaque even then: hang an ape by its long arms, face on, and it is named at once. Draw an animal doing what only it does.
* **Give arms that lie over one another each its own share of the width.** Eight octopus arms set round a circle showed as four.
* **Look for the file before you name one.** `likeness_figures.py` was already taken; `ls Tools/Build/<name>_figures.py` first.
* **A stripe is a whole row left out, not a hole.** Holes punched in a tiger's face read as damage; bend the rows along the stripes and leave out every third one.
* **Give a horn, a bill or an ear its own part.** As a corner of an outline it is thinner than a tile and comes out as a few loose pieces.
* **The first piece of a bill set inside the head is dropped.** Start it just outside the head's radius, or it floats.
* **Leaves on a twig under an animal read as its legs.** Keep the thing it stands on bare.
* **Two bodies of one build need a bare sky behind them.** Stones and ripples under a lizard and a newt hid both; with nothing there, the toes and the tails told them apart.
* **Spots on a face do not work.** Rings cut in a leopard's brow ran into the eyes. Say it with a whole body, or with another animal.
* **A neck of feathers is a column, not a skirt.** Let it widen by no more than half, or the head sits on a ghost.
* **Two strangers that came to look alike are as sure as two kin.** Hummingbird and hawkmoth at one stem, toucan and hornbill on one bough: put them face to face over the thing they share.
* **Turn a lattice until its rings are open to the camera.** The same diamond cell was a tangle at +24 degrees and the schoolbook picture at -16; try three turns side by side.
* **A closed outline must stay clear of the crystal.** The crystal's clearing cut a doorway in both cells' walls until they stood further apart.
* **Two schoolbook diagrams beside each other explain one another.** The volcano's chamber made both judges read the bowl above it as a crater; neither would have been sure of the bowl alone.
* **Rings along a bent line need to stand close.** Far apart they read as ribs or a caterpillar, close together as a spring.
* **A round animal needs a round body.** The beaver cut from an outline was a board from the side; `body` with its own widths and depths gave it its hump.
* **Classroom ideas that are not things can be drawn too, if the drawing itself is agreed.** Solid, liquid and gas as balls in three boxes, two kinds of cell division, fusion and fission: every one was named at certainty 5.
* **Build small balls from eighteen plates, not from a `shell`.** Six faces and the twelve between them stay round at a radius of 6; rows of small shells melted into columns.
* **A long leaf must arch and end in a point.** Straight and closed at both ends it was read as a pod twice; bent over at the tip it is grass.
* **Search the index for how your own drawing would be described.** A second pair of root systems and a second chart of bacteria were drawn before a wider search found the first: try the parts, the whole and the plain word.
* **A process is drawn as its steps, side by side, with the same thing in each.** Three grains outside, in the bag and in the bubble carried the eye through how a cell swallows; the same three ribbons without grains, meant as a river, were read as that very process.
* **When a judge names another subject with certainty, look whether it is the better one.** The river was already in the game; the thing the judge saw was not, and it became the drawing.
* **Slow change reads at once as a row of the same place at three times.** Fossil, bare rock to wood and atoll were all named at first sight, two with arrows and one without.
* **A mountain built of even rings is a pyramid.** Give it five faces with ridges, let the rows of each face step in and out, and lean the top.
* **Fine tiles beside coarse ones are two materials.** Soil in crumbs over bedrock in blocks was read as soil getting deeper, in one colour.
* **A chimney of even rings is brick.** What told both judges that it stands in the deep sea was the thicket of tube worms at its foot: give a doubtful thing the neighbour nothing else has.
* **A wave drawn as a strip is a pipe.** Fill its cut side with tiles and it is water.
* **Birds in a formation need air between them.** Nine geese touching were a chain; seven with a wing's width between were geese to both judges.
* **The same frame four times over makes a sequence with no arrows.** A forked twig drawn four times, with more web in it each time, was read in order by both judges.
* **Things on shelves are a shelf.** A mountain pulled apart into floors needed its own craggy outline up both sides before it was a mountain.
* **One animal caught four times along its path reads as movement.** A frog's leap and a gull's wingbeat were both named as stages of one action.
* **Day over night, with the arrows turned round, says why.** Two small pictures that differ in one thing explain more than one large one.
* **A famous sequence is named at once.** The falling cat, the galloping horse and the inchworm's loop were each named by both judges with the words of the lesson itself.
* **A horse small in the picture is a dog.** Give it a long straight face, a hanging mane and a tail of several strands.
* **Fill the cut side of water in columns, each cut to the height the water has there.** A square grid under a curve makes a city skyline.
* **The crystal eats what stands within 8 units of the origin.** A whole limb can go missing on one side only: move the figure, not the limb. If all three root prisms sit that close, nothing is joined and every prism is 'out of the body's reach': raise `clear` in `lit`.
* **A six-sided plate wants rings of six-sided tiles**, not a square grid.
* **An animal changing shape names itself.** Rolled up, swollen or fanned out, the last picture explains the first: a hedgehog, a pufferfish and a peacock were each named by both judges.
* **Draw the small parts first.** When two tiles touch, the later one gives way, so ears, eyes, fins and tails go in before the body.
* **A round body wants spines leaning, short and thick**, on about 130 evenly spread points; long thin ones on small bodies tangle with the neighbours.
* **What people need in each picture is the ONE thing that changed.** Keep everything else in the four pictures the same: four starfish, one arm.
* **Things left behind tell the story**: the crushed shell beside the snake, the tail still jumping behind the gecko, the crown of spray after the whale.
* **Close every open end.** A stump, a snout or a star's middle left hollow reads as a crater or a vase.
* **A peak in a hollow needs building by itself.** A bump in the ground's own height vanishes: stand a separate cone in the middle, and cut the block through the crater's centre.
* **An animal in four poses: write it once with an angle for every limb** (back, thigh, shin, foot, tail, arms). The poses then cost one line each, and the likeness holds from one to the next.
* **A fish is its tail.** Loose blades at the end of a body read as a frog's toes: build the tail as a solid notched fan that widens from the root. And leave out falling drops under a leaping animal: they read as legs.
* **A thing buried in a cut block needs an empty room round it**, or it is one more tile pattern in the wall.
* **A bubble is one tile.** Hundreds of small balls cost thousands of tiles and look no better.
* **In a sequence every picture must hold alone.** The first and quietest one (a bird at rest, a shut shell) is always the one judges cannot read: give it the most care, not the least.
* **A coil of snake is stacked bands of one thickness**; rings that shrink as they rise read as a beehive or a pot.
* **Two rows of large pictures beat one row of small ones** once each has legs, claws or feelers.
* **The same animal keeps the same measures in every picture.** A giraffe whose neck is shorter in the second picture is read as a younger giraffe.
* **A flipper or a wing on the near side vanishes against the body**: stand it off to one side, where there is sky behind it.
* **Water needs rings.** A flat strip is ground until something makes a ring in it.
* **A head drawn as a flat outline with thickness** (`shape`) beats a head made of a ball with parts stuck on: ears, brow and muzzle all join.
* **An ear or a tuft is wide where it starts.** Two equal sticks on a round head are an insect's feelers.
* **A bear is as wide as half its height**, even standing. Slim, with a long muzzle, it is a meerkat.
* **`np.cross(NEAR, d)` points DOWN when d points right.** For the upper side of something drawn side on, write `np.cross(d, NEAR)`; a giraffe had its horns under its chin and still passed the judges.
* **A shell is a few big shields, each with a smaller raised one on it.** Many small even tiles on a dome are an igloo.
* **Search the index before drawing, not beside it**: an inchworm and a jellyfish were drawn a second time in the same minute the search ran.
* **One sign over a picture tells what it is about.** Rain over the first rock and a snowflake over the second made both judges say 'frost' although ice and rock are one colour.
* **Slow things work as well as quick ones** in three pictures: a pearl, a split rock and a strangler fig were all named with their whole story.
* **Two parts that hide each other want a turn away from each other.** The ladybird was a jumble until its cases swung outwards, not across; check the sign of a turn on the side `s = 1` first.
* **A small fish says 'under water' at once.** Without it an anemone is a palm tree.
* **A story needs its second character.** An opossum on its back is a mound; with the fox walking off, both judges said 'playing dead', sure 5.
* **A map from above fails in one colour**: a river delta was a wall of tiles with gaps. Draw what stands up.
* **Two large pictures beat three small ones.** The squirrel was read as a fire twice at 60 units; at 80, with one picture fewer, both judges were sure 5.
* **Give an animal's tail its own stack of plates**, three across and fluffed out, not an outline: an outlined tail beside an outlined body is two flames.
* **Keep two animals that touch a hand apart**, or they become one animal with a crest.
* **Name a thing what the judges call it, when that is as true.** Drawn as a crow and a walnut, both judges said a gull and a sea urchin, which gulls do as well; the spines were made longer and the text changed.
* **An animal the colour of what it sits on vanishes.** The squirrel landed on the trunk is the weakest of the three; put a landed animal at the edge, against the sky.
* **Solid beside hooped says 'full' beside 'empty'** in one colour: a snake in tiles, its old skin in open rings.
* **Leave out the prop nobody asked for.** A stone at the snake's nose was read as an egg and as an eye; without it the lesson stands.
* **The same thing four times, a little less of it each time**, is the plainest story there is: a leaf being eaten was named by both judges, sure 5, with almost nothing against it.
* **Keep two scenes in one picture 20 units apart.** A jaw that reached up to the crocodile above it joined the two into a letter Z.
* **A drawing named by one judge of two is dropped after its last try.** An octopus with a coconut was an egg, a chest and a barbecue.
* **Close a rolled-up thing at the sides.** A ball of plates with a hole through it reads as a wheel.
* **One big and one small, with an arrow each way**, is enough for breathing: both judges, sure 5.
* **An empty space can be the subject.** A shoal opened into a ring says more about a shark than the shark does.
* **Loose blocks for water read as eggs.** A squid's jet was named by both judges only once it was drawn as arrows.
* **One thing at six places on one path** teaches a rule by itself: a comet's tail always away from the sun, both judges sure 5.
* **Read the whole list the index gives, not the first few lines.** A lizard leaving its tail was drawn and judged before `PaysWithItsTail` was seen under "tail".
* **One idea in two states, one over the other**, is the surest classroom picture there is: solar and lunar, then and now, far and near, each named by both judges, sure 5.
* **Coast lines in tiles of 4 units read at once**, even squeezed: a world map needs nothing else.
* **Search by what a thing looks like before drawing.** The planets in a row were drawn a second time; `EightWorlds` says "worlds", not "planets".
* **A contracted muscle is short as well as fat**, with a long cord at each end.
* **Solid tiles for land and thin lines for sea make a globe**; a ball with a few raised tiles is only a ball (`globe` in nevermet_figures.py takes any longitude to face you).
* **Solid for the lit half, ribs for the dark half** is day and night in one colour.
* **Two pieces that touch need a dark seam**: draw each at 0.86 of its size, or the fitted one melts into its holder.
* **A rabbit is two ears apart.** Joined in one point they made a hen of it.
* **A row on a shelf, each shelf shorter than the one below**, is a pyramid of the living: both judges, sure 5.
* **With and without, side by side, tells what a thing is for**: an otter over tall kelp, no otter over urchins. Both judges, sure 4 and 5.
* **Show an animal in its best-known pose, not the one the story needs.** The otter diving read as nothing; afloat on its back with an urchin on its belly it was named at once.
* **One ancestor over its descendants needs only arrows**: a wolf over a dachshund, a poodle and a bulldog. Take the breeds with the least alike outlines.
* **Neck and head belong in the same outline as the body.** A camel with its neck set on as a chain was a camel and a swan.
* **One thing twice with its cause drawn above it** (rain and sun over a pine cone) was named by both judges, sure 5. It is the surest picture there is.
* **An empty thing is an outline, a whole one is filled**: that alone told a crab from its cast shell.
* **A tail of hair is a filled plume with tufts lying along its edge**; tufts standing off it on stalks made a cactus of it.
* **Before drawing, ask the index what the thing DOES as well as what it is.** The pores of a leaf were drawn twice because the first ones are described as "the mouths a leaf breathes through".
* **Cut the floor and put the story on both sides of it.** A bear above a hole in the ice and a seal below it: both judges, sure 5.
* **A shot thing is a cloud of small drops, widest at the far end, and the target keeps its mouth shut.** A few tiles into an open mouth were a tongue.
* **A small animal beside a big one is still a filled outline.** Two bars and a V were tweezers.
* **A holes list for `shape` is circles** `(x, y, r)`: a row of them cuts a mouth or a gill.
* **Fill the cut face of a wave.** An outline alone was a horse's neck.
* **An eyespot is a ring, a dark gap and a bright middle in a round hole.**
* **A row of small animals needs one part each that shows**: a curly tail on every piglet.
* **A block of soil with tunnels cut right through, and one thing at the top** (a leaf going down) names the worm.
* **A mother and her young are named at first sight**, even when the young one alone would not be: the pair explains it.
* **Nose to nose needs a gap you can see.** Two heads that overlap are one lump.
* **An ear on a tiled body must stand out at its back edge**, or it is part of the wall.
* **Small animals in a row all face the same way and do not touch.** Beak to beak they were one shape.
* **A curled-up animal is a thick C, a head and a tail, each with a dark line round it.** A filled disc was nothing.
* **Small things on a big one: leave the big one hollow and set them in ONE layer** against the sky. Over a filled body they were scribble.
* **A trick told in two pictures** (the wing dragged, the wing whole) names the bird, though the bird alone would not be named.
* **Three things in a line need two gaps.** Octopus, ink and shark touching read as a fight; a hand of dark sky on each side of the cloud told the story.
* **Show the thing twice at two sizes**: a hailstone small on its way through the cloud and large cut in half names both.
* **Cut the hiding place open and put the seeker on top** (a wasp, its drill, the wood, the grub): both judges sure 5, down to the kind of wasp.
* **A snake from above needs a wedge of a head, a forked tongue and a tail that ends in something.** With a round head it was a kidney tubule.
* **Few ripples, broken.** Nine full rows were water or skin.
* **Ask the index in a SHORT sentence and read all ten lines.** A heart was drawn twice and named at once by both judges: the older one came third, not first. `--like` now counts what a drawing says it is in its opening words three times.
* **From above, a shaggy animal is a beetle.** Musk oxen in a ring failed on sight; three from in front, with a wolf below, were named by both judges.
* **An animal in outline with only one organ system filled in** (a cow and her four stomachs) is named down to each stomach. Give the outline the one part that settles the animal: here the udder.
* **Field lines are beads in nested bows**, broken where something lies in them.
* **The whole animal above, one part of it very large below** (a fly on a ceiling, its foot): the lower one alone is a face, the pair is sure 5.
* **The same thing twice with one cause moved** (a seedling, the sun) is sure 5.
* **Signs inside a cloud need an open cloud.** On a cloud of tiles plus and minus vanish; inside a bare outline both judges read them at once.
* **Put the owner above the part**: a gull over a hollow bone and a bear over a full one, sure 5.
* **An arrow into a mouth reads as a tongue or a bill** unless a second picture shows the arrows coming out.
* **One mechanism, two states, one over the other** (a claw in and out, a fish breathing in and out) keeps working.
* **A cutaway holds together only if its layers touch.** The hill over its water read as a bridge until its line ran unbroken from edge to edge.
* **Why something is where it is, in one cut** (rain and firs on one slope, sun and cactuses on the other) is sure 5 at the first showing.
* **Give the crystal a cave.** In a solid mountain it was buried; a hole of 14 units round it lets it be seen and reads as a cave.
* **An arrow in open air has nothing to hold on to** (38 units to a part nearer the crystal). Tell the wind some other way.
* **An agreed diagram with odd parts** (the ear: a snail, three hoops, a stirrup) needs no polish to be sure 5.
* **A crowd of animals reads side on, few and large.** Two dozen penguins from in front were robots; nine in profile, all facing one way, were sure 5.
* **A bird made of upright strips is solid; one filled by an outline is a cage.** Leave a strip open where something inside must show.
* **The same frame three times over** (one bowl: water, mud, trees) says "this is one place at three times" without a word.
* **Snow has six arms** drawn as six short pieces round an empty middle; three crossed bars are one lump.
* **Two things hanging side by side under a body are its legs.** Tadpoles under a frog made a walking person; frog at one end, eggs at the other, and it was sure 5.
* **A shell or a fish in strips across its length** is solid, and its pattern is the strips cut short or left out.
* **Upright strips with staggered ends are a cracked egg.** No crack has to be drawn; the broken edge is where the strips stop.
* **Few and large beats a whole tree.** A cicada on a full tree was a speck; on the foot of a trunk that leaves the frame it was named at once.
* **A thin slab of ground with roots under it is a table.** Break it where things pass through, and put a round room below.
* **All the feet of a thing on tiptoe meet at one point.** Spread out, the same legs were a net held between them.
* **Earth is uneven beds, not blocks.** Courses of one height are a brick wall; thick and thin beds that dip and break are a river bank.
* **A cutaway head inside its own outline** (skull, tongue, bill in a hole) is sure 4 to 5 at the first showing.
* **Two animals meeting mirror each other**: draw one, multiply x by the side, and join them with a burst of short lines.
* **The crystal eats what passes behind it.** Work out where it sits along a slope before putting a head there.
* **Drops in a row are a field line.** Loose water is scattered, each drop with its own small tail pointing back, never strung along a curve.
* **When both judges read the story but another animal, take their animal** if it is just as true: a frozen frog became a jumping mouse, which also sleeps half the year.
* **A snail is a solid disc of upright strips with a coil laid on its near side.** An open coil in the air is a flower or a gear.
* **Blades that all stream one way are a kelp in a current;** blades on both sides, crossing, are a muddle.
* **Two birds on one trunk are told apart by bill and tail alone**: curved and long, straight and short.
* **Two scenes of one place, before and after, stacked**, are read as such at once: a stream with and without beavers, a desert before and after rain.
* **A tall block that leans is a falling building**, whatever it is meant to be. A calving glacier was dropped for it, twice: courses are bricks, stepped tips are towers. Do not draw leaning blocks.
* **A head in side view is upright strips along its profile**, two pieces to a strip at most. Rows of tiles are a brick wall.
* **A soaring bird shows its wings to you**, never edge on, each time turned another way.
* **Cut the nest open.** A bird at a hole in a trunk is always a woodpecker; the same trunk cut away, with hen and chick inside, is a sure 5.
* **Star trails**: rings of arcs with gaps round one still star, over a line of firs, is sure 5.
* **Young on a back need a gap between each and a head held up**, or they are spines and plates. Four large ones beat six small.
* **An animal in a burrow must not be cut in the same slabs as the bank**: keep it clear of the floor on a bed of thin tilted leaves, and give it its odd parts at both ends (bill, flat tail).
* **The crystal eats what is nearest to it**: move the scene until the crystal hangs in a real gap, an open mouth or the air beside a neck.
* **A clay dome cut open beside two birds is a bowerbird to everybody**, and the game has two bowers. The ovenbird was dropped.
* **An arrow is a shaft and two long barbs running back from the very tip.** Barbs that stand clear of the shaft are a bird; a stepped head is a cross.
* **Earth is upright flutes of uneven height, never courses**: courses are a castle.
* **A piece of leaf is five strips side by side making a pointed oval**, never rows stacked up.
* **Show the trick beside the plain animal**: a heron standing, then the same legs under a dome of wings. Alone, the dome is an igloo.
* **An ape or any broad face wants its front nearly flat to you** (lean the halves 0.2, not 0.6), or it splits down the middle.
* **A famous behaviour is surer than a famous animal**: ducklings leaping from a tree, an elephant with its trunk as a snorkel and a woodpecker at its acorn store were all sure 5 at first sight, by both judges.
* **Water cut open is one thin wavy line of tiles**, with everything that matters above and below it.
* **A life cycle needs no ring**: a mangrove reads left to right on one strip of mud, hang, fall, root, grow.
* **Two broken limbs turn a drilled trunk from a house into a tree.**
* **Animals in a row on snow were dropped**: five small walkers with their legs in the snow are a caravan of nobody.
* **Something that hangs must hang from something**: a hydra standing up is a palm tree; hung from a leaf it was named at once.
* **A small wild animal needs its own odd part made plain**: the water bear was a sow until its body was cut into four rolls, each with a pair of clawed legs joined to it.
* **Loose tiles near the feet are read as more animals**: four legs drawn a little apart from the body became piglets.
* **Two states need the cause in the picture**: a grasshopper on the stem tells why the leaf has folded, sun and rain tell why the barrel became an animal.
* **An object everybody knows names the animal that uses it**: the knobbed bone made a plain cigar of a bird a bearded vulture, sure 5, and the pellet with its row of ribs did the same for the owl.
* **Raised wings side on: two fans of long parallel feathers**, the near one leaning back and the far one forward, each feather two or three tiles long, lengths following the outline of the wing.
* **Jaws are a wedge, never a bracket**: a deep square gap between two long bars is a digging machine; the upper jaw starts low at the hinge and thins towards the nose.
* **The young wear their mother's shape**: low lumps in a crocodile's jaws were plovers to both judges; given long jaws, a tail and bent legs they were her young.
* **Young ones on or beside their parent: few and big.** Nine tiny seahorses joined into three chains; six with space round each read at once.
* **The crystal can hang clear above a low, long subject**, which then keeps every tile of its own.
* **An egg shows its round underside**: the first one stood on the ice behind loose toes and was a chick to both judges; lifted clear, with one end rounder, it was an egg.
* **A flock is few and spaced**: nine geese wingtip to wingtip were a zigzag, seven with air between them a skein at first sight.
* **Something shown larger needs a ring round it and a pointer to where it came from**: both judges read the cut root knob as a magnified view.
* **The crystal must not sit inside a big body**: lower the whole animal until the crystal hangs over its back.
* **A sow standing behind her young was a hill with sheep before it**: show the whole outline of the big animal, legs and the light under its belly, and put the young before and behind it.
* **Stripes in one colour are bands standing proud of a plain body**, never a body built of separate bands, which is a brick hut.
* **The time of day can be drawn**: half a disc with rays on the edge of the ground is sunrise, and with a cockerel it was sure 5.
* **A voice is a cloud at an open mouth with the neck stretched up.**
* **Earth lessons draw themselves in two or three pictures one under the other**, each a block of ground cut across, the same width every time: an atoll was sure 5 with both judges.
* **Something small proves a story as big as a mountain**: shells on a peak were specks, one fish above and its bones below was named at once. Break the rock away round the bones, or one colour hides them.
* **A heartbeat line says fast or slow without a word**: put the animal above its own line, and give both lines the same length.
* **Two riddles that tell the same joke are the same plant**: a valley cut by ice was drawn a second time and only the riddle gave it away. Read the riddles as well as the names.
* **The same animal fed and hungry, one over the other, needs no words**: a camel's hump, a bear in autumn and in spring, a python before and after a deer. Keep the size, the place and the ground the same and change one thing only.
* **What an animal ate has to be drawn large**: a ring of falling leaves before a bear was read as fish, berries and bees; two salmon ended that.
* **A load needs its grip**: a stone over an ant's head floated until it touched thick jaws. A hollow stone round the crystal gives the crystal room.
* **The dark between two things can be the drawing**: two swans' necks make a heart, sure 5 at once.
* **A frog is a frog from behind**: side on it was a sloth; from above, a broad head with an eye bulging at each side and round toe tips named it at once. Hang it on a slender stem, not a wide trunk, so that the limbs stand against the sky.
* **Cut a round thing open right through**, front and back: the egg and the grubs in a clay jar vanished before its back wall and were sure 5 against the sky.
* **A fin or a sail is laid in courses along the body, each shorter than the last.** A row of upright sticks is a comb.
* **A young one doing the same as its mother says learned, not found**: a dolphin with a sponge was a fish biting an urchin until the calf wore one too.
* **Check that the species name is free as well as the module name**: one landed over an older plant of the same name (the landing script now looks).
* **A spider needs its small head with eyes and fangs below the round belly and four full pairs of legs**; with three pairs it was a beetle to one judge of two.
* **An animal on a flower: the flower side on, the animal upright above it.** On the petals, seen from above, it vanished into them.
* **A flat animal is drawn flat**: a horned lizard as tall as it was long was a stegosaurus.
* **The strange true detail named it**: four small legs under a jacana's wing, blood from a lizard's eye. Both judges knew the story at once.
* **A web can stand behind an animal** when its threads are under 3 units wide and the animal's tiles over 6.
* **Imposter under original, with the very same head**: a caterpillar beneath the viper it copies was named by both judges, idea and all.
* **A bear is a head with round ears on a barrel, and the head must be bent toward what it looks at**; in line with a climbing body it was a bird.
* **Two animals large and apart beat five crowded**: overlapping sheep hid each other's faces.
* **What is hidden under the ground is shown in a gap cut right through**, right under the nose that smells it.
* **A face in the moon on a ring round the Earth was six masks or an atom**: tidal locking failed; try it only with a really different idea.
* **COPYCATS ARE THE SUREST OF ALL** (seven of seven named at first sight, species and story): the copy beside its model, or the one false thing among three real ones, or the bait at the end of the hunter. The likeness does the work, so one colour is no handicap.
* **The false one keeps one honest part**: legs on the twig, a head on the leaf, no waist on the fly. That part is what the judges named.
* **A long animal is drawn flat to the eye, all of it seen from above.** The viper coiled on a ledge in depth was a ring of stones; laid out in two curves it was named to the species.
* **An eye must stand clear of the head tiles** (its middle at least half the head's depth plus 3): overlapping, it is silently dropped.
* **Put the copy and its model in the same outline, then change one thing**: a mantis with the orchid's petals on its legs, a thorn with an eye and feet, a cleaner fish with a dropped jaw. All six were named, with the story, by both judges.
* **Two pairs over each other tell honest from cheat**: the same big fish twice, the little one at its lip above and at its tail below. Move the little fish, not the big one.
* **An animal that carries something must touch it**: a gap between holder and load reads as two things, or as a sun over a beach. Run the holding legs right up beside the load.
* **A small striped body made of two halves with a dark gap reads as a pair of tongs**: make it solid and raise the stripe.
* **ANIMALS THAT USE TOOLS are as sure as copycats** (four of four, story and all): a stone over an egg, sticks on a snout, a burning stick in the feet. Draw the tool large and well clear of the body, and show its purpose at the far end.
* **Let the judges name it when they agree on something truer**: four soaring birds over a rabbit, meant as a hawk among vultures, were Harris's hawks to both, so they became Harris's hawks.
* **An eye on a solid head needs a hole round it**: a raised round eye vanishes in one colour. Cut a socket with `shape(..., holes=...)` and set a smaller disc in it.
* **The same shape twice explains itself**: a flame on the stick was understood only because the same flames stand on the ground.
* **PARASITES THAT STEER THEIR HOSTS are named with the whole story** (six of six): show the host doing the odd thing (biting a leaf, waving at a bird, walking to the cat) and the cause beside it or coming out of it.
* **The cause can stand in a round window**: a ring with the parasite drawn large inside, over the small scene it explains. It costs forty prisms.
* **What hangs upside down swaps its sides**: cocoons on the back of a hanging caterpillar read as feet first. Make the real feet plainly different, and leave a gap between the two.
* **A cut-up thing needs three rows: whole, in pieces, whole again.** With only pieces above and new worms below, the dashes that marked the cuts were taken for legs and the cut worm for a lizard; with the whole worm on top both judges named the experiment at once.
* **A tool in line with a beak is a tongue.** Slant it and let its near end stick out past the grip.
* **Cut a tunnel by drawing its edges** (an outer ground and an island of roof as two outlines), not by punching round holes: the holes leave an outline running across the doors.
* **A dead or sleeping animal must still show its own outline**: a mouse on its back was a hull or a heart; the same mouse on its belly, with its nose, round ear and tail, was a mouse.
* **Let both animals of a scene touch**: a rat's feet on a snake's snout, a beetle's feelers over the mouse. One of two dolphins hung in the air above the first and was taken out; the scene lost nothing.
* **A round eye in this kit is a dark hole with a ring of eight small plates in it**, the ring no wider than two thirds of the hole and no deeper than the head: it worked for an owl and for a spider.
* **Spiders and turtles are seen from above, never from the side**: from the side two spiders were ants to both judges; from above, legs spread like a star, the parcel between them was a wedding gift at first sight.
* **A turtle's shell is three rows of plates, not stripes**: striped, eight hatchlings were bees; with a middle row and a row on each side they were turtles.
* **Put a narrow waist at the crystal**: an insect seen from above has a gap there anyway, so the crystal's empty room costs nothing.
* **Honeybees round a hornet are a queen's court to everybody**, so it became one.
* A tail or a branch drawn as a chain of blocks breaks into lumps; a closed outline (`shape`) reads as one thing (a squirrel's tail).
* An animal's eyes and patches vanish on a body 20 deep, because it bulges: draw the body 9 deep and set the eyes in front.
* A scene in three pictures along one cut strip of ground (autumn, winter, spring) is read left to right without help.
* An animal and the thing it makes: the work in small steps along the top, the maker large underneath. Drawn at the same size, the leaf-rolling weevil was lost behind its own leaf.
* A knot drawn upright and even is a pretzel: lean it, and give the two ends different shapes.
* A small butterfly's wing is four wedges with dark lines between them; a closed outline at that size is a scribble.
* Rings on water under two separate feet are the wheels of a cart: draw one pool under all four.
* An animal's tail drawn as an outline is a paddle (a mongoose was a beaver to both judges); draw it as one tapering row.
* Before drawing, search for the animal by its plain name in the index as it stands today, not in yesterday's copy: three doubles were drawn from an old copy, one down to the same riddle.
* A tongue, a tail or a trunk that bends: run a smooth curve through the points and lay one band per step; straight pieces with gaps at the bends read as a string of boxes.
* Show who loses as well as who wins: the hyena under the leopard's tree and the ant over the lacewing's eggs made the story plain to both judges.
* Ground cut open is the same dots whether it is earth or snow: say which with what stands on it. Snow needed flakes in the air and a laden fir before both judges called it snow.
* A thing worn or grown on a body must stick out past its outline; laid on top of it in the same colour it is lost.
* Turning a picture into 'this animal, two ways' settled a shape that alone was a moth (the gurnard from above).
* A lodger names its host: a crested lizard is an iguana until a seabird sits in its burrow, and then both judges said tuatara.
* A thing taken for something else by its first look (froth for eggs, a wet stone for an egg) is settled by what moves through it: bubbles rising, a current, the grown insect leaving.
* A leaf blade is one flat shape tapering to a point; two thin lines side by side were a giant insect's legs.
* A jug or a nest with somebody inside: leave out its back wall as well as its front, or the lodger is lost against tiles of its own colour.
* A bird seen small in a crowd is two bent wings with a gap between them; one falcon is a whole outline, head and tail told apart.
* One famous oddity settles a plain animal: six cubes on a stone made a brown lump a wombat.
* A mark on a back (a skull, an eye spot) is a flat shape with big holes, and nothing may stand behind the holes: start wings and legs outside it.
* A hunter that shoots something faces its prey with a gap between, the shot straight across the gap and tangled only where it lands.
* An animal known for what it builds with is best drawn four times, each with another stuff.
* Young in a line nose to tail are a shrew caravan to a stranger; stand them in pairs, nose to nose, with a gap between.
* Marks for movement (a few loose strokes) mean nothing to anybody in this style: leave them out and let the pose tell it.
* A cat over its prey needs a head of its own outline; a body with a face drawn on reads as a pig.
* A mussel or clam is known by two shells gaping from a hinge at one side; an oval of growth rings is a coil of rope or a snail.
* A lure must be seen to grow out of its owner: run the flesh of it back into the gap.
* Search the index by the animal AND by each of its cousins' names: a flounder drawn before was missed by looking for a flatfish.
* Before drawing a behaviour, search the index by the act and by the animal's cousins (plover and killdeer, starfish and sea star): four doubles were drawn from ideas searched by one name only.
* A bent arm is one outline, shoulder to hand, with the notch drawn at the inside of the elbow; blocks strung on a line read as a robot.
* A small animal that touches a big one is taken for a part of it (a finch at a booby's tail read as a wing): leave a gap, give it legs, and put a second one apart.
* A copycat hidden among its models needs one of its kind out in the open beside them, or nobody knows what is hiding.
* An animal known by its POSE keeps that pose: a standing capybara was a hippopotamus to both judges, a sitting one was a capybara at once.
* A famous experiment is a famous picture: the gull chick at its parent's bill was named with the experimenter's name, though its one spot hardly showed.
* The classic experiments in animal behaviour are named by both judges with their books: the goose and the egg, the stickleback's nest, the bee's dance, the water flea's helmet.
* A bird thrown back with its wings spread reads as a human hand; side on, veering away with both wings up, it is a bird.
* Birds in a ring seen from above, tails to the middle, are a flower.
* Weeds that pass behind a fish and reach the bottom are its legs: two judges out of two called a pike among weeds a tripod fish. Let weeds stand beside the fish, not under it.
* In a cut block of ground, leave the ground out for a hand's width round whatever the picture is about; a thing drawn in front of tiles of its own colour is lost.
* Hang small animals by their feet with a clear gap round each one: the honeypot ants were named by their round bellies.
* The crystal can BE a part of the animal: in the glass frog it is the heart, with the liver and the gut hung below it.
* A clear animal is drawn as a line round nothing, with each organ a small solid patch inside; the ring round it needs a rib down the middle and side ribs, or a leaf is taken for an egg.
* Four birds of growing size side by side with their bills in one cut block tell the whole lesson of who eats what.
* A crystal shut in on all sides by a solid block of ground can root nothing: every plate comes back out of reach. Put it in the tunnel.
* A long thing hanging straight down from a body that stands clear of the ground is a leg: lampreys had to trail back along the trout.
* Animals that nobody would know alone are named by their work: two sausages in a tunnel with soil flying out of the shaft are naked mole-rats.
* A hunter with its catch in its jaws is a mother with her young until the body says otherwise: the weasel had to be long and low, with short legs, and the vole needed a tail.
* A bird cut out of a full moon is named as a bird at once and as a kind only by its outline: line the hole with a bright edge, and give a swift long bent wings and a forked tail.
* The camera fits by height: tall grass behind a long low animal brings both its ends back into the picture.
* Two joints side by side need no labels: a ball in a cup beside a hinge, and both judges named the hip, the knee and the lesson.
* An arrowhead drawn as two slanted bars is swallowed by its own thick shaft: build a big one from three columns that shrink to the point.
* Spots cut in a body show only when the body is thin: two bulging faces a hand apart hide the dark between them.
* Dashes between balls are chemical bonds to everybody: a thing in flight needs an arrow of its own, clear of whatever it left.
* Lungs that are narrow above a heart with two round holes are a rabbit's face: give them a windpipe and a broad foot, and the heart one wall down the middle.
* Rings round a swimmer explain it only if the swimmer is clear of the first ring; its head must not touch them.
* A small picture inside a tile wall can't be cut out of it, the tiles are too big: open a dark hollow in the wall and draw the thing standing in it.
* A round glass beside the whole thing says 'the same, larger' to everybody; two lines from one to the other are enough.
* Any mark inside a ring is read as a letter or a clock: a thing that is only meant to be round must be a plain ball.
* BONES read better than anything drawn so far: a skeleton is already made of separate tiles, so every judge named every one at the first guess. One bone is one row of tiles, joints are a square or an orb.
* A backbone is a chain along a smooth curve, and each bead carries its own pair of ribs swept back; the sweep shows which way the animal faces.
* Move the crystal BESIDE the body (shift the whole figure by its half width) when it would cut the backbone in two.
* The best skeletons carry a surprise the living animal hides: seven bones in a giraffe's neck, a penguin's knees, a turtle whose shell is its ribs.
* A thin outline of the living animal round its bones (width 2.4, set behind) says who it is when the bones alone would not.
* An animal with wide limbs reads from above (frog, turtle, crocodile); one with a neck or a tail reads from the side.
* Helpers for bones, in sloth, triceratops and later figure modules: `backbone(f, pts, w0, w1, step, spike)` strings beads along a line and returns their places, `ribs(f, spine, first, n, long, wide)` hangs a cage from them.
* A limb bone needs an oblong at each joint a little wider than the bone; without it a bent leg reads as one bent stick.
* A skull needs its eye hole at radius 5 or more and `deep` 3 or less, or the far wall fills it.
* Outline ears (thin loops, no filling) on a skeleton tell hare from kangaroo; a skeleton has none, but nobody minded.
* A gibbon drawn as bones is a person: leave the apes out of the hall of bones.
* A tall figure on one leg needs its crystal in the open in front of it; inside the small body it cuts the only connection.
* An animal known for its hands or its armour (mole, ankylosaur) is best drawn as bones from above, both sides spread.
* The crystal needs about 14 units of open space inside a skeleton: a break in the backbone is noticed but costs no recognition.
* Loose bones that a living animal joins with gristle (a platypus's bill) need the soft edge drawn round them, or they are pincers.
* Keep the crystal beside a backbone, not in it: shift the whole figure 15 units.
* One body part compared across four animals (ears, tongues, horns) is named as a set at once; keep the four from touching.
* A dot of prey must have its own silhouette (a damselfly, not a moth of tiles).
* A fossil cut into a filled slab vanishes; draw only the slab's rough edge and lay the fossil in it in bars (named at once).
* Birds stacked nose to tail read as a totem: leave a clear gap of sky between them.
* An animal drawn as a thick edge with one filled thing inside is read as a lesson about that thing. Put the crystal in the empty room of the outline.
* Legs may not cross the part that is being explained.
* Oval bags inside an animal read as eggs: draw the pipe that joins them and leave the lung solid.
* An outlined bird needs its feathers: a fan for a tail and a row hung from the front edge of the wing, or it reads as an insect.
* Two round things over a row of bars read as a grinning face: move one of them to the edge or leave it open.
* A bend near the tip of a feeler reads as an ant's elbow: a thread is one smooth curve.
* Two round rooms over a wide one is a goggle-eyed face: put the animal it belongs to above it and give it space.
* A cut trunk needs its wedge to meet at a solid core and one branch stub, or it is an arena or a cable.
* One animal in four moods, or four animals doing one thing, is named as a set at once: whole bodies side on, 115 units between the columns.
* A head low is a horse grazing, a head hung with a hind hoof tipped is only just a horse asleep.
* Four panels on one idea carry their weakest member: a plain ball or a straight stick is read from its neighbours, so give the other three a clear act.
* An elephant needs its whole body: heads alone read as beetles.
* A bushy tail is one filled outline; a chain of wide bars reads as a ringed tail.
* A drinker over its hunter: give the hunter its whole long head and a ridge, two eyes alone are not seen.
* Splashes and feathers are the same strokes: keep the drops small and further out than the wing.
* Breath drawn as lines from a muzzle is whiskers: leave it out and make the tongue long.
* A plume is one filled leaf shape; two rows of barbs are a butterfly.
* A nose under a tail needs air between the two bodies, or the pair is one long animal.
* A dome built in straight courses is a beehive: for a shell use an outline and three great scutes.
* An animal under the ground needs its one mark facing you (a badger its stripes, a rabbit its ears above the grass): side on, every burrower is the same loaf.
* A grasshopper is its bent knee above its back, also in the air.
* Wings at the top and the bottom of one stroke are two filled shapes; loose quills read as sticks.
* Two animals facing each other: mirror the points or set flip, never both.
* Two swimmers side by side with one outline are mother and calf: to show a different stroke choose a different body (an eel for side to side).
* An ape hangs by arms longer than its body; short ones make a teddy bear.
* A cloud drawn as a ring of balls is a molecule: scatter tiles at random, smaller at the edge.
* Light is short beams close round the lamp; long ones read as whiskers or legs.
* A worm is a loop in and out of the ground; standing up it is a seedling.
* Beside three plain ones a weak animal is still named: put the strongest first, at the top left.
* Divers head down under a flat sea hang from a ceiling: draw them side on, each lower than the last.
* Legs that hang end at different heights and bend; straight ones of one length stand.
* A bushy tail is one filled outline, never a chain of thick blocks.
* A filled face has two skins: give shape deep=1 where it has eyes, or the back skin hides the hole.
* A head cut off at the neck beside a loose ear is an insect; draw the whole elephant.
* A trunk of two posts is a ladder: put a third bar behind.
* Stripes work as an outline with some bands filled and dark between; the whole animal must be the outline.
* One shape in four different things (a curl, a fork) is named at once by the set, and carries its weakest panel.
* A river standing upright is a tree: draw it from above and let it run sideways into three wavy lines.
* Classroom sets (insect mouths, insect legs, leaves on a stem, young and grown) are named by theme AND by every item: the best six in a row so far.
* A ring of leaves seen level is a clump: tip each ring so the near leaves hang low and the far ones stand high.
* An animal at a flower needs both its wings; the bat with one wing was a rabbit.
* A thing taken apart is stacked along one line with gaps; tip each flat ring towards the viewer, or it is a line.
* A round slice with three walls is a peace sign; five walls make a tomato.
* Peas, pips and other round things are flat filled discs with a dark gap between them, never balls of loose tiles.
* A pattern that winds (a brain coral, a maze) is drawn as rows of # and . in the code: curves break into loose tiles.
* at() returns a point already turned to the camera: to use it again as x, y take p @ RIGHT and p @ UP, or the part lands in the wrong place.
* Before a new set, compare it with every set already drawn AND waiting, by its description: a second set of four beetles was drawn and thrown away.
* Things compared by size stand on one line, the biggest first, and the smallest still needs eight prisms or it is dust.
* In a chart with arrows, check the arrow against what moved: both judges saw that the sliding fault went the other way.
* A braided river with even crossings is DNA. Give it three strands, islands of different size and no rhythm.
* An odd shape from above (a crescent, a star, a horseshoe) needs its wind beside it, or it is a moon, a starfish and a magnet.
* Two wings filled side by side with a small head between them are a pair of eyes. Build a soaring bird from rows of long feathers and give it a real head and neck.
* When the crystal falls inside a body, move the whole drawing sideways or up; do not leave a hole in the animal.
* A thin thing by itself under a face (whiskers) is a hand or a twig: leave it off.
* A track eaten through a leaf must also cut the midrib, or it breaks into holes.
* A bite out of an edge moves the edge itself: build the outline with the bite in it.
* Before drawing, read the list of what is still waiting to land as well as the index: a second set of insect-eating plants was drawn and thrown away.
* Fans of sight beside a plain round head are taken for wings. Give the hunter its own wings and tail first.
* A hole for an eye in a filled shape needs a radius of about 6 at a tile step of 3.6; at 4 the tile in it closes it.
* An animal's head cut off flat is a boat. Give it the beginning of its next part: a back fin, a breast fin, a neck.
* Small raindrops are one column of five tiles that swell and close; an outline of six sides at that size is a loose ring.
* A bubble carried at the tail is taken for the head: draw the real head with feelers at the other end and make the bubble smaller.
* When both judges name something truer than what was meant (an anemone with a clownfish for an urchin with a fish), draw that properly and say so.
* A thing in a hole needs the hole beside it, not round it: a wall above and below, the neck through the gap.
* Four fruits cut across are named by how many rooms they have; round the apple off, or it is an okra.
* A tusk that curls out to the side and back is an arm on a hip: keep it close to the face and stop it early.
* Four things of one kind name each other: a spiky ball alone is a virus, beside a thistle and a lionfish it is a sea urchin.
* A snail from in front, two stalks before a round shell, is an electric machine with a wheel; a scallop open a crack is a dividing cell. Faces from in front only work for animals people know from in front.
* A rolled-up animal needs one thing sticking out to say who it is: two feelers made the ball a pill bug.
* A thin tail streamer that hangs from a bird on a branch is a leg. Give the set a peacock or a pheasant and the eye goes to the tails.
* The spikes of one round ball say virus; three other grains beside it say pollen.
* Four whole animals from one place, each on its own strip of ground, are named without fail: the certain ones (giraffe, camel, toucan, walrus) carry the weak ones (wombat, moa, great auk). Put at least two certain ones in a set.
* A curled-up animal is a loaf and an owl from in front at this size is a person in a hood: use the side view.
* Two horns side by side say cow; one long horn says antelope. A beak drawn as a filled shape touching the face beats a chain of tiles, which floats away.
* Stripes may be gaps between bars, but a body made only of bars is a rib cage: keep the shoulders solid.
* Four spiders or four squid-kin from above or side on are told apart by leg thickness and outline alone: exaggerate the one difference.
* Ridged horns must bend back over the body in one half circle; a horn that sweeps up is read as a trunk or a tail.
* Two animals with fins like ears in one set are read as the same animal twice: a hatchetfish replaced the vampire squid beside the dumbo octopus.
* A frill all round a face from in front is a lion. Side on, with the frill behind an open jaw, it is a lizard.
* Before drawing AND before shipping, compare what every drawing says it is with every other: on 2026-12-28 that found thirteen pairs that a word search had missed, two of them in this batch.
* A particle, an electron or a proton is ONE cube. A ball of tiles under 6 units across is a mess of corners.
* Classroom diagrams need no boxes or bar magnets to be named: a stiff block, a heap and scattered cubes are solid, liquid and gas; plus and minus in two rings do the work of two magnets. That keeps human-made things out.
* Count what a book counts: protons in the heart of the atom, electrons in the shells. The judges do count.
* A cut-open tooth or bone with a wide empty room needs the crystal's clear distance raised (lit clear=16), or its own first limbs are cleared away and everything is out of reach.
* Loose blocks under a neck are read as a stand; end a head at its outline.
* A bear standing up needs two ears and a blunt nose, or it is a mole.
* A sun straight in line with a stem is a flower. Put it to one side, with three arrows across the gap.
* A star map reads at once when its brightest stars are twice as big and the lines stop short of them.
* A long blunt snout on an ape is a bear: keep the lips within a third of the head.
* A river from its spring to the sea reads as a map from above, never as a hillside.
* A slab of skin needs its layers and a vessel with cells in it, or the panel is a tank.
* An animal rolling up is any animal: show it once from above with its own outline, then the side views.
* The dark seas of the moon are thinly tiled, not empty; empty ones read as a hole.
* Four of one kind of tree are told apart by their trunks before their leaves.
* Four plants of one country (desert, pond) read as a set at once when no two have the same outline.
* The weakest of four borrows its name from the rest: draw the hard one last and beside the easy ones.
* Animals living in a tree are read only when each is a quarter as wide as the crown; push the leaves up out of their way.
* A bird seen from the side needs a head of its own outline and a bill longer than its body; a neck that runs into a bill in one line is a tail.
* Loose tiles for bubbles or jets beside an animal are read as feet: leave them out.
* A year under the ground: keep the same corm at the same depth in every picture, and let only what grows from it change.
* Four heads face on, drawn alike with only the antlers changed, were named to the species at first sight: vary one part and hold the rest still.
* An open mouth belongs in the outline of the head; two loose halves of a beak are ears.
* Star maps read at once: small eight-pointed stars, short dashes between them, and room between one map and the next.
* A bat's face from in front is a rabbit or a pig: its ears and nose are not enough.
* Two bubbles of gas closed at the ends are a peanut; open at the ends, foot to foot, with a ring at the waist, they are an hourglass nebula.
* A fish known for its armour: the back row stands above the outline; a row on the flank is dark holes with a tile in each.
* Schoolbook cutaways are named best of all: a whole beside one part of it very large, or a flat cut through with every layer built of its own mark.
* Two round frames side by side with something on a stalk are a bicycle: make cells boxes with shoulders.
* A disc of rings is a cell until its rim says otherwise: the sun needed tongues of flame and loops of fire.
* A round thing with tassels is a dreamcatcher: one small sign of where it belongs (the ringed planet) made it a moon.
* Write the whole description first and compare it with every drawing's (the best four, not the best one): that finds a repeat before it is drawn.
* A trunk seen close, cut off at the top, is a wall or a column: show the whole tree or leave it.
* A change through the ages reads best with the same thing kept in the same place in every picture (the skin on the left, the nerve on the right) and only one part altered.
* If a drawing is shifted by replacing f.plate, put it back (del f.plate) before f.finish: the parallel writer cannot pass on a figure that holds a local function, and then writes nothing for the whole batch.
* A line inside a filled body (an elephant's ear) is drawn as a groove: a row of small holes, each a little under half a tile wide, along the line. A raised rim on the same colour does not show.
* A trunk or neck drawn as a separate chain falls apart into blocks. Put it in the outline of the head.
* A plain egg-shaped outline with something in it is an egg. Give a lump an uneven outline.
* The same animal drawn four times and only filled differently (all tiles, tiles with holes, an edge, an edge with patches) shows a change of coat at once, in one colour.
* Whose view it is: put that creature's own eye under each picture.
* Hollow beside filled says old skin beside new animal.
* Search for repeats with the WHOLE description, not a short sentence: a short one missed a drawing of the seasons that calls the Earth a small world.
* Two opposite flows are told by their arrows and by where they start and end: draw the leaves and the roots, or a cut trunk is only stripes.
* A room under the ground needs a level line of water across it, or nobody sees that the upper half is air.
* A skull with broad flat antlers in a dark hollow was read as an organ of the body by both judges; thin branching antlers with points, and eye holes in the skull, put it right.
* Evenly spaced side lines off a thick stack of tiles are a backbone with ribs: give a root one smooth outline and hairs of uneven length.
* Leave out the innocent bystander: a fish drawn under a drinking swallow made both judges think of a bird that catches fish.
* A wide scene is cut off at the left; the camera fits the height, so a few flakes above or a pond bed below bring the whole width into view.
* A thing that has no outline of its own (pancake ice, an iceberg on its side) cannot be named in one colour, however true the drawing: two judges saw cells and hermit crabs.
* A beard or fringe is a row of hanging plates; drawn as spikes in the outline it became a mammoth's tusk.
* Before drawing also search the figures' first lines for the two plain nouns together (snake and egg): the description test missed that pair.
* The whole animal small beside its one odd part large, in two states (cocked and shut, full and empty), was named down to the mechanism by both judges five times out of five.
* A pattern of dark bands eats a small fish: draw its edge first, then leave whole columns of tiles out of the filling.
* A long thing growing out of a block is a plant in soil to most eyes; the pit in the skin and the closed sheath with a core are what make it a feather.
* Honeycomb cells must close: plates on each cell's own edges, not beside them, or the foam reads as scattered ticks.
* A tunnel eaten through a leaf reads as one road only when it is as long as the leaf and leaves broad green on both sides; close loops fall apart into separate holes.
* A crowd is one of each, well apart: three clear animals low and the same three high say more than two overlapping shoals.
* A thing that creeps is drawn from one corner outward, with a thick front: spread evenly from the middle it is a flower or a wheel.
* Brains need thick winding ridges with dark between them, a striped half round behind and a stalk; tiles with small holes in them read as nothing.
* The small owner beside one part made very large is named by nearly everyone: draw the owner first and give it one sign of where it lives (ice, snow, a twig).
* One colour can still say grey and pink: leave the first body empty and fill the second one.
* Two versions of one machine side by side, with the owner under each and the one difference drawn plainly (a gap in a lining), is named with full certainty.
* A slice needs its place marked on the whole animal and two lines running down from there.
* Two lines running down from a part to a round or framed slice say 'very large, from here'; without a frame, a magnified piece on a floor is taken for a second thing in the same scene (wing ridges became fir trees).
* Name what a loose shape is with its own outline or leave it out: three falling leaves drawn as spindles were the only thing either judge could not place.
* A round frame round the magnified piece settled the wing scale at once, where the same ridges on a bare floor had read as fir trees.
* Two states of a machine need the thing that turned drawn turned as well: the root's tip lies on its side in the second frame.
* An animal with its head down needs a thin neck: a thick one hanging from a round body is an elephant's trunk, whatever stands on the head.
* The lines to the closer look must not cross the animal's own legs or tail, or they are read as sticks.
* A hook must be drawn with its bent end over the bar it holds and dark sky round both: six thin hooks against a slab were read as pillars, four thick ones over a bare bar as hooks.
* One part cut through and laid open is best where the animal itself is odd: the barreleye needed no frame at all.
* A machine inside an animal is clearest twice, one over the other, with only the moving part changed: the viper's fang folded and swung out.
* Put the crystal in the room the drawing opens itself (an open mouth, the soil between two tunnels) and nothing has to be cut away for it.
* Something that is not really there (where a thing seems to be) is drawn as a broken outline of the same shape, and both judges read it at once.
* A round body with rays is a sun until something of its own is beside it: a sea urchin needed its spine's joint below to be sure.
* Two states of one head, with only the moving part changed, need no body: a frog's head alone was named.
* A drop of water is an empty ring: with a tile of shine inside it is an eye.
* A neck bent back over the body needs both its edges drawn, or the head hangs in the air on its own.
* Growth rings read at once when their spacing changes: a fish's scale with narrow and wide rings was the surest of the six.
* Alive beside dead, or full beside empty, tells the lesson before the closer look does: the spider's knee was only understood because of the curled spider next to it.
* Bricks in rows must be one tile each with sky between them: a brick made of two tiles made the wall read as a plain grid.
* Loose tiles round a shell or a cell are read as spikes on a germ: leave roughness out.
* A bird built from an edge and loose feathers became a reindeer; the same bird as ONE filled outline with a wing thrown back was a hummingbird to both judges at once.
* A fish holding on by a cup on its belly reads only from below and whole, with the falling water on both sides; the cup alone in a side frame was a plant trap and a breathing hole. Draw no ring for an eye at the side of a body seen from below: it becomes an ear.
* Edges only against filled solid stands for pale against deep coloured: the same spider on the same flower drawn both ways told a colour change to both judges with one colour of tile.
* Something small clamped on a comb is lost when the comb is fine: three wide blades and two solid shells were named where five blades and three outlines were a thicket.
* Scales read as scales when each is one square tile stood on its corner, in staggered rows; a scale made of two strokes is noise.
* Whole animal filled in above, the same outline as an edge below with one organ in it: a pangolin's tongue was named by both judges with certainty 5.
* A bird with its head under water is not a bird to anyone: a duck and a swan feeding in a pond were missed twice and dropped.
* Four stages side by side of one plain outline need no owner: a mending bone was named with certainty 5 by both judges.
* The barest classroom picture is the surest: an onion over a round scrap of its cells, certainty 5 twice.
* A plant cut across means nothing without the whole plant being known at sight: a rolled blade of dune grass was a sponge, a rose hip and a pineapple, and was dropped.
* A disc of rings is a cog wheel until the thing it was cut from stands above it: the tree over its own cut trunk was named at once.
* An animal too wide for the picture is turned to the slope it really hangs at: a humpback sings head down, and that alone told both judges it was singing.
* Whole body before the head: a camel's head and neck alone is a horse, the hump settles it.
* A flat fish drawn with four straight sides is a kite: a round disc, eyes on top and a thin tail make the stingray.
* A branch seen end on under a bird's foot is a wheel: run the branch across the picture and let the toes hang over it.
* The same animal awake and asleep on one branch tells how it holds on without any words.
* A tongue alone is a shield: lips and a row of teeth above it make it a tongue.
* Warm and cold are told by a sun and a snow star over two like blocks: both judges named goose bumps with certainty 5.
* A diving walrus drawn whole stands on its tusks like a bird on legs: set aside.
* A wide head that runs out of the picture is made to fit by giving the scene height: a river bed below and reeds above, not by squeezing the head.
* A cow's head filled with tiles is a peanut; drawn as an edge with eye, nostril, mouth and ear inside it is a cow.
* `strip`'s w is half the width: 104 is a floor right across the picture.
* A line of short dashes through the same point of every picture tells the eye what stays still: a hen's head over three steps.
* Bones read better as edges with a spine above and below than as solid blocks, which turn into chromosomes.
* A shut shell from the edge with its muscle inside is an eye at first glance: set the whole shell, a ribbed fan, beside it.
* **Leave air in a fringe.** Icicles side by side were fur. Half as many, in four lengths, were icicles, for half the prisms.
* **Where a flat strip turns a sharp corner, step the next flight behind the last.** Plates that meet at a corner overlap, and the later one is dropped, which breaks the line. Lightning needs this.
* **Turn it to its known side.** A breaking wave seen from in front was a dome. Turned side on, the curl named it at once. Choose the side a child would draw.
* **Rings round a thing are Saturn's.** An iceberg in rings of water was a floating island, or a planet. In a flat square of waves it was an iceberg to both judges.
* **A round foot under a round top is a glass.** A twister with a neat skirt of dust was a sundae. Ragged dust and a real lean cured it.
* **One subject at a time.** An egg with ferns inside was a terrarium. The empty egg with its cap beside it was an egg. Put the greenery at the foot.
* **A ring of round things round a round thing is a flower.** A rock pool with boulders was a coral dish, then a daisy, however solid the boulders were. It was dropped.
* **The best subjects have a hole where the crystal goes.** An orb web's hub, a whale's ribs, a nest and the way through an arch were each named by both judges, most of them sure 3 of 3. Look for the hole first, then draw the thing round it.
* **Level the jaw.** A whale skull whose beak bent down was an eagle's. Long, straight and low, with the lower jaws bowed wide, it was a whale's.
* **Cut it flat to show the inside.** A geode broken with a ragged lip was a nest. Sawn, with rings on the flat face and the crystals only in the hollow, it was a geode to both judges.
* **What grows on a thing must not come out of its mouth.** Ferns near the opening of a shell were tentacles. Moved to the roof, with flowers on stalks and turf underneath, they were a garden.
* **Two holes side by side are eyes.** The leaf skeleton read as a mask until its holes were three, of different sizes, on one side.
* **Stand a jar up.** Lying down, a pointed amphora with weed at its mouth was a fish. A thing is known by the way up it is used.
* **Move the plant, not the crystal.** The clear space round the crystal cuts anything thin that runs through the middle, such as an anchor's shank. Slide the whole drawing until the crystal hangs in an opening.
* **A round belly needs rows close together at its foot and shoulder.** Where the radius grows by more than about 9 in one row, the next row is out of reach. Start the belly wider, or step by 7.
* **Hoops with spikes along the top are a rib cage.** A bare willow tunnel read as a skeleton; leaves lying over the roof, and its mouth turned to the viewer, made it a tunnel.
* **Root a drawing on a piece nothing else overlaps.** A piece that lies inside an earlier one is dropped, and if that was the root the whole plant is "out of reach".
* **Two shapes that turn into something else.** A thick bare trunk with a small crown is a baobab, so give a winter oak elbows and fine twigs. A cut round face with spokes is a wheel.
* **Draw what must stay whole first.** A stump's roots drawn after its bark lost their upper ends to it and floated free. Drawn first, the bark filled in round them.
* **Broad petals laid in rows are a wall.** A pansy came out as a skull: this kit has one colour, so a flower known by its markings is not a subject.
* **`lathe()` turns its staves over where the axis passes 30 degrees from level.** A stem that crosses that slope gets long crossed staves and stray prisms: keep each piece
  on one side of it.
* **Later prisms yield.** Draw a stalk before the fruit it carries, or the fruit's skin deletes the stalk and the fruit is out of reach.
* **A big leaf from many veins falls apart.** Rhubarb leaves drawn as seven veins with loose panels were rubble. A broad leaf wants one rib and rows that touch (`blade()`), or a few very large plates, as on the Banyan's roof.
* **Fat bodies stand back and hold hands.** Sea squirts too wide to stand near the crystal sit 24 to 29 units out, each joined to the middle by a low runner. No prism may be further than 12 units from its parent, so build long cores in steps of about 5.6.
* **Two or three big fruit beat six small ones.** Rambutan and durian were tangles at six and three fruit to a bough; at three and two, each half as big again, they read at once.
* **A thin wing needs a ridge.** Star fruit built from flat faces was a stack of tiles. One square bar along the outline of each wing, with a thin web behind it, gave five clean edges.
* **One arched stem, not two.** Solomon's seal with a second stem beside it was a thicket; alone, with half the leaves at a third more size, the bells under the arch read at once. A line with things hung from it needs empty space under it.
* **A single gesture carries a plain plant.** Garlic scapes are a bulb, a stem and a bud, but the full loop in the stem names them. Give a loop a little sideways drift (0.24 of a step) so it clears itself.
* **Staves make a body, small cubes make rubble.** A turnip, a cherry and an aubergine built with `lathe()` (8 to 12 staves a storey, 4 to 6 storeys) read at once. Romanesco built from 500 little knobs, and a five-ribbed cactus built from thin walls, did not: dropped. Fewer, larger, curved to one surface.
* **Hung fruit is measured from the ground up.** Add the fruit's length to the drop of its stem before choosing the node, or it ends up under the floor (y = -13).
* **Look in `Assets/_Prefabs/FloraAndFauna` before drawing**, not only in the `*_figures.py` files: Fiddlehead, Lotus and GiantKelp are older plants with their own code.
* **A pair of hooks opens before it closes.** Two arcs that turn inward from the start cross at the root and end up facing away. Start each heading outward by about 70 degrees and turn it slowly in, and the tips meet.
* **What lies in a cup goes three quarters of the way up.** Eggs at the true depth of a bird's nest fungus were never seen; raise the bed until a side view shows them.
* **Look past the figure list for doubles.** Some plants come from other tools: a Lotus was drawn here before anyone saw `LotusFlora.prefab`. Search
  `Assets/_Prefabs/FloraAndFauna` for every name the plant could have, first.
* **Then see it in the game.** `python3 Tools/Build/figure_in_game.py WhaleBones BlackHole:mass` grows a plant in Amoebius and
  photographs it from six sides, upright. Of ten figures seen this way on 2026-12-27, the best were one bold hole (cat in a moon, bear in a
  mountain), ribs and rings with sky between them, and one smooth skin (Klein bottle, volcano). Judge from within 316 units: further off
  the game swells prisms into dark blocks and a rib cage is a lump. So the outline alone must say what it is from afar.
* **A single root prism is a weak spot while the plant is young.** Ram it before the second ring stands and the plant dies. Charge waits 5
  seconds a ring, so there it happens most. Where a drawing allows it, let two or three prisms stand on the crystal.

## 10. Checklist for a new or reworked species

1. `/ecology`: restate which LOCKED invariants the change touches and confirm none is violated.
2. Growth order is connected from the crystal at every tick — **asserted**, with the
   rejected ordering as the negative control.
3. Every limb is aimed at a bond, stretched to it, and scales the spindle's CHILDREN.
4. The orientation field is combed — with the before/after angle measured.
5. Four elements: one anchor, two perturbations, Charge FITTED against `1.5 × leafSize`
   octahedra with a measured clearance and zero shielded overlaps.
6. Budgets stated: heart colliders, prism count, per-prism volume, and whether any cell's
   `PhaseThresholds` have to move.
7. Tool chain green: `measure --check`, `verify --self-test`, `author --check`,
   `author_lifeform_heart_sizes.py --check`, `author_flora_populations.py --check`.
8. Compile the new C# (a stub harness is enough — see the `asset-surgery` skill) and say
   plainly that nothing has been run in the editor, if it has not.
9. If a cell ADOPTS it, run §7.1: N configs not one, re-anchor the reference forest rather
   than letting the authored volume pair float, assert the density row divides evenly across
   the configs, and say who owns them.
10. Record the findings in `Docs/ECOSYSTEM.md` and the invariant in `CLAUDE.md` if the change
    is one — and check no parallel branch has claimed your section number.
