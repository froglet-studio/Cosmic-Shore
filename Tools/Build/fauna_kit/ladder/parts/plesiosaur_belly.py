"""PlesiosaurBelly: the widest reach of the plesiosaur's broad teardrop body, a basket of staves, skinned.

THE REAL ANIMAL: between its girdles a plesiosaur's trunk was a stiff, wide box, the belly braced by a basket of
gastralia (belly ribs) so the four flippers had a rigid frame to pull against (from memory, not looked up).
THE HYPERSEA'S: broad in the icon plane and slim across it (an oval barrel of eight staves), with flush plates down its
two broad flanks; nested deep in the reach ahead so the body reads as one teardrop, never as rings.
"""
from _env import K, member, staves, skin

N = 2
L = 36.0
NEST = 7.0
prisms, membranes = [], []
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -12.0], [0, 0, -24.0], [0, 0, -L]], girth=(1.0, 0.9), design="core", step=3.0,
               sway={"dir": [0, 1, 0], "amp": 0.3, "waves": 0.3})
WIDE = [(0.8, 2.4), (14.0, 1.4), (30.0, -4.0), (33.5, -12.0), (34.0, -24.0), (33.0, -L)]
SLIM = [(0.8, 2.0), (8.0, 1.0), (14.0, -4.0), (15.8, -14.0), (16.0, -26.0), (15.6, -L)]
DIAG = [(0.8, 1.8), (10.0, 0.8), (20.0, -4.0), (23.5, -13.0), (24.0, -25.0), (23.3, -L)]
SHAPES = [(90.0, WIDE, [0.55, 0.74, 0.93]), (0.0, SLIM, [0.6, 0.88]), (45.0, DIAG, [0.6]), (135.0, DIAG, [0.6])]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.6, 3.6, 7.0), design="rib", step=3.0, sway={"dir": "radial", "amp": 0.3, "waves": 0.3})
skin(N, SHAPES, membranes, across=3)

PART = member("PlesiosaurBelly", N, [keel] + wall, prisms, membranes,
              premise="The widest reach of the plesiosaur's body: a stiff oval basket the flippers pull against.",
              feel="A broad, steady hull.", rear=L, nest=NEST)
