# The Thresher arcade lab

A headless judge for the three Thresher games that had none: Jackstraw (Charge), Haul (Mass) and Harvest (Space).
It flies the SHIPPED `ThresherChainSolver` and `ThresherChainLinks` with the SHIPPED dials (`ThresherConfig.asset`)
on a simple hull and applies `ThresherExecutor`'s contact rules. Written 2026-12-01 for Yash's fun pass.

```
py Tools/Build/thresher_arcade_lab/run.py [swing|haul|harvest|jackstraw]     (python3 on Linux)
```

No argument runs all four (about four minutes; Jackstraw is the slow one). Needs a dotnet SDK (8 or later). Works on
Windows and Linux, writes nothing into the repo. A READER tool: it prints tables and changes no asset.

| Scenario | What it flies | What it answered |
|---|---|---|
| `swing` | a hull holding a lap | the ball rides OUTSIDE the lap: 19-22 u with the Winch held, 105-133 u slack |
| `haul` | Mass Mode round a bale (the first field) and inside a hoop (`HaulField`) | 0 prisms stolen a bale; about 9 in 10 of a ring with the Winch held; 0 with it slack |
| `harvest` | the reaper's plan round one wheel sheaf, at the four AI levels | prisms destroyed a minute; the dive used to end before the ball reached the core |
| `jackstraw` | two hunters (and one against a pilot who only laps), with and without the run-out and the Magnet | strikes a minute; pure pursuit locks into a chase; the Magnet trades a strike every 2-3 s |

## What it is, and is not

- **The hull** is a set speed and the prefab's flat 120 deg/s turn, steered at a point the way `AIPilot` is handed
  one by a mode. It is not `AIPilot`: no throttle changes, no avoidance, no sling policy.
- **A prism** is a sphere of half its box diagonal; the ball adds its radius, a chain link the cut radius; the ball
  hits once per contact and is swept before the chain cuts; the hull breaks what it flies into.
- **Not flown:** the rope's tug on the ship, the Plant, the Windmill, the sticks in Jackstraw's heap, silence beyond
  a fixed 4 s, petals changing a pilot's level, a person.

A number from here is a first estimate to set a target from. A played match replaces it.

## Keeping it honest

The steering rules in `Lab.cs` are copies of the modes' own (`HaulHauler.LapPoint`, `HarvestReaper`'s mow, climb and
dive, `JackstrawHunter`'s run and run-out) and the numbers are the settings assets'. If a mode's AI changes, change
its copy here, or the lab judges an AI that no longer ships.

The Unity stubs are the chain harness's (`Tools/Build/thresher_chain_harness/Stubs.cs`); `Vector3.RotateTowards` was
added there on 2026-12-01 because the shipped solver now calls it.
