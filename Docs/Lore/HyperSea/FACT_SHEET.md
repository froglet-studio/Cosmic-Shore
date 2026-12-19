<!-- Snapshot of the Claude Doc **HyperSea Fact Sheet** (https://claude.ai/artifact/8bvB2BA3AoUWmkt89wwGB2), revision 8, exported 2026-12-11 as markdown. The doc stays the live source. Index: README.md beside this file. -->

# HyperSea Fact Sheet

Nov 1, 2026 · @Garrett Milliron

One consistent set of lore and physics anchors for the HyperSea. Every number is tagged: **\[S\]** taken from a source (Notion or the repo, named), **\[D\]** derived here from sourced numbers, **\[A\]** an assumption made here that needs a yes or no.

## The one anchor that ties lore to the game

- **A cell is 20 light years across** \[S: Notion, The Hypersea Design Document; Outline Document\].
- **A cell's membrane radius in the game is 1,200 units, so a cell is 2,400 units across** \[S: repo, the menu cell and Barren cell, `Docs/ECOSYSTEM.md` §5 table, `Docs/VESSEL_VISION.md`\]. Skim Race stretches its membrane to 3,000; that is a mode exception, not the canon cell.
- Therefore **1 Unity unit = 1/120 light year = 0.00833 ly ≈ 527 AU** \[D\].
- The traveller's own perception is a separate scale, **k ≈ 8.4 × 10^7**, set so interstitial hydrogen looks like water (see How compressed the HyperSea is). In that perception one Unity unit is 936 km, so the game is drawn like a chart, not the pilot's eye \[D\].

Everything below follows from those lines.

## The galaxy

| Fact | Value | Tag |
| --- | --- | --- |
| Galaxy diameter | 100,000 ly | \[S\] Notion Timelines chart ("80 hours, 100,000 light years"); real Milky Way stellar disk |
| Galaxy thickness | 1,000 ly | \[S\] Notion Timelines ("MW thickness 1000 LY"); matches the real thin disk |
| Cells across the galaxy | 5,000 | \[D\] 100,000 / 20 |
| Cells thick | 50 | \[D\] 1,000 / 20 |
| Total cells | about 1.9 billion | \[D\] disk volume 7.85 × 10^12 ly³ over a cell's 4,189 ly³, cells packed like foam (Notion: "foam-like cell sizing"). Packed as hard spheres it would be 1.4 billion |
| Perceived galaxy size | 75 AU across, 0.75 AU thick, to a traveller; 12,000 km by 120 km if a game unit were a metre | \[D\] **the traveller's view is about the size of our solar system out to the Kuiper belt** |
| Stars per cell | about 17 near Sol, about 34 at Notion's 5 ly spacing, 50 to 200 galaxy average | \[D\] real local density 0.004 stars/ly³; Notion Timelines "average star spacing 5 light year"; 100 to 400 billion stars over 1.9 billion cells |
| Average cell spacing | 20 ly | \[S\] Notion Timelines (cells touch, so spacing equals diameter) |
| Cell parts in game | nucleus radius 392 u (6.5 ly across), membrane radius 1,200 u | \[S\] repo `Docs/ECOSYSTEM.md` §5, `ArkReverse.md` |
| Tumult to Sol | 20 hours of Ark travel, about 24,000 ly | \[S\] Notion Timelines chart (hours); \[D\] distance |
| Sol to the galaxy's edge | 15 hours, about 18,000 ly | \[S\] chart; \[D\] distance |

## Speeds

The Ark's lore speed comes from the Outline Document: **"a 100 lightyear journey becomes a 5 minute trip"** \[S\]. Notion Timelines says the same thing in three ways: a 20 ly cell in 1 minute, 1,000 ly of thickness in 50 minutes, 100,000 ly in about 80 hours \[S\].

| Who | Game speed | Light years per minute | Times light speed | Crosses a cell in | 100 ly in | Tag |
| --- | --- | --- | --- | --- | --- | --- |
| Ark, voyage average | 40 u/s | 20 | 10.5 million c (3.15 × 10^15 m/s) | 60 s | 5 min | \[S\] lore; \[D\] game units |
| Ark inside a cell | 18 u/s | 9 | 4.7 million c | 133 s | 11 min | \[S\] `Wander_WithArk.asset` arkSpeed 18 |
| Ark cruising between cells | 72 u/s | 36 | 19 million c | 33 s | 2.8 min | \[S\] arkCruiseSpeedFactor 4 |
| Manta cruise | 180 u/s | 90 | 47 million c | 13 s | 67 s | \[S\] Manta prefab DefaultThrottleScaler 180 (`Docs/SPEED_TUNNEL.md` fleet table) |
| Manta full speed (boosted) | 720 u/s | 360 | 190 million c | 3.3 s | 17 s | \[S\] same table, boost ×4 |
| Light | 0.0000038 u/s | 1/525,960 | 1 | 20 years | 100 years | \[D\] |

- The game's Ark already averages the lore speed: the 40 u/s voyage average is met when about a quarter of the distance is flown at the in-cell 18 u/s and the rest at the 72 u/s cruise \[D\].
- **The Manta at full speed is 18 times the Ark's average** and covers the Ark's whole 5-minute voyage in 17 seconds \[D\]. Its Ark leash is "S-tier = 4 cell diameters" \[S: Notion, Class - Manta\], so 80 ly, which it crosses in about 13 seconds flat out \[D\].
- **Light moves at 3.6 m/s in the traveller's view (3.8 micrometres per second in game units)** \[D\]. This is why "entire star systems become undetectable without etherion based technology" \[S: Hypersea Design Document\]: nothing can be seen by light here, only by etherion.
- The voyage chart artifact uses 2 minutes per cell \[S: the HyperSea Charts page, marked "invented for this page"\]. Canon is 1 minute per cell; the chart should move to 1 minute or to 60 s × the lane's real cell count.

## Sizes, in game units and in real space

| Thing | Game size | Real size | Tag |
| --- | --- | --- | --- |
| One Unity unit | 1 u | 0.0083 ly, 527 AU | \[D\] |
| Cell | 2,400 u | 20 ly | \[S\] both |
| Nucleus | 784 u across | 6.5 ly | \[S\] game; \[D\] ly |
| Omnicrystal | about 7.5 u across, always one size | about 0.06 ly, about 4,000 AU | \[S\] `Docs/Studios/OMNI_SHEPARD_LAB.md` (omni body world size 7.5 u, `Crystal.prefab` root scale 10); one size: Garrett, 2026-10-28 in `ArkReverse.md`; \[D\] real size |
| Manta | 3.95 u wide, 2.3 u long | 0.033 ly, about 2,100 AU wide | \[S\] `Docs/VesselModels/Manta.md`; \[D\] |
| The Sun | 0.000018 u (18 micrometres) | 1.39 million km | \[D\] about the size of a biological cell |
| The Earth | 0.16 micrometres | 12,742 km | \[D\] about the size of a bacterium |
| Neptune's orbit | 0.11 u (11 cm) | 60 AU across | \[D\] |
| The heliosphere | 0.46 u | about 240 AU across | \[D\] a Manta is about 9 heliospheres wide |
| The Oort cloud | 240 u | about 2 ly across | \[D\] a tenth of a cell |

So a whole solar system fits inside a vessel's skimmer, and an omnicrystal is about the size of the Oort cloud's inner edge. Arks and vessels pass through star systems without noticing them, which fits the Notion line that star systems are undetectable without etherion technology.

## How compressed the HyperSea is

**The HyperSea is compressed by k ≈ 8.4 × 10^7, the factor at which interstitial hydrogen looks exactly as dense as water.** The rule is Garrett's (2026-11-01): beings and ships infused with etherions expand into a gaseous crystal as they climb out of a gravity well, and shrink again as they fall into the well at their destination. They do not feel themselves grow. They see the universe shrink into a squeezed sponge, which re-expands when they arrive. Nothing happens to the hydrogen. Its liquid density is how a traveller perceives the sheer amount of it they move through at these speeds \[S\].

```latex
\rho_{\text{perceived}} = n \, m_H \, k^3 \qquad k = \left( \frac{1\ \text{g/cm}^3}{n \, m_H} \right)^{1/3}
```

| Measure | Value | Tag |
| --- | --- | --- |
| Linear compression in open HyperSea | k = 8.4 × 10^7, for the disk-average 1 hydrogen atom per cm³ (7.5 × 10^7 if helium counts too) | \[D\] |
| Volume compression | 6.0 × 10^23 | \[D\] |
| One perceived metre | 84,000 km of real space, 0.56 AU | \[D\] |
| Time | not compressed: a minute is a minute | \[A\] Notion travel times are in ordinary minutes and hours |
| Near a gravity well | k falls back toward 1 at the surface of a world. The warp field (`Docs/WARP_FIELD.md`) is how the game can show this, since every length the pilot sees scales together | \[S\] Garrett; the law of how fast k changes with depth is not set yet |

## What a traveller sees

**At this compression the whole galaxy looks about the size of our solar system out to the Kuiper belt, and light moves at a jog.**

| Thing | Real | Perceived in open HyperSea | Tag |
| --- | --- | --- | --- |
| A cell | 20 ly | 2.25 million km, about 6 Earth-Moon distances | \[D\] |
| The galaxy | 100,000 × 1,000 ly | 75 AU across, 0.75 AU thick | \[D\] |
| The Sun | 1.39 million km | 16.5 m, a boulder | \[D\] |
| The Earth | 12,742 km | 15 cm, a grapefruit | \[D\] |
| Earth's orbit | 1 AU from the Sun | 1.8 km from the Sun | \[D\] |
| Neptune's orbit | 60 AU across | 107 km across | \[D\] |
| The Oort cloud | about 2 ly across | 225,000 km | \[D\] |
| Light | 300,000 km/s | 3.6 m/s, a jog | \[D\] |
| Ark, voyage average | 20 ly/min | 37,000 km/s, still 10.5 million times light | \[D\] |
| Manta at full speed | 360 ly/min | 674,000 km/s | \[D\] |
| Gas in one cell | about 3 solar masses of hydrogen and helium | a sphere of water 2.25 million km wide | \[D\] |

The ratio to light is the same in every frame, so the Ark is always about 10 million times faster than light. Seeing by light is useless at these speeds, which fits the Notion line that star systems are undetectable without etherion technology.

## The water is regional

**Interstitial gas is not even, so the sea a traveller feels changes from spray to something heavier than gold.** One k means the perceived density in g/cm³ equals the real atoms per cm³ \[D\]. Real densities are standard astronomy values \[S: general astrophysics, not Froglet sources\].

| Region | Real gas, atoms/cm³ | Perceived, g/cm³ | Feels like |
| --- | --- | --- | --- |
| Hot bubbles (Sol sits in one, the Local Bubble) | 0.005 to 0.05 | 0.005 to 0.05 | spray and foam, as light as fresh snow |
| Warm medium | 0.2 to 0.5 | 0.2 to 0.5 | a froth, half as dense as water |
| Disk average | 1 | 1.0 | water |
| Cold clouds | 20 to 50 | 20 to 50 | heavier than molten gold |
| Molecular clouds | 100 to 10,000 and more | 100 to 10,000 | denser than any material, a reef the Ark must route around |

This is a natural base for the regional work later: Sol's neighbourhood is thin spray, and dense clouds are reefs and walls.

## Black holes

**The largest is Sagittarius A\* at the centre: 4.3 million suns, with an event horizon 25 million km (0.17 AU) across, about 18 Suns side by side.** Every other black hole in the galaxy is tiny by comparison. Figures are standard astronomy \[S: general astrophysics, not Froglet sources\]; sizes are \[D\] from the Schwarzschild radius, 2.95 km per solar mass.

| Black hole | Mass (suns) | Horizon across | Traveller's view (k = 8.4 × 10^7) | Game units |
| --- | --- | --- | --- | --- |
| Sgr A\*, galactic centre | 4.3 million | 25 million km | 300 m | 0.0003 u |
| Omega Centauri, best intermediate-mass candidate | at least 8,200 | 48,000 km | 0.6 m |  |
| Gaia BH3, largest stellar black hole known | 33 | 195 km | 2 mm |  |
| Cygnus X-1 | 21 | 124 km | 1.5 mm |  |

- Black holes born from single stars stop at about 50 suns, because heavier stars blow themselves apart (pair instability) instead of collapsing. To a traveller every one of them is a speck, smaller than the 16.5 m Sun.
- Sgr A\* dominates the stars around it out to about 6 ly, so its reach is about one cell. In the traveller's view it is a 300 m pit at the heart of a cell 2.25 million km wide, and it grows as the traveller shrinks on the way down.
- The game's black holes (the Stoat's attractor wormholes, `Docs/BLACK_HOLE.md`) are a separate gameplay system and are not tied to these sizes.

## The rings of cells around the centre

**The real galactic centre already arranges itself in rings, and each ring changes the HyperSea in a different way: shear, reefs, crowding and contraction.** Real structure is \[S: general astrophysics\]; perceived densities use one k, so g/cm³ equals hydrogen atoms per cm³ \[D\]; the HyperSea readings are \[A\] proposals.

| Ring, outward from Sgr A\* | Distance | What is really there | Perceived sea | Orbit around the centre |
| --- | --- | --- | --- | --- |
| The central cell | 0 to 10 ly | Sgr A\*, the S-stars (S2 passes it at 7,650 km/s), the minispiral of infalling gas streams in a thinner hot cavity, and the core of the nuclear star cluster: millions of stars where Sol's neighbourhood has about 20 per cell | streams of 1,000 to 100,000 g/cm³ through a cavity of 10 to 1,000 | about 86,000 years at 5 ly |
| Ring 1 | 10 to 30 ly | The circumnuclear disk: a ring of molecular clumps 5 to 23 ly from the centre, 10,000 to 10 million atoms per cm³ | a solid reef ring, the wall around the Heart | about 200,000 to 370,000 years |
| Rings 2 to about 30 | 30 to about 650 ly | The Central Molecular Zone: the densest gas in the galaxy, only 100 to 160 ly thick (5 to 8 cells instead of 50), with clouds like Sgr B2 up to 10 million per cm³ | reef country, with lanes only through gaps | about 3.4 million years at 300 ly |
| Beyond | out to about 15,000 ly | The galactic bar, then the spiral arms | water and froth again |  |

What that does to the cells:

1. **Shear: the inner cells are arcs, not spheres.** Cells orbit the centre, and near it the inner edge of a cell orbits several times faster than its outer edge. Over a few hundred thousand years that stretches any cell in rings 0 to 2 into an arc along its orbit. So around the Heart the cells are banded rings rather than a foam \[A\]. Orbits take 10^5 to 10^6 years, so in play the rings are fixed geometry, not something that turns during a voyage.
2. **Reefs: the centre is walled in.** The circumnuclear disk is a reef ring one cell out, and the Central Molecular Zone is a reef plateau out to about 650 ly. Reaching the Heart means finding gaps between clumps, which is why the voyage chart treats it as I4 water \[A\].
3. **Contraction: travel slows on the way in.** Travellers shrink as they descend a gravity well. A pilot keeps their own speed in their own frame, so their real speed drops with k, and cells near the centre take longer to cross than the 1 minute elsewhere \[A\]. The sea also reads thinner as k falls, which partly offsets the reefs. The size of both effects waits on the open law for how k changes with well depth.
4. **Time runs normally.** Gravitational time dilation from Sgr A\* is about one part in 10 million even at the cell's edge, and matters only within a few hundred AU of the horizon. That's far inside the 300 m pit.
5. **Crowding: the richest cells.** The central cell holds millions of stars and the galaxy's densest gas. If cells grow around omnicrystallization, the centre is the richest and most contested water in the galaxy \[A\].

Proposal \[A\]: the central cell's nucleus *is* Sgr A\*. Its 6-ly reach is about the size of a cell's nucleus (6.5 ly), the circumnuclear disk is its membrane, and the Central Molecular Zone is the reef around it.

## The game's scale

**The game draws a cell 2,400 units across, so in the traveller's perception one Unity unit is 936 km** \[D\]. At that scale a Manta (3.95 u) would be 3,700 km wide against its cell. So the game is drawn like a sea chart, not the pilot's eye: cells, crystals and lifeforms are drawn at gameplay size, and vessels are drawn about a million times larger than a pilot would see them against the cell. The game-unit columns above stay exact; only the claim that a unit is a metre is dropped.

## Assumptions to confirm

1. **The game is drawn like a chart.** A Unity unit is 1/120 ly in the game and 936 km in the traveller's view, so vessels are drawn about a million times larger than a pilot would see them against a cell.
2. **The galaxy is 100,000 × 1,000 ly** (Notion's numbers). The real Milky Way's disk is 100,000 to 120,000 ly and its gas layer is thinner than its stars, so this is a fair round figure.
3. **Cells fill the disk like foam**, with no gaps, and all are 20 ly. The Hypersea Design Document notes smaller cells along etherion rivers and larger ones in sparse regions; that is a later regional layer.
4. **Time is not compressed.**

## Sources

- Notion: The Hypersea Design Document; Lore / Timelines (the Caddis travel-time table and the "Cosmic Length scales" chart); Lore / Open Questions / Outline Document ("a 100 lightyear journey becomes a 5 minute trip"); Cosmic Shore Initial Onboarding ("compressed to the density of a liquid"); Class - Manta (Ark range 4 cell diameters); Ark Design Document (speed from mass); Omnicrystals lexicon entry.
- Repo (bleeding-edge, 62a2f68e): `Docs/ECOSYSTEM.md` §5 (membrane 1,200, nucleus 392); `Docs/SPEED_TUNNEL.md` §3 (Manta 180 / 720); `Docs/VesselModels/Manta.md` (hull 3.95 u); `Docs/VesselModels/ArkReverse.md` (the omni crystal is one size); `Docs/Studios/OMNI_SHEPARD_LAB.md` (omni 7.5 u); `Assets/_SO_Assets/Toys/Wander_WithArk.asset` (Ark 18 u/s, cruise ×4); `Docs/Voyages/VOYAGES.md` (2 to 5 minutes per lane).
- Not found anywhere: an explicit compression factor, a hydrogen-density calculation, an omnicrystal size in light years, or a Manta speed in light years. All of those are derived above.

## Later, not started

Regional differences (pirate territory, kaiju sightings, etherion rivers with smaller cells) and how players see the paths come next, on top of these anchors.
