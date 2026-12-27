"""An opera house for an audience of giants: boxes in tiers all the way round, two open stages, and the lights still up."""
import math

import numpy as np

import quilt as Q
import detail
import world as W

KEY = "opera"
SEED = 227
NAME = "House Lights"
DESCRIPTION = "Tier on tier of boxes ring this great round hall, and at either end a curtain has been drawn back from a stage with nothing behind it but the sky. The scenery has been left hanging on its ropes. Fly along the front of the balconies, round a painted moon, between the rings of a chandelier, skim the empty seats, and go out through the curtain to a full house of echoes."
ORIGIN = {
    "maker": "built: a hall made round so that everyone in it could hear one voice",
    "today": "the world lays the house; its creatures are the only company tonight",
    "needs": "a place that answers sound, so that a boost on the stage is heard from every box",
}
JADE, RUBY, GOLD = W.TEAMS
WALL = 1104.0
AXIS = W.unit(np.array([0.10, 0.98, 0.16]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


def angle(a, b):
    return math.acos(float(np.clip(a @ b, -1, 1)))


def turned(w, at, up, profile, colour, course=50, pane=52, thick=9):
    """A thing off a potter's wheel, in level courses. profile = [(height, radius)]; colour(t) for t up the profile, 0 to 1."""
    p = np.array(profile, float)
    walk = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    u, v = W.tangent_pair(up)
    n = max(2, int(round(walk[-1] / course)))
    for a in range(n):
        t = (a + 0.5) / n
        (h0, r0), (h1, r1), (h, r) = (tuple(np.interp(x * walk[-1], walk, p[:, j]) for j in (0, 1)) for x in (t - 0.5 / n, t + 0.5 / n, t))
        slant = math.hypot(h1 - h0, r1 - r0)
        many = max(6, int(round(math.tau * r / pane)))
        for b in range(many):
            f = math.tau * (b + 0.5 * (a % 2)) / many
            o = u * math.cos(f) + v * math.sin(f)
            go = W.unit(up * (h1 - h0) + o * (r1 - r0))
            out = W.unit(o * (h1 - h0) - up * (r1 - r0))
            w.plate(at + up * h + o * r, out, go, (math.tau * r / many * 0.92, thick, slant * 0.92), colour(t))


STAGES = [at(0, 0), at(0, math.pi)]
OPEN = 0.47                                                    # how wide a stage is, from its middle
TIERS = [(-0.80, RUBY), (-0.53, JADE), (-0.26, RUBY), (0.01, GOLD), (0.28, JADE), (0.55, RUBY), (0.82, JADE)]


def frame_at(lat, lon):
    """At a place on the wall: (out, along, up). Up is the way the building stands, not away from the core."""
    d = at(lat, lon)
    along = W.unit(np.cross(AXIS, d))
    return d, along, W.unit(np.cross(d, along))


def box(w, lat, lon, wide, team, k):
    """One box: a front that swells out over the hall, a floor, two chairs, and an arch between two columns behind it."""
    d, along, up = frame_at(lat, lon)
    c = d * 1040
    n = 5
    for i in range(n):                                         # the front, bowed like a chest of drawers, and a rail on it
        t = (i + 0.5) / n * 2 - 1
        bow = 40 * math.cos(t * math.pi / 2)
        face = W.unit(-d + along * t * 0.55)
        go = W.unit(np.cross(up, face))
        p = c + along * t * wide * 0.46 - d * (18 + bow)
        long = wide * 0.92 / n * (1.02 + 0.16 * abs(t))
        w.plate(p + up * 4, face, go, (78, 11, long), team)
        w.plate(p + up * 52, up, go, (17, 11, long), W.BLUE)
        if i % 2 == 0:
            w.plate(p - up * 46 + d * 10, W.unit(-d - up), go, (22, 9, long * 0.8), W.BLUE)
    for i in range(3):
        w.plate(c + along * (i - 1) * wide * 0.29 + d * 12 - up * 24, up, along, (52, 8, wide * 0.27), W.BLUE)
    for e in (-1, 1):
        w.plate(c + along * e * wide * 0.17 + d * 12 + up * 8, d, up, (30, 9, 50), W.BLUE)


def pillar(w, lat, lon, tall, team):
    """The column between two boxes, from one floor to the next."""
    d, along, up = frame_at(lat, lon)
    for i, (h, r) in enumerate(((-0.05, 40), (0.13, 24), (0.33, 22), (0.53, 24), (0.70, 42))):
        w.add(d * 1034 + up * h * tall, W.frame(up, d), (r, r, tall * (0.10 if r > 30 else 0.185)), team if r > 30 else W.BLUE)


def curtain(w, m, team):
    """Two halves of a curtain tied back at the sides, a scalloped pelmet over them, and the gilded arch they hang in."""
    lon0 = 0.0 if m is STAGES[0] else math.pi
    spot = lambda x, y, r: at(y, lon0 + x) * r
    H = OPEN * 0.93
    for e in (-1, 1):
        for j in range(9):
            x0 = OPEN * (0.95 - 0.098 * j)
            P = []
            for t in np.linspace(0, 1, 16):
                draw = 1 - 0.80 * math.sin(min(1.0, t / 0.68) * math.pi / 2) ** 1.6 if t < 0.68 else 0.20 + 0.22 * (t - 0.68) / 0.32
                x = OPEN * 0.95 - (OPEN * 0.95 - x0) * draw
                P.append(spot(e * x, H * (0.86 - 1.72 * t), 1082 + (13 if j % 2 else -13)))
            w.rod(P, 40, 11, 66, team, normal=W.unit, fill=0.94, taper=lambda t: 1.0 - 0.42 * math.exp(-((t - 0.66) / 0.2) ** 2))
        w.rod([spot(e * OPEN * (0.95 - 0.03 * i), -H * 0.33 - 0.02 * i, 1052) for i in range(8)], 24, 12, 34, W.BLUE, normal=W.unit)      # the cord
    for j in range(7):                                         # the pelmet, looped along the top
        x = (j - 3) * OPEN * 0.27
        for row in range(3):
            for i in range(4):
                t = (i + 0.5) / 4 * 2 - 1
                w.plate(spot(x + t * OPEN * 0.13, H * 0.93 - 0.052 * row - 0.05 * (1 - t * t), 1062 - 6 * row), m, W.unit(np.cross(AXIS, m)) + AXIS * t * 0.5, (46, 10, OPEN * 0.062 * 1062), W.BLUE if row == 2 else team)
    u, v = np.cross(AXIS, m), AXIS
    for ring, (a, size, deep) in enumerate(((OPEN * 1.09, 46, 40), (OPEN * 1.19, 34, 20))):
        n = 44
        for k in range(n):
            f = math.tau * (k + 0.5 * ring) / n
            c, s = math.cos(f), math.sin(f)
            q = (abs(c) ** 3.2 + abs(s) ** 3.2) ** (-1 / 3.2)   # a square with soft corners
            d = W.unit(m + (u * c + v * s) * q * math.tan(a))
            go = W.unit(-u * s + v * c)
            w.plate(d * (1074 - 24 * ring), d, go, (size, deep, 72), W.BLUE if ring else (GOLD if team != GOLD else JADE))


def chandelier(w, pole, team):
    """Four rings of lights on one stem, the widest lowest, with glass drops hung under every lamp."""
    c = pole * 1.0
    u, v = W.tangent_pair(pole)
    w.rod([c * 1050, c * 640], 16, 16, 46, W.BLUE, normal=u)
    for i, (r, R) in enumerate(((655, 215), (735, 165), (815, 115), (895, 68))):
        n = int(math.tau * R / 44)
        w.ring(c * r, pole, R, 20, 16, n, team, face="axis")
        for k in range(n):
            f = math.tau * k / n
            o = u * math.cos(f) + v * math.sin(f)
            if k % 2 == 0:
                w.add(c * (r + 22) + o * R, W.frame(pole, o), (12, 12, 26), W.BLUE, W.SHIELDED)                    # a candle
                w.add(c * (r - 30) + o * R, W.frame(pole, o), (9, 9, 32), W.BLUE)                                  # and what it shines through
            if k % max(2, n // 6) == 0:
                w.rod([c * (r + 6) + o * (R - 12), c * (r + 64) + o * 14], 8, 8, 36, W.BLUE, normal=o)


def moon(x, y):
    return x * x + y * y < 1 and (x - 0.42) ** 2 + (y - 0.12) ** 2 > 0.70


def cloud(x, y):
    return y > -0.42 and any((x - a) ** 2 + (y - b) ** 2 < q * q for a, b, q in ((-0.95, -0.2, 0.42), (-0.35, 0.18, 0.56), (0.35, 0.02, 0.50), (0.95, -0.2, 0.38), (0, -0.2, 0.6)))


def disc(x, y):
    return x * x + y * y < 0.34


def fly_scenery():
    """[(place, kind, size, team)]: what the stage hands left up, spaced out through the middle of the hall."""
    kinds = ("moon", "cloud", "sun", "cloud", "star", "cloud")
    out = []
    for i, d in enumerate(W.fibonacci(22)):
        if abs(d @ AXIS) > 0.72 or max(d @ m for m in STAGES) > 0.90:
            continue
        kind = kinds[i % 6]
        out.append((d * (690 + 75 * (i % 3)), kind, {"moon": 128, "cloud": 112, "sun": 120, "star": 112}[kind], W.TEAMS[(2, 0, 2, 1, 1, 0)[i % 6]]))
    return out


SCENERY = fly_scenery()


def flat(w, c, kind, size, team):
    """One painted flat: boards cut to an outline, a batten behind, and two ropes going up out of sight."""
    out = W.unit(c)
    d = W.unit(np.cross(AXIS, out) + 0.35 * out)               # it faces whoever is flying round the hall
    up = W.unit(AXIS - d * (AXIS @ d))
    along = np.cross(up, d)
    shape = {"moon": moon, "cloud": cloud, "sun": disc, "star": lambda x, y: x * x + y * y < 0.10}[kind]
    h = 0.27
    for i, y in enumerate(np.arange(-1.08, 1.09, h)):
        xs = [x for x in np.arange(-1.5, 1.5, 0.03) if shape(x, y)]
        if not xs:
            continue
        cuts = [xs[0]] + [x for q, x in zip(xs, xs[1:]) if x - q > 0.05] + [None]
        for a in cuts[:-1]:
            run = [x for x in xs if x >= a]
            run = [x for j, x in enumerate(run) if j == 0 or x - run[0] < 0.031 * (j + 1)]
            wide = run[-1] - run[0]
            n = max(1, int(round(wide / 0.46)))
            for k in range(n):
                x = run[0] + wide * (k + 0.5) / n
                w.plate(c + (along * x + up * y) * size, d, along, (h * size * 0.92, 11, max(16, wide * size / n * 0.94)), team)
    if kind in ("sun", "star"):
        n = 12 if kind == "sun" else 5
        for k in range(n):
            f = math.tau * k / n + math.pi / 2
            o = along * math.cos(f) + up * math.sin(f)
            if kind == "sun":
                w.plate(c + o * size * (0.88 if k % 2 else 0.96), d, o, (24, 11, 44 if k % 2 else 62), W.BLUE if k % 2 else team)
            else:
                for t, q in ((0.42, 56), (0.70, 38), (0.97, 20)):
                    w.plate(c + o * size * t, d, o, (q, 11, 0.27 * size), team)
    for e in (-1, 1):
        w.rod([c + up * e * size * 0.5 + d * 14 + out * 40, c + up * e * size * 0.5 + d * 14 + out * (1070 - np.linalg.norm(c))], 7, 7, 62, W.BLUE, normal=up)


def build(w):
    w.part = "curtain"
    for m, team in zip(STAGES, (RUBY, JADE)):
        curtain(w, m, team)
    w.part = "box"
    for i, (lat, team) in enumerate(TIERS):
        n = max(8, int(round(math.tau * math.cos(lat) * 1040 / 172)))
        for k in range(n):
            lon = math.tau * (k + 0.5) / n
            d = at(lat, lon)
            wide = math.tau * math.cos(lat) * 1040 / n
            clear = lambda q: all(max(abs(q @ np.cross(AXIS, m)), abs(q @ AXIS)) > math.sin(OPEN * 1.32) or q @ m < 0 for m in STAGES)
            if clear(d):
                box(w, lat, lon, wide, team, k)
            e = lon + math.pi / n
            if clear(at(lat, e)):
                pillar(w, lat, e, 0.27 * 1040, team)
    w.part = "chandelier"
    for s, team in ((1, GOLD), (-1, RUBY)):
        chandelier(w, AXIS * s, team)
    w.part = "scenery"
    for q in SCENERY:
        flat(w, *q)
    w.part = "seat"                                            # the stalls: every chair turned to the nearer stage
    chairs = []
    for lat in np.arange(-1.12, 1.13, 0.16):
        n = int(math.tau * math.cos(lat) * 450 / 62)
        for b in range(n):
            lon = math.tau * (b + 0.5) / n
            d = at(lat, lon)
            if abs(math.sin(lon)) < 0.22:                      # the aisles
                continue
            to = STAGES[0] if math.cos(lon) > 0 else STAGES[1]
            f = W.unit(to - d * (to @ d))
            team = W.TEAMS[int(round((lat + 1.12) / 0.16)) // 2 % 3]
            w.plate(d * 458 + f * 4, d, f, (40, 12, 30), team)
            w.plate(d * 474 - f * 17, f, d, (42, 9, 38), team)
            chairs.append(d)
    w.part = "wall"
    rows = 42
    for a in range(rows):
        lat = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(lat) * WALL / 84)))
        for b in range(n):
            d = at(lat, math.tau * (b + 0.5 * (a % 2)) / n)
            if any(d @ m > 0 and max(abs(d @ np.cross(AXIS, m)), abs(d @ AXIS)) < math.sin(OPEN * 1.12) for m in STAGES):
                continue
            w.plate(d * (WALL + 14), d, W.unit(np.cross(AXIS, d)), (74, 8, math.tau * math.cos(lat) * WALL / n * 0.93), W.BLUE)
    w.part = "aisle"
    for d in W.fibonacci(900):
        if min(angle(d, c) for c in chairs) > 0.085:
            w.plate(d * 442, d, W.unit(np.cross(AXIS, d)), (34, 6, 34), W.BLUE)
    bare = [d for d in W.fibonacci(420) if min(angle(d, c) for c in chairs) > 0.075]
    for k, j in enumerate(Q.spaced(np.array(bare) * 440, 105)):
        w.sow(bare[j] * 448, bare[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for s in (-1, 1):
        for k in range(16):
            d = at(s * (1.12 + 0.16 * (k % 2)), math.tau * k / 16)
            w.sow(d * (WALL - 6), -d, W.WATER)
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    detail.paint(w, box=W.TEAMS[2], curtain=W.TEAMS[1], seat=W.TEAMS[0], chandelier=W.TEAMS[0], scenery=W.TEAMS[0])


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


_d, _a, _u = frame_at(0.14, 1.35)
_m = next(q for q in SCENERY if q[1] == "moon")[0]
SHOTS = {
    "whole": {"azimuth": -55, "elevation": -5, "radius": 1010, "distance": 1.04, "centreOrigin": True, "fov": 48},
    "stage": eye(STAGES[0] * 560 + _y * 120 + AXIS * 60, STAGES[0] * 1080, AXIS, 92),
    "boxes": eye(_d * 830 - _a * 260, _d * 1040 + _a * 190, _u, 88),
    "scenery": eye(_m - W.unit(np.cross(AXIS, _m)) * 330 + W.unit(_m) * 40, _m, AXIS, 88),
}
PARTS = {"membrane": "Lampions", "nucleus": "Castle", "cytoplasm": ("Fairground", "clumps"), "sky": "Curtainup"}
FLORA = [
    {"species": "StarMoss", "element": "Mass", "count": 6, "cap": 8, "sites": W.CLIMB, "scale": 1.4},
    {"species": "CaveFlower", "element": "Charge", "count": 6, "cap": 8, "sites": W.LEDGE, "scale": 1.5},
    {"species": "GhostBells", "element": "Time", "count": 6, "cap": 8, "sites": W.BED, "scale": 1.3},
    {"species": "FallFern", "element": "Time", "count": 7, "cap": 9, "sites": W.WATER, "scale": 1.5},
    {"species": "MossBeard", "element": "Charge", "count": 6, "cap": 8, "sites": W.WATER, "scale": 1.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Flittermouse", "Time"), ("Flittermouse", "Space"), ("Firefly", "Charge"), ("Silkmoth", "Mass"), ("Beetle", "Mass"), ("Harvestman", "Space"))]
HIVES = []
