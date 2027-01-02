"""A very high old bridge over a green river, with a man standing on the wrong side of the wall in his swimming trunks.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "collectinghats"
SEED = 4162
NAME = "He Is Not Going Until There Is Enough in the Hat"
DESCRIPTION = "It is twenty four metres down, and the water comes out of the mountain and is as cold as a fridge. The boys of the town have been jumping off this bridge for four hundred and fifty years, because the girls are watching. Now it is the tourists. He stands on the edge, and shivers a bit, and somebody goes round with a hat, and he says that he will go in a minute. It is a beautiful bridge. It goes up in the middle like a cat's back. Go off it, feet first, and arms out until the last moment."
ORIGIN = {
    "maker": "a town on both sides of a very cold river",
    "today": "a bridge like a cat's back, and four hundred and fifty years of showing off",
    "needs": "a few more coins",
}
G0 = 456.0
H = W.frame([0.21, 0.95, 0.23], [0.92, 0.03, 0.39])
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
S1, S2 = X, Z
R = 468.0


def at(b, y=0.0, r=1.0):
    return ((S1 * math.cos(b) + S2 * math.sin(b)) * math.cos(y) + UP * math.sin(y)) * r


def seat(b, y=0.0, way=1):
    d = at(b, y)
    f = turned(d, at(b + 0.02 * way, y) - d)
    return d * (R + 5), d, f, np.cross(d, f)


def lat(d):
    return math.asin(max(-1.0, min(1.0, d @ UP)))


LEAD = 0.5
BANK = 178.0


def up(q):
    """how high the ground is. The river is a long way down"""
    q = abs(q)
    x = max(0.0, min(1.0, (q - 0.27) / 0.09))
    return BANK * x * x * (3 - 2 * x)


def bridge(w):
    d = at(LEAD)
    f = turned(d, at(LEAD + 0.1) - at(LEAD))
    z0 = R + 74.0
    n = 17
    for i in range(n):
        g = math.pi * (i + 0.5) / n
        o = UP * math.cos(g) * 1.0 + d * math.sin(g)
        p = d * z0 + UP * math.cos(g) * 146 + d * math.sin(g) * 156
        t = W.unit(-UP * math.sin(g) * 146 + d * math.cos(g) * 156)
        for j in range(3):
            w.part = "arch"
            w.plate(p + f * (j - 1) * 28, W.unit(o), t, (26, 21, 25), W.BLUE if (i + j) % 2 else C)
    m = 24
    for i in range(m):
        y = ((i + 0.5) / m - 0.5) * 2 * 236
        top = R + 192 + 78 * (1 - abs(y) / 236)
        w.part = "deck"
        k = -78 / 236 * np.sign(y)
        v = W.unit(UP + d * k)
        w.plate(d * top + UP * y, W.unit(d - UP * k), v, (88, 9, 20), C if i % 2 else W.BLUE)
        for e in (-1, 1):
            w.part = "wall"
            w.plate(d * (top + 17) + UP * y + f * e * 45, f, v, (26, 8, 20), W.BLUE)
            low = z0 + 170 * math.sqrt(max(0, 1 - (y / 160) ** 2)) if abs(y) < 160 else R + BANK * 0.4
            h = top - 8 - low
            if h > 14:
                w.plate(d * (low + h / 2) + UP * y + f * e * 40, f, d, (18, 8, h * 0.96), B if i % 2 else W.BLUE)
    for e in (-1, 1):                                             # one tower each
        c = d * (R + BANK) + UP * e * 262 + f * -e * 12
        for h in range(5):
            for q in (-1, 1):
                w.part = "tower"
                w.plate(c + d * (22 + 42 * h) + f * q * 37, f, d, (62, 9, 40), B if h % 2 else W.BLUE)
                w.plate(c + d * (22 + 42 * h) + UP * q * 32, UP, d, (64, 9, 40), B if h % 2 else W.BLUE)
            w.plate(c + d * (24 + 42 * h) + f * 43, f, d, (13, 5, 22), A)
        for j in range(3):
            w.part = "roof"
            w.plate(c + d * (222 + 17 * j), d, f, (80 - 23 * j, 15, 88 - 26 * j), C)


def diver(w, c, u, f, arms, K, col, tuck=0.0):
    """feet first, always. arms are for showing off"""
    s = np.cross(u, f)
    w.part = "diver"
    for m in (-1, 1):
        w.plate(c + (u * 20 + s * m * 8 + f * tuck * 12) * K, f, W.unit(u + f * tuck), (12 * K, 13 * K, 40 * K), W.BLUE)
        a = s * m * math.sin(arms) + u * math.cos(arms) * -1
        w.plate(c + (u * 88 + s * m * 17 + a * 22) * K, W.unit(np.cross(a, s) + f), a, (10 * K, 10 * K, 44 * K), W.BLUE)
    w.plate(c + u * 49 * K, f, u, (30 * K, 19 * K, 19 * K), C)     # red trunks
    w.plate(c + u * 78 * K, f, u, (30 * K, 17 * K, 37 * K), col)
    w.plate(c + u * 109 * K, f, u, (18 * K, 18 * K, 19 * K), W.BLUE)
    w.plate(c + (u * 121 - f * 2) * K, u, f, (20 * K, 8 * K, 20 * K), B)


def show(w):
    d = at(LEAD)
    f = turned(d, at(LEAD + 0.1) - at(LEAD))
    top = R + 192 + 78
    diver(w, d * (top + 31) + f * 50, d, f, 1.2, 1.15, A)          # any minute now
    diver(w, d * (R + 176) + f * 118 + UP * 34, W.unit(d - f * 0.12), f, 1.75, 1.15, A)
    diver(w, d * (R + 74) + f * 92 - UP * 60, d, f, 0.12, 1.15, A)
    c = at(LEAD + 0.24, 0.05)                                     # that one hurt
    t = turned(c, f)
    s = np.cross(c, t)
    for k in range(3):
        n = 7 + 3 * k
        for j in range(n):
            g = math.tau * (j + 0.5 * k) / n
            o = t * math.cos(g) + s * math.sin(g)
            w.part = "splash"
            w.plate(c * (R + 26 - 7 * k + 26 * (2 - k)) + o * (17 + 21 * k), W.unit(o - c * 0.3), W.unit(c + o * 0.35 * (k + 1)), (13, 5, 46 - 10 * k), W.BLUE if (j + k) % 2 else A)
    y = 58                                                        # there is not enough in it yet
    p = d * (R + 192 + 78 * (1 - y / 236) + 5) + UP * y - f * 8
    w.part = "people"
    person(w, p, d, f, B, W.BLUE, (1.4, 1.4), 0.76)
    w.part = "hat"
    w.plate(p + d * 58 + f * 34, d, f, (28, 7, 28), C)
    w.plate(p + d * 66 + f * 34, d, f, (15, 9, 15), A)
    for i in range(13):
        y = -196 + 33 * i
        if abs(y) < 28 or abs(y - 58) < 24:
            continue
        p = d * (R + 192 + 78 * (1 - abs(y) / 236) + 5) + UP * y - f * (12 + 10 * (i % 2))
        w.part = "people"
        person(w, p, d, W.unit(f + UP * 0.3 * (-1) ** i), (W.BLUE, C, A, B)[i % 4], (A, B, C)[i % 3], ((1.4, 2.3), (0.6, 0.6), (2.6, 0.6))[i % 3], 0.68)


def town(w):
    SEEN.clear()
    for k in range(420):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        e = UP * z + (S1 * math.cos(a) + S2 * math.sin(a)) * math.sqrt(1 - z * z)
        q = abs(lat(e))
        o = e - UP * (e @ UP)
        if q < 0.44 or (q < 0.68 and W.unit(o) @ at(LEAD) > math.cos(0.21)) or any(e @ v > math.cos(0.205) for v in SEEN):
            continue
        SEEN.append(e)
        n = len(SEEN)
        f = turned(e, UP * -np.sign(z))
        s = np.cross(e, f)
        c = e * (R + BANK + 1)
        if n % 6 == 0:                                            # a thin tower with a balcony on
            for h in range(6):
                for j in range(5):
                    g = math.tau * j / 5
                    v = f * math.cos(g) + s * math.sin(g)
                    w.part = "minaret"
                    w.plate(c + e * (22 + 41 * h) + v * 13, v, e, (15, 6, 39), W.BLUE)
            w.plate(c + e * 222, e, f, (48, 9, 48), C)
            w.plate(c + e * 262, f, e, (14, 14, 52), A)
            continue
        H = 1 + n % 2
        for h in range(H):
            for m in (-1, 1):
                w.part = "house"
                w.plate(c + e * (22 + 42 * h) + f * m * 36, f, s, (40, 8, 72), W.BLUE if n % 3 else B)
                w.plate(c + e * (22 + 42 * h) + s * m * 35, s, f, (40, 8, 60), W.BLUE if n % 3 else B)
                w.part = "window"
                w.plate(c + e * (24 + 42 * h) + f * 42 + s * m * 17, f, e, (14, 5, 20), A)
        for m in (-1, 1):
            w.part = "roof"
            w.plate(c + e * (42 * H + 17) + f * m * 22, W.unit(e + f * m * 0.7), s, (56, 8, 84), C if n % 4 else B)
    for i in range(44):                                           # and the ones on the rocks, who have brought sandwiches
        for m in (-1, 1):
            b = LEAD + (i - 21.5) * 0.034
            if (i * 5 + m) % 4 == 0:
                continue
            q = 0.262
            p = at(b, m * q) * (R + up(q) + 8)
            u = at(b, m * q)
            w.part = "people"
            col = (A, C, W.BLUE, B)[(i + m) % 4]
            v = turned(u, -UP * m)
            w.plate(p + u * 16, v, u, (22, 16, 28), col)
            w.plate(p + u * 38, v, u, (14, 14, 14), W.BLUE if col is not W.BLUE else C)
    for i in range(6):
        b = LEAD + (0.62, -0.52, 1.7, 2.6, 3.7, -1.5)[i]
        p, u, f, s = seat(b, 0.08 * (-1) ** i)
        for j in range(5):
            w.part = "boat"
            w.plate(p + f * (j - 2) * 25 + u * (12 + 2.5 * (j - 2) ** 2), u, W.unit(f + u * 0.18 * (j - 2)), (38 - 7 * abs(j - 2), 13, 25), C if j % 2 else B)
        for j in (-1, 0, 1):
            w.plate(p + f * j * 26 + u * 34, f, u, (20, 14, 27), (A, W.BLUE, C)[j + 1])


def valley(w):
    def paint(e, i, h):
        q = abs(lat(e))
        if q < 0.262:
            return ("river", A if (i + 2 * h) % 5 else W.BLUE, False, 0)
        if q < 0.40:
            return ("cliff", W.BLUE if (i + h) % 3 else B, False, 0)
        return ("green", (B, W.BLUE, B, C)[(i // 2 + h) % 4], q > 0.6 and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda e: R - 6 + up(lat(e)), 46, paint)


SEEN = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    show(w)
    bridge(w)
    town(w)
    valley(w)
    core(w)
    air.fill(w, "hat", "river", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="crown")
    land.first(w, "diver", "splash", "hat", "people", "boat", "wall", "deck", "arch", "tower", "window", "minaret", "roof", "house", "river", "cliff", "green", "core")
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
    "whole": look(at(LEAD + 0.95, 0.30, 1130), at(LEAD, 0.0, 640), 104, at(LEAD)),
    "bridge": look(at(LEAD + 0.72, 0.03, 610), at(LEAD, 0.0, 640), 104, at(LEAD + 0.4)),
    "edge": look(at(LEAD + 0.21, 0.10, 860), at(LEAD + 0.04, 0.0, 790), 104, at(LEAD + 0.1)),
    "under": look(at(LEAD - 0.42, 0.0, 505), at(LEAD + 0.25, 0.0, 570), 104, at(LEAD - 0.1)),
    "deck": look(at(LEAD - 0.015, 0.215, 835), at(LEAD + 0.01, 0.0, 762), 104, at(LEAD, 0.15)),
    "far": look(at(LEAD - 0.9, -0.55, 1150), at(LEAD - 0.1, 0.0, 600), 104, at(LEAD - 0.4)),
}
PARTS = {"nucleus": "Hats", "membrane": "Astride", "cytoplasm": ("Commuters", "even"), "sky": "Silentrunning"}
FLORA = [
    {"species": "Calla", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "GiantPad", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Sturgeon", "Space", 4), ("Clawfish", "Charge", 4), ("WaterBug", "Mass", 4), ("Calopteryx", "Time", 4), ("Heron", "Space", 4))]
HIVES = []
