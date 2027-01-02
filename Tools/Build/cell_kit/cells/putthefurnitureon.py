"""A race between two paddle steamers on a wide river, with sparks and black smoke coming from the tall chimneys.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "putthefurnitureon"
SEED = 4083
NAME = "Put the Furniture On"
DESCRIPTION = "They have burned all the coal, and the deck chairs, and most of the piano. The other boat is still a nose in front."
ORIGIN = {
    "maker": "a mile of brown river and two captains who do not get on",
    "today": "two boats with a wheel on each side, and anything that burns",
    "needs": "a piano, until about four o'clock",
}
G0 = 456.0
H = W.frame([0.22, 0.93, 0.30], [0.89, 0.03, -0.45])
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


UP = Y                                                            # the river goes round along S1
S1, S2 = X, Z
R = 474.0


def at(t, y=0.0, r=1.0):
    d = (UP * math.cos(t) + S1 * math.sin(t)) * math.cos(y) + S2 * math.sin(y)
    return W.unit(d) * r


def away(d):
    return math.atan2(d @ S1, d @ UP), math.asin(max(-1.0, min(1.0, d @ S2)))


def boat(w, t0, y0, col, trim):
    d = at(t0, y0)
    f = turned(d, at(t0 + 0.02, y0) - d)
    s = np.cross(d, f)
    c = d * (R + 6)

    def p(x, y, z):                                               # out, along and up. The river bends down, so it does too
        e = at(t0 + y / R, y0)
        return e * (R + 6 + z) + s * x, e, turned(e, f)
    n = 9
    for i in range(n):
        y = (i - (n - 1) / 2) * 44
        wide = 58 * min(1.0, 0.35 + 0.65 * math.sin(math.pi * (i + 0.7) / (n + 0.4)) ** 0.6)
        for m in (-1, 1):
            q, e, g = p(m * wide, y, 18)
            w.part = "hull"
            w.plate(q, W.unit(s * m - e * 0.15), g, (34, 9, 42), col)
        q, e, g = p(0, y, 38)
        w.part = "deck"
        w.plate(q, e, g, (2 * wide + 22, 7, 42), W.BLUE)
        if 0 < i < n - 1:                                         # two more floors, with a verandah
            for h in (1, 2):
                if h == 2 and i in (1, 7):
                    continue
                q, e, g = p(0, y, 38 + 46 * h)
                w.plate(q, e, g, (2 * wide + 14 - 14 * h, 7, 42), W.BLUE if h == 1 else col)
                for m in (-1, 1):
                    q, e, g = p(m * (wide + 3 - 6 * h), y, 15 + 46 * h)
                    w.part = "post"
                    w.plate(q, s, e, (6, 6, 38), W.BLUE)
                    q, e, g = p(m * (wide - 20), y, 15 + 46 * h)
                    w.part = "cabin"
                    w.plate(q, s, e, (30, 7, 37), trim if (i + h) % 2 else W.BLUE)
    for m in (-1, 1):                                             # the chimneys, and what is coming out of them
        for h in range(7):
            q, e, g = p(m * 30, 92, 138 + 27 * h)
            for j in range(4):
                o = s * math.cos(math.tau * j / 4) + g * math.sin(math.tau * j / 4)
                w.part = "chimney"
                w.plate(q + o * (11 + (7 if h == 6 else 0)), W.unit(o - e * (0.7 if h == 6 else 0)), e, (20, 6, 25), trim if h in (2, 6) else B)
        q0, e, g = p(m * 30, 92, 335)
        for k in range(26):
            z = k / 26
            a = 2.399963 * k
            o = (s * math.cos(a) + e * math.sin(a)) * (12 + 62 * z)
            at_ = q0 + e * (22 + 150 * z ** 0.6) - g * (18 + 430 * z) + o * 0.8
            w.part = "smoke"
            w.plate(at_, W.unit(o + e * 6), W.unit(np.cross(W.unit(o), g) + 0.01 * s), (26 + 34 * z, 13, 28 + 34 * z), B if k % 4 else W.BLUE)
        for k in range(17):                                       # that will be the piano
            a = 2.1 * k + m
            v = W.unit(e * (1.3 - 0.05 * k) - g * (0.3 + 0.08 * k) + s * 0.6 * math.cos(a) + g * 0.4 * math.sin(a))
            w.part = "spark"
            w.plate(q0 + v * (24 + 11 * k), np.cross(v, W.unit(s + e * 0.1)), v, (8, 7, 20), C)
        q, e, g = p(m * 92, -26, 44)                              # the wheels
        for j in range(12):
            a = math.tau * j / 12 + 0.2
            o = e * math.cos(a) + g * math.sin(a)
            v = np.cross(s, o)
            w.part = "paddle"
            w.plate(q + o * 60, v, s, (22, 7, 40), C if col is not C else A)
            for x in (-17, 17):
                w.part = "spoke"
                w.plate(q + s * x + o * 28, s, o, (6, 6, 42), W.BLUE)
            if o @ e > -0.1:
                w.part = "box"
                w.plate(q + o * 86, o, v, (56, 7, 42), trim if j % 2 else W.BLUE)
        for k in range(16):                                       # and the river going up behind them
            z = (k + 0.5) / 16
            a = 2.399963 * k
            x, e2, g2 = p(m * 92 + 26 * math.cos(a), -96 - 76 * z, 10 + 92 * z * (1.3 - z) + 11 * math.sin(a))
            w.part = "spray"
            w.plate(x, W.unit(e2 + g2 * math.sin(a)), W.unit(e2 * (0.9 - z) - g2), (15, 9, 26), W.BLUE if k % 3 else A)
    q, e, g = p(0, 40, 145)                                       # the captain, and he is not going to look round
    w.part = "bridge"
    w.plate(q + e * 4, e, g, (52, 7, 52), trim)
    w.part = "person"
    person(w, q + e * 9 + g * 8, e, g, trim, W.BLUE, (1.2, 2.5), 0.62)
    for k in range(5):                                            # there goes a chair
        q, e, g = p((k - 2) * 19, -8 - 22 * k, 43 if k < 2 else 89 if k < 0 else 43)
        w.part = "person"
        person(w, q, e, g if k % 2 else -g, (A, C, B)[k % 3], (C, B, A)[k % 3], (1.6, 1.6), 0.36)
    for k in range(4):
        q, e, g = p(0, -196 - 10 * k, 55 + 26 * k)
        w.part = "flag"
        w.plate(q, s, W.unit(e - g * 0.2), (4, 4, 27), W.BLUE) if k < 3 else w.plate(q - g * 24, s, g, (32, 4, 48), trim)


def crowd(w):
    for k in range(70):
        t = -1.0 + 2.6 * ((k * 0.618) % 1.0)
        m = -1 if k % 2 else 1
        y = m * (0.60 + 0.055 * (k % 3))
        d = at(t, y)
        f = turned(d, at(t + 0.4, 0) - d)
        w.part = "person"
        person(w, d * (R + 24), d, f, (A, C, B)[k % 3], (C, B, A)[(k // 2) % 3], ((2.7, 0.6), (2.6, 2.6), (0.6, 0.6))[k % 3], 0.72)
    for k in range(7):                                            # landings, with cotton on
        t = -2.6 + 0.62 * k
        m = -1 if k % 2 else 1
        d = at(t, m * 0.53)
        f = turned(d, at(t, 0) - d)
        s = np.cross(d, f)
        for j in range(5):
            w.part = "landing"
            w.plate(d * (R + 25) + s * (j - 2) * 25 + f * 12, d, f, (22, 8, 96), C if j % 2 else W.BLUE)
        for j in range(6):
            w.part = "bale"
            w.plate(d * (R + 44 + 30 * (j // 4)) + s * (((j % 4) - 1.5) * 33 + (15 if j > 3 else 0)) - f * 8, d, f, (29, 27, 36), W.BLUE if j % 2 else B)
    for k in range(34):                                           # and a tree or two, with moss
        t = 2.399963 * k
        y = (-1 if k % 2 else 1) * (0.86 + 0.42 * ((k * 0.7549) % 1.0))
        d = at(t, y)
        f = turned(d, S1 + UP * 0.2)
        s = np.cross(d, f)
        c = d * (R + 18)
        w.part = "trunk"
        for h in range(2):
            w.plate(c + d * (20 + 38 * h), f, d, (16, 16, 36), B)
        w.part = "leaf"
        for j in range(6):
            o = f * math.cos(math.tau * j / 6) + s * math.sin(math.tau * j / 6)
            w.plate(c + d * 92 + o * 33, W.unit(d + o * 0.5), np.cross(d, o), (38, 12, 34), A)
            w.plate(c + d * 66 + o * 47, o, d, (9, 4, 34), A if j % 2 else W.BLUE)
        w.plate(c + d * 106, d, f, (38, 12, 38), A)


def river(w):
    def rise(d):
        t, y = away(d)
        return R if abs(y) < 0.50 else R + 22

    def paint(d, i, h):
        t, y = away(d)
        if abs(y) < 0.50:
            for t0, y0 in RACE:
                if -1.5 < t - t0 < -0.3 and abs(abs(y - y0) - 0.10 * (t0 - t) * 0.6 - 0.05) < 0.06:
                    return ("wake", W.BLUE, False, 0)
            return ("river", C if abs(y) < 0.30 else W.BLUE, False, 0)
        if abs(y) < 0.58:
            return ("bank", W.BLUE, False, 0)
        return ("field", (B, A, W.BLUE)[int(abs(y) * 7) % 3], (i + 2 * h) % 4 == 0, 0)
    ground(w, rise, 46, paint)


RACE = ((0.10, 0.215), (-0.13, -0.225))


def steam(w):
    boat(w, *RACE[0], A, C)
    boat(w, *RACE[1], B, A)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    steam(w)
    crowd(w)
    river(w)
    core(w)
    air.fill(w, "chair", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="barrel")
    land.first(w, "person", "spark", "flag", "spoke", "paddle", "box", "chimney", "bridge", "post", "cabin", "deck", "hull", "spray", "smoke", "leaf", "trunk", "bale", "landing", "wake", "river", "bank", "field", "core")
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
    "whole": look(at(0.62, 0.10, 1060), at(-0.05, 0.0, 560), 104, UP),
    "front": look(at(0.92, 0.02, 640), at(0.0, 0.0, 600), 104, at(0.4)),
    "between": look(at(-0.55, 0.0, 580), at(0.2, 0.02, 600), 104, at(-0.1)),
    "wheel": look(at(-0.62, 0.42, 570), at(0.0, 0.10, 570), 104, at(-0.3, 0.2)),
    "bank": look(at(0.50, 0.74, 600), at(0.02, 0.0, 630), 104, at(0.2, 0.5)),
    "far": look(at(-1.1, -0.5, 1150), at(-0.1, 0.0, 520), 104, UP),
}
PARTS = {"nucleus": "Luggage", "membrane": "Holdthereins", "cytoplasm": ("Prizegiving", "streams"), "sky": "Harbour"}
FLORA = [
    {"species": "BirdOfParadise", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "Bromeliad", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("FlyingFrog", "Space", 3), ("Mayfly", "Charge", 5), ("Macrochelys", "Mass", 4), ("Pipa", "Time", 4), ("Spoonbill", "Space", 4))]
HIVES = []
