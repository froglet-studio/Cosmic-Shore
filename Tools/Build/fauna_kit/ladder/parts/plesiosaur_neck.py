"""PlesiosaurNeck: one reach of the plesiosaur's long neck: a smooth tube of six long staves round a keel, skinned.

THE REAL ANIMAL: an elasmosaur's neck held up to 72 vertebrae and was longer than its body and tail together; it was
stiff-ish, a long slowly tapering cylinder carrying a small head far ahead of the flippers (from memory, not looked up).
THE HYPERSEA'S: not a ring of plates: each reach is one smooth tube, a little wider at its rear than its front, its
staves running the whole length with only two flush plates on each, and nested deep in the reach ahead so the seams
vanish and the neck reads as one swan line. The colony scales each reach by its place, so the tube tapers to the skull.
"""
from _env import K, member, staves, skin

N = 2
L = 30.0
NEST = 6.0
prisms, membranes = [], []
keel = K.grown("Keel", None, [[0, 0, 2.4], [0, 0, -10.0], [0, 0, -20.0], [0, 0, -L]], girth=(0.7, 0.6), design="core", step=2.4,
               sway={"dir": [1, 0, 0], "amp": 0.4, "waves": 0.3})
# (off, profile, plates): off 90 lies in the icon plane (the flippers' plane), off 0 across it; the tube is a little
# wider in the icon plane, so from above the neck is a bold line and edge-on it stays slender
SHAPES = [
    (90.0, [(0.8, 2.2), (6.0, 1.2), (9.2, -3.0), (9.8, -12.0), (10.4, -22.0), (11.0, -L)], [0.6, 0.86]),
    (0.0, [(0.8, 2.0), (5.4, 1.0), (8.0, -3.0), (8.5, -12.0), (9.0, -22.0), (9.5, -L)], [0.74]),
    (45.0, [(0.8, 1.6), (5.6, 0.6), (8.6, -3.5), (9.2, -12.0), (9.7, -22.0), (10.3, -L)], []),
]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.5, 2.6, 6.0), design="rib", step=2.4,
              sway={"dir": "radial", "amp": 0.4, "waves": 0.3})
# the diagonal staves turned the other way round too (135 deg), so the tube has eight lines and no flat side
SHAPES2 = [(135.0, SHAPES[2][1], [])]
wall += staves(N, "Keel", SHAPES2, prisms, design="rib", step=2.4, sway={"dir": "radial", "amp": 0.4, "waves": 0.3}, prefix="Line")
ring = sorted([((90.0 + k * 180.0) % 360.0, f"Stave0_{k}") for k in range(2)] + [((0.0 + k * 180.0) % 360.0, f"Stave1_{k}") for k in range(2)]
              + [((45.0 + k * 180.0) % 360.0, f"Stave2_{k}") for k in range(2)] + [((135.0 + k * 180.0) % 360.0, f"Line0_{k}") for k in range(2)])
for i, (_, a) in enumerate(ring):
    membranes.append({"name": f"Skin{i}", "a": a, "b": ring[(i + 1) % len(ring)][1], "across": 2})

PART = member("PlesiosaurNeck", N, [keel] + wall, prisms, membranes,
              premise="A reach of the plesiosaur's long neck: one smooth tapering tube, the seams hidden in the reach ahead.",
              feel="A long, unhurried reach.", rear=L, nest=NEST)
