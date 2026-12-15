"""SeadragonSeg: one bony ring of the leafy seadragon's body, and the two great branched leaves that sprout from it.

THE REAL ANIMAL: Phycodurus eques. The body is a chain of bony rings (the seahorse family's armour), and from spines
on those rings grow leaf-like skin lobes: camouflage, not fins (it swims with tiny clear fins). A child draws: a
seahorse with leaves sticking out all over.
THE HYPERSEA'S: with no up, the ring is four bony staves round a keel (N = 2), and each ring grows TWO leaves, one on
each side of its ridge, much bigger than the animal's (exaggerated about three times): a spine (the stalk) out from
the ridge that forks twice into four lobes, each lobe a membrane between two fine toothed edges. The colony uses this
ring for the neck, the trunk and the tail at different scales, so the leaves shrink toward the tail tip.
"""
from _env import K, member, staves, skin

N = 2
prisms, membranes, leaves = [], [], []
keel = K.grown("Keel", None, [[0, 0, 2.4], [0, 0, -9.0], [0, 0, -20.0], [0, 0, -30.0]], girth=(0.8, 0.6), design="spar", step=2.0,
               sway={"dir": [0, 1, 0], "amp": 0.5, "waves": 0.4})
SHAPES = [
    (0.0, [(1.0, 2.0), (8.4, 0.6), (13.0, -5.0), (12.8, -17.0), (11.0, -30.0)], [0.55, 0.85]),      # the ridge: the leaves' spines stand on it
    (90.0, [(1.0, 2.0), (7.6, 0.4), (11.0, -5.0), (10.8, -17.0), (9.4, -30.0)], [0.7]),
]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.7, 3.0, 4.0), step=2.4, sway={"dir": "radial", "amp": 0.5, "waves": 0.4})
skin(N, SHAPES, membranes, across=2)
waft = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.5, "pow": 1.4}          # leaves waft in the water like kelp
LOBES = [  # (fork, way out from the fork as (radial, z), length, half-width): lobes on alternate sides of the spine, as on an oak leaf
    (0, (0.55, 0.85), 24.0, 7.5),
    (0, (0.35, -1.0), 26.0, 7.5),
    (1, (0.75, 0.65), 26.0, 8.0),
    (1, (0.8, -0.6), 30.0, 9.0),
]


def _lobe(P, name, parent, root, way, length, w, phase):
    """A lobe: a toothed leading edge and a fine hind edge meeting at its point, a membrane between, wavy as kelp."""
    n = (way[0] ** 2 + way[1] ** 2) ** 0.5
    ux, uz = way[0] / n, way[1] / n
    px, pz = -uz, ux                                          # square to the lobe in the leaf's plane
    at = lambda t, o: P(root[0] + ux * length * t + px * o, root[1] + uz * length * t + pz * o)
    lead = K.grown(f"{name}a", parent, [P(*root), at(0.3, w * 0.9), at(0.6, w * 1.1), at(0.82, w * 0.5), at(1.0, 0.0)],
                   girth=(0.3, 0.08), design="frond", step=2.6, sway=dict(waft, phase=phase))
    hind = K.grown(f"{name}b", parent, [P(*root), at(0.35, -w * 0.8), at(0.65, -w * 0.9), at(0.85, -w * 0.4), at(1.0, 0.0)],
                   girth=(0.3, 0.08), design="vein", step=2.8, sway=dict(waft, phase=phase + 0.3))
    return lead, hind


for k, a in enumerate(K.angles(N, phase=90.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    ridge = K.find(wall, f"Stave0_{k}")
    r0, z0 = K.rz(K.along(ridge, 0.42)[0])
    forks = [(18.0, z0 - 6.0), (38.0, z0 - 12.0)]
    # the spine: the leaf's stalk, out from the ridge and raked a little back, forking twice
    s1 = K.grown(f"Spine{k}", ridge["name"], [P(r0, z0), P(13.0, z0 - 3.0), P(*forks[0])], girth=(0.5, 0.3), design="spar", step=2.4, sway=waft)
    s2 = K.grown(f"Fork{k}", s1["name"], [P(*forks[0]), P(28.0, z0 - 9.0), P(*forks[1])], girth=(0.3, 0.2), design="spar", step=2.4,
                 sway=dict(waft, phase=0.15))
    leaves += [s1, s2]
    for j, (fk, way, ln, w) in enumerate(LOBES):
        lead, hind = _lobe(P, f"Lobe{k}_{j}", [s1, s2][fk]["name"], forks[fk], way, ln, w, 0.2 * j)
        leaves += [lead, hind]
        membranes.append({"name": f"Leaf{k}_{j}", "a": lead["name"], "b": hind["name"], "across": 3})
        edge = min((lead, hind), key=lambda e: K.along(e, 0.45)[0][2])          # the edge further back carries the plate
        at, axis = K.along(edge, 0.45)
        prisms.append({"name": f"Lobe{k}_{j}", "spindle": edge["name"], "kind": "health", "at": at, "size": [0.5, 2.4, 3.4], "axis": axis})

PART = member("SeadragonSeg", N, [keel] + wall + leaves, prisms, membranes,
              premise="A bony ring of the leafy seadragon, sprouting two great branched leaves that hide it in the kelp.",
              feel="A drifting frond of weed.", rear=30.0, nest=3.6)
