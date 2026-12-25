"""FlyingFishFan: a slimmer sector of the flying fish's fin-wing, behind the broad leading one (parts/flying_fish_wing.py,
whose `sector` builds both; the real animal and the HyperSea's reading are written there).

THE REAL ANIMAL: behind its longest leading rays a flying fish's pectoral fin fans back in shorter rays toward the body,
so the spread fin's trailing edge is a rounded, stepped arc (Davenport 1994, Rev. Fish Biol. Fish. 4:184; from memory,
not looked up).
THE HYPERSEA'S: 9 degrees either side of its spar, a ray and a rim either side; the colony sets two of them behind the
leading sector at shorter scales, so the fan steps in toward the tail.
"""
from flying_fish_wing import sector

HALF = 9.0         # this sector's half-angle, degrees
PART = sector("FlyingFishFan", HALF, rays=(0.5,), ray_plates=((0.42, 0.6, 0.78, 0.94),),
              premise="A trailing sector of the flying fish's fin-wing: shorter rays fanned behind the leading ones.",
              feel="Held rigid; it only trembles.")
