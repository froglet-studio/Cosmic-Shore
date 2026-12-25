"""FlyingFishPelvic: the flying fish's second pair of wings: the enlarged pelvic fins, a small rayed fan either side.

THE REAL ANIMAL: the "four-winged" flying fishes (Cypselurus, Cheilopogon, Hirundichthys) have pelvic fins grown into
a second, smaller pair of gliding surfaces behind the pectorals, used for trim and stability in the glide (Park and
Choi 2010, J. Exp. Biol. 213:3269, who found the pelvics improve the glide's lift to drag and pitch stability; from
memory, not looked up). A child who has seen one draws two big wings and two small ones.
THE HYPERSEA'S: one member: a short keel set inside the body's torpedo, behind the great wings, carrying a small fan
of three rays and skin either side, in the colony's ICON PLANE with everything else.
"""
from _env import K, member

N = 2
prisms, membranes, limbs = [], [], []
tremble = {"dir": [0, 1, 0], "amp": 1.0, "waves": 0.4, "pow": 1.4}
keel = K.grown("Keel", None, [[0, 0, 2.4], [0, 0, -6.0], [0, 0, -14.0], [0, 0, -22.0]], girth=(0.6, 0.4), design="spar", step=2.4, sway=tremble)
limbs.append(keel)
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    rays = [[P(0.6, -2.0), P(9.0, -6.0), P(19.0, -12.0), P(30.0, -20.0)],
            [P(0.6, -4.0), P(9.0, -9.6), P(18.0, -17.0), P(27.0, -27.0)],
            [P(0.6, -6.0), P(7.0, -12.6), P(13.0, -21.0), P(19.0, -31.0)]]
    names = []
    for j, pts in enumerate(rays):
        r = K.grown(f"Ray{k}{j}", "Keel", pts, girth=(0.6 if j == 0 else 0.4, 0.2), design="spar" if j == 0 else "rib", step=2.2,
                    sway=dict(tremble, phase=0.3 * j))
        limbs.append(r)
        names.append(r["name"])
    for j in range(2):
        membranes.append({"name": f"Web{k}{j}", "a": names[j], "b": names[j + 1], "across": 2})
    for i, s in enumerate((0.5, 0.85)):
        at, axis = K.along(limbs[-3], s)
        prisms.append({"name": f"Fan{k}_{i}", "spindle": names[0], "kind": "health", "at": at, "size": [0.5, 2.0, 3.4], "axis": axis})
    at, axis = K.along(limbs[-2], 0.8)
    prisms.append({"name": f"Fan{k}_2", "spindle": names[1], "kind": "health", "at": at, "size": [0.5, 1.8, 3.0], "axis": axis})

PART = member("FlyingFishPelvic", N, limbs, prisms, membranes,
              premise="The flying fish's second, smaller wings: the pelvic fans that trim the glide.",
              feel="Small, stiff, steadying.", rear=22.0, nest=0.0)
