# Footage loop board

Updated 2026-12-14T13:30Z. Best iteration: **022**.

## Score by iteration

| iteration | score | gates | judged | note |
|---|---|---|---|---|
| 000 | 63.6 | 8/18 | yes | first cut for 'EVERY TRAIL TELLS A TALE' from /mnt/project-files/footage-loop/library |
| 001 | 67.4 | 9/18 | yes |  |
| 002 | 72.9 | 13/18 | yes | match action library + cast by critic score; 72.9; beats main-loop best 006 in blind A/B 5-4 frames and whole video |
| 003 | 69.9 | 10/18 | yes | E001 c_escalate -> rejected |
| 004 | void | 11/18 | yes | E002 voided: tool bug: the pool kept stale per-shot scores (only the best iteration fed it), so a shot the critic marked 1 twice was cast again; and casting capped the beat fit, so the one trail-impact shot fell out of the teach beat. Fixed in learn_shot_scores and cast_score's beat bonus. |
| 005 | - | 5/18 | no |  |
| 006 | void | 13/18 | yes | E003 voided: tool bug: the pool kept the elements a shot was tagged with, not what the critic saw in later cuts, so the cut dropped the only real PvP shot while believing a Squirrel shot covered PvP. Fixed: learn_shot_scores now also learns elements from every judged iteration. |
| 008 | 77.1 | 14/18 | yes | E004 s_stage_teach -> rejected |
| 009 | 78.6 | 13/18 | yes | E005 s_hook_stage -> rejected |
| 010 | - | 4/18 | no | void: a mistaken re-cut of rejected E005 (operator slip), never judged |
| 011 | 42.9 | 10/23 | yes | E006 s_stage_teach -> kept |
| 012 | 44.4 | 12/23 | yes | E007 c_title_card -> rejected |
| 013 | 43.5 | 10/23 | yes | E008 c_climax_stop -> rejected |
| 014 | 43.2 | 10/23 | yes | E009 c_title_card -> kept |
| 015 | - | 5/23 | no |  |
| 016 | 46.5 | 13/23 | yes | E010 s_audio_take -> rejected |
| 017 | 45.1 | 14/23 | yes | E011 s_stage_teach -> kept |
| 018 | void | 6/23 | no | E012 voided: tool bug: the SFX layer used audio from shots cut out of the old reel (its music), doubling the track; fixed with game_audio |
| 019 | 47.3 | 15/24 | yes | E013 c_sfx_layer -> kept |
| 020 | 43.1 | 11/24 | yes | E014 c_drop_empty -> rejected |
| 021 | - | 6/24 | no |  |
| 022 (best) | 53.4 | 18/24 | yes | E015 s_reference_frame -> kept |

## Open problems (best iteration)

| criterion | gate | value | failing for | shots | next layer |
|---|---|---|---|---|---|
| j_reference | yes | 1 | 9 (ongoing) |  | new lever |
| j_premium | yes | 1 | 9 (ongoing) |  | cut |
| j_arc | yes | 1 | 9 (ongoing) |  | cut |
| b_promise | yes | 1 | 17 (ongoing) |  | new lever |
| j_one_second | yes | 1.42 | 9 (ongoing) | 2, 3, 4, 8, 9, 10, 11 | shoot |
| subject_size |  | 0.0506 | 22 (ongoing) | 2, 3 | cut |
| j_volume |  | 1 | 9 (ongoing) |  | shoot |
| j_depth_light |  | 1 | 9 (ongoing) |  | cut |
| j_ground |  | 1 | 9 (ongoing) |  | look |
| climax_hole |  | 0.1 | 9 (ongoing) |  | cut |
| duration_slot | yes | 43.467 | 22 (ongoing) |  | cut |
| shot_length_range |  | 1.951 | 22 (ongoing) |  | cut |

## Experiments

| exp | lever | layer | verdict | score | blind B share | why |
|---|---|---|---|---|---|---|
| E001 | c_escalate v0 | cut | rejected | 72.9 -> 69.9 | 0.5 | a passing gate now fails: no_empty_space, j_teach, j_one_second |
| E002 | s_stage_teach v0 | shoot | void | 72.9 -> 70.6 | 0.5 | tool bug: the pool kept stale per-shot scores (only the best iteration fed it), so a shot the critic marked 1 twice was cast again; and casting capped the beat fit, so the one trail-impact shot fell out of the teach beat. Fixed in learn_shot_scores and cast_score's beat bonus. |
| E003 | s_stage_teach v0 | shoot | void | 72.9 -> 76.1 | 0.75 | tool bug: the pool kept the elements a shot was tagged with, not what the critic saw in later cuts, so the cut dropped the only real PvP shot while believing a Squirrel shot covered PvP. Fixed: learn_shot_scores now also learns elements from every judged iteration. |
| E004 | s_stage_teach v0 | shoot | rejected | 72.9 -> 77.1 | 0.5 | a passing gate now fails: hook_motion |
| E005 | s_hook_stage v0 | shoot | rejected | 72.9 -> 78.6 | 0.778 | a passing gate now fails: j_teach |
| E006 | s_stage_teach v0 | shoot | kept | 72.9 -> 83.5 | 0.625 | score 72.9 -> 83.5; up: j_hook, b_trail_is_the_game, b_promise |
| E007 | c_title_card v0 | cut | rejected | 42.9 -> 44.4 | 0.2 | cheaper (blind comparison preferred the old frames 4-1): Y keeps bigger subjects (a close hull, a squad through a ring); X has the better end card (logo) but smaller subjects in the middle. Neither is near a shipped trailer. I had judged X's frames, so I could tell the sides apart. |
| E008 | c_climax_stop v0 | cut | rejected | 42.9 -> 43.5 | 0.0 | cheaper (blind comparison preferred the old frames 1-0): the same shots; the only change is a pale frozen last frame, which reads weaker, not stronger. Not blind: the shots were identical. |
| E009 | c_title_card v1 | cut | kept | 42.9 -> 43.2 | 0.5 | score 42.9 -> 43.2; up: j_text |
| E010 | s_audio_take v0 | shoot | rejected | 43.2 -> 46.5 | 0.8 | a passing gate now fails: no_empty_space |
| E011 | s_stage_teach v0 | shoot | kept | 43.2 -> 45.1 | 0.75 | score 43.2 -> 45.1; up: j_teach, j_pvp |
| E012 | c_sfx_layer v0 | cut | void |  ->  |  | tool bug: the SFX layer used audio from shots cut out of the old reel (its music), doubling the track; fixed with game_audio |
| E013 | c_sfx_layer v0 | cut | kept | 45.1 -> 48.6 | 0.5 | score 45.1 -> 48.6; up: sfx_mix |
| E014 | c_drop_empty v0 | cut | rejected | 47.3 -> 43.1 | 0.4 | cheaper (blind comparison preferred the old frames 3-2): Y shows the trail steal by 4 s; X spends 4-14 s on three tiny skimmers on the hex overlay and ends on specks in a void. |
| E015 | s_reference_frame v0 | shoot | kept | 47.3 -> 53.4 | 1.0 | score 47.3 -> 53.4; up: j_reference_points, j_one_second |

## What the loop has learned

- c_climax_stop: kept 0, rejected 1
- c_drop_empty: kept 0, rejected 1
- c_escalate: kept 0, rejected 1
- c_sfx_layer: kept 1, rejected 0
- c_title_card: kept 1, rejected 1
- s_audio_take: kept 0, rejected 1
- s_hook_stage: kept 0, rejected 1
- s_reference_frame: kept 1, rejected 0
- s_stage_teach: kept 2, rejected 1

## Current recipe

```json
{
 "cut": {
  "loudnorm": {
   "I": -14,
   "TP": -1.5,
   "LRA": 11
  },
  "order": "beats",
  "open_s": 3.9,
  "drop_empty_over": 0.45,
  "card_text": "EVERY TRAIL TELLS A TALE",
  "card_logo": true,
  "sfx": true,
  "sfx_gain": 1.0
 },
 "shoot": {
  "script": [
   "arcade Shatterplane 4 2 Squirrel",
   "shields off",
   "sky _CellOverlayStrength 0",
   "hud off",
   "sec 8",
   "chase local 18 4 0",
   "slowmo 2",
   "record {name} 720",
   "menu"
  ],
  "director": "camera on the hull's root with world-up kept (no roll, no gun-seat or turret transform); fly the subject past fixed mass (prism walls, shard clouds, crystals) inside 5-20 u so the static things stream by; reject a take where nothing still is in frame"
 },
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
  },
  {
   "id": "c_title_card",
   "variant": 1
  },
  {
   "id": "s_stage_teach",
   "variant": 0
  },
  {
   "id": "c_sfx_layer",
   "variant": 0
  },
  {
   "id": "s_reference_frame",
   "variant": 0
  }
 ]
}
```
