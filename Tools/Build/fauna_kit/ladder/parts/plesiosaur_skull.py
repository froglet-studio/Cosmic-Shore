"""PlesiosaurSkull: the plesiosaur's skull: two long slender jaws held agape ahead of its crystal, each lined with a
fence of long needle teeth that splay outward, and a compact skull of staves behind.

THE REAL ANIMAL: an elasmosaur's head was small for its body, its long jaws set with long, slender, outward-splaying
teeth that interlocked into a fish trap when the jaws closed (from memory, not looked up).
THE HYPERSEA'S: exaggerated on purpose: the skull is drawn large against the neck so it is the first thing seen, and
the teeth are its one noun, a comb of needles on each jaw. N = 2 about its travel axis: the two jaws are the same jaw
turned half round (there is no upper or lower), both lying in the icon plane with the flippers.
"""
from _env import K, member, staves, skin

N = 2
L = 44.0
prisms, membranes, jaws = [], [], []
snap = {"dir": "radial", "amp": 1.0, "waves": 0.5}
stem = K.grown("Stem", None, [[0, 0, 2.6], [0, 0, -10.0], [0, 0, -20.0], [0, 0, -L]], girth=(1.0, 0.8), design="core", step=2.0,
               sway={"dir": [1, 0, 0], "amp": 0.4, "waves": 0.4})
# the skull: broad in the jaws' plane (the brow staves carry the jaws), the cheeks across it carry the two lenses;
# behind, it narrows to the neck's width (the first neck reach nests in it)
BROW = [(1.0, 2.6), (11.0, 1.0), (16.0, -7.0), (15.5, -20.0), (11.0, -L)]
CHEEK = [(1.0, 2.0), (10.0, 0.5), (13.5, -8.0), (12.5, -20.0), (9.5, -L)]
DIAG = [(1.0, 1.8), (10.0, 0.4), (14.5, -7.5), (13.5, -20.0), (10.2, -L)]
SHAPES = [(90.0, BROW, [0.45, 0.7]), (0.0, CHEEK, []), (45.0, DIAG, [0.5]), (135.0, DIAG, [0.5])]
wall = staves(N, "Stem", SHAPES, prisms, plate=(0.7, 3.6, 5.4), step=2.2, sway={"dir": "radial", "amp": 0.5, "waves": 0.4})
skin(N, SHAPES, membranes, across=2, every=1)
for k, a in enumerate(K.angles(N, phase=180.0)):          # the jaws lie in the icon plane (x), the same angles as the brow staves
    P = lambda r, z, a=a: K.polar(r, a, z)
    brow = K.find(wall, f"Stave0_{k}")
    r0, z0 = K.rz(K.along(brow, 0.28)[0])        # the jaw's outer line leaves the brow where the skull is widest: no waist
    r1, z1 = K.rz(K.along(brow, 0.06)[0])        # the gum leaves it near the axis
    inward = [round(-v, 6) for v in K.polar(1.0, a, 0.0)]
    # the jaw: an outer line and an inner gum line, webbed: a long blade tapering to the tip, the two jaws agape
    outer = K.grown(f"Jaw{k}", brow["name"], [P(r0, z0), P(r0 + 0.6, 10.0), P(r0 + 0.4, 22.0), P(r0 - 1.5, 33.0), P(r0 - 4.0, 41.0)],
                    girth=(0.9, 0.35), design="spar", step=1.6, sway=snap)
    gum = K.grown(f"Gum{k}", brow["name"], [P(r1, z1), P(5.5, 10.0), P(6.5, 22.0), P(8.5, 33.0), P(r0 - 4.0, 41.0)],
                  girth=(0.35, 0.15), design="vein", step=1.6, sway=dict(snap, phase=0.4),
                  barbs={"count": 12, "length": [6.5, 4.5], "angle": 56.0, "sides": 1, "dir": inward, "flutter": 0.04, "from": 0.1, "to": 0.93})
    jaws += [outer, gum]
    membranes.append({"name": f"Lip{k}", "a": f"Jaw{k}", "b": f"Gum{k}", "across": 3})
for k, a in enumerate(K.angles(N, phase=90.0)):            # the lenses, across the jaws' plane
    side = K.find(wall, f"Stave1_{k}")
    at, axis = K.along(side, 0.42)
    prisms.append({"name": f"Lens{k}", "spindle": side["name"], "kind": "health", "at": at, "size": [1.0, 7.0, 7.0], "axis": axis})

PART = member("PlesiosaurSkull", N, [stem] + wall + jaws, prisms, membranes,
              premise="The plesiosaur's skull: long jaws held agape, a fence of splayed needle teeth on each.",
              feel="It snaps sideways at shoals.", rear=L)
