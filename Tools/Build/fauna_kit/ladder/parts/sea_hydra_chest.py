"""SeaHydraChest: the front of the Ruby Hydra's massive trunk, the broad shoulder the five necks erupt from.

THE REAL ANIMAL: none (a creature of story). THE HYPERSEA'S: the trunk is deepest at its front, a rounded shoulder as
tall as five necks side by side (y, the icon plane), so the necks fan out of it like fingers out of a palm.
"""
from sea_hydra_body import trunk

L = 40.0
DEEP = [(0.8, 2.6), (22.0, 1.6), (33.0, -5.0), (36.0, -16.0), (36.0, -28.0), (35.0, -L)]
WIDE = [(0.8, 2.2), (14.0, 1.2), (21.0, -5.0), (24.0, -16.0), (25.0, -28.0), (25.5, -L)]
PART = trunk("SeaHydraChest", L, DEEP, WIDE, ([0.74, 0.9], [0.45, 0.62], [0.55], [0.55]), 6.0,
             "The front of the hydra's trunk: a deep shoulder the five necks erupt from.", "A great heart that five heads answer to.")
