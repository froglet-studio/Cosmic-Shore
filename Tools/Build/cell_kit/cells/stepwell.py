"""Six square wells dug towards one another from six sides, so that the steps of one are the walls of the next. Every
face that looks the same way has the same colour, so a floor in one well turns out to be a wall in its neighbour.
"""
import itertools
import math

import numpy as np

import quilt as Q
import world as W

KEY = "stepwell"
SEED = 151
NAME = "Stepwells"
DESCRIPTION = "Six deep wells with stairs down every side, dug from six directions until they shared their walls. Fly through a doorway and the floor becomes a wall. Which way is down depends on the well you are in."
ORIGIN = {
    "maker": "cut by crystal eaters that always take a square bite, straight towards the core, one ledge at a time",
    "today": "the world lays the ledges; a bite in the game takes prisms but leaves no new face",
    "needs": "an eater that leaves a clean ledge of new prisms where it has bitten",
}
STEP, FIRST, LEVELS = 64.0, 330.0, 8
POOL = 474.0
COLOUR = (W.RUBY, W.GOLD, W.JADE)                              # by the axis a face looks along
TURN = W.frame([0.42, 0.36, 0.83], [-0.2, 0.93, -0.3])
STARTS = ((8, 1120, 150),)                                     # eight pilots have room here, for a few lamps


def build(w):
    E = np.eye(3)

    def at(a, b, c, x, y, z):
        return TURN @ (a * x + b * y + c * z)

    def slab(p, n, along, size, dom):
        if np.linalg.norm(p) < 1168:
            return w.plate(p, TURN @ n, TURN @ along, size, dom)
        return False

    h = [FIRST + STEP * k for k in range(LEVELS + 1)]
    for i, j in ((0, 1), (1, 2), (2, 0)):
        l = 3 - i - j
        for si, sj in itertools.product((-1, 1), repeat=2):
            a, b, c = E[i] * si, E[j] * sj, E[l]
            doors = [(1, 0.0), (4, -300.0), (4, 300.0)]        # doorways between the two wells: (ledge, how far along)
            for k in range(LEVELS):
                half = h[k] + STEP * 0.5
                n = int(half // STEP)
                for q in range(-n, n + 1):
                    z = q * STEP
                    if any(k in (m, m + 1) and abs(z - x) < STEP * 0.9 for m, x in doors):
                        continue
                    w.part = "ledge"
                    slab(at(a, b, c, h[k] + STEP / 2, h[k], z), b, c, (52, 9, 60), COLOUR[j])
                    slab(at(a, b, c, h[k + 1], h[k] + STEP / 2, z), a, c, (52, 9, 60), COLOUR[i])
                w.part = "stair"                               # short flights, each ledge leaning the other way: a zigzag down the well
                lean = 1 if k % 2 else -1
                for q in range(-3, 4):
                    z0 = q * 184.0 + (92 if k % 2 else 0)
                    if abs(z0) > half - 60 or any(k in (m, m + 1) and abs(z0 - x) < 150 for m, x in doors):
                        continue
                    for s in range(4):
                        z = z0 + lean * (s - 1.5) * 21
                        up = 13 + s * 14.5
                        slab(at(a, b, c, h[k + 1] - 18, h[k] + up, z), b, c, (23, 12, 19), W.BLUE)
                        slab(at(a, b, c, h[k] + up + STEP, h[k + 1] - 18, z), a, c, (23, 12, 19), W.BLUE) if k < LEVELS - 1 else None
                if k % 2 == 0:
                    for z in (-half * 0.62, half * 0.37):
                        p = at(a, b, c, h[k] + STEP * 0.42, h[k] + 7, z)
                        w.sow(p, TURN @ b, (W.BED, W.LEDGE, W.CLIMB)[(k // 2 + i) % 3])
            w.part = "door"
            for m, x in doors:
                mid = h[m] + STEP
                p, n = at(a, b, c, mid + STEP / 2, mid - STEP / 2 + 8, x), TURN @ W.unit(a - b)
                w.ring(p, n, 82, 17, 14, 16, W.BLUE)
    w.part = "pool"                                            # still water, in squares, with a gap to look through
    for i in range(3):
        for s in (-1, 1):
            a, b, c = E[i] * s, E[(i + 1) % 3], E[(i + 2) % 3]
            for u, v in itertools.product(range(-6, 7), repeat=2):
                ring = max(abs(u), abs(v))
                if ring == 0 or ring * 62 > POOL - 60:
                    continue
                slab(at(a, b, c, POOL + 3 * (-1) ** ring, u * 62.0, v * 62.0), a, c, (54, 8, 54), W.BLUE if ring % 3 == 0 else COLOUR[(i + 1) % 3])
            for u, v in ((-4, -4), (4, -4), (-4, 4), (4, 4)):
                w.sow(at(a, b, c, POOL + 8, u * 62.0, v * 62.0), TURN @ a, W.WATER)
    w.part = "tower"                                           # lamp towers that stand in the water, tier on tier
    for i in range(3):
        for s in (-1, 1):
            a, b, c = E[i] * s, E[(i + 1) % 3], E[(i + 2) % 3]
            for m, (u, v) in enumerate(((-190, -190), (190, -190), (-190, 190), (190, 190))):
                x = POOL + 22
                for tier in range(9):
                    f = 1 - 0.075 * tier
                    slab(at(a, b, c, x, u, v), a, b, (26 * f, 26, 26 * f), COLOUR[(i + 2) % 3])
                    slab(at(a, b, c, x + 20, u, v), a, b, (54 * f, 9, 54 * f), W.BLUE if tier % 2 else COLOUR[(i + 2) % 3])
                    x += 40
    w.part = "kiosk"                                           # a domed kiosk where three wells meet at the rim
    for m, s in enumerate(itertools.product((-1, 1), repeat=3)):
        d = TURN @ W.unit(np.array(s, float))
        u, v = W.tangent_pair(d)
        for f in np.arange(6) * math.tau / 6:
            o = u * math.cos(f) + v * math.sin(f)
            w.rod([d * 952 + o * 84, d * 1056 + o * 84], 17, 17, 34, W.BLUE, normal=o)
        c = COLOUR[m % 3]
        for r, rad, n in ((0, 90, 16), (22, 84, 15), (43, 68, 12), (60, 45, 8), (71, 20, 4)):
            w.ring(d * (1066 + r), d, rad, 24, 10, n, W.BLUE if r == 0 else c)
        w.ring(d * 946, d, 62, 58, 9, 7, c, face="axis")
        w.sow(d * 954, d, W.BASKET)
    w.part = "lamp"                                            # strings of lamps across each well
    for i in range(3):
        for s in (-1, 1):
            a, b, c = E[i] * s, E[(i + 1) % 3], E[(i + 2) % 3]
            for m, (p, q) in enumerate(((b + c, -b - c), (b - c, c - b))):
                t = np.linspace(-1, 1, 60)[:, None]
                line = (p * t) * 560 + a * (700 + 110 * t ** 2 + 60 * m)
                P = W.resample(line @ TURN.T, 62)
                for k, x in enumerate(P[1:-1]):
                    go = W.unit(P[k + 2] - P[k])
                    w.plate(x, W.unit(x), go, (15, 15, 15) if k % 2 else (7, 7, 48), COLOUR[(i + 2) % 3] if k % 2 else W.BLUE)
    Q.open_lane(w, STARTS)


def eye(at, to, fov=84):
    return {"pos": (TURN @ np.asarray(at, float)).tolist(), "target": (TURN @ np.asarray(to, float)).tolist(), "fov": fov}


SHOTS = {
    "whole": {"azimuth": 24, "elevation": 22, "radius": 1010, "distance": 1.0, "centreOrigin": True, "fov": 48},
    "well": eye([120, 1120, 260], [-60, 420, -120], 88),
    "stairs": eye([-260, 600, 300], [420, 560, -160], 92),
    "door": eye([300, 660, 60], [700, 420, -20], 92),
}
FLORA = [
    {"species": "Lotus", "element": "Space", "count": 6, "cap": 9, "sites": W.WATER, "scale": 1.0},
    {"species": "CaveFlower", "element": "Space", "count": 9, "cap": 12, "sites": W.CLIMB, "scale": 0.9},
    {"species": "TubeWorm", "element": "Time", "count": 9, "cap": 12, "sites": W.BED, "scale": 1.2},
    {"species": "StarMoss", "element": "Mass", "count": 9, "cap": 12, "sites": W.LEDGE, "scale": 1.4},
    {"species": "LanternCap", "element": "Space", "count": 6, "cap": 8, "sites": W.BASKET, "scale": 1.0},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Beetle", "Space"), ("Wisp", "Time"), ("Copepod", "Mass"), ("Glasscud", "Charge"))]
HIVES = []
