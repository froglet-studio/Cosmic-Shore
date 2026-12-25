"""SeaHydraNeck: one reach of one of the Ruby Hydra's five long necks: a smooth tube of eight long staves round a
keel, skinned, with flush scale plates down its two broad sides.

THE REAL ANIMAL: none. The many-headed sea serpent is a creature of story (the Lernaean Hydra, and the sea serpents of
old charts); a child draws it as one fat body with several long snaking necks, each with a toothy head.
THE HYPERSEA'S: not a ring of plates: each reach is one smooth tube, a little wider at its rear than its front, its
staves running the whole length, nested deep in the reach ahead so the seams vanish and each neck reads as one line.
The colony scales each reach by its place along the neck, so every neck tapers toward its head.
"""
from _env import K, member, staves

N = 2
L = 36.0
NEST = 7.0
prisms, membranes = [], []
keel = K.grown("Keel", None, [[0, 0, 2.4], [0, 0, -12.0], [0, 0, -24.0], [0, 0, -L]], girth=(0.7, 0.6), design="core", step=3.0,
               sway={"dir": [1, 0, 0], "amp": 0.4, "waves": 0.3})
# (off, profile, plates): off 90 lies in the icon plane, off 0 across it; wider in the icon plane so from above the
# neck is a bold line
SHAPES = [
    (90.0, [(0.8, 2.2), (6.0, 1.2), (10.2, -3.0), (10.5, -14.0), (10.8, -26.0), (11.0, -L)], [0.4, 0.58, 0.76, 0.94]),
    (0.0, [(0.8, 2.0), (5.4, 1.0), (9.4, -3.0), (9.7, -14.0), (10.0, -26.0), (10.2, -L)], [0.4, 0.82]),
    (45.0, [(0.8, 1.6), (5.6, 0.6), (9.8, -3.5), (10.1, -14.0), (10.4, -26.0), (10.6, -L)], []),
]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.5, 2.8, 5.0), design="rib", step=3.0,
              sway={"dir": "radial", "amp": 0.4, "waves": 0.3})
wall += staves(N, "Keel", [(135.0, SHAPES[2][1], [])], prisms, design="rib", step=3.0,
               sway={"dir": "radial", "amp": 0.4, "waves": 0.3}, prefix="Line")
ring = sorted([((90.0 + k * 180.0) % 360.0, f"Stave0_{k}") for k in range(2)] + [((0.0 + k * 180.0) % 360.0, f"Stave1_{k}") for k in range(2)]
              + [((45.0 + k * 180.0) % 360.0, f"Stave2_{k}") for k in range(2)] + [((135.0 + k * 180.0) % 360.0, f"Line0_{k}") for k in range(2)])
for i, (_, a) in enumerate(ring):
    membranes.append({"name": f"Skin{i}", "a": a, "b": ring[(i + 1) % len(ring)][1], "across": 2})

PART = member("SeaHydraNeck", N, [keel] + wall, prisms, membranes,
              premise="A reach of one of the hydra's five long necks: one smooth tapering tube, the seams hidden in the reach ahead.",
              feel="A long neck that weaves and strikes.", rear=L, nest=NEST)
