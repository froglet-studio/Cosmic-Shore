"""AbyssAnglerTrunk: the Lantern Maw's short body behind the globe: a closed barrel that runs on from the ball's
taper and narrows fast toward the tail.

THE REAL ANIMAL (Melanocetus): behind the huge head the body is short and narrows quickly to a slim caudal peduncle;
the skin is smooth, loose and black, without scales (Pietsch 2009; from memory, not looked up).
THE HYPERSEA'S: one smooth skinned barrel, no rings or plates in rows (a chain of plated rings reads as an arthropod);
the same girth across as the globe (0.72 of its depth), its plates on the icon-plane outline.
"""
from _env import K, member, math

N = 2
LEN = 20.0
R0, R1 = 9.8, 5.2        # half-depth at the front (inside the globe's taper) and at the end
THICK = 0.72
prisms, membranes, limbs = [], [], []


def depth(z):
    u = min(1.0, max(0.0, -z / LEN))
    return R1 + (R0 - R1) * (1.0 - u ** 1.4)


def rad(a, z):
    A = depth(z)
    B = THICK * A
    return A * B / math.sqrt((A * math.cos(a)) ** 2 + (B * math.sin(a)) ** 2)


keel = K.grown("Keel", None, [[0, 0, 1.6], [0, 0, -6.0], [0, 0, -13.0], [0, 0, -LEN]], girth=(0.9, 0.7), design="core", step=2.0,
               sway={"dir": [0, 1, 0], "amp": 0.6, "waves": 0.35})
limbs.append(keel)
UPPER = [90.0, 50.0, 130.0, 10.0, 170.0]
ZS = [2.6, 0.0, -4.0, -9.0, -14.0, -LEN]
for k in range(N):
    for j, a0 in enumerate(UPPER):
        a = math.radians(a0 + 180.0 * k)
        pts = [[0, 0, 2.4]] + [K.polar(rad(a, z) * (0.55 if z > 1.0 else 1.0), a, z) for z in ZS[1:]]
        pts[1] = K.polar(rad(a, 0.0) * 0.9, a, 0.6)
        st = K.grown(f"Stave{j}_{k}", "Keel", pts, girth=(0.7, 0.45) if j == 0 else (0.45, 0.3), design="rib" if j == 0 else "vein",
                     section=2, step=2.2, sway={"dir": "radial", "amp": 0.6, "waves": 0.35, "phase": 0.3 * j})
        limbs.append(st)
        for i, t in enumerate((0.47, 0.66, 0.87) if j == 0 else ((0.5, 0.82) if j < 3 else (0.7,))):
            at, axis = K.along(st, t)
            prisms.append({"name": f"Plate{j}_{k}_{i}", "spindle": st["name"], "kind": "health", "at": at,
                           "size": [0.6, 2.4, 3.4] if j == 0 else [0.5, 2.0, 3.0], "axis": axis})
ring = sorted(((a0 + 180.0 * k) % 360.0, f"Stave{j}_{k}") for k in range(N) for j, a0 in enumerate(UPPER))
for i, (_, a) in enumerate(ring):
    membranes.append({"name": f"Hide{i}", "a": a, "b": ring[(i + 1) % len(ring)][1], "across": 3})

PART = member("AbyssAnglerTrunk", N, limbs, prisms, membranes,
              premise="The Lantern Maw's short body: a smooth barrel narrowing fast behind the globe.",
              feel="A short strong flex.", rear=LEN, nest=4.0)
