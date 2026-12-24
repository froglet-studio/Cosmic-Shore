"""An old mine. Six galleries run right round the world, each held up by timber frames, with rails on the floor and a seam
of ore in the wall, and shafts drop from one to the next.
"""
import math

import numpy as np

import quilt as Q
import world as W

KEY = "workings"
SEED = 257
NAME = "Old Workings"
DESCRIPTION = "A mine nobody came back to. Six timbered galleries run right round the world at different depths, each following its seam. Ride the rails, look for the glint in the wall, and drop down a shaft where two of them cross."
ORIGIN = {
    "maker": "dug by borers that follow a seam wherever it goes, and propped by the wood of the roots they cut",
    "today": "Rootvoles and borers dig through what is there; none follows a colour",
    "needs": "a borer that follows one colour of prism and leaves the rest standing",
}
_g = (1 + math.sqrt(5)) / 2
AXES = np.array([W.unit(np.array(v, float)) for v in ((0, 1, _g), (0, 1, -_g), (1, _g, 0), (1, -_g, 0), (_g, 0, 1), (-_g, 0, 1))]) @ W.frame([0.5, 0.62, 0.6]).T
DEPTH = (590.0, 690.0, 790.0, 890.0, 990.0, 1050.0)            # the floor-to-roof middle of each gallery
WIDE, TALL = 98.0, 82.0                                        # half of each
STARTS = ((6, 860, 165), (7, 820, 300), (8, 840, 300), (9, 860, 300))    # where six or more pilots have room, for about 140 pieces


def spot(i, f):
    """Gallery i at angle f: its middle, the way along, the way up and the way out to the side."""
    n = AXES[i]
    u, v = W.tangent_pair(n)
    f2 = f
    r = DEPTH[i] - (28 if i == 5 else 0)
    up = u * math.cos(f2) + v * math.sin(f2)
    go = -u * math.sin(f2) + v * math.cos(f2)
    return up * r, go, up, n


def build(w):
    others = {}
    for i in range(6):                                         # where each gallery is crossed by another, seen from above
        others[i] = [W.unit(np.cross(AXES[i], AXES[j])) * s for j in range(6) if j != i for s in (1, -1)]
    for i in range(6):
        r = DEPTH[i]
        wood = stone = W.TEAMS[i % 3]                         # one colour to a gallery, and the ore glints in the next one
        ore = W.TEAMS[(i + 1) % 3]
        sets = round(math.tau * r / 106)
        for k in range(sets):                                  # a timber set: two posts, a cap, two braces and a sill
            c, go, up, n = spot(i, math.tau * k / sets)
            w.part = "timber"
            for s in (-1, 1):
                w.rod([c + n * s * WIDE - up * TALL, c + n * s * WIDE * 0.9 + up * (TALL - 14)], 19, 19, 50, wood, normal=go)
                w.plate(c + n * s * (WIDE - 32) + up * (TALL - 32), go, W.unit(up - n * s), (12, 12, 44), W.BLUE)
            w.rod([c - n * (WIDE + 18) + up * TALL, c + n * (WIDE + 18) + up * TALL], 21, 21, 50, wood, normal=go)
        cells = sets * 2
        for k in range(cells):
            f = math.tau * (k + 0.5) / cells
            c, go, up, n = spot(i, f)
            long = math.tau * r / cells
            cross = max(up @ x for x in others[i])
            shaft = cross > math.cos(75 / r)
            w.part = "rail"
            for s in (-1, 1):
                w.plate(c - up * (TALL - 14) + n * s * 34, up, go, (9, 13, long * 0.92), W.BLUE)
            if not shaft:
                w.plate(c - up * (TALL + 6), up, n, (17, 11, 104), wood)
            w.part = "seam"                                    # the wall: planks of rock with the ore winding up and down in it
            for s in (-1, 1):
                gap = (k // 2 + 5 * (s > 0)) % 9 in (0, 1)      # a side cut, open to the dark
                line = 0.55 * math.sin(3 * f + s) + 0.3 * math.sin(7 * f)
                for lv in range(3):
                    h = (lv - 1) * 0.62
                    rich = abs(h - line * 0.8) < 0.30
                    if gap and not rich:
                        continue
                    w.plate(c + n * s * (WIDE + 25 - (12 if rich else 0)) + up * h * TALL, n, go, (TALL * 0.55, 26 if rich else 11, long * 0.9), ore if rich else stone)
            w.part = "roof"
            if not shaft and k % 7 not in (3,):
                for q in (-1, 0, 1):
                    w.plate(c + up * (TALL + 21) + n * q * 66, up, go, (60, 10, long * 0.9), stone)
            if k % 6 == 0:
                w.sow(c + n * (WIDE + 4) * (1 if k % 12 else -1) - up * 10, -n if k % 12 else n, (W.CLIMB, W.BASKET)[k // 6 % 2])
            if k % 9 == 4 and not shaft:
                w.sow(c - up * (TALL - 4) + n * 74, up, (W.BED, W.LEDGE)[k // 9 % 2])
        for k in (sets // 5, 3 * sets // 5):     # two carts left standing, heaped with ore
            c, go, up, n = spot(i, math.tau * (k + 0.5) / sets)
            b = c - up * (TALL - 38)
            w.part = "cart"
            for s in (-1, 1):
                w.plate(b + n * s * 31, W.unit(n * s + up * -0.2), go, (32, 8, 66), wood)
                w.plate(b + go * s * 38, go, n, (32, 8, 54), wood)
                for e in (-1, 1):
                    w.plate(b - up * 23 + n * s * 34 + go * e * 22, n, go, (17, 7, 17), W.BLUE)
            for q in range(6):
                a = math.tau * q / 5
                w.plate(b + up * (20 if q < 5 else 34) + (n * math.cos(a) * 15 + go * math.sin(a) * 20 if q < 5 else 0), W.unit(up + n * math.cos(a) * 0.5), go, (17, 15, 19), ore)
    w.part = "tip"                                             # the core is the spoil heap: rubble in long tongues
    for x in W.fibonacci(780):
        s = math.sin(5 * x[0] + 3 * x[2]) + math.sin(6 * x[1] - 2 * x[0])
        n = W.unit(x + 0.35 * W.unit(w.rng.normal(size=3)))
        w.plate(x * 452, n, W.tangent_pair(x)[0], (40, 13, 40), W.BLUE if abs(s) < 0.1 else W.TEAMS[0 if s > 0.7 else 1 if s < -0.7 else 2])
    Q.open_lane(w, STARTS, 122)                                # wide, because the sleepers are long


def eye(at, to, fov=84):
    return {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}


def ride(i, f, on, up=0.0, side=0.0):
    a, _, u, n = spot(i, f)
    b, _, v, m = spot(i, f + on)
    return dict(eye(a + u * up + n * side, b + v * up * 0.5 - m * side * 0.4, 94), up=u.tolist())


SHOTS = {
    "whole": {"azimuth": 109, "elevation": 15, "radius": 1010, "distance": 1.0, "centreOrigin": True, "fov": 48},
    "rails": ride(3, 0.35, 0.42, -10, 14),
    "deep": ride(1, 2.1, 0.5, 10, -20),
    "outer": ride(5, 1.0, 0.34, 6, 30),
}
PARTS = {"nucleus": "Rootball", "cytoplasm": ("Dust", "layers"), "sky": "Murk"}
FLORA = [
    {"species": "CaveFlower", "element": "Space", "count": 9, "cap": 12, "sites": W.CLIMB, "scale": 0.5},
    {"species": "GhostBells", "element": "Space", "count": 9, "cap": 12, "sites": W.BASKET, "scale": 0.5},
    {"species": "TubeWorm", "element": "Time", "count": 9, "cap": 12, "sites": W.BED, "scale": 0.6},
    {"species": "StarMoss", "element": "Mass", "count": 9, "cap": 12, "sites": W.LEDGE, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("StarMole", "Mass"), ("StarMole", "Charge"), ("Flittermouse", "Time"), ("WhipSpider", "Space"), ("Wisp", "Charge"))]
HIVES = []
