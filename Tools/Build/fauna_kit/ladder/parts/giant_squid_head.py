"""GiantSquidHead: the Giant Squid's head: a neck inside the mantle's collar, and the crown its arms grow from.

THE REAL ANIMAL: a squid's head is narrower than its mantle; round the beak a ring of eight arms and two tentacles,
the arms short, thick and close together, held as a bundle when it jets. The eyes sit on the head's sides.
THE HYPERSEA'S: eight staves from the neck out and back to the arm ring, skinned into a short barrel; from the ring
eight thick arm roots run on, bare and close, sucker plates down each, so even alone the head carries a crown of
arms. The two eyes are members of their own beside it (parts/giant_squid_eye.py).
"""
from _env import K, member, staves, skin

N = 2
L = 30.0                       # the head's barrel ends here; the arm roots run on to ROOT_END
ROOT_END = 56.0
prisms, membranes, roots = [], [], []
stem = K.grown("Stem", None, [[0, 0, 2.6], [0, 0, -14.0], [0, 0, -28.0], [0, 0, -ROOT_END]], girth=(0.9, 0.6), design="core", step=3.0,
               sway={"dir": [0, 1, 0], "amp": 0.5, "waves": 0.4})
HEAD = [(1.0, 2.4), (12.0, 1.4), (16.6, -6.0), (17.2, -14.0), (14.6, -23.0), (12.0, -L)]
SHAPES = [(off, HEAD, [0.5]) for off in (22.5, 67.5, 112.5, 157.5)]
wall = staves(N, "Stem", SHAPES, prisms, plate=(0.7, 3.4, 4.6), step=3.0, sway={"dir": "radial", "amp": 0.8, "waves": 0.4})
skin(N, SHAPES, membranes, across=2)
curl = {"dir": "radial", "amp": 1.6, "waves": 0.6, "pow": 1.2}
for st in wall:
    end = st["path"][-1]
    r, z = K.rz(end)
    ux, uy = end[0] / r, end[1] / r
    pts = [end, [ux * 12.4, uy * 12.4, -40.0], [ux * 12.2, uy * 12.2, -48.0], [ux * 11.6, uy * 11.6, -ROOT_END]]
    name = st["name"].replace("Stave", "Root")
    root = K.grown(name, st["name"], pts, girth=(3.4, 3.0), design="spar", step=2.4, sway=curl)
    roots.append(root)
    at, axis = K.along(root, 0.6)
    prisms.append({"name": "Cup" + name[4:], "spindle": name, "kind": "health", "at": at, "size": [1.4, 2.6, 3.4], "axis": axis})

PART = member("GiantSquidHead", N, [stem] + wall + roots, prisms, membranes,
              premise="The Giant Squid's head: a short barrel and the crown of eight thick arm roots.",
              feel="It turns, and the arms follow.", rear=ROOT_END, nest=6.6)
ARM_RING, TENTACLE_RING, TENTACLE_Z = 11.6, 16.0, -36.0     # where the arms and the tentacles leave it, at scale 1 (colonies/giant_squid.py)
