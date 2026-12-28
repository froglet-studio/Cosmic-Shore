"""A night market that has no end: two streets of stalls crossing right round the world, awnings, wares, and lanterns strung over the way.

Every stall sells one kind of thing, piled the way that thing piles: round fruit in pyramids, cloth in rolls, pots in stacks, rugs hung up.
"""
import math

import numpy as np

import land
import world as W

KEY = "market"
SEED = 739
NAME = "The Night Market"
DESCRIPTION = "Two streets of striped stalls run right round the world and cross twice. Fly low between the counters under strings of lanterns, or skim the awnings and drop in where the roofs part."
ORIGIN = {
    "maker": "many small keepers who settled along the way that everyone already took",
    "today": "creatures cross each other's paths and trade nothing (ECOSYSTEM 41.3)",
    "needs": "a place where unlike things are worth more side by side",
}
H = W.frame([0.35, 0.8, 0.48], [0.9, -0.3, -0.2])
STREETS = [(H[:, 0], H[:, 1]), (W.unit(H[:, 0] * 0.35 + H[:, 1] * 0.94), H[:, 2])]
N = 16


def spot(s, f):
    """(up, along the street, across it) at angle f of street s"""
    a, b = STREETS[s]
    b = W.unit(b - a * (a @ b))
    d = a * math.cos(f) + b * math.sin(f)
    go = -a * math.sin(f) + b * math.cos(f)
    return d, go, np.cross(d, go)


def crossing(s, f):
    d, _go, _x = spot(s, f)
    a, b = STREETS[1 - s]
    n = W.unit(np.cross(a, b))
    return abs(d @ n) < 0.29


def lamp(w, c, up, x, r, team):
    z = np.cross(up, x)
    n = 8
    for j, (h, q) in enumerate(((-0.62, 0.74), (0.0, 1.0), (0.62, 0.74))):
        for i in range(n):
            e = math.tau * (i + 0.5) / n
            o = x * math.cos(e) + z * math.sin(e)
            w.plate(c + o * r * q + up * r * h, W.unit(o + up * h * 0.6), np.cross(up, o), (r * 0.56, 5, 2 * r * q * math.tan(math.pi / n) * 0.93), team)


def wares(w, kind, c, up, go, x, team, trim):
    """What is on the counter. c is the middle of its top."""
    w.part = "ware"
    if kind == 0:                                                # fruit, in pyramids
        for g in (-1, 1):
            for j, m in enumerate((3, 2, 1)):
                for a in range(m):
                    for b in range(min(m, 2)):
                        p = c + go * (g * 44 + (a - (m - 1) / 2) * 21) + x * (b - (min(m, 2) - 1) / 2) * 21 + up * (11 + 17 * j)
                        w.plate(p, up, go, (17, 15, 17), trim if (a + j) % 2 else team)
    elif kind == 1:                                              # rolls of cloth on their ends
        for a in range(7):
            q = 34 + 26 * ((5 * a) % 7) / 7
            w.plate(c + go * (a - 3) * 23 + up * (q / 2 + 4), x, up, (17, 17, q), W.TEAMS[a % 3])
    elif kind == 2:                                              # pots, stacked
        for g in (-1, 0, 1):
            for j in range(3):
                n, r = 6, (19, 15, 10)[j]
                for i in range(n):
                    e = math.tau * (i + 0.5 * j) / n
                    o = go * math.cos(e) + x * math.sin(e)
                    w.plate(c + go * g * 50 + o * r + up * (12 + 21 * j), o, np.cross(up, o), (18, 5, 2 * r * math.tan(math.pi / n) * 0.9), team if j % 2 else trim)
    else:                                                        # books and boxes in rows
        for a in range(6):
            for j in range(1 + (3 * a) % 4):
                w.plate(c + go * (a - 2.5) * 26 + up * (9 + 14 * j), up, x, (22, 11, 34), W.TEAMS[(a + j) % 3])


def stall(w, s, f, side, k):
    d, go, x = spot(s, f)
    x = x * side
    team, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    c = d * 460 + x * 122
    up = W.unit(c)
    x = W.unit(x - up * (x @ up))
    w.part = "counter"
    for a in range(4):
        w.plate(c + go * (a - 1.5) * 39 + up * 34, up, go, (50, 8, 37), team)
        w.plate(c + go * (a - 1.5) * 39 - x * 26 + up * 13, x, go, (30, 7, 37), W.BLUE if a % 2 else team)
    w.part = "post"
    tall = 142 + 14 * ((7 * k) % 3)
    for g in (-1, 1):
        w.rod([c + go * g * 80 - x * 30, c + go * g * 80 - x * 30 + up * (tall - 16)], 9, 9, 44, trim)
        w.rod([c + go * g * 80 + x * 42, c + go * g * 80 + x * 42 + up * (tall + 26)], 9, 9, 44, trim)
    w.part = "awning"                                            # stripes from the back down over the street, with a cut edge
    for a in range(8):
        col = team if a % 2 else W.BLUE
        g = (a - 3.5) * 23.5
        run = -x * 104 - up * 48
        n = np.cross(go, run)
        w.plate(c + go * g + up * (tall + 14) + x * 2, n, run, (22, 6, 56), col)
        w.plate(c + go * g + up * (tall - 12) - x * 54, n, run, (22, 6, 56), col)
        w.plate(c + go * g + up * (tall - 38) - x * 82, x, up, (20, 5, 26), col)
    if k % 2:
        w.part = "rug"                                           # hung up behind
        for a in range(5):
            for j in range(3):
                w.plate(c + go * (a - 2) * 31 + x * 46 + up * (52 + 31 * j), x, go, (29, 5, 29), trim if (a in (0, 4) or j != 1) else W.TEAMS[(k + 2) % 3])
    wares(w, k % 4, c + up * 38, up, go, x, W.TEAMS[(k + 2) % 3], trim)
    if k % 3 == 0:
        w.sow(c + up * (tall + 38) + x * 40, up, W.BASKET)
    w.sow(W.unit(c + x * 108) * 460, up, (W.BED, W.CLIMB, W.LEDGE)[k % 3])


def build(w):
    k = 0
    for s in (0, 1):
        for i in range(N):
            f = math.tau * (i + 0.5) / N
            for side in (-1, 1):
                if not crossing(s, f):
                    stall(w, s, f, side, k)
                k += 1
            d, go, x = spot(s, math.tau * i / N)                 # lanterns between, on a line from side to side
            if crossing(s, math.tau * i / N):
                continue
            w.part = "line"
            for g in (-1, 1):
                w.rod([d * 456 + x * g * 172, d * 726 + x * g * 172], 11, 11, 52, W.BLUE)
            sag = [d * (722 - 62 * (1 - (q / 4) ** 2)) + x * q * 40 for q in range(-4, 5)]
            w.rod(np.array(sag), 5, 5, 38, W.BLUE)
            w.part = "lamp"
            for q in (-3, -1, 1, 3):
                lamp(w, d * (722 - 62 * (1 - (q / 4) ** 2) - 34) + x * q * 40, d, x, 22 if q % 3 else 17, W.TEAMS[(i + (q + 3) // 2) % 3])
    n = W.unit(np.cross(*STREETS[0]))                            # where the streets cross, a great lantern
    m = W.unit(np.cross(*STREETS[1]))
    hub = W.unit(np.cross(n, m))
    for s in (-1, 1):
        w.part = "lamp"
        a, b = W.tangent_pair(hub * s)
        for j in range(9):
            t = math.pi * (j + 1) / 10
            r = 128 * math.sin(t)
            q = max(8, 2 * round(math.tau * r / 58))
            for i in range(q):
                if i % (q // 4) == 0 and 2 <= j <= 6:
                    continue                                     # four tall ways in
                e = math.tau * i / q
                o = a * math.cos(e) + b * math.sin(e)
                w.plate(hub * s * (820 + 150 * math.cos(t)) + o * r, W.unit(o * math.sin(t) + hub * s * math.cos(t)), np.cross(hub * s, o), (42, 7, math.tau * r / q * 0.93), W.TEAMS[1 if s > 0 else 0] if j % 4 else W.TEAMS[2])
        w.sow(hub * s * 992, hub * s, W.BASKET)
    w.part = "paving"
    lines = np.array([spot(s, f)[0] for s in (0, 1) for f in np.linspace(0, math.tau, 180)])
    rows = 29
    for j in range(rows):
        b = math.pi * (j + 0.5) / rows
        q = max(4, round(math.tau * 450 * math.sin(b) / 62))
        for i in range(q):
            e = math.tau * (i + 0.5 * (j % 2)) / q
            c = H @ np.array([math.sin(b) * math.cos(e), math.sin(b) * math.sin(e), math.cos(b)])
            near = math.acos(np.clip((lines @ c).max(), -1, 1))
            w.plate(c * 449, c, np.cross(H[:, 2], c), (40, 6, math.tau * 450 * math.sin(b) / q * 0.92), W.TEAMS[2] if near < 0.13 and (i + j) % 2 else W.BLUE)
            if near > 0.5 and (i + 3 * j) % 9 == 0:
                w.sow(c * 455, c, (W.WATER, W.BED)[j % 2])
    land.first(w, "lamp", "ware", "awning", "counter")


def by(s, f, a, r, df, ta, tr, fov=90):
    d, go, x = spot(s, f)
    e, _g, y = spot(s, f + df)
    return {"pos": (d * r + x * a).tolist(), "target": (e * tr + y * ta).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "street": by(0, 0.62, 0, 560, 0.7, 0, 560, 96),
    "stall": by(0, 1.02, -60, 590, 0.14, 150, 540, 88),
    "roofs": by(1, 0.55, -40, 850, 0.8, 0, 560, 90),
    "crossing": by(1, 0.9, 60, 640, 0.75, 0, 800, 96),
}
PARTS = {"nucleus": "Paperlamps", "membrane": "Paperdragon", "cytoplasm": ("Procession", "streams"), "sky": "Justcameinformilk"}
FLORA = [
    {"species": "Calla", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Orchid", "element": "Time", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Space", 5), ("Firefly", "Charge", 6), ("Hare", "Mass", 4), ("Swallow", "Time", 5), ("Beetle", "Mass", 5), ("Hummingbird", "Charge", 4))]
HIVES = []
