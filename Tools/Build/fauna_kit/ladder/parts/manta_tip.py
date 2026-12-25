"""MantaTip: the star manta's wingtip: a short sector that closes to a point, set on the end of the tip's broad ray.

THE REAL ANIMAL: a manta's wingtips are pointed and swept back; the tip travels furthest on each stroke (from memory,
not looked up).
THE HYPERSEA'S: a sector as broad as parts/manta_vane.py (its HALF either side) from DT to DT + LT out from the
fan's root, so it starts exactly where the tip's broad ray stops (the colony sets its scale so DT lands on the ray's end), then its two
rims close to a point POINT further out: the diamond's corner.
"""
from manta_vane import HALF, sector

DT = 96.0
LT = 6.0           # a short square band, then the point
POINT = 40.0
PART = sector("MantaTip", DT, LT, HALF, veins=(0.4, 0.75), plates=(0.72, 0.86, 0.97), point=POINT, plate=(0.5, 1.2, 2.4),
              premise="The star manta's wingtip: a sector that closes to the diamond's point.",
              feel="It travels furthest on every stroke.", rear=LT + POINT)
