"""MantaMouth: the star manta's mouth: a wide square gape at the very front, a box of lips with its back closed.

THE REAL ANIMAL: a manta's mouth is terminal (at the front edge, not underneath as in most rays), wide and
rectangular; it swims open-mouthed through plankton, and gill rakers inside sieve the water (Paig-Tran, Kleinteich and
Summers 2013, J. Morphol. 274:1026, on mobulid filter pads; from memory, not looked up). A child draws: a wide square
mouth between two horns.
THE HYPERSEA'S: EXAGGERATED: from ahead the mouth is a wide flat rectangle, a third of the disc's width. Four corner
staves (N = 2: two corners a half) run out from a closed back to the lip, skinned into a box open at the front; a lip
frames the gape square, and filter plates (the rakers) line the lips inside.
"""
import math

from _env import K, member

N = 2
W, H = 21.0, 8.0         # the gape's half-width and half-height at scale 1
DEPTH = 10.0             # how far back the mouth's box runs
R = math.hypot(W, H)
A = math.degrees(math.atan2(H, W))
prisms, membranes, limbs = [], [], []
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -4.0], [0, 0, -9.0], [0, 0, -DEPTH - 2.0]], girth=(0.9, 0.7), design="core", step=1.4,
               sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.3})
limbs.append(keel)
sw = {"dir": "radial", "amp": 0.5, "waves": 0.4}
corners = {}
for k in range(N):
    for j, a in enumerate((A, 180.0 - A)):
        ar = math.radians(a + 180.0 * k)
        P = lambda r, z, ar=ar: K.polar(r, ar, z)
        st = K.grown(f"Corner{j}_{k}", "Keel", [[0, 0, -DEPTH], P(0.5 * R, -DEPTH), P(R, -DEPTH + 0.5), P(R, -5.0), P(R, -2.6), P(1.06 * R, -1.4)],
                     girth=(0.5, 0.35), design="rib", step=1.4, sway=dict(sw, phase=0.3 * j))
        limbs.append(st)
        corners[(j, k)] = ar
# the lip: top (corner 0 to corner 1 of the same half) and side (corner 1 to the next half's corner 0)
for k in range(N):
    a0, a1, a2 = corners[(0, k)], corners[(1, k)], corners[(0, (k + 1) % N)]
    c0, c1, c2 = (K.polar(R, a0, -2.6), K.polar(R, a1, -2.6), K.polar(R, a2, -2.6))
    top = K.grown(f"Lip{k}", f"Corner0_{k}", [c0, K.lerp(c0, c1, 0.33), K.lerp(c0, c1, 0.67), c1], girth=(0.6, 0.6), design="frond", step=1.4,
                  sway=dict(sw, amp=0.3))
    side = K.grown(f"Cheek{k}", f"Corner1_{k}", [c1, K.lerp(c1, c2, 0.5), c2], girth=(0.6, 0.6), design="frond", step=1.4, sway=dict(sw, amp=0.3))
    limbs += [top, side]
    for i, t in enumerate((0.12, 0.3, 0.5, 0.7, 0.88)):
        at, axis = K.along(top, t)
        prisms.append({"name": f"Raker{k}{i}", "spindle": top["name"], "kind": "health", "at": [at[0], at[1], at[2] - 1.0], "size": [0.6, 1.2, 2.6], "axis": axis})
    for j in range(2):
        at, axis = K.along(K.find(limbs, f"Corner{j}_{k}"), 0.62)
        prisms.append({"name": f"Corner{j}{k}", "spindle": f"Corner{j}_{k}", "kind": "health", "at": at, "size": [0.8, 1.6, 3.0], "axis": axis})
ring = sorted(((math.degrees(ar) % 360.0), f"Corner{j}_{k}") for (j, k), ar in corners.items())
for i, (_, a) in enumerate(ring):
    membranes.append({"name": f"Box{i}", "a": a, "b": ring[(i + 1) % len(ring)][1], "across": 3})

PART = member("MantaMouth", N, limbs, prisms, membranes,
              premise="The star manta's mouth: a wide square gape at its front, rakers lining the lips.",
              feel="It swims open-mouthed and sieves the sea.", rear=DEPTH + 2.0, nest=1.0)
