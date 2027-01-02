"""One pipe going right across a country, being lowered into its trench by a row of tractors, all holding it up at once.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "donotkinkit"
SEED = 4024
NAME = "Do Not Kink It"
DESCRIPTION = "It goes from there to there, and they are putting it in all in one go, like a very long worm. Seven tractors have got hold of it, and not one of them may sneeze."
ORIGIN = {
    "maker": "a country with a line drawn across it",
    "today": "one long piece of pipe, held up by seven tractors",
    "needs": "seven people who can all count to three",
}
G0 = 456.0
H = W.frame([0.20, 0.94, -0.28], [0.60, 0.18, 0.78])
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


UP = Y                                                            # the pipe goes round the middle
S1, S2 = X, Z
R = 506.0
PIPE = 60.0


def spot(a, y=0.0, h=0.0):
    d = S1 * math.cos(a) + S2 * math.sin(a)
    return W.unit(d * R + UP * y) * (R + h)


def frame_(a, y=0.0):
    d = spot(a, y) / R
    f = turned(d, spot(a + 0.05, y) - spot(a, y))
    return d, f, turned(d, UP)


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


STRUNG, JOINED, LIFTED, DOWN, COVER, DONE = 0.0, 1.35, 2.0, 3.45, 4.35, 5.15


def height(a):
    """How far off the ground the middle of the pipe is."""
    h = 78.0
    h += 92 * ease((a - 1.75) / 0.55) - (92 + 78) * ease((a - 2.75) / 0.75)
    return h


def deep(d):
    a = math.atan2(d @ S2, d @ S1) % math.tau
    return LIFTED + 0.35 < a < DONE - 0.35 and abs(d @ UP) < 0.155


def fields(w):
    def paint(d, i, h):
        a = math.atan2(d @ S2, d @ S1) % math.tau
        y = abs(d @ UP)
        if deep(d):
            return ("trench", B if (i + h) % 3 else W.BLUE, False, 0)
        if y < 0.42:
            return ("track", C if (i + 2 * h) % 4 == 0 and a < DONE else W.BLUE, y > 0.33 and (i + h) % 3 == 0, 0)
        k = int(a / math.tau * 9) + (5 if d @ UP > 0 else 0)
        return ("field", ((A, W.BLUE), (W.BLUE, B), (C, W.BLUE), (W.BLUE, A))[k % 4][(h if k % 2 else i // 2) % 2], (i * 2 + h) % 4 == 0, 0)
    ground(w, lambda d: 436 if deep(d) else R - 4, 40, paint)


def tube(w, a0, a1, hue, joint=None):
    """You could drive a small car down it. Somebody has."""
    n = max(1, round((a1 - a0) * 570 / 62))
    for i in range(n):
        a = a0 + (a1 - a0) * (i + 0.5) / n
        p0 = spot(a - (a1 - a0) / n / 2, 0, height(a - (a1 - a0) / n / 2))
        p1 = spot(a + (a1 - a0) / n / 2, 0, height(a + (a1 - a0) / n / 2))
        v = W.unit(p1 - p0)
        L = np.linalg.norm(p1 - p0)
        n1 = W.unit(np.cross(UP, v))
        band = joint is not None and i % joint == joint - 1
        w.part = "pipe"
        for j in range(10):
            b = math.tau * j / 10
            o = n1 * math.cos(b) + UP * math.sin(b)
            w.plate((p0 + p1) / 2 + o * PIPE, o, v, (37, 8, L * (0.70 if band else 0.94)), hue)
            if band and j % 2 == 0:
                w.part = "weld"
                w.plate(p1 + o * (PIPE + 2) - v * L * 0.07, o, np.cross(o, v), (7, 8, 36), C)
                w.part = "pipe"


def tractor(w, a, k):
    d, f, s = frame_(a, 158)
    c = spot(a, 158)
    w.part = "tractor"
    for m in (-1, 1):
        w.plate(c + d * 18 + s * m * 31, s, f, (34, 18, 104), W.BLUE)
        w.plate(c + d * 19 + s * m * 42, s, f, (15, 6, 76), B)
    w.plate(c + d * 46 + f * 20, d, f, (40, 27, 58), C)
    w.plate(c + d * 66 - f * 24, d, f, (44, 58, 34), C)
    w.plate(c + d * 72 - f * 5, f, s, (30, 5, 36), A)
    w.plate(c + d * 46 + s * 54, d, f, (22, 40, 62), B)           # something heavy, so that it does not go over
    top = spot(a, 26, height(a) + 176)
    w.part = "boom"
    for m in (-1, 1):
        bar(w, c + d * 34 - s * 34 + f * m * 24, top + f * m * 6, 5, 9, C)
    bar(w, c + d * 88 + s * 24, top, 4, 4, W.BLUE)
    p = spot(a, 0, height(a))
    w.part = "sling"
    bar(w, top - d * 8, p + d * (PIPE + 26), 2, 6, A)
    e, g, t = frame_(a)
    for j in range(8):                                            # it is only a belt
        b = math.tau * (j + 0.5) / 8
        o = e * math.cos(b) + t * math.sin(b)
        w.plate(p + o * (PIPE + 13), o, np.cross(o, g), (21, 6, 53), A if j % 2 else B)
    w.part = "person"
    person(w, spot(a + 0.10, 92), *frame_(a + 0.10, 92)[:2], (B, A)[k % 2], C, (2.6, 2.6) if k == 3 else (0.6, 1.4), 0.95)


def working(w):
    for k in range(7):
        tractor(w, 2.02 + 0.215 * k, k)
    for k in range(5):                                            # what is coming
        a = STRUNG + 0.05 + 0.265 * k
        tube(w, a, a + 0.205, A if k % 2 else B)
        for m in (0.04, 0.165):
            for h in range(2):
                w.part = "wood"
                d, f, s = frame_(a + m)
                w.plate(d * (R + 3 + 11 * h), d, s if h % 2 else f, (15, 9, 118 if h % 2 else 62), C)
    tube(w, JOINED + 0.03, DONE - 0.45, A, 4)
    for k in range(4):                                            # do not look at the blue light
        a = 1.45 + 0.17 * k
        d, f, s = frame_(a)
        for m in (0,):
            for h in range(2):
                w.part = "wood"
                w.plate(d * (R + 3 + 11 * h), d, s if h % 2 else f, (15, 9, 118 if h % 2 else 62), C)
        z = (-1) ** k
        d, f, s = frame_(a + 0.08, z * 104)
        w.part = "person"
        person(w, spot(a + 0.08, z * 104), d, -s * z, B, (A, C)[k % 2], (1.5, 1.5), 1.0)
        for j in range(9):
            b = 2.4 * j
            o = d * math.cos(b) + f * math.sin(b)
            r = 6.5 * math.sqrt(j + 1)
            w.part = "spark"
            w.plate(spot(a + 0.08, z * 72, 72) + o * r + s * z * j, W.unit(o + s * z * 0.4), o, (4, 4, 13), A if j % 2 else W.BLUE)


def earth(w):
    n = 40
    for i in range(n):                                            # all that came out of it
        a = LIFTED + 0.40 + (COVER - LIFTED - 0.30) * i / n
        for m in (-1, 1):
            d, f, s = frame_(a, -150)
            c = spot(a, -150)
            w.part = "spoil"
            w.plate(c + s * m * 21 + d * (23 + 4 * math.sin(2.1 * i)), W.unit(d + s * m * 0.9), f, (60, 9, 37), B if (i + (m > 0)) % 3 else C)
    for i in range(17):                                           # going back in again
        a = COVER + 0.10 + (DONE - COVER - 0.05) * i / 17
        g = ease((a - COVER - 0.05) / 0.42)
        for j in range(5):
            y = (j - 2) * 36
            d, f, s = frame_(a, y)
            w.part = "cover"
            h = -22 + 34 * g + 26 * math.cos(math.pi * (j - 2) / 5) * g
            if g < 0.45 and abs(j - 2) < 2:
                continue
            w.plate(spot(a, y, h), W.unit(d + s * (j - 2) * 0.16), f, (35, 10, 29), B if (i + j) % 3 else W.BLUE)
    for k, (a, y, z) in enumerate(((COVER + 0.12, -190, 1), (COVER + 0.36, 190, -1), (COVER + 0.62, -185, 1))):
        d, f, s = frame_(a, y)
        c = spot(a, y)
        g = s * z
        w.part = "dozer"
        for m in (-1, 1):
            w.plate(c + d * 18 + f * m * 30, f, g, (34, 17, 90), W.BLUE)
        w.plate(c + d * 45 + g * 14, d, g, (38, 26, 52), C)
        w.plate(c + d * 62 - g * 24, d, g, (42, 54, 30), C)
        for m in (-1, 0, 1):
            w.plate(c + d * 25 + g * 62 + f * m * 37, W.unit(g - d * 0.2), f, (48, 7, 35), A)


def after(w):
    """In two years nobody will know. Except the cows, who like it, because it is warm."""
    for k in range(7):
        a = DONE + 0.10 + 0.145 * k
        d, f, s = frame_(a, 70)
        c = spot(a, 70)
        w.part = "marker"
        w.plate(c + d * 36, s, d, (8, 8, 70), W.BLUE)
        w.plate(c + d * 82, W.unit(s + d * 0.3), f, (24, 6, 38), C)
    for k in range(9):
        a = DONE + 0.13 + 0.115 * k
        y = (-34, 14, -90)[k % 3]
        d, f, s = frame_(a, y)
        c = spot(a, y)
        g = W.unit(f * math.cos(2.2 * k) + s * math.sin(2.2 * k))
        e = np.cross(d, g)
        w.part = "cow"
        w.plate(c + d * 40, d, g, (32, 31, 66), W.BLUE)
        w.plate(c + d * 43 - g * 6, d, g, (35, 24, 24), B if k % 2 else C)
        w.plate(c + d * (56 if k % 2 else 20) + g * 46, d, W.unit(g - d * (0.2 if k % 2 else 0.9)), (20, 19, 30), W.BLUE)
        for x in (-23, 23):
            for m in (-1, 1):
                w.plate(c + d * 13 + g * x + e * m * 9, e, d, (9, 9, 25), W.BLUE)
    for i in range(14):                                           # and a hedge, that had to be moved
        for z in (-1, 1):
            a = DONE - 0.05 + 0.088 * i
            d, f, s = frame_(a, z * 176)
            w.part = "hedge"
            w.plate(spot(a, z * 176, 21), s, f, (38, 24, 41), A if i % 3 else W.BLUE)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    working(w)
    after(w)
    earth(w)
    fields(w)
    core(w)
    air.fill(w, "cog", "rope", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="bucket")
    land.first(w, "person", "spark", "weld", "sling", "boom", "tractor", "dozer", "cow", "marker", "hedge", "pipe", "wood", "cover", "spoil", "trench", "track", "field", "core")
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
    "whole": look(spot(2.6) * 1.75 + UP * 640, UP * 20, 104, UP),
    "lifting": look(spot(1.75, 190, 250), spot(2.6, 0, 90), 104, spot(2.2)),
    "inside": look(spot(2.35, 0, height(2.35)), spot(2.60, 0, height(2.6)), 106, spot(2.4)),
    "trench": look(spot(4.15, -40, 180), spot(3.55, 0, 10), 104, spot(3.8)),
    "welding": look(spot(1.38, 230, 150), spot(1.65, 60, 66), 104, spot(1.5)),
    "far": look(spot(5.7) * 1.9 - UP * 420, UP * 0, 104, UP),
}
PARTS = {"nucleus": "Railway", "membrane": "Rigging", "cytoplasm": ("Pappus", "layers"), "sky": "Attheplugend"}
FLORA = [
    {"species": "Chestnut", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Panorpa", "Space", 4), ("Wasp", "Mass", 4), ("Mantid", "Charge", 4), ("LeafInsect", "Time", 4), ("Alucita", "Space", 4))]
HIVES = []
