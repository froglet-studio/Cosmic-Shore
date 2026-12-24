"""Six atolls that share one sea: a surface to break through, reef walls that drop from it to the bed, and a blue hole in every lagoon.

Each atoll is hollow. Its wall is spur and groove, the way surf cuts a living reef: fins of coral with sand chutes between them, and
broad table corals out on the ledges. The swell bends round every reef and breaks on it. Two passes lead in through each rim; in the
lagoon the floor falls away into a shaft, and the shaft opens on a hall inside the reef.
"""
import math

import numpy as np

import detail
import land
import world as W

KEY = "atoll"
SEED = 241
NAME = "Atoll"
DESCRIPTION = "Six ring reefs under one sea. Skim the swell, slip through a pass into a lagoon, drop down its blue hole into the hall inside the reef, and leave through the coral fins."
ORIGIN = {
    "maker": "a thousand generations of small builders, each growing on the ones before it and always up towards the light",
    "today": "coral here grows from its own crystal and never builds on the dead coral under it (ECOSYSTEM 34)",
    "needs": "a plant that takes root on standing mass of its own kind, and grows only where nothing stands over it",
}
SEA, BED = 880.0, 440.0
TILT = W.frame([0.45, 0.75, 0.5], [0.8, -0.3, 0.2])
HEARTS = [TILT @ np.array(d, float) for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0), (0, -1, 0), (0, 0, -1))]
SIZE = (0.44, 0.38, 0.42, 0.36, 0.45, 0.40)


def rim(k, a):
    """How far the reef's edge lies from its middle at bearing a, in radians."""
    return SIZE[k] * (1 + 0.10 * math.sin(2 * a + k) + 0.06 * math.sin(3 * a + 2.1 * k) + 0.025 * math.sin(7 * a + k))


def at(k, a, th, high):
    u, v = W.tangent_pair(HEARTS[k])
    return (HEARTS[k] * math.cos(th) + (u * math.cos(a) + v * math.sin(a)) * math.sin(th)) * high


def passes(k, a):
    """True in the two gaps in each rim."""
    return any(abs((a - p + math.pi) % math.tau - math.pi) < 0.15 for p in (0.9 + k, 3.8 + 1.3 * k))


def reefs(w):
    for k in range(6):
        own, other = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
        w.part = "crest"                                        # the edge the surf breaks on: two heavy rows, broken by the passes
        n = round(math.tau * SIZE[k] * SEA / 36)
        for row, (back, high, wide) in enumerate(((0.0, 868, 26), (0.036, 860, 24), (0.070, 850, 22))):
            for j in range(n):
                a = math.tau * (j + 0.5 * (row % 2)) / n
                if passes(k, a):
                    continue
                p, q = at(k, a - 0.02, rim(k, a - 0.02) - back, high), at(k, a + 0.02, rim(k, a + 0.02) - back, high)
                c = (p + q) / 2
                w.plate(c, c, q - p, (wide, 9 if row == 0 else 6, math.tau * (rim(k, a) - back) * high / n * 0.88), W.BLUE if row == 1 else own)
        w.part = "spur"
        fins = 46
        for j in range(fins):
            a = math.tau * j / fins
            if passes(k, a):
                continue
            groove = j % 2
            stop = 1.0 if j % 4 != 1 else 0.62
            pts = []
            for t in np.linspace(0.03, stop, 22):
                b = a + 0.05 * math.sin(4 * t + j)
                th = rim(k, b) + (0.006 if groove else 0.028) + 0.19 * t ** 2.3 + 0.014 * math.sin(9 * t + 1.7 * j)
                pts.append(at(k, b, th, 856 - (856 - BED - 6) * t))
            if groove:
                w.rod(pts, 24, 5, 38, W.BLUE, normal=lambda c, k=k: c - HEARTS[k] * (c @ HEARTS[k]))
            else:                                               # a fin stands on edge, thick at the top where the coral lives
                side = lambda c, k=k: np.cross(HEARTS[k], c)
                w.rod(pts, 44, 9, 38, lambda i, n, own=own, other=other, j=j: other if (i + j) % 5 == 0 else own, normal=side, taper=lambda t: 1.15 - 0.45 * t)
        w.part = "lagoon"                                       # the floor in rings, falling towards the hole
        hole = 0.105
        for q in range(5):
            f = (q + 0.5) / 5
            n = None
            pts = []
            for a in np.linspace(0, math.tau, 80, endpoint=False):
                th = hole + (rim(k, a) - 0.095 - hole) * f
                pts.append(at(k, a, th, 838 - 74 * (1 - f) ** 1.5))
            w.rod(pts, 21, 5, 39, W.BLUE if q % 2 else other, normal=lambda c: c, closed=True)
        w.part = "blue hole"
        for i in range(12):
            a = math.tau * i / 12
            pts = [at(k, a + 0.5 * t, hole * (1 - 0.2 * math.sin(math.pi * t)) + 0.10 * max(0, t - 0.6) ** 1.5, 752 - 200 * t) for t in np.linspace(0, 1, 12)]
            w.rod(pts, 24, 6, 36, W.BLUE if i % 3 == 0 else W.TEAMS[(k + 2) % 3], normal=lambda c, k=k: c - HEARTS[k] * (c @ HEARTS[k]))
        c0 = HEARTS[k]
        for i in range(4):
            w.sow(at(k, math.tau * i / 4 + k, SIZE[k] * 0.62, 822), W.unit(at(k, math.tau * i / 4 + k, SIZE[k] * 0.62, 822)), W.WATER)
        w.sow(c0 * 452, c0, W.BASKET)


def tables(w):
    """Table corals on the walls: round shelves one over another, each on a stem that leans out from the reef."""
    w.part = "table"
    rng = np.random.default_rng(SEED + 1)
    for k in range(6):
        for i in range(7):
            a = math.tau * (i + 0.3 * (k % 3)) / 7 + 0.1
            t = 0.12 + 0.62 * ((i * 3 + k) % 7) / 6
            foot = at(k, a, rim(k, a) + 0.03 + 0.19 * t ** 2.3, 856 - (856 - BED) * t)
            up = W.unit(foot)
            out = W.unit(foot - HEARTS[k] * (foot @ HEARTS[k]))
            size = rng.uniform(38, 62)
            c = foot + out * (size + 32) + up * 16
            u, v = W.tangent_pair(up)
            own = W.TEAMS[(k + 1 + i % 2) % 3]
            w.rod([foot + out * 26 - up * 12, foot + out * (size * 0.5 + 30) - up * 6, c - up * 8], 14, 12, 22, own, normal=up)
            for ring, (r, wide) in enumerate(((0.98, 0.20), (0.70, 0.28), (0.36, 0.30))):
                n = max(6, round(math.tau * size * r / 27))
                for j in range(n):
                    b = math.tau * (j + 0.5 * ring) / n
                    g = u * math.cos(b) + v * math.sin(b)
                    lift = 5 * r * r + 3 * math.sin(3 * b + i)
                    w.plate(c + g * size * r + up * lift, W.unit(up - g * 0.2 * r), np.cross(up, g), (size * wide, 6, math.tau * size * r / n * 0.84), W.BLUE if ring == 0 else own)
            w.sow(c + up * 10, up, W.LEDGE)


def sea(w):
    """The swell: lines of crests that bend round each reef, and break into a curling lip where they meet it."""
    V, _F = land.ball(6)
    H = np.array(HEARTS)
    off = np.full(len(V), 9.0)
    for k in range(6):
        u, v = W.tangent_pair(H[k])
        th = np.arccos(np.clip(V @ H[k], -1, 1))
        a = np.arctan2(V @ v, V @ u)
        edge = SIZE[k] * (1 + 0.10 * np.sin(2 * a + k) + 0.06 * np.sin(3 * a + 2.1 * k))
        off = np.minimum(off, th - edge)
    w.part = "swell"
    for q, d in enumerate((0.055, 0.115, 0.185, 0.265, 0.36, 0.47)):
        for run in land.lines(off, d):
            long = land.span(run)
            if long < 0.2:
                continue
            C, G, L = land.even(run, max(5, round(long * SEA / 42)))
            for j, (c, g, l) in enumerate(zip(C, G, L)):
                near = int((H @ c).argmax())
                back = W.unit(np.cross(g, c))
                back = back if back @ H[near] < 0 else -back     # away from the reef
                if q == 0:                                      # the breaker: a face, and a lip thrown forward over it
                    if j % 11 > 8:
                        continue
                    w.plate(c * 893, W.unit(back - c * 0.4), g, (28, 6, l * SEA * 0.88), W.TEAMS[(near + 2) % 3])
                    w.plate(c * 914 - back * 15, W.unit(c + back * 0.4), g, (22, 5, l * SEA * 0.84), W.BLUE)
                elif (j // 9 + q) % 4:                          # farther out the crests are long, low and broken
                    lean = W.unit(c + back * 0.35)
                    w.plate(c * (SEA + 4), lean, g, (20 if q < 3 else 15, 5, l * SEA * 0.88), W.BLUE if q != 3 else W.TEAMS[(near + 2) % 3])


def islets(w):
    """Crescents of sand on the rims, open towards the lagoon."""
    w.part = "islet"
    for k in range(6):
        for i in range(4):
            a0 = math.tau * i / 4 + 0.35 * k + 0.4
            if passes(k, a0):
                a0 += 0.35
            for row in range(3):
                n = 7 - row
                for j in range(n):
                    x = (j - (n - 1) / 2) * 0.095
                    a = a0 + x
                    c = at(k, a, rim(k, a) - 0.045 - 0.030 * row - 0.8 * x * x, 885 + 9 * row - 60 * x * x)
                    q = at(k, a + 0.01, rim(k, a + 0.01) - 0.045 - 0.030 * row, 885)
                    w.plate(c, c, q - at(k, a, rim(k, a) - 0.045 - 0.030 * row, 885), (22, 6, 0.095 * rim(k, a) * 885 * 0.88), W.TEAMS[(k + 2) % 3] if row != 1 else W.BLUE)
            p = at(k, a0, rim(k, a0) - 0.075, 910)
            w.sow(p, W.unit(p), W.CLIMB)


def bed(w):
    """Sand on the core, rippled across the current that runs between the reefs."""
    w.part = "sand"
    f = detail.wander(SEED + 5, 2.0)
    for k, run in enumerate(detail.streams(f, 0.078, longest=70, shortest=8, tries=1100, seed=SEED)):
        near = int((np.array(HEARTS) @ run[len(run) // 2]).argmax())
        w.rod(run * (BED - 2), 18, 5, 39, W.BLUE if k % 3 == 1 else W.TEAMS[(near + k % 2) % 3], normal=lambda c: c)
        if k % 3 == 0:
            d = run[len(run) // 2]
            w.sow(d * (BED + 8), d, W.BED)


def build(w):
    reefs(w)
    islets(w)
    sea(w)
    tables(w)
    bed(w)


def seen(k, a, th, high, a2, th2, high2, fov=84):
    p = at(k, a, th, high)
    return {"pos": p.tolist(), "target": at(k, a2, th2, high2).tolist(), "fov": fov, "up": W.unit(p).tolist()}


SHOTS = {
    "whole": {"azimuth": 35, "elevation": 28, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "lagoon": seen(2, 1.0, 0.72, 1080, 1.0, 0.0, 800),
    "wall": seen(0, 2.0, 0.80, 640, 2.3, 0.46, 690, 88),
    "hole": seen(4, 0.5, 0.20, 890, 0.5, 0.0, 700, 88),
    "hall": seen(1, 2.6, 0.24, 500, 0.6, 0.12, 720, 94),
}
PARTS = {"nucleus": "Radiolarian", "membrane": "Shoal", "cytoplasm": ("Minnow", "clumps"), "sky": "Murk"}
FLORA = [
    {"species": "Anemone", "element": "Time", "count": 10, "cap": 14, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Coral", "element": "Time", "count": 12, "cap": 16, "sites": W.BED, "scale": 1.8},
    {"species": "SeaFan", "element": "Space", "count": 5, "cap": 7, "sites": W.BASKET, "scale": 0.8},
    {"species": "Lotus", "element": "Mass", "count": 8, "cap": 12, "sites": W.WATER, "scale": 0.6},
    {"species": "TableCoral", "element": "Mass", "count": 8, "cap": 12, "sites": W.CLIMB, "scale": 1.0},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ray", "Mass"), ("Salp", "Space"), ("Copepod", "Space"), ("Tern", "Time"), ("Glasscud", "Mass"), ("FanWorm", "Time"), ("Sawfish", "Charge"))]
HIVES = []
