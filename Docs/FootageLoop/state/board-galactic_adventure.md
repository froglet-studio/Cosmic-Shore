# Footage loop board

Updated 2026-12-15T14:55Z. Best iteration: **000**.

## Score by iteration

| iteration | score | gates | judged | note |
|---|---|---|---|---|
| 000 (best) | 20.0 | 6/26 | yes | first cut for 'A GALACTIC ADVENTURE' from /mnt/project-files/footage-loop |
| 002 | 33.7 | 8/26 | yes | E001 s_ark_voyage -> rejected |

## Open problems (best iteration)

| criterion | gate | value | failing for | shots | next layer |
|---|---|---|---|---|---|
| j_game_story | yes | 0 | 2 |  | new lever |
| sfx_mix | yes | 0.0 | 2 |  | cut |
| j_arc | yes | 0 | 2 |  | cut |
| b_promise | yes | 0 | 2 |  | new lever |
| j_reference | yes | 1 | 2 |  | new lever |
| b_voyage | yes | 0 | 2 |  | new lever |
| escalation | yes | 0.214 | 2 |  | cut |
| j_hook | yes | 1 | 2 |  | shoot |
| j_teach | yes | 1 | 2 |  | shoot |
| j_pvp | yes | 1 | 2 |  | cut |
| j_reference_points | yes | 1 | 0 |  | shoot |
| j_premium | yes | 1 | 2 |  | cut |
| j_impact | yes | 1 | 2 |  | cut |
| j_variety | yes | 1 | 0 |  | cut |
| j_one_second | yes | 1.25 | 2 | 1, 4, 5, 6, 7 | cut |
| j_ground |  | 1 | 0 |  | shoot |
| j_crowd |  | 1 | 2 |  | shoot |
| j_clean | yes | 1 | 0 |  | shoot |
| b_squad_roles | yes | 1 | 2 |  | new lever |
| hook_motion | yes | 0.684 | 2 |  | shoot |
| subject_size |  | 0.0509 | 2 | 6 | cut |
| j_volume |  | 1 | 2 |  | shoot |
| j_depth_light |  | 1 | 0 |  | cut |
| duration_slot | yes | 32.256 | 2 |  | cut |
| climax_hole |  | 0.2 | 0 |  | cut |
| j_text |  | 1 | 0 |  | cut |
| no_empty_space | yes | 0.167 | 0 | 4, 5 | cut |
| cuts_on_beat |  | 0.5 | 0 |  | cut |
| focal_continuity |  | 0.289 | 2 |  | cut |

## Experiments

| exp | lever | layer | verdict | score | blind B share | why |
|---|---|---|---|---|---|---|
| E001 | s_ark_voyage v0 | shoot | rejected | 20.0 -> 33.7 | 0.889 | a passing gate now fails: j_maneuver, j_destruction |

## What the loop has learned

- s_ark_voyage: kept 0, rejected 1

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
  "card_text": "A GALACTIC ADVENTURE"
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
