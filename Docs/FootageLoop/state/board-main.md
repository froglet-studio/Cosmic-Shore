# Footage loop board

Updated 2026-12-11T07:23Z. Best iteration: **006**.

## Score by iteration

| iteration | score | gates | judged | note |
|---|---|---|---|---|
| 000 | 54.1 | 2/16 | yes | baseline: the video as it is |
| 001 | void | 4/16 | no | E001 voided: cutter bug: the music-phase offset dropped the last gameplay shot (fixed in cut.py) |
| 002 | 61.3 | 4/16 | yes | E002 c_loudnorm -> kept |
| 003 | void | 4/16 | no | E003 voided: lever bug: best_first ignored the critic's per-shot scores and picked a 1.5 s shot that opens inside geometry (fixed: judged scores synced to the pool, opener must be long enough) |
| 004 | 64.3 | 6/16 | yes | E004 c_open_on_best -> kept |
| 005 | 64.4 | 8/16 | yes | E005 c_drop_empty -> rejected |
| 006 (best) | 63.9 | 8/16 | yes | E006 c_drop_empty_keep_elements -> kept |
| 007 | 64.0 | 7/16 | yes | E007 c_grade_pop -> rejected |
| 008 | 65.1 | 6/16 | yes | E010 s_real_slowmo -> rejected |

## Open problems (best iteration)

| criterion | gate | value | failing for | shots | next layer |
|---|---|---|---|---|---|
| escalation | yes | 0.19 | 7 (ongoing) |  | cut |
| j_teach | yes | 1 | 7 (ongoing) |  | shoot |
| j_pvp | yes | 1 | 7 (ongoing) |  | cut |
| j_destruction | yes | 1 | 7 (ongoing) |  | cut |
| j_premium | yes | 1 | 7 (ongoing) |  | cut |
| j_creation | yes | 1 | 7 (ongoing) |  | shoot |
| subject_size |  | 0.0493 | 9 (ongoing) | 7 | cut |
| j_depth_light |  | 1 | 7 (ongoing) |  | cut |
| j_ground |  | 1 | 1 |  | look |
| j_crowd |  | 1 | 7 (ongoing) |  | shoot |
| j_one_second | yes | 1.62 | 7 (ongoing) | 1, 7 | shoot |
| duration_slot | yes | 33.053 | 9 (ongoing) |  | cut |
| climax_hole |  | 0.2 | 6 (ongoing) |  | cut |
| cuts_on_beat |  | 0.5 | 3 (ongoing) |  | cut |
| end_card_share |  | 0.197 | 9 (ongoing) |  | cut |

## Experiments

| exp | lever | layer | verdict | score | blind B share | why |
|---|---|---|---|---|---|---|
| E001 | c_loudnorm v0 | cut | void |  ->  |  | cutter bug: the music-phase offset dropped the last gameplay shot (fixed in cut.py) |
| E002 | c_loudnorm v0 | cut | kept | 54.2 -> 61.5 | 0.5 | score 54.2 -> 61.5; up: loudness, true_peak |
| E003 | c_open_on_best v0 | cut | void |  ->  |  | lever bug: best_first ignored the critic's per-shot scores and picked a 1.5 s shot that opens inside geometry (fixed: judged scores synced to the pool, opener must be long enough) |
| E004 | c_open_on_best v0 | cut | kept | 61.5 -> 64.2 | 0.5 | score 61.5 -> 64.2; up: hook_motion, j_hook, first_cut_by_5s |
| E005 | c_drop_empty v0 | cut | rejected | 64.2 -> 63.6 | 0.8 | no gain (score 64.2 -> 63.6, targets unchanged) |
| E006 | c_drop_empty_keep_elements v0 | cut | kept | 64.2 -> 64.9 | 1.0 | score 64.2 -> 64.9; up: no_empty_space, j_one_second |
| E007 | c_grade_pop v0 | cut | rejected | 64.9 -> 64.9 | 0.0 | cheaper (guard): sharpness_guard: the picture kept 0.85 of the source's detail; crush_guard: clipped pixels x5.79 against the source |
| E008 | s_fill_frame v0 | shoot | awaiting-footage |  ->  |  | /mnt/project-files/footage-loop/experiments/E008/shoot-request.md |
| E009 | s_crowd v0 | shoot | rejected |  ->  |  | both takes (orbit 150 out, dark off) are full-screen trail shards and cell noise; no readable vessels (contact sheets, Gbox 2026-12-09) |
| E010 | s_real_slowmo v0 | shoot | rejected | 64.9 -> 65.1 | 0.0 | cheaper (blind comparison preferred the old frames 1-0): only the opener differs; the old opener (two vessels racing through a ring) reads as action, the new one is a beautiful-but-static plastic hull. Pairs 3-8 not inspected one by one: same shots as pairs 1-2 show, shifted |
| E011 | s_crowd v1 | shoot | rejected |  ->  |  | filmed as E009 v2 on Gbox 2026-12-09 (orbit 85 u, default sea): still trail shards, at most one small hull |
| E012 | s_crowd v2 | shoot | rejected |  ->  |  | staged formation held still and read as three specks at 70 u on a membrane wall (subject 0.005-0.007); the lead left the muster point within 4 s |
| E013 | s_shoot_on_latest v0 | shoot | rejected |  ->  |  | filmed on bleeding-edge 70bd81f7e8 (Gbox 2026-12-09): hulls still pale translucent glass and the membrane wallpaper still fills every background, same as the Nov 13 takes; current code has no newer look for the shoot to pick up. Close slowmo (e013b) subject 0.14-0.17 is the one shot that works |
| E014 | l_colour_set_sweep v0 | look | kept |  ->  |  | every non-Photic set repaints the HyperSea sky pale grey-blue (the colour trace gives nebula colours rim pigments at full brightness): that is the 'membrane wallpaper'. Photic keeps a deep purple-black nebula and trails pop. _CellOverlayStrength 0 removes the Voronoi net and darkens the ground; 'void' (black deep colour, no atmosphere) is cleanest. DoF f/2 @36 invisible; bloom 2 washes out; grade +15 contrast mild help. Garrett's equipped set is Blue-ringed Octopus (pale sky). Next: shoot on Photic + overlay 0.04; game-side: retune non-Photic sets' traced sky values (a new colour set or sky traced overrides). |

## What the loop has learned

- c_drop_empty: kept 0, rejected 1
- c_drop_empty_keep_elements: kept 1, rejected 0
- c_grade_pop: kept 0, rejected 1
- c_loudnorm: kept 1, rejected 0
- c_open_on_best: kept 1, rejected 0
- l_colour_set_sweep: kept 1, rejected 0
- s_crowd: kept 0, rejected 3
- s_real_slowmo: kept 0, rejected 1
- s_shoot_on_latest: kept 0, rejected 1

## Current recipe

```json
{
 "cut": {
  "loudnorm": {
   "I": -14,
   "TP": -1.5,
   "LRA": 11
  },
  "order": "best_first",
  "open_s": 3.9,
  "drop_empty_over": 0.45
 },
 "shoot": {},
 "look": {},
 "active": [
  {
   "id": "c_loudnorm",
   "variant": 0
  },
  {
   "id": "c_open_on_best",
   "variant": 0
  },
  {
   "id": "c_drop_empty_keep_elements",
   "variant": 0
  }
 ]
}
```
