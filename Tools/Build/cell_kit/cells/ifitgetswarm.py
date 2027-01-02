"""A town standing on legs on ground that is frozen all the way down, with its hot water going round the streets in fat pipes on trestles.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "ifitgetswarm"
SEED = 4035
NAME = "If It Gets Warm We Sink"
DESCRIPTION = "Every house stands on concrete legs with the cold blowing underneath, because a warm house would melt the ground that it stands on. The pipes cannot be buried either, so they run along the streets and climb up and over at every crossing, like gates. Somebody has shut the cold out from under their house to keep their feet warm. You can see which one."
ORIGIN = {
    "maker": "people who came for the nickel and stayed",
    "today": "a town that must keep its own ground cold",
    "needs": "somebody to stop that one",
}
G0 = 456.0
H = W.frame([0.24, 0.93, 0.28], [0.74, 0.02, 0.67])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


def ball(w, rows, size, hue, lift=0.0):
    """The core in courses; hue(lat, q) says what colour a place is."""
    w.part = "core"
    for j in range(rows):
        lat = math.pi / 2 - math.pi * (j + 0.5) / rows
        r = G0 * math.cos(lat)
        n = max(6, size * max(1, round(math.tau * r / 60 / size)))
        for i in range(n):
            q = math.tau * (i + 0.5) / n
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            t, up = hue(lat, q)
            w.plate(d * (G0 - 14 + up), d, Z * math.cos(q) - X * math.sin(q), (math.pi * G0 / rows * 0.94, 9, math.tau * r / n * 0.94), t)
            if (3 * i + 5 * j) % 11 == 0 and abs(lat) > 0.3:
                w.sow(d * (G0 - 4), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def dirn(q, t):
    """q round and t up, both as angles."""
    return W.unit(at(q, 1.0, t))


def ground(w, rise, rows, paint, turn=None):
    """Lay the whole ground in courses round `turn`, tilted to its own slope. paint(d, i, h) gives (part, team, sow, sink)."""
    up = Y if turn is None else W.unit(turn)
    e = W.tangent_pair(up)[0]
    g = np.cross(up, e)
    for h in range(rows):
        t = math.pi * ((h + 0.5) / rows - 0.5)
        n = max(5, round(math.tau * math.cos(t) * 560 / 66))
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            d = W.unit((e * math.cos(a) + g * math.sin(a)) * math.cos(t) + up * math.sin(t))
            got = paint(d, i, h)
            if got is None:
                continue
            part, team, sow, sink = got
            r = rise(d) - sink
            s = g * math.cos(a) - e * math.sin(a)
            v = np.cross(d, s)
            m = 0.02
            gs = (rise(W.unit(d + s * m)) - rise(W.unit(d - s * m))) / (2 * m * r)
            gv = (rise(W.unit(d + v * m)) - rise(W.unit(d - v * m))) / (2 * m * r)
            u = W.unit(d - s * gs - v * gv)
            along = W.unit(s - u * (s @ u))
            w.part = part
            w.plate(d * r, u, along, (math.pi * r / rows * 0.96 * min(1.5, math.sqrt(1 + gv * gv)), 14, math.tau * math.cos(t) * r / n * 0.95 * min(1.5, math.sqrt(1 + gs * gs))), team)
            if sow:
                w.sow(d * (r + 9), d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def smooth(a, b, x):
    k = min(1.0, max(0.0, (x - a) / (b - a)))
    return k * k * (3 - 2 * k)


def set_up(d, r, toward):
    """Where to stand: the spot, up, forward, and right as you look forward."""
    u = W.unit(d)
    f = W.unit(toward - u * (toward @ u))
    return u * r, u, f, np.cross(u, f)


def block(w, c, u, f, size, team):
    """A box of four walls and a lid: size is across, high, deep, and c is the middle of its foot."""
    s = np.cross(u, f)
    a, h, b = size
    for z in (-1, 1):
        w.plate(c + s * z * (a / 2 - 5) + u * h / 2, s, f, (h * 0.96, 9, b - 22), team)
        w.plate(c + f * z * (b / 2 - 5) + u * h / 2, f, s, (h * 0.96, 9, a), team)
    w.plate(c + u * (h + 5), u, f, (a, 8, b), team)


def bar(w, a, b, n, th, team, other=None):
    """A straight thing from here to there."""
    v = W.unit(b - a)
    L = np.linalg.norm(b - a)
    s = W.tangent_pair(v)[0]
    for i in range(n):
        w.plate(a + v * L * (i + 0.5) / n, s, v, (th, th, L / n * 0.93), team if other is None or i % 2 else other)


def turned(d, hint):
    """A way to look, lying flat on the ground at d."""
    return W.unit(hint - d * (hint @ d))


def drum(w, part, p, q, r0, r1, m, hue, other=None):
    """A round thing from p to q, of plates."""
    v = W.unit(q - p)
    e, g = W.tangent_pair(v)
    size = np.linalg.norm(q - p)
    w.part = part
    for i in range(m):
        b = math.tau * (i + 0.5) / m
        o = e * math.cos(b) + g * math.sin(b)
        t = W.unit(v * size + o * (r1 - r0))
        s = np.cross(v, o)
        w.plate((p + q) / 2 + o * (r0 + r1) / 2, W.unit(np.cross(s, t)) * (1 if np.cross(s, t) @ o > 0 else -1), t, (math.tau * (r0 + r1) / 2 / m * 0.93, 6, math.hypot(size, r1 - r0) * 0.96), hue if other is None or i % 2 else other)


def flat(d, f):
    return W.unit(f - d * (f @ d))


UP = Y
S1, S2 = X, Z
R = 470.0


def spot(a, lat, r=1.0):
    return ((S1 * math.cos(a) + S2 * math.sin(a)) * math.cos(lat) + UP * math.sin(lat)) * r


HOUSES = ((0.0, 11), (0.58, 9), (-0.58, 9), (1.08, 4), (-1.08, 5))
SINKING = (0.58, 2)


def block(w, a, lat, k, bad):
    """Three floors, and a nice cold draught underneath."""
    d = spot(a, lat)
    f = turned(d, np.cross(UP, d))
    s = np.cross(d, f)
    c = d * R
    u = d
    if bad:                                                       # they put a board round the bottom, to be cosy
        u = W.unit(d + f * 0.30 + s * 0.12)
        f = turned(u, f)
        s = np.cross(u, f)
        c = d * (R - 62)
    P = lambda x, y, z: c + f * x + s * y + u * z
    hue = C if bad else (A, B, A, W.BLUE)[k % 4]
    for x in (-60, 0, 60):
        for m in (-1, 1):
            w.part = "leg"
            w.plate(P(x, m * 30, 37), s, u, (13, 13, 72), W.BLUE)
    w.part = "slab"
    for x in (-1, 0, 1):
        w.plate(P(x * 58, 0, 80), u, f, (98, 10, 55), W.BLUE)
        w.plate(P(x * 58, 0, 224), u, f, (102, 9, 56), hue)
    for h in range(3):
        for m in (-1, 1):
            for x in range(4):
                w.part = "window" if (x * 2 + h + k + (m > 0)) % 3 == 0 else "wall"
                w.plate(P(-63 + 42 * x, m * 44, 107 + 45 * h), s * m, f, (41, 8, 39), C if w.part == "window" and not bad else A if w.part == "window" else hue)
            w.part = "wall"
            w.plate(P(m * 88, 0, 107 + 45 * h), f, u, (74, 7, 40), W.BLUE if h % 2 else hue)
    w.part = "stair"                                              # up to the door
    for j in range(4):
        w.plate(P(98 + 2 * j, 30 - 17 * j, 10 + 18 * j), u, s, (28, 7, 17), W.BLUE)
    if bad:
        for m in (-1, 1):
            w.part = "boards"
            for x in range(4):
                w.plate(P(-63 + 42 * x, m * 52, 42), s * m, u, (36, 7, 66), C)


def town(w):
    for r, (lat, n) in enumerate(HOUSES):
        for k in range(n):
            block(w, math.tau * (k + 0.5 * (r % 2)) / n + 0.12 * r, lat, k + r, (lat, k) == SINKING)


def pipe(w, pts, hue, th=26):
    for j, (p, q) in enumerate(zip(pts, pts[1:])):
        v = W.unit(q - p)
        o = turned(v, W.unit(p))
        L = np.linalg.norm(q - p)
        w.part = "pipe"
        for m in (-1, 1):
            w.plate((p + q) / 2 + np.cross(o, v) * m * 19, o, v, (th, th, L * 0.96), hue if m > 0 else B)
        w.part = "band"
        if j % 2 == 0:
            w.plate((p + q) / 2 + o * 19, o, v, (72, 8, 11), W.BLUE)


def pipes(w):
    """One is going and the other one is coming back."""
    for lat, n in ((0.29, 7), (-0.29, 7), (0.84, 4), (-0.84, 5)):
        per = 8
        m = n * per
        pts = []
        for i in range(m + 1):
            a = math.tau * i / m
            j = i % per
            z = 162 if j in (1, 2) else 48
            if j == 1:
                pts.append(spot(a - 0.18 * math.tau / m, lat, R + 48))
                pts.append(spot(a - 0.18 * math.tau / m, lat, R + z))
            elif j == 2:
                pts.append(spot(a + 0.18 * math.tau / m, lat, R + z))
                pts.append(spot(a + 0.18 * math.tau / m, lat, R + 48))
            else:
                pts.append(spot(a, lat, R + 48))
                d = spot(a, lat)
                w.part = "trestle"
                w.plate(d * (R + 16), turned(d, np.cross(UP, d)), d, (62, 8, 30), W.BLUE)
        pipe(w, pts, C)


def works(w):
    """And this is where it is hot."""
    for m, (x, H) in enumerate(((-74, 400), (74, 470))):
        for h in range(9):
            r = 46 - 2.4 * h
            for j in range(10):
                b = math.tau * j / 10
                o = S1 * math.cos(b) + S2 * math.sin(b)
                w.part = "chimney"
                w.plate(UP * (R + 20 + H * (h + 0.5) / 9) + S1 * x + o * r, o, UP, (math.tau * r / 10 * 0.93, 8, H / 9 * 0.95), C if h % 3 == 2 else A)
        for k in range(16):                                       # straight up, because it is that cold
            t = k / 16
            b = 2.4 * k
            q = UP * (R + H + 40 + 250 * t) + S1 * x + (S1 * math.cos(b) + S2 * math.sin(b)) * (12 + 34 * t)
            w.part = "steam"
            w.plate(q, W.unit(S1 * math.cos(b) + S2 * math.sin(b)), UP, (36 + 22 * t, 14, 40), W.BLUE if k % 3 else A)
    for m in (-1, 1):
        w.part = "works"
        for x in (-1, 0, 1):
            w.plate(UP * (R + 44) + S2 * m * 84 + S1 * x * 72, S2, UP, (68, 9, 84), B)
        w.plate(UP * (R + 100) + S2 * m * 45, W.unit(UP + S2 * m * 0.5), S1, (86, 9, 60), B)


def people(w):
    for k in range(34):
        lat = (0.16, -0.16, 0.42, -0.42)[k % 4]
        a = 0.185 * k + 0.09
        d = spot(a, lat)
        f = turned(d, np.cross(UP, d) * (-1) ** k)
        w.part = "coat"
        person(w, d * (R + 1), d, f, (C, A, B)[k % 3], (B, C, A)[k % 3], (0.4, 0.4), 0.78)
    lat, k = SINKING
    a = math.tau * (k + 0.5) / 9 + 0.12
    for j in range(5):                                            # they have all come to look
        d = spot(a + 0.24 + 0.05 * (j % 2), lat - 0.14 + 0.09 * j)
        w.part = "coat"
        person(w, d * (R + 1), d, turned(d, spot(a, lat) - d), (A, B)[j % 2], C, (1.9 if j == 1 else 0.5, 0.5), 0.86)


def frost(w):
    def paint(d, i, h):
        g = math.sin(9 * (d @ S1) + 4 * (d @ UP)) + math.sin(8 * (d @ S2) - 5 * (d @ UP))
        return ("ice", A if g > 1.0 else W.BLUE if g > -0.9 else B, (i * 3 + h) % 7 == 0, 0)
    ground(w, lambda d: R - 5, 40, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    people(w)
    town(w)
    pipes(w)
    works(w)
    frost(w)
    core(w)
    air.fill(w, "snowman", "road", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="house")
    land.first(w, "coat", "window", "boards", "wall", "slab", "stair", "leg", "pipe", "band", "chimney", "works", "steam", "trestle", "ice", "core")
    room.open_starts(w)


def person(w, c, u, f, hue, hat, arms=(0.5, 0.5), K=1.0):
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    P = lambda x, y, z: c + (s * x + f * y + u * z) * K
    w.plate(P(0, 0, 20), f, u, (24 * K, 15 * K, 38 * K), W.BLUE)
    w.plate(P(0, 0, 55), f, u, (30 * K, 17 * K, 29 * K), hue)
    w.plate(P(0, 1, 81), f, u, (18 * K, 18 * K, 18 * K), W.BLUE)
    w.plate(P(0, -2, 94), u, f, (24 * K, 8 * K, 30 * K), hat)
    for z, a in zip((-1, 1), arms):
        v = W.unit(-u * math.cos(a) + f * math.sin(a) + s * z * 0.3)
        w.plate(P(z * 19, 0, 64) + v * 18 * K, s, v, (9 * K, 9 * K, 34 * K), hue)


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (Y if up is None else np.asarray(up)).tolist()}




SHOTS = {
    "whole": look(spot(0.9, 0.62, 1190), UP * 120, 104, UP),
    "under": look(spot(0.18, 0.0, 512), spot(0.75, 0.0, 505), 104, spot(0.4, 0.0)),
    "street": look(spot(0.85, 0.29, 680), spot(1.45, 0.29, 610), 104, spot(1.15, 0.29)),
    "sinking": look(spot(math.tau * 2.5 / 9 + 0.62, 0.40, 640), spot(math.tau * 2.5 / 9 + 0.12, 0.58, 555), 104, spot(2.1, 0.5)),
    "works": look(spot(0.3, 0.72, 850), UP * 700, 104, UP),
    "far": look(-spot(0.6, 0.45, 1190), UP * 60, 104, UP),
}
PARTS = {"nucleus": "Viaducts", "membrane": "Walkingtown", "cytoplasm": ("Thaw", "layers"), "sky": "Hamlet"}
FLORA = [
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hydrangea", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Badger", "Charge", 4), ("Gallus", "Mass", 4), ("Greyhound", "Space", 4), ("Bison", "Time", 2), ("Harvestman", "Charge", 4))]
HIVES = []
