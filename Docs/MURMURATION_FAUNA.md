# Murmuration fauna: lab flock rules on real creatures

Garrett approved four behaviours from the lab on 2026-12-13 (the "Unshipped flora and fauna" triage) and asked to get
them into the game. This is how they are in it.

## What a flock is

Every creature whose species data is one `MurmurationDataSO` (a `LightFaunaDataSO` plus a flock rule) flies as ONE
flock. The data is bound through a lifeform config's `SpeciesDataOverride`, so any `LightFauna` body flies a rule with
no prefab or class of its own.

| Flock | Rule (`MurmurationRule`) | Body | Reacts to vessels | Lab source |
|---|---|---|---|---|
| Spindle Swifts | twin counter-rotating vortices that trade birds through the waist | Swift | no | `Tools/Build/murmuration_lab/species/spindle-swifts` |
| Kite Tail | a dense head chasing a lure, a tail replaying the head's path | Dragonfly | no | `.../kite-tail` |
| Hourglass Swarm | parts into two lobes round a vessel's path, re-merges | Tern | yes | `.../hourglass-swarm` |
| Flashburst | a tight ball that bursts from a vessel and snaps back | QuadFish | yes | `Tools/Build/schooling_lab` flashburst-sardine |

## Code

- `Assets/_Scripts/Controller/Environment/FloraAndFauna/Murmuration/MurmurationCore.cs`: the rules, pure C# in the lab's
  units, ported line for line from each `species.py` (`MurmurationParams.Lab` holds the approved numbers).
- `MurmurationFlock.cs`: the Unity glue. A member asks for its velocity in `LightFauna.Update`; the first ask in a frame
  steps the flock. The sim frame is the flock's roost (where it gathered), which drifts slowly round the cell. Vessels
  are sensed with one overlap a step (Hourglass and Flashburst only).
- `MurmurationDataSO.cs`: the rule, `unitScale` (world units per lab unit), roost drift, agility, `forageBelow` (a member
  this hungry leaves the flock to eat on its own steering and rejoins), `reactsToVessels`.
- Feeding, a rider, a leash and the wither keep their own motion; the flock never spawns, feeds or kills.

## Tools

- `bash Tools/Build/murmuration_harness/run.sh` flies the shipped core at the game's flock size (24) against each card's
  signature. `--frames <dir>` + `render.py` draws GIFs; `--dump-params params.json` writes the numbers the assets carry.
- `python3 Tools/Build/author_murmuration_cell.py [--check]` writes the data assets, the Murmurations cell (four
  alpine flora as food, six of each element per flock) and its Cell Selector entry.

## Changes from the lab, and open points

- Game flocks are 24, not 300. Spindle Swifts drop cohesion and widen separation so 12 birds spread round each wheel.
- Hourglass merges harder than the lab (the card's own next step); it still splits fully (neck 0) under threat rather
  than leaving a thin neck.
- Flashburst adds the flash itself (a burst outward that re-arms once the vessel leaves) and a pull home to the ball's
  centre; the school lab only had a 1/d^2 flee.
- The Swift got a Charge form (a hooked scythe per blade) to pass the port gate; its other forms have no anatomy of their
  own yet, and the silhouette check calls Time/Mass/Space close to the Krill and to each other.
- Not run in the Unity editor yet (Docs/UNITY_VERIFICATION_CHECKLIST.md).
