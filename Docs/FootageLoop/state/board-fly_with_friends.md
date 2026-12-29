# Footage loop board

Updated 2026-12-14T07:16Z. Best iteration: **002**.

## Score by iteration

| iteration | score | gates | judged | note |
|---|---|---|---|---|
| 000 | 84.4 | 16/18 | yes | first cut for 'FLY WITH YOUR FRIENDS' from /mnt/project-files/footage-loop/tl-trail_tale |
| 001 | void | 6/18 | no | E001 voided: tool bug: the copied pool kept footage the base loop had rejected (experiment ids are per loop), so one shot was cast three times. Fixed in cmd_brief and sync_judged. |
| 002 (best) | 41.7 | 11/24 | yes | E002 s_crowd -> kept |
| 003 | 40.5 | 10/24 | yes | E003 s_crowd -> rejected |

## Open problems (best iteration)

| criterion | gate | value | failing for | shots | next layer |
|---|---|---|---|---|---|
| j_pvp | yes | 1 | 2 |  | cut |
| sfx_mix | yes | 0.0 | 2 |  | cut |
| j_reference | yes | 1 | 2 |  | new lever |
| j_teach | yes | 1 | 3 (ongoing) |  | new lever |
| j_reference_points | yes | 1 | 2 |  | shoot |
| j_premium | yes | 1 | 2 |  | cut |
| j_arc | yes | 1 | 2 |  | cut |
| j_impact | yes | 1 | 2 |  | cut |
| b_promise | yes | 1 | 2 |  | new lever |
| j_one_second | yes | 1.25 | 2 | 1, 2, 3, 4, 5, 7, 8, 10 | cut |
| j_creation | yes | 1 | 2 |  | new lever |
| j_variety | yes | 1 | 2 |  | cut |
| j_volume |  | 1 | 2 |  | shoot |
| j_depth_light |  | 1 | 2 |  | cut |
| j_ground |  | 1 | 2 |  | shoot |
| subject_size |  | 0.0534 | 4 (ongoing) | 11 | cut |
| climax_hole |  | 0.2 | 4 (ongoing) |  | cut |
| j_text |  | 1 | 2 |  | cut |
| escalation | yes | -0.252 | 4 (ongoing) |  | cut |
| shot_length_range |  | 1.952 | 4 (ongoing) |  | cut |
| cuts_on_beat |  | 0.583 | 0 |  | cut |

## Experiments

| exp | lever | layer | verdict | score | blind B share | why |
|---|---|---|---|---|---|---|
| E001 | s_crowd v0 | shoot | void |  ->  |  | tool bug: the copied pool kept footage the base loop had rejected (experiment ids are per loop), so one shot was cast three times. Fixed in cmd_brief and sync_judged. |
| E002 | s_crowd v0 | shoot | kept | 84.4 -> 84.9 | 0.6 | score 84.4 -> 84.9; up: overall |
| E003 | s_crowd v1 | shoot | rejected | 41.7 -> 40.5 | 0.8 | a passing gate now fails: hook_motion |

## What the loop has learned

- s_crowd: kept 1, rejected 1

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
  "card_text": "FLY WITH YOUR FRIENDS"
 },
 "shoot": {
  "script": [
   "menu",
   "hud off",
   "dark off",
   "spawn vessel all 8",
   "autopilot on",
   "sec 8",
   "orbit fleet 150 45 5",
   "slowmo 2",
   "record {name} 900",
   "menu"
  ],
  "director": "6+ AI vessels of several classes, very wide slow orbit"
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
   "id": "s_stage_teach",
   "variant": 0
  },
  {
   "id": "s_crowd",
   "variant": 0
  }
 ]
}
```
