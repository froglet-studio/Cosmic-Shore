"""The inside of a bread oven on the morning of a feast: a plaited wreath right round the core, and pretzels to fly through."""
import math

import numpy as np

import quilt as Q
import room
import world as W

KEY = "bakery"
SEED = 223
NAME = "First Batch"
DESCRIPTION = "The inside of a bread oven on the morning of a feast. A plaited loaf goes right round the core, pretzels hang from the bricks with three holes each to fly through, and below them are racks of croissants, baskets of long loaves, and a sliced loaf with a way down the middle. The peels are already in at the doors."
ORIGIN = {
    "maker": "baked: dough was plaited, rolled, knotted and left to rise, and the heat did the rest",
    "today": "a body that eats swells ring by ring; dough rises in the same way, all over and all at once",
    "needs": "a prism that rises: one that swells slowly to its full size after it is laid, for as long as it is kept warm",
}
JADE, RUBY, GOLD = W.TEAMS
WALL = 1100.0
AXIS = W.unit(np.array([0.30, 0.90, -0.32]))
_x, _y = W.tangent_pair(AXIS)
WREATH = 800.0


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


def angle(a, b):
    return math.acos(float(np.clip(a @ b, -1, 1)))


def curve(P, n):
    """A smooth line of n points through the points P."""
    P = np.asarray(P, float)
    P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for t in np.linspace(0, len(P) - 3 - 1e-6, n):
        i, f = int(t), t - int(t)
        a, b, c, d = P[i:i + 4]
        out.append(0.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3))
    return np.array(out)


def dough(w, line, radius, colour, step=46, sides=6, thick=10, closed=False, up=None):
    """A rolled length of dough: a tube of long panes. radius(t) and colour(k, side) for t from end to end."""
    p = np.asarray(line, float)
    if closed:
        p = np.vstack([p, p[:1]])
    p = W.resample(p, step)
    n = len(p) - 1
    ref = up if up is not None else W.tangent_pair(W.unit(p[1] - p[0]))[0]
    for k in range(n):
        go = p[k + 1] - p[k]
        long = np.linalg.norm(go)
        go = go / long
        mid = (p[k] + p[k + 1]) / 2
        a = ref(mid) if callable(ref) else ref
        a = W.unit(a - go * (a @ go))
        if not callable(ref):
            ref = a
        b = np.cross(go, a)
        r = radius((k + 0.5) / n)
        for s in range(sides):
            f = math.tau * (s + 0.5) / sides
            o = a * math.cos(f) + b * math.sin(f)
            w.plate(mid + o * r, o, go, (2 * r * math.tan(math.pi / sides) * 0.88, thick, long * 0.92), colour(k, s))


def boule(w, c, up, R, team, tall=0.72):
    """A round loaf with a cross cut in its crust."""
    u, v = W.tangent_pair(up)
    rows = 6
    for a in range(rows):
        lat = (a + 0.5) / rows * math.pi / 2
        n = max(4, int(round(math.tau * R * math.cos(lat) / 54)))
        for b in range(n):
            f = math.tau * (b + 0.5 * (a % 2)) / n
            o = u * math.cos(f) + v * math.sin(f)
            p = o * math.cos(lat) * R + up * math.sin(lat) * R * tall
            out = W.unit(o * math.cos(lat) * tall + up * math.sin(lat))
            cut = a > 1 and min(abs(p @ u), abs(p @ v)) < 15
            w.plate(c + p - out * (9 if cut else 0), out, np.cross(up, o), (math.pi / 2 / rows * R * 0.86, 10, math.tau * R * math.cos(lat) / n * 0.92), W.BLUE if cut else team)


def baguette(w, a, b, r, team):
    """A long loaf with slashes across its back."""
    n = max(4, int(np.linalg.norm(b - a) / 40))
    dough(w, np.linspace(a, b, 8), lambda t: r * min(1.0, 0.45 + 2.6 * min(t, 1 - t)), lambda k, s: W.BLUE if (k + s) % 4 == 0 and s < 4 else team, step=38, sides=5, thick=9)


def croissant(w, c, up, side, R, fat, team):
    """A crescent, rolled: every turn of the dough stands over the next one."""
    f = np.cross(up, side)
    turns = 7
    for j in range(turns):
        t = (j + 0.5) / turns * 2 - 1
        q = t * 1.75
        p = c + (side * math.sin(q) + f * math.cos(q)) * R
        go = side * math.cos(q) - f * math.sin(q)
        r = fat * (1 - 0.68 * abs(t))
        n = 8
        for s in range(n):
            g = math.tau * (s + 0.5) / n
            o = up * math.cos(g) + np.cross(go, up) * math.sin(g)
            lean = W.unit(go - o * 0.35 * (1 if t < 0 else -1) * (1 if abs(t) > 0.01 else 0))
            w.plate(p + o * r, W.unit(o - lean * (o @ lean)), lean, (2 * r * math.tan(math.pi / n) * 0.88, 10, R * 3.5 / turns * 0.94 * (1 - 0.18 * abs(t))), team)


KNOT = [(0.60, -0.70, 0.20), (0.20, -0.16, 0.15), (0.0, 0.16, 0.13), (-0.16, 0.50, 0.04), (-0.52, 0.86, 0), (-0.96, 0.62, 0), (-1.10, 0.0, 0), (-0.76, -0.70, 0), (0, -1.0, 0),
        (0.76, -0.70, 0), (1.10, 0.0, 0), (0.96, 0.62, 0), (0.52, 0.86, 0), (0.16, 0.50, -0.04), (0.0, 0.16, -0.13), (-0.20, -0.16, 0.10), (-0.60, -0.70, 0.20)]


def pretzel(w, c, up, face, S, team):
    """A knot of dough with three holes, fat at the bottom and thin at its two ends, with salt on it."""
    side = np.cross(up, face)
    line = np.array([c + (side * x + up * y + face * z) * S for x, y, z in curve(KNOT, 90)])
    dough(w, line, lambda t: S * (0.085 + 0.075 * math.sin(math.pi * t) ** 1.5), lambda k, s: team, step=S * 0.20, sides=5, thick=11, up=lambda p: face)
    for i in (30, 36, 42, 48, 54, 60, 22, 68):
        w.add(line[i] + face * S * (0.085 + 0.075 * math.sin(math.pi * i / 89) ** 1.5 + 0.075), W.frame(W.unit(side + up * (i % 5 - 2)), face), (15, 13, 15), W.BLUE, W.SHIELDED)


def bagel(w, c, axis, R, r, team):
    u, v = W.tangent_pair(axis)
    line = [c + (u * math.cos(a) + v * math.sin(a)) * R for a in np.linspace(0, math.tau, 40)[:-1]]
    dough(w, line, lambda t: r, lambda k, s: team, step=math.tau * R / 10, sides=6, thick=10, closed=True, up=lambda p: axis)


def slice_(w, c, go, up, S, team, whole):
    """One slice of a tin loaf: a square foot and a round top, its crust in the team's colour, and a hole to fly through unless it is the heel."""
    side = np.cross(up, go)
    edge = [(-0.80, -0.95), (0.80, -0.95), (0.80, 0.15), (1.0, 0.45), (0.86, 0.82), (0.42, 1.0), (-0.42, 1.0), (-0.86, 0.82), (-1.0, 0.45), (-0.80, 0.15)]
    P = [c + (side * x + up * y) * S for x, y in edge]
    w.rod(P, 34, 15, S * 0.40, team, closed=True, normal=lambda p: W.unit(p - c), fill=0.9)
    for x in np.arange(-2, 3):
        for y in np.arange(-2, 3):
            p = np.array([x, y]) * 0.335
            if not whole and np.hypot(*p) < 0.62:
                continue
            w.plate(c + (side * p[0] + up * (p[1] - 0.02)) * S, go, up, (S * 0.30, 12, S * 0.30), W.BLUE)


def rack(w, c, up, go, long, wide):
    """A wire rack on four legs, for cooling on."""
    side = np.cross(up, go)
    for e in (-1, 1):
        w.rod([c - go * long / 2 + side * e * wide / 2, c + go * long / 2 + side * e * wide / 2], 13, 13, 66, W.BLUE, normal=up, fill=0.95)
    n = int(long / 44)
    for i in range(n + 1):
        w.plate(c + go * (i / n - 0.5) * long * 0.96, up, side, (9, 9, wide * 0.88), W.BLUE)


def basket(w, d, team):
    """A round basket on the oven floor with six long loaves stood in it."""
    u, v = W.tangent_pair(d)
    c = d * 456
    for j in range(5):
        r = 74 + j * 6
        n = 14
        for b in range(n):
            f = math.tau * (b + 0.5 * (j % 2)) / n
            o = u * math.cos(f) + v * math.sin(f)
            w.plate(c + d * (14 + 27 * j) + o * r, o, np.cross(d, o), (23, 10, math.tau * r / n * 0.86), W.BLUE)
    for i in range(6):
        f = math.tau * i / 6 + 0.3
        o = u * math.cos(f) + v * math.sin(f)
        baguette(w, c + o * (18 if i == 0 else 40) + d * 24, c + o * 135 + d * (330 + 40 * (i % 2)), 25, team)


def choose(want, gap, ok, seed=700, turn=0.0):
    """`want` directions at least `gap` apart that pass ok(d)."""
    got = []
    for d in W.fibonacci(seed):
        if ok(d) and all(angle(d, g) > gap for g in got):
            got.append(d)
            if len(got) == want:
                break
    return got


lat = lambda d: abs(math.asin(float(np.clip(d @ AXIS, -1, 1))))
MOUTHS = [(at(1.571, 0), 0.25), (at(-1.571, 0), 0.25), (at(0.62, 0.4), 0.21), (at(-0.62, 2.6), 0.21), (at(0.62, 4.4), 0.21)]
off = lambda d, a: all(angle(d, m) > r + a for m, r in MOUTHS)
RACKS = choose(8, 0.72, lambda d: lat(d) > 0.52 and off(d, 0.12))
PRETZELS = choose(12, 0.52, lambda d: lat(d) > 0.40 and off(d, 0.16) and all(angle(d, r) > 0.30 for r in RACKS))
BASKETS = choose(4, 1.1, lambda d: lat(d) < 0.30)
LOAVES = choose(14, 0.44, lambda d: all(angle(d, b) > 0.42 for b in BASKETS))


def strand(k, a):
    """The line of one strand of the plait, a turn a of the way round."""
    f = a * 8 + math.tau * k / 3
    d = _x * math.cos(a) + _y * math.sin(a)
    return d * (WREATH + 62 * math.sin(2 * f)) + AXIS * 104 * math.sin(f)


def build(w):
    w.part = "wreath"                                          # three strands, one to a team, plaited right round the core
    for k, team in enumerate(W.TEAMS):
        dough(w, [strand(k, a) for a in np.linspace(0, math.tau, 700)[:-1]], lambda t: 38, lambda i, s, team=team: team, step=62, sides=6, thick=12, closed=True, up=W.unit)
    w.part = "pretzel"
    for i, d in enumerate(PRETZELS):
        u, v = W.tangent_pair(d)
        f = i * 1.9
        face = u * math.cos(f) + v * math.sin(f)
        c = d * 850
        pretzel(w, c, d, face, 172, GOLD)
        side = np.cross(d, face)
        for e in (-1, 1):
            w.rod([c + (side * e * 0.52 + d * 1.06) * 172, d * (WALL - 6) + side * e * 30], 9, 9, 40, W.BLUE, normal=face)
    w.part = "rack"
    goods = []
    for i, d in enumerate(RACKS):
        u, v = W.tangent_pair(d)
        f = i * 1.3
        go = u * math.cos(f) + v * math.sin(f)
        side = np.cross(d, go)
        kind = i % 4
        c = d * 640
        if kind != 3:
            rack(w, c, d, go, 420, 250)
        goods.append((kind, c, d, go, side))
    w.part = "small"
    for kind, c, d, go, side in goods:
        if kind == 0:
            for x in (-1, 1):
                croissant(w, c + go * x * 106 + d * 52 - side * 35, d, go, 72, 44, RUBY)
        elif kind == 1:
            for x in (-1, 0, 1):
                bagel(w, c + go * x * 136 + d * 88, W.unit(go + side * 0.35), 54, 25, JADE)
        elif kind == 2:
            for x in (-1, 0, 1):
                for y in (-0.5, 0.5):
                    boule(w, c + go * x * 134 + side * y * 122 + d * 12, d, 55, JADE, 0.9)
        else:
            for j in range(7):
                slice_(w, c + go * (j - 3) * 84 + d * (10 if j == 6 else 0), go, d, 128, RUBY, j == 6)
    w.part = "basket"
    for d in BASKETS:
        basket(w, d, JADE)
    w.part = "loaf"
    for i, d in enumerate(LOAVES):
        boule(w, d * 454, d, 98 if i % 3 else 116, RUBY if i % 2 else GOLD)
    w.part = "peel"                                            # the baker's paddles, in at every door, each with a loaf on it
    for i, (m, a) in enumerate(MOUTHS):
        u, v = W.tangent_pair(m)
        out = u * math.cos(i) + v * math.sin(i)
        side = np.cross(m, out)
        for x in (-1, 0, 1):
            for j in range(3):
                w.plate(m * (800 + j * 62) + side * x * 60 + out * 40, out, m, (55, 11, 58), W.BLUE)
        w.rod([m * 962 + out * 40, m * 1172 + out * 40], 26, 14, 60, W.BLUE, normal=out)
        boule(w, m * 860 + out * 50, out, 92, (JADE, GOLD, RUBY, JADE, GOLD)[i])
    w.part = "mouth"
    for m, a in MOUTHS:
        u, v = W.tangent_pair(m)
        n = int(math.tau * math.sin(a) * WALL / 56)
        for k in range(n):
            f = math.tau * k / n
            d = W.unit(m * math.cos(a) + (u * math.cos(f) + v * math.sin(f)) * math.sin(a))
            w.plate(d * (WALL - 6), d, d - m * math.cos(a), (50, 40, 74), W.BLUE)
    w.part = "brick"                                           # plain courses, so that what stands before them shows
    rows = 46
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 104)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if any(angle(d, m) < r + 0.075 for m, r in MOUTHS):
                continue
            w.plate(d * (WALL + 10), d, W.unit(np.cross(AXIS, d)), (66, 12, math.tau * math.cos(la) * WALL / n * 0.92), W.BLUE)
    w.part = "floor"                                           # hearth tiles, with the embers swept into heaps between the loaves
    for la in np.arange(-1.5, 1.51, 0.125):
        n = max(3, int(round(math.tau * math.cos(la) * 440 / 56)))
        for b in range(n):
            d = at(la, math.tau * b / n)
            w.plate(d * 436, d, W.unit(np.cross(AXIS, d)), (49, 8, 49), W.BLUE)
    full = LOAVES + BASKETS
    clear = [d for d in W.fibonacci(300) if min(angle(d, f) for f in full) > 0.28]
    for k, j in enumerate(Q.spaced(np.array(clear) * 440, 90)):
        w.sow(clear[j] * 442, clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(260) if off(x, 0.1) and all(angle(x, p) > 0.2 for p in PRETZELS)][:44]:
        w.sow(d * (WALL - 8), -d, W.WATER)
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


_d = PRETZELS[0]
_u, _v = W.tangent_pair(_d)
_s = RACKS[3]
_su, _sv = W.tangent_pair(_s)
_go = _su * math.cos(3.9) + _sv * math.sin(3.9)
_w = lambda a, up=0.0, side=0.0: (_x * math.cos(a) + _y * math.sin(a)) * (WREATH + up) + AXIS * side
_b = BASKETS[0]
_bu, _bv = W.tangent_pair(_b)
SHOTS = {
    "whole": eye(at(0.98, 1.6) * 1060, at(0.2, 1.9) * 120, None, 98),
    "wreath": eye(_w(2.2, -150, 330), _w(2.85, -20, 0), W.unit(_w(2.5)), 88),
    "pretzel": eye(_d * 840 - _u * 400 + _v * 50, _d * 835, _d, 78),
    "slices": eye(_s * 700 - _go * 560 + np.cross(_s, _go) * 170, _s * 650, _s, 72),
    "basket": eye(_b * 640 + _bu * 420 + _bv * 60, _b * 610, _b, 82),
}
PARTS = {"nucleus": "Knot", "cytoplasm": ("Kitchen", "streams"), "sky": "Hearth"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Weevil", "element": "Time", "count": 4},
    {"species": "Ant", "element": "Charge", "count": 4},
    {"species": "Koala", "element": "Space", "count": 4},
    {"species": "Ladybird", "element": "Mass", "count": 2},
]
HIVES = []
