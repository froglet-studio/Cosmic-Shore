"""SeaHydraHead: one of the Ruby Hydra's five heads: long jaws held agape ahead of its crystal, each with a fence of
teeth and one great hooked fang at its tip, a broad wedge of a skull behind, and two long horns swept back from the
brow.

THE REAL ANIMAL: none (the hydra is a creature of story). A child draws each head as a dragon's: a wide snout, a mouth
open on big fangs, horns sweeping back.
THE HYPERSEA'S: exaggerated on purpose: the head is drawn far larger than its neck so the five heads are the first thing
seen, and each has three nouns, the gape, the fangs and the horns. N = 2 about its travel axis: the two jaws are one
jaw turned half round (they gape across the icon plane, so the side view shows the open mouths), and the two horns are
one horn turned half round (they sweep back in the icon plane, so the view from above shows five horned wedges).
"""
from _env import K, member, staves, skin

N = 2
L = 44.0
prisms, membranes, extra = [], [], []
snap = {"dir": "radial", "amp": 1.0, "waves": 0.5}
stem = K.grown("Stem", None, [[0, 0, 2.6], [0, 0, -10.0], [0, 0, -20.0], [0, 0, -L]], girth=(1.0, 0.8), design="spar", step=3.0,
               sway={"dir": [1, 0, 0], "amp": 0.4, "waves": 0.4})
# the skull: a wedge, broad in the icon plane (BROW, which carries the horns) and deep across it (CHEEK, which carries
# the jaws); behind, it narrows to the neck's width (the neck's first reach nests in it)
BROW = [(1.0, 2.6), (12.0, 1.0), (19.0, -8.0), (18.0, -20.0), (12.0, -L)]
CHEEK = [(1.0, 2.0), (10.0, 0.5), (14.0, -8.0), (13.0, -20.0), (10.0, -L)]
DIAG = [(1.0, 1.8), (11.0, 0.4), (16.5, -7.5), (15.5, -20.0), (11.0, -L)]
SHAPES = [(90.0, BROW, [0.45, 0.72]), (0.0, CHEEK, [0.6]), (45.0, DIAG, []), (135.0, DIAG, [0.78])]
wall = staves(N, "Stem", SHAPES, prisms, plate=(0.7, 3.8, 5.6), step=3.0, sway={"dir": "radial", "amp": 0.5, "waves": 0.4})
skin(N, SHAPES, membranes, across=2, every=1)
for k, a in enumerate(K.angles(N, phase=90.0)):          # the jaws gape across the icon plane (y)
    P = lambda r, z, a=a: K.polar(r, a, z)
    cheek = K.find(wall, f"Stave1_{k}")
    r0, z0 = K.rz(K.along(cheek, 0.28)[0])
    r1, z1 = K.rz(K.along(cheek, 0.06)[0])
    inward = [round(-v, 6) for v in K.polar(1.0, a, 0.0)]
    outer = K.grown(f"Jaw{k}", cheek["name"], [P(r0, z0), P(r0 + 1.5, 8.0), P(r0 + 0.5, 18.0), P(r0 - 2.0, 28.0), P(r0 - 4.5, 36.0)],
                    girth=(1.0, 0.45), design="spar", step=2.4, sway=snap)
    gum = K.grown(f"Gum{k}", cheek["name"], [P(r1, z1), P(4.5, 8.0), P(5.5, 18.0), P(6.5, 28.0), P(r0 - 4.5, 36.0)],
                  girth=(0.35, 0.15), design="vein", step=1.8, sway=dict(snap, phase=0.4),
                  barbs={"count": 5, "length": [3.0, 4.5], "angle": 70.0, "sides": 1, "dir": inward, "flutter": 0.04, "from": 0.15, "to": 0.8})
    tip = K.polar(r0 - 4.5, a, 36.0)
    fang = K.grown(f"Fang{k}", f"Jaw{k}", [tip, P(r0 - 7.0, 35.0), P(3.5, 31.5), P(0.8, 27.0)],
                   girth=(1.6, 0.25), design="spar", step=1.5, sway=snap)
    extra += [outer, gum, fang]
    membranes.append({"name": f"Lip{k}", "a": f"Jaw{k}", "b": f"Gum{k}", "across": 2})
for k, a in enumerate(K.angles(N, phase=225.0)):          # the horns sweep back on the diagonal: seen from the side and from above
    P = lambda r, z, a=a: K.polar(r, a, z)
    brow = K.find(wall, f"Stave3_{k}")
    ra, za = K.rz(K.along(brow, 0.42)[0])
    horn = K.grown(f"Horn{k}", brow["name"], [P(ra, za), P(ra + 7.0, za - 8.0), P(ra + 12.0, za - 20.0), P(ra + 15.0, za - 36.0)],
                   girth=(2.2, 0.3), design="spar", step=3.2, sway={"dir": "radial", "amp": 0.8, "waves": 0.4})
    extra.append(horn)
    for i, t in enumerate((0.55, 0.8)):
        at, axis = K.along(horn, t)
        prisms.append({"name": f"Spike{k}{i}", "spindle": horn["name"], "kind": "health", "at": at, "size": [1.0, 2.6, 6.0], "axis": axis})
for k, a in enumerate(K.angles(N, phase=135.0)):          # the lenses, on the skull's shoulders
    side = K.find(wall, f"Stave2_{k}")
    at, axis = K.along(side, 0.42)
    prisms.append({"name": f"Lens{k}", "spindle": side["name"], "kind": "health", "at": at, "size": [1.0, 6.0, 6.0], "axis": axis})

PART = member("SeaHydraHead", N, [stem] + wall + extra, prisms, membranes,
              premise="One of the hydra's five heads: jaws agape on hooked fangs, a broad wedge of skull, two horns swept back.",
              feel="Five heads, each striking on its own.", rear=L)
