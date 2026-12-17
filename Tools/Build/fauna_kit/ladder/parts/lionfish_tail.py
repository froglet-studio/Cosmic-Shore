"""LionfishTail: the lionfish's tail stock and its rounded, spotted tail fan, with a sting at each lobe's tip.

THE REAL ANIMAL: Pterois volitans' caudal fin is rounded, its rays banded with rows of dark spots; it cruises slowly,
mostly by sculling its fins, and the tail gives the short burst of the strike (Morris 2009, NOAA Tech. Memo NOS
NCCOS 99). A child draws: a round fan at the back of the fish.
THE HYPERSEA'S: a short stock and a fan of rays in the same plane as the crown of spines (N = 2: the fan's two
halves). The outermost ray of each half runs on past the fan's edge as a fine whip with the member's stinger: the
body's last points.
"""
import math
from _env import K, member, staves, skin

N = 2
prisms, membranes, rays = [], [], []
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -8.0], [0, 0, -16.0], [0, 0, -22.0]], girth=(0.8, 0.5), design="core", step=2.0,
               sway={"dir": [0, 1, 0], "amp": 1.6, "waves": 0.5})
SHAPES = [
    (0.0, [(1.0, 2.4), (9.0, 1.0), (11.0, -5.0), (7.0, -14.0), (4.0, -21.0)], [0.5, 0.8]),
    (90.0, [(1.0, 2.4), (6.0, 1.0), (7.0, -5.0), (4.6, -14.0), (3.0, -21.0)], [0.6]),
]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.6, 2.4, 3.6), step=2.0, sway={"dir": [0, 1, 0], "amp": 1.2, "waves": 0.5})
skin(N, SHAPES, membranes, across=3)
beat = {"dir": [1, 0, 0], "amp": 3.5, "waves": 0.5, "pow": 1.4}
RAYS = 4
for k, a in enumerate(K.angles(N)):
    names = []
    for i in range(RAYS):
        th = math.radians(4.0 + 17.0 * i)             # degrees out from straight back: the fan's half, from the middle out
        L = 30.0 + 3.0 * i
        P = lambda t, L=L, th=th: K.polar(0.8 + t * L * math.sin(th), a, -19.0 - t * L * math.cos(th))
        ray = K.grown(f"Ray{k}_{i}", "Keel", [P(0.0), P(0.35), P(0.7), P(1.0)], girth=(0.4, 0.15), design="vein", step=2.0, sway=dict(beat, phase=0.1 * i))
        rays.append(ray)
        names.append(ray["name"])
        at, axis = K.along(ray, 0.45 if i % 2 else 0.75)
        prisms.append({"name": f"Spot{k}_{i}", "spindle": ray["name"], "kind": "health", "at": at, "size": [0.6, 1.6, 2.8], "axis": axis})
    for i in range(RAYS - 1):
        membranes.append({"name": f"Fin{k}_{i}", "a": names[i], "b": names[i + 1], "across": 3})
    end = K.along(K.find(rays, f"Ray{k}_0"), 1.0)[0]
    tip = K.grown(f"Lash{k}", f"Ray{k}_0", [end, [end[0], end[1], end[2] - 5.0], [end[0], end[1], end[2] - 10.0]],
                  girth=(0.2, 0.06), design="whip", step=1.6, sway=dict(beat, amp=1.0))
    rays.append(tip)
    prisms.append({"name": f"Sting{k}", "spindle": tip["name"], "kind": "danger", "role": "stinger",
                   "at": [end[0], end[1], end[2] - 12.6], "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})

PART = member("LionfishTail", N, [keel] + wall + rays, prisms, membranes,
              premise="The lionfish's tail stock and rounded spotted fan, a sting trailing from its middle.",
              feel="A short sharp burst.", rear=22.0, nest=4.4)
