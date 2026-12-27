"""A fire mountain with its rivers roofed over. Seven lava tubes wind down from one crater, each with a gold river along
its floor, and break out under the world, where the rivers fall to a lake of fire with plates of cold crust afloat on it.
"""
import math

import numpy as np

import quilt as Q
import world as W

KEY = "firefalls"
SEED = 131
NAME = "Firefalls"
DESCRIPTION = "Drop into the crater and pick one of seven tunnels. A gold river runs along the floor of each. Light comes in where the roof has fallen, and at the end the river leaps out and falls to the lake of fire below."
ORIGIN = {
    "maker": "poured by the core itself: the skin of each river cooled to a roof and the river ran on beneath it",
    "today": "the world lays the tubes and the falls as still prisms",
    "needs": "a river that flows, prisms that move along a line and take their colour with them",
}
AXIS = W.unit(np.array([0.30, 0.88, 0.36]))
_x, _y = W.tangent_pair(AXIS)
MANY, WIDE, TALL = 7, 122.0, 104.0
ROCK, FIRE, BANK = W.RUBY, W.GOLD, W.JADE


def river(k):
    """The middle of a tube: from the crater's wall down the side of the world, winding, then in through its underside."""
    t = np.linspace(0, 1, 400)
    lat = math.radians(56) - t * math.radians(112)
    lon = math.tau * k / MANY + 0.36 * np.sin(t * math.tau * 1.5 + 0.4) * np.sin(t * math.pi) ** 0.6 + 0.5 * t
    r = 1010 - 40 * t + 16 * np.sin(t * 17 + k)
    d = (np.cos(lat) * np.cos(lon))[:, None] * _x + (np.cos(lat) * np.sin(lon))[:, None] * _y + np.sin(lat)[:, None] * AXIS
    return W.resample(d * r[:, None], 60)


RIVERS = [river(k) for k in range(MANY)]


def fallen(k, m, n):
    """Where the roof has come down: twice on each river, never at the same place on two neighbours."""
    s = m - n * (0.30 + 0.08 * (k % 3))
    q = m - n * (0.66 + 0.07 * ((k + 1) % 3))
    return min(abs(s), abs(q))


def build(w):
    rng = w.rng
    seats = []
    for k, L in enumerate(RIVERS):
        n = len(L) - 1
        for m in range(n):
            c, go = (L[m] + L[m + 1]) / 2, W.unit(L[m + 1] - L[m])
            up = W.unit(W.unit(c) - go * (W.unit(c) @ go))
            side = np.cross(go, up)
            gap = fallen(k, m, n)
            w.part = "roof"
            many = 11
            for q in range(many):                              # the arch, from bank to bank
                f = math.radians(-24) + math.radians(228) * (q + 0.5) / many
                if gap < 2.6 and math.sin(f) > 0.45 + 0.17 * gap:
                    continue
                o = side * math.cos(f) * WIDE + up * math.sin(f) * TALL
                nrm = W.unit(side * math.cos(f) / WIDE + up * math.sin(f) / TALL)
                if w.plate(c + o, nrm, go, (37, 8, 54), W.BLUE if m % 7 == 3 else ROCK) and 0.2 < math.sin(f):
                    seats.append((c + o, -nrm))
            w.part = "river"
            for q in range(3):
                x = (q - 1) * 46
                w.plate(c - up * (62 + 3 * math.sin(m * 1.3 + q * 2)) + side * x, W.unit(up + go * 0.10 * math.sin(m * 1.3 + q * 2)), go, (42, 8, 53), FIRE)
            w.part = "bank"
            for s in (-1, 1):
                w.plate(c - up * 48 + side * s * 88, W.unit(up - side * s * 0.15), go, (34, 14, 53), BANK)
        w.part = "fall"                                        # the river leaps out and falls to the lake in strands
        p, go = L[-1], W.unit(L[-1] - L[-2])
        d = W.unit(p)
        go = W.unit(go - d * (go @ d))
        side = np.cross(go, d)
        for q in range(7):
            x = (q - 3) * 21.0
            foot = (d * 482 + go * (150 + 10 * math.sin(q * 2.1)) + side * x * 1.5)
            s = np.linspace(0, 1, 40)[:, None]
            a = p - d * 62 + side * x
            line = (1 - s) ** 2 * a + 2 * s * (1 - s) * (a + go * 165 - d * 10) + s ** 2 * foot
            w.rod(line, 17, 7, 46, W.BLUE if q in (1, 5) else FIRE, normal=go, fill=0.88)
        w.part = "mouth"
        w.ring(p, W.unit(L[-1] - L[-2]), 118, 20, 16, 26, W.BLUE)
        foot = W.unit(d * 482 + go * 150)
        for j in range(3):                                     # rings that spread from where it lands
            w.ring(foot * 484, foot, 70 + 38 * j, 14, 9, 14 + 7 * j, W.BLUE if j == 1 else FIRE)
    w.part = "crater"                                          # steps down into the mountain's mouth, open where each river leaves
    slope = W.unit(np.array([44.0, 19.0]))
    for j in range(8):
        rad, high = 592 - 19 * j, 942 - 45 * j
        count = round(math.tau * rad / 60)
        for q in range(count):
            f = math.tau * (q + 0.5 * (j % 2)) / count
            o = _x * math.cos(f) + _y * math.sin(f)
            p = o * rad + AXIS * high
            if min(np.linalg.norm(L[:3] - p, axis=1).min() for L in RIVERS) < 124:
                continue
            w.plate(p, o * slope[0] - AXIS * slope[1], np.cross(AXIS, o), (45, 9, 54), W.BLUE if j in (0, 7) else ROCK if j % 3 else BANK)
    w.part = "pool"                                            # a gold pool on the crater's floor, with a hole in the middle to dive through
    for j in range(6):
        rad = 140 + 52 * j
        count = round(math.tau * rad / 52)
        for q in range(count):
            f = math.tau * (q + 0.5 * (j % 2)) / count
            o = _x * math.cos(f) + _y * math.sin(f)
            w.plate(o * rad + AXIS * (612 + 5 * math.sin(3 * f + j)), AXIS, np.cross(AXIS, o), (45, 8, 45), W.BLUE if j == 0 else FIRE)
    w.part = "crust"                                           # the mountain itself: slabs of rock between the tubes, with cracks to look through
    slabs = W.fibonacci(70) @ W.frame([.6, .3, .74]).T
    line = np.concatenate(RIVERS)
    for d in W.fibonacci(2900):
        near = np.sort(-(slabs @ d))[:2]
        p = d * (905 + 14 * math.sin(int(np.argmax(slabs @ d)) * 1.9))
        if near[1] - near[0] < 0.013 or np.linalg.norm(line - p, axis=1).min() < 146 or (p @ AXIS > 560 and np.linalg.norm(p - AXIS * (p @ AXIS)) < 610):
            continue
        w.plate(p, d, W.tangent_pair(d)[0], (59, 10, 59), BANK)
    for L in RIVERS:
        w.ring(L[0], W.unit(L[1] - L[0]), 116, 18, 14, 24, W.BLUE)
    w.part = "lake"                                            # the lake shines through the cracks between plates of cold crust
    G = W.unit(rng.normal(size=(6, 3)))
    mids = W.fibonacci(64) @ W.frame([.2, .4, .9]).T
    for i, d in enumerate(W.fibonacci(900)):
        near = np.sort(-(mids @ d))[:2]
        plate = int(np.argmax(mids @ d))
        crack = near[1] - near[0] < 0.055
        if crack:
            w.plate(d * 450, d, W.tangent_pair(d)[0], (44, 7, 44), FIRE)
        else:
            w.plate(d * (462 + 9 * math.sin(plate * 2.3)), W.unit(d + 0.10 * G[plate % 6]), W.tangent_pair(d)[0], (45, 13, 45), (ROCK, W.BLUE, BANK)[plate % 3])
            if i % 5 == 0:
                w.sow(d * 476, d, (W.BED, W.LEDGE)[plate % 2])
    w.part = "drip"                                            # drips of cooled lava under the tubes, and in them
    P = np.array([p for p, _ in seats])
    under = []
    for L in RIVERS:
        for m in range(2, len(L) - 2):
            under.append(L[m] - W.unit(L[m]) * 80)
    for j, p in enumerate(under):
        d = W.unit(p)
        u, v = W.tangent_pair(d)
        for s in range(2):
            a = rng.uniform(0, math.tau)
            x = p + (u * math.cos(a) + v * math.sin(a)) * rng.uniform(10, 74)
            long = rng.uniform(60, 190)
            w.rod(np.array([x - d * long * t for t in np.linspace(0, 1, 20)]), 15, 15, 32, (ROCK, BANK)[(j + s) % 2], normal=u, fill=0.86, taper=lambda t: 1 - 0.75 * t)
        w.sow(p - d * 8, -d, W.WATER)
    order = rng.permutation(len(seats))
    for i, j in enumerate(Q.spaced(P[order], 190, 90)):
        p, nrm = seats[order[j]]
        w.sow(p + nrm * 6, nrm, (W.CLIMB, W.BASKET)[i % 2])


def eye(at, to, fov=84):
    return {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}


_L = RIVERS[2]
_e = W.unit(_L[-1])
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 34, "radius": 1010, "distance": 1.0, "centreOrigin": True, "fov": 48},
    "tube": eye(_L[5] + W.unit(_L[5]) * 8, _L[11], 92),
    "fall": eye(_e * 640 + W.unit(_L[-1] - _L[-3]) * 420, _e * 700 - W.unit(_L[-1] - _L[-3]) * 60, 92),
    "crater": eye(AXIS * 1150 + _x * 200, AXIS * 860 - _x * 260, 92),
}
PARTS = {"nucleus": "Pterosaurs", "membrane": "Highdive", "cytoplasm": ("Cavern", "clumps"), "sky": "Cavemouth"}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 9, "cap": 12, "sites": W.WATER, "scale": 1.6},
    {"species": "CaveFlower", "element": "Space", "count": 9, "cap": 12, "sites": W.CLIMB, "scale": 0.9},
    {"species": "TubeWorm", "element": "Time", "count": 9, "cap": 12, "sites": W.BED, "scale": 1.3},
    {"species": "StarMoss", "element": "Space", "count": 9, "cap": 12, "sites": W.LEDGE, "scale": 1.6},
    {"species": "GhostBells", "element": "Space", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Time"), ("Harvestman", "Mass"), ("Wisp", "Charge"), ("Wisp", "Space"), ("Copepod", "Charge"), ("Glasscud", "Time"))]
HIVES = []
