"""SeaHydraHips: the rear of the Ruby Hydra's massive trunk, narrowing fast into the long tail.

THE REAL ANIMAL: none (a creature of story). THE HYPERSEA'S: deep at its front, it tapers to the tail's width, so the
egg of the trunk runs on into the tail with no waist.
"""
from sea_hydra_body import trunk

L = 40.0
DEEP = [(0.8, 2.6), (26.0, 2.0), (35.0, -1.0), (35.0, -10.0), (28.0, -22.0), (17.0, -32.0), (10.5, -L)]
WIDE = [(0.8, 2.2), (17.0, 1.8), (24.0, -1.0), (24.5, -10.0), (20.0, -22.0), (13.0, -32.0), (9.0, -L)]
PART = trunk("SeaHydraHips", L, DEEP, WIDE, ([0.5, 0.7], [0.45, 0.65], [0.58], [0.58]), 8.0,
             "The rear of the hydra's trunk, narrowing into its long tail.", "The tail's root, where the drive begins.")
