"""One glasshouse that runs right round the world and joins up, so that a flight through it never has to end.

Four times on the way the long house opens into a high round palm house. Only the ribs and glazing bars are drawn, since a pane would hide
the garden, and here and there a vent stands open.
"""
import math

import numpy as np

import land
import world as W

KEY = "glasshouse"
SEED = 769
NAME = "The Glasshouse"
DESCRIPTION = "One long glasshouse that runs right round the world and joins up again. Fly the central walk between the beds, rise into four palm houses, and leave by any open vent."
ORIGIN = {
    "maker": "a skin grown not to keep things out but to keep a season in",
    "today": "every plant here lives in the same weather (ECOSYSTEM 41.3)",
    "needs": "an inside that is warmer than the outside",
}
B = W.frame([0.5, 0.62, 0.6], [0.8, -0.5, -0.1])
WALK, HALF, WALL = 560.0, 112.0, 66.0                            # how high the walk is, half the width, how tall the side walls are
HOUSES, DOME = 4, 205.0
RIBS = 76


def at(f):
    """(up, along, across) an angle f round"""
    d = B[:, 0] * math.cos(f) + B[:, 1] * math.sin(f)
    return d, -B[:, 0] * math.sin(f) + B[:, 1] * math.cos(f), B[:, 2]


def profile(n):
    """The outline of the long house from one foot to the other: a wall, a round roof, a wall."""
    pts = [(-HALF, 0.0), (-HALF, WALL)]
    pts += [(-HALF * math.cos(a), WALL + HALF * 0.92 * math.sin(a)) for a in np.linspace(0, math.pi, n)[1:-1]]
    return pts + [(HALF, WALL), (HALF, 0.0)]


def in_house(f):
    g = (f + math.pi / HOUSES) % (math.tau / HOUSES) - math.pi / HOUSES
    return abs(g) < 0.95 * DOME / WALK


def long_house(w):
    P = profile(8)
    step = math.tau / RIBS
    for i in range(RIBS):
        f = step * i
        if in_house(f):
            continue
        d, go, x = at(f)
        w.part = "rib"
        for j, ((a0, h0), (a1, h1)) in enumerate(zip(P[:-1], P[1:])):
            p, q = d * (WALK + h0) + x * a0, d * (WALK + h1) + x * a1
            w.plate((p + q) / 2, go, q - p, (15, 11, np.linalg.norm(q - p) * 0.93), W.TEAMS[1] if i % 4 == 0 else W.TEAMS[0])
        g = f + step / 2
        if in_house(g + step / 2):
            continue
        e, along, _x = at(g)
        for j, (a, h) in enumerate(P[1:-1]):                     # the bars that run lengthwise
            w.part = "bar"
            r = WALK + h
            w.plate(e * r + x * a, W.unit(e * h * 0.5 + x * a), along, (7, 6, step * r - 19), W.BLUE)
        w.part = "ridge"
        w.plate(e * (WALK + WALL + HALF * 0.92 + 17), x, along, (22, 6, step * (WALK + 190) * 0.86), W.TEAMS[1])
        w.part = "vent"
        if i % 5 == 2:                                           # a run of vents, propped open
            for s in (-1, 1):
                o = W.unit(e + x * s * 0.62)
                c = e * (WALK + WALL + 58) + x * s * 104
                w.plate(c + o * 26, W.unit(o + x * s * 0.9 - e * 0.2), along, (58, 6, 36), W.TEAMS[2])
    w.part = "walk"
    n = 150
    for i in range(n):
        f = math.tau * i / n
        d, go, x = at(f)
        L = math.tau * (WALK - 6) / n * 0.9
        w.plate(d * (WALK - 6), d, go, (38, 6, L), W.BLUE if i % 2 else W.TEAMS[1])
        if in_house(f):
            continue
        for s in (-1, 1):                                        # the beds, raised, with a kerb to the walk
            w.part = "bed"
            w.plate(d * (WALK + 2) + x * s * 70, d, go, (62, 10, L), W.BLUE)
            w.plate(d * (WALK + 9) + x * s * 34, x, go, (24, 6, L), W.TEAMS[2])
            if i % 6 == (0 if s > 0 else 3):
                w.sow(d * (WALK + 9) + x * s * 72, d, (W.BED, W.CLIMB, W.LEDGE)[(i // 6) % 3])
            w.part = "walk"
    w.part = "leg"
    for i in range(0, RIBS, 2):                                  # what it stands on
        d, go, x = at(math.tau * i / RIBS)
        for s in (-1, 1):
            w.rod([d * 458 + x * s * 58, d * (WALK - 16) + x * s * 96], 12, 12, 46, W.TEAMS[2 if i % 4 else 1])


def palm_house(w, k):
    """A round house as high as three of the long one, with a gallery and a lantern on top."""
    d, go, x = at(math.tau * k / HOUSES)
    team = W.TEAMS[k % 3]
    line = [(DOME, 0.0), (DOME, 92.0)] + [(DOME * math.cos(a), 92 + 196 * math.sin(a)) for a in np.linspace(0, 1.27, 6)[1:]]
    n = 20
    for i in range(n):
        e = math.tau * (i + 0.5) / n
        o = go * math.cos(e) + x * math.sin(e)
        door = abs(math.sin(e)) * DOME < HALF * 0.98
        w.part = "dome"
        for j, ((r0, h0), (r1, h1)) in enumerate(zip(line[:-1], line[1:])):
            if (door and j < 2) or (j > 4 and i % 2):
                continue
            p, q = d * (WALK + h0) + o * r0, d * (WALK + h1) + o * r1
            w.plate((p + q) / 2, np.cross(d, o), q - p, (15, 10, np.linalg.norm(q - p) * 0.93), team)
        t = math.tau * i / n
        m = go * math.cos(t) + x * math.sin(t)
        for j, (r, h) in enumerate(line[1:]):
            if j > 3 and i % 2:
                continue
            wide = 2 * r * math.tan(math.pi / (n if j <= 3 else n / 2)) - 17
            if not (j == 0 and abs(math.sin(t)) * DOME < HALF):
                w.plate(d * (WALK + h) + m * r, W.unit(m * r + d * h), np.cross(d, m), (8, 7, max(wide, 10)), W.BLUE)
        w.part = "gallery"
        if abs(math.sin(t)) * DOME > HALF:
            w.plate(d * (WALK + 118) + m * (DOME - 38), d, np.cross(d, m), (30, 6, math.tau * (DOME - 38) / n * 0.92), W.TEAMS[(k + 1) % 3])
        w.part = "floor"
        for r in (182, 142):
            if abs(math.sin(t)) * r > 24:
                w.plate(d * (WALK - 6) + m * r, d, np.cross(d, m), (32, 7, math.tau * r / n * 0.92), W.BLUE if r > 150 else team)
    w.part = "lantern"
    for h, r in ((306, 52), (338, 44), (366, 26)):
        for i in range(8):
            e = math.tau * i / 8
            o = go * math.cos(e) + x * math.sin(e)
            w.plate(d * (WALK + h) + o * r, W.unit(o + d * (h - 306) / 60), np.cross(d, o), (24, 6, 2 * r * math.tan(math.pi / 8) * 0.92), W.TEAMS[(k + 2) % 3])
    for i in range(4):
        e = math.tau * (i + 0.5) / 4
        w.sow(d * (WALK + 1) + (go * math.cos(e) + x * math.sin(e)) * 100, d, W.BASKET)
    w.part = "leg"
    for i in range(10):
        e = math.tau * (i + 0.5) / 10
        o = go * math.cos(e) + x * math.sin(e)
        w.rod([W.unit(d * 458 + o * 160) * 458, d * (WALK - 18) + o * 178], 14, 14, 50, team)


def grounds(w):
    """Outside: clipped rounds and long lawns, in rings about the two ends of the axis."""
    w.part = "lawn"
    for s in (-1, 1):
        d = B[:, 2] * s
        a, b = W.tangent_pair(d)
        for j in range(13):
            t = 0.09 + j * 0.098
            m = max(5, round(math.tau * 452 * math.sin(t) / (62 if j % 3 else 40)))
            for i in range(m):
                e = math.tau * (i + 0.5 * (j % 2)) / m
                o = a * math.cos(e) + b * math.sin(e)
                c = d * math.cos(t) + o * math.sin(t)
                path = min(abs((e + 0.2 + q * math.tau / 8) % math.tau) for q in range(8)) * math.sin(t) * 452 < 26
                w.plate(c * (450 if j % 3 else 458), c, np.cross(d, o), (36, 7 if j % 3 else 18, math.tau * 452 * math.sin(t) / m * 0.92), W.TEAMS[1] if path else W.TEAMS[0] if j % 3 == 0 else W.BLUE)
        w.part = "fountain"
        for j, (r, h) in enumerate(((58, 476), (74, 520), (52, 580), (38, 640), (20, 700))):
            m = max(6, 2 * round(math.tau * r / 52))
            for i in range(m):
                e = math.tau * (i + 0.5 * j) / m
                o = a * math.cos(e) + b * math.sin(e)
                w.plate(d * h + o * r, W.unit(o + d * (0.3 if j else 0)), d, (17, 6, 40), W.TEAMS[2] if j else W.TEAMS[1])
        w.sow(d * 455 + a * 0, d, W.WATER)
        for i in range(6):
            e = math.tau * i / 6
            c = d * math.cos(0.72) + (a * math.cos(e) + b * math.sin(e)) * math.sin(0.72)
            w.sow(c * 462, c, W.WATER)
        w.part = "lawn"


def build(w):
    long_house(w)
    for k in range(HOUSES):
        palm_house(w, k)
    grounds(w)
    land.first(w, "bar", "rib", "dome", "ridge", "lantern", "walk")


def by(f, h, a, df, th, ta, fov=96):
    d, _g, x = at(f)
    e, _h, y = at(f + df)
    return {"pos": (d * (WALK + h) + x * a).tolist(), "target": (e * (WALK + th) + y * ta).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "walk": by(0.62, 78, 0, 0.5, 60, 0),
    "palms": by(-0.33, 120, 0, 0.4, 190, 0, 104),
    "outside": by(0.35, 330, 420, 0.3, 60, 0, 86),
    "dome": by(1.35, 60, 330, 0.22, 130, 0, 90),
}
PARTS = {"nucleus": "Vault", "membrane": "Palmhouse", "cytoplasm": ("Spoon", "streams"), "sky": "Glasshouse"}
FLORA = [
    {"species": "Orchid", "element": "Space", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.55},
    {"species": "Calla", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Trumpet", "element": "Charge", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hummingbird", "Charge", 6), ("Silkmoth", "Space", 5), ("Beetle", "Mass", 5), ("Firefly", "Charge", 5), ("Swallow", "Time", 4), ("Dragonfly", "Time", 5))]
HIVES = []
