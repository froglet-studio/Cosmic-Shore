# Brood Rush and Broadside re-measure, 2026-12-14 (measure only, nothing re-tuned)

**Why.** Caleb asked for both arenas re-measured on the new Stoat. Tree: `claude/caleb-arena` ffc14444 (= bleeding-edge
dbd3c9b4: Stoat slingshot faster, shielded stone 40% size, Urchin rail rework; also Garrett's 2026-12-09 Brood Rush
scoring fix, where the books count only the nucleus and a team's super-shielded prisms there hold the claim).

## Brood Rush

Judge, Medium, 3 teams of 3, the 17-hull card, 60 fps, deal seeds 11-19 (5 rounds each), **90 matches**, 46-49 seats a
hull. Runs = deal seeds 11-13 / 14-16 / 17-19. Bar 0.90-1.10. Not re-run at 30 fps.

| hull | pooled index | runs | 2026-12-09 (60 fps) |
|---|---|---|---|
| Grizzly | 2.08 ± 0.11 **out** | 2.33 / 1.77 / 2.14 | 0.96 |
| Urchin | 1.58 ± 0.18 **out** | 1.52 / 1.71 / 1.52 | 0.72 |
| Honeyguide | 1.23 ± 0.09 **out** | 1.24 / 1.07 / 1.37 | 1.05 |
| Swordfish | 1.13 ± 0.12 **out** | 1.25 / 1.09 / 1.06 | 0.98 |
| Wrasse | 1.11 ± 0.11 **out** | 0.97 / 1.08 / 1.27 | 0.90 |
| Dolphin | 1.11 ± 0.06 **out** | 1.19 / 1.11 / 1.01 | 1.05 |
| Orca | 1.09 ± 0.06 | 0.97 / 1.27 / 1.02 | 0.83 |
| TigerMoth | 0.97 ± 0.10 | 0.94 / 1.09 / 0.87 | 1.23 |
| Rhino | 0.91 ± 0.06 | 0.94 / 0.95 / 0.85 | 0.97 |
| Sparrow | 0.90 ± 0.10 | 0.67 / 1.07 / 0.95 | 1.49 |
| Shrike | 0.89 ± 0.08 **out** | 0.88 / 0.79 / 1.01 | 0.99 |
| Scarab | 0.88 ± 0.05 **out** | 1.01 / 0.75 / 0.87 | 0.91 |
| Meerkat | 0.73 ± 0.06 **out** | 0.59 / 0.89 / 0.73 | 0.96 |
| Squirrel | 0.73 ± 0.06 **out** | 0.89 / 0.70 / 0.60 | 0.96 |
| Manta | 0.65 ± 0.06 **out** | 0.54 / 0.77 / 0.63 | 1.00 |
| Stoat | 0.59 ± 0.05 **out** | 0.64 / 0.58 / 0.57 | 0.93 |
| Thresher | 0.36 ± 0.04 **out** | 0.40 / 0.33 / 0.36 | 1.09 |
4 of 17 inside the bar (was 12). Every hull moved; the biggest: Grizzly 0.96 to 2.08, Urchin 0.72 to 1.58, Thresher
1.09 to 0.36, Stoat 0.93 to 0.59, Sparrow 1.49 to 0.90. Nearly all of this lands with the 12-09 scoring change (only
the nucleus counts now), plus the Urchin rework and the new Stoat. The Dec 9 numbers are no longer a baseline.

## Broadside

Judge, 4v4, timed 240 s, rest start, the six card hulls plus Orca and Grizzly, Thresher still out (its omni crystal
change has not landed). Plan seeds 1-3, **45 matches**. Bar 0.90-1.10.

| hull | pooled share | runs | 2026-12-10 |
|---|---|---|---|
| Stoat | 1.93 ± 0.10 **out** | 1.79 / 2.11 / 1.89 | 1.04 |
| Jacks | 1.07 ± 0.10 | 1.06 / 1.20 / 0.93 | 1.17 |
| Brittle Star | 1.04 ± 0.10 | 1.00 / 0.91 / 1.19 | 1.22 |
| Angler | 0.93 ± 0.08 | 1.05 / 0.82 / 0.93 | 1.03 |
| Scarab | 0.92 ± 0.06 | 0.97 / 0.86 / 0.91 | 0.83 |
| Orca | 0.85 ± 0.08 **out** | 0.82 / 0.83 / 0.90 | 1.03 |
| Meerkat | 0.67 ± 0.05 **out** | 0.69 / 0.72 / 0.61 | 0.97 |
| Grizzly | 0.60 ± 0.06 **out** | 0.62 / 0.55 / 0.63 | 0.72 |

The new Stoat scores nearly twice a fair share in every run. Shares are relative to the match, so its gain pushes
everyone else down; Meerkat, Orca and Grizzly fall below the bar mostly for that reason.

## Reading

- The Stoat swung both ways: far too strong in Broadside (Charge), too weak in Brood Rush (Mass-Space). It is Yash's
  lane and still being reworked.
- Brood Rush needs a playtest on the new scoring before any lever: the judge now says the Grizzly scores double and
  the Thresher a third, which a person should see in a real match first (playtests beat the judge).
- Nothing re-tuned. Not run in Unity, at L5 or at Legendary.
