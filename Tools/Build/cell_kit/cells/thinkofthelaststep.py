"""A mountain in the dark with five thousand steps up it, and a string of lights going all the way to the top.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "thinkofthelaststep"
SEED = 4245
NAME = "The Shop at the Top Has Run Out of Tea"
DESCRIPTION = "A mountain in the dark with five thousand steps up it, and a string of lights going all the way to the top. Everybody is going up. There are grandmothers going up with no shoes on, and somebody is being carried. You have to be there before the sun is. When it comes the mountain has a shadow, and the shadow is a perfect triangle, whatever shape the mountain is, and nobody has ever explained that to anyone's grandmother. There is a bell. You ring it once for every time that you have been."
ORIGIN = {
    "maker": "a footprint, which four different religions say is theirs",
    "today": "stone, and very strong tea",
    "needs": "your grandmother, who is already in front",
}
G0 = 456.0
H = W.frame([0.22, 0.94, 0.26], [0.94, 0.10, 0.32])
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


UP = Y
F, S = X, Z
R = 464.0
LEV = R + 4.0


def spot(a, r):
    return UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)


def P(x, z, h):
    return UP * (LEV + h) + F * x + S * z


def stick(w, p, q, a, b, t, k=0.97):
    """from here to there"""
    v = W.unit(q - p)
    o = UP if abs(v @ UP) < 0.8 else F
    w.plate((p + q) / 2, W.unit(o - v * (o @ v)), v, (a, b, np.linalg.norm(q - p) * k), t)


def hoop(w, c, v, ref, r, n, wide, thick, cols, tilt=0.0, off=0.0, flat=1.0):
    """a ring of plates round v. Most bodies are made of these"""
    a = W.unit(ref - v * (ref @ v))
    b = np.cross(v, a)
    for j in range(n):
        g = math.tau * (j + off) / n
        o = a * math.cos(g) + b * math.sin(g) * flat
        t = W.unit(-a * math.sin(g) + b * math.cos(g) * flat)
        m = W.unit(np.cross(t, v))
        if m @ o < 0:
            m = -m
        w.plate(c + o * r, W.unit(m + v * tilt), t, (wide, thick, math.tau * r * (1 + flat) / 2 / n * 0.95), cols[j % len(cols)])


def run(t, z=0.0, h=0.0):
    # along the street, and across it
    return W.unit(UP * math.cos(t) + F * math.sin(t) + S * (z / R)) * (R + h)


TALL = 440.0


def rise(d):
    q = math.acos(max(-1.0, min(1.0, d @ UP)))
    return R + 1 + 16 * math.sin(6 * d @ S + 3 * d @ F) * min(1.0, max(0.0, (q - 0.95) / 0.3))


def wide(h, a):
    x = max(0.0, 1 - h / TALL)
    return 24 + 318 * x ** 1.22 * (1 + 0.09 * math.sin(5 * a + 1.3) + 0.05 * math.sin(9 * a))


def on(a, h, out=0.0):
    o = F * math.cos(a) + S * math.sin(a)
    r = wide(h, a) + out
    drop = math.sqrt(max(0.0, R * R - r * r)) - 8 if h <= 0 else 0
    base = math.sqrt(max(0.0, R * R - wide(0, a) ** 2)) - 10
    return UP * (base + (R + TALL - 10 - base) * h / TALL) + o * r, o


def steps(w):
    # think of the last step. No, do not think of it
    turns, n = 2.75, 150
    for i in range(n):
        g = (i + 0.5) / n
        g = 1 - (1 - g) ** 1.5
        a = 0.9 + math.tau * turns * g
        h = TALL * g * 0.985
        p, o = on(a, h, 15)
        e, _ = on(a + 0.03, h + TALL * 0.985 * 0.03 / (math.tau * turns), 15)
        f = W.unit(e - p)
        w.part = "step"
        side = np.cross(UP, f)
        w.plate(p, UP, W.unit(f - UP * (f @ UP)), (32, 10, 24), W.BLUE)
        q = p + o * 15
        if i % 2 == 0:                                            # a string of lights
            w.part = "post"
            w.plate(q + UP * 29, o, UP, (6, 6, 52), B)
            w.part = "light"
            w.plate(q + UP * 63, o, UP, (15, 13, 18), C)
            w.plate(q + UP * 77, UP, o, (21, 5, 21), C)
        if i % 3 != 1 and 6 < i < n - 4:
            person(w, p + UP * 5, UP, W.unit(f - UP * (f @ UP)), (A, W.BLUE, B)[i % 3] if i % 7 else W.BLUE, (W.BLUE, A, W.BLUE)[i % 3], (0.4, 1.2) if i % 2 else (1.5, 0.4), 0.47 if i % 4 else 0.36)


def mountain(w):
    rows = 11
    for k in range(rows):
        h = TALL * (k + 0.5) / rows
        n = max(8, round(math.tau * wide(h, 0) / 58))
        for j in range(n):
            a = math.tau * (j + 0.5 * (k % 2)) / n
            p, o = on(a, h)
            q, _ = on(a, h + 12)
            up = W.unit(q - p)
            out = W.unit(np.cross(up, np.cross(o, up)))
            size = TALL / rows * 1.16
            w.part = "rock"
            lit = o @ F > 0.35
            w.plate(p, out, up, (math.tau * wide(h, a) / n * 0.95, 13, size * 0.93), C if lit else B if (j * 3 + k) % 4 == 0 else W.BLUE)
    c = UP * (R + TALL + 2)                                       # you ring it once for every time
    w.part = "terrace"
    hoop(w, c, UP, F, 40, 10, 25, 11, (W.BLUE,), 30.0)
    w.plate(c + UP * 2, UP, F, (46, 11, 46), W.BLUE)
    w.part = "temple"
    for m in (-1, 1):
        for x in (-1, 1):
            w.plate(c + S * m * 24 + F * x * 24 + UP * 40, F, UP, (10, 10, 68), A)
    for h in range(3):
        w.plate(c + UP * (80 + 17 * h), UP, F, (76 - 22 * h, 11, 76 - 22 * h), A if h != 1 else W.BLUE)
    w.part = "bell"
    hoop(w, c + UP * 52, UP, F, 10, 6, 18, 7, (C,), 0.25)


def sun(w):
    # there it is
    c = W.unit(F * 0.98 + UP * 0.30) * 985
    f = W.unit(-c)
    w.part = "sun"
    v = turned(f, UP)
    w.plate(c, f, v, (56, 12, 56), C)
    hoop(w, c, f, v, 62, 11, 44, 11, (C,), 30.0)
    for j in range(14):
        a = math.tau * j / 14
        o = v * math.cos(a) + np.cross(f, v) * math.sin(a)
        w.plate(c + o * 122, f, o, (12, 10, 40), C)


def below(w):
    n = 0
    for i in range(92):
        z = 0.62 - 1.58 * (i + 0.5) / 92
        a = 2.399963 * i
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if dark(d) or d @ UP > 0.60:
            continue
        n += 1
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (rise(d) + 2)
        if n % 4 == 0:                                            # they are open all night
            w.part = "stall"
            for m in (-1, 1):
                for x in (-1, 1):
                    w.plate(c + s * m * 30 + f * x * 22 + d * 31, f, d, (7, 7, 60), B)
                w.plate(c + f * m * 14 + d * 67, W.unit(d + f * m * 0.6), s, (33, 7, 78), C if n % 8 else A)
            w.plate(c + f * 18 + d * 24, d, s, (17, 9, 58), W.BLUE)
            person(w, c - f * 6, d, f, W.BLUE, A, (1.4, 1.4), 0.62)
        else:
            w.part = "tea"
            for m in range(4):
                g = math.tau * m / 4 + i
                o = f * math.cos(g) + s * math.sin(g)
                w.plate(c + o * 22 + d * 12, W.unit(d + o * 0.4), o, (30, 17, 30), A if m % 2 else W.BLUE)
            w.part = "tree"
            if n % 4 == 1:
                w.plate(c + d * 40, f, d, (11, 11, 74), B)
                hoop(w, c + d * 88, d, f, 25, 7, 31, 13, (A, W.BLUE), 0.3)


def dark(d):
    # whatever shape the mountain is
    far = math.atan2(-(d @ F), d @ UP)
    if not 0.55 < far < 2.65:
        return False
    return abs(math.asin(max(-1.0, min(1.0, d @ S)))) < 0.62 * (2.65 - far) / 2.1


def ground_(w):
    def paint(d, i, h):
        q = math.acos(max(-1.0, min(1.0, d @ UP)))
        if q < 0.62:
            return None
        if dark(d):
            return ("shadow", B, False, 0)
        return ("grass", W.BLUE if (i + 2 * h) % 9 else C, (i + 2 * h) % 3 == 0, 0)
    ground(w, rise, 50, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    steps(w)
    mountain(w)
    sun(w)
    below(w)
    ground_(w)
    core(w)
    air.fill(w, "lantern", "steps", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="cup")
    land.first(w, "man", "bell", "light", "temple", "post", "step", "terrace", "sun", "stall", "tree", "tea", "rock", "shadow", "grass", "core")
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
    "whole": look(S * 760 + F * 240 + UP * 960, UP * 620, 104, UP),
    "steps": look(on(4.4, 230, 92)[0], on(5.6, 262, 30)[0], 104, UP),
    "top": look(UP * (R + 560) - F * 230 + S * 150, UP * (R + 450), 104, UP),
    "shadow": look(-F * 900 + UP * 620, -F * 300 + UP * 330, 104, UP),
    "sun": look(-F * 330 + UP * 800 + S * 190, F * 700 + UP * 560, 104, UP),
    "far": look(-S * 960 - F * 220 + UP * 520, UP * 420, 104, UP),
}
PARTS = {"nucleus": "Stairwell", "membrane": "Starbear", "cytoplasm": ("Procession", "even"), "sky": "Starfield"}
FLORA = [
    {"species": "MonkeyPuzzle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "InkCap", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Gentian", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "BleedingHeart", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.2},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tiger", "Space", 2), ("Acherontia", "Mass", 4), ("Zeus", "Charge", 4), ("Pachycephalosaurus", "Time", 2), ("Weta", "Space", 4))]
HIVES = []
