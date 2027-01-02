"""Somebody dressed as a bird, in a very small aeroplane with no sides, and forty young birds following it because they think it is their mother.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theythinkheistheirmother"
SEED = 4242
NAME = "They Think That He Is Their Mother"
DESCRIPTION = "Somebody dressed as a bird, in a very small aeroplane with no sides, and forty young birds following it because they think it is their mother. Nobody had ever shown them the way. There were not any old ones left to do it. So he has got a white sheet on and a loudspeaker which goes honk, and he is doing thirty miles an hour. It is twelve hundred miles. In the spring they will come back by themselves, and he will have to go by train."
ORIGIN = {
    "maker": "a bird that nobody had left to follow",
    "today": "a bed sheet, and a very small engine",
    "needs": "forty eggs, and somebody willing to honk",
}
G0 = 456.0
H = W.frame([0.22, 0.94, 0.25], [0.30, 0.12, 0.95])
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


def L(t, q, h=0.0):
    # round the world at t, and q of the way over to one side
    return ((UP * math.cos(t) + F * math.sin(t)) * math.cos(q) + S * math.sin(q)) * (R + h)


def along(t):
    return F * math.cos(t) - UP * math.sin(t)


def rise(d):
    q = d @ F
    return R + 2 + (26 * max(0.0, math.sin(5 * d @ S + 3 * d @ UP + 1.0)) * min(1.0, max(0.0, (abs(q) - 0.15) / 0.3)))


def bird(w, c, d, f, k, beat):
    s = np.cross(d, f)
    w.part = "crane"
    w.plate(c, d, f, (17 * k, 15 * k, 46 * k), W.BLUE)
    w.part = "neck"
    w.plate(c + (f * 40 + d * 3) * k, d, f, (7 * k, 7 * k, 36 * k), B)
    w.plate(c + (f * 64 + d * 5) * k, d, f, (10 * k, 9 * k, 14 * k), B)
    w.plate(c - (f * 40 - d * 1) * k, d, f, (7 * k, 5 * k, 34 * k), B)
    w.part = "wing"
    for m in (-1, 1):
        p = c + (s * m * 9 + d * 5) * k
        up = beat
        for j in range(3):
            v = W.unit(s * m + d * up - f * (0.05 + 0.13 * j))
            w.plate(p + v * 17 * k, np.cross(v, np.cross(d, v)) if abs(v @ d) < 0.9 else d, v, ((33, 29, 21)[j] * k, 6, 32 * k), A if j < 2 else W.BLUE)
            p = p + v * 33 * k
            up = up * 0.35 - 0.12 * beat


def mother(w):
    # honk
    T = 0.34
    p = L(T, 0, 250)
    d, f = W.unit(p), along(T)
    s = S
    k = 1.25

    def at(x, z, y):
        return p + (f * x + s * z + d * y) * k
    w.part = "sail"
    for m in (-1, 1):
        for i in range(7):
            z = 16 + 28 * i
            front, back = 74 - 17 * i, -42 - 5 * i
            n = 3 if i < 4 else 2
            for j in range(n):
                x = front + (back - front) * (j + 0.5) / n
                w.plate(at(x, m * z, 88 + 3.5 * i - 0.08 * i * i * 4), W.unit(d - s * m * 0.12), f, (26 * k, 7, (front - back) / n * 0.94 * k), C if (i + j) % 3 else W.BLUE)
    w.part = "bar"
    for m in (-1, 1):
        stick(w, at(4, 0, 84), at(34, m * 34, 12), 7, 7, B)
    stick(w, at(34, -34, 12), at(34, 34, 12), 7, 7, B)
    stick(w, at(0, 0, 84), at(-14, 0, -14), 9, 9, B)
    w.part = "seat"
    w.plate(at(0, 0, -18), d, f, (44 * k, 9 * k, 80 * k), B)
    w.plate(at(56, 0, -12), W.unit(d - f * 0.6), W.unit(f + d * 0.6), (32 * k, 8 * k, 34 * k), C)
    w.part = "wheel"
    for x, z in ((62, 0), (-22, 48), (-22, -48)):
        w.plate(at(x, z, -36), s, f, (25 * k, 11 * k, 25 * k), B)
    w.part = "engine"
    w.plate(at(-46, 0, 6), f, s, (30 * k, 26 * k, 34 * k), B)
    for a in (0.4, 0.4 + math.tau / 3, 0.4 + math.tau * 2 / 3):
        v = d * math.cos(a) + s * math.sin(a)
        w.plate(at(-68, 0, 6) + v * 36 * k, W.unit(f + np.cross(v, f) * 0.4), v, (13 * k, 6, 58 * k), A)
    w.part = "mother"                                             # it is a sheet. It has got a beak
    w.plate(at(-4, 0, 16), f, d, (36 * k, 28 * k, 46 * k), W.BLUE)
    w.plate(at(2, 0, 50), f, d, (24 * k, 24 * k, 24 * k), W.BLUE)
    w.plate(at(28, 0, 48), d, f, (9 * k, 8 * k, 30 * k), C)
    w.plate(at(2, 0, 65), d, f, (18 * k, 6 * k, 22 * k), C)
    for m in (-1, 1):
        stick(w, at(2, m * 16, 30), at(32, m * 24, 14), 11, 11, W.BLUE)
    for m in (-1, 1):                                             # forty of them
        for i in range(20):
            t = T - 0.30 - 0.092 * i
            z = m * (52 + 15.5 * i)
            q = z / R
            h = 236 - 1.6 * i + 9 * math.sin(1.3 * i + m)
            g = W.unit(L(t, q))
            bird(w, g * (R + h), g, turned(g, along(t)), 1.0 - 0.008 * i, 0.55 * math.sin(0.95 * i + m))


def below(w):
    # everybody comes out to look
    for i in range(104):
        z = 0.94 - 1.88 * (i + 0.5) / 104
        a = 2.399963 * i
        d = S * z + (UP * math.cos(a) + F * math.sin(a)) * math.sqrt(1 - z * z)
        q = d @ F
        c = d * (rise(d) + 3)
        f = turned(d, along(math.atan2(d @ F, d @ UP)))
        s = np.cross(d, f)
        kind = i % 5
        if q < -0.12:                                             # it is getting cold here
            if kind < 3:
                w.part = "fir"
                for h in range(4):
                    r = 27 - 6 * h
                    for m in range(4):
                        g = math.tau * (m + 0.5 * h) / 4
                        o = f * math.cos(g) + s * math.sin(g)
                        w.plate(c + o * r * 0.6 + d * (22 + 25 * h), W.unit(o + d * 0.55), W.unit(d - o * 0.55), (r * 1.1, 7, 30), B if h % 2 else W.BLUE)
            else:
                w.part = "reed"
                for m in range(7):
                    o = f * math.cos(2.4 * m) + s * math.sin(2.4 * m)
                    v = W.unit(d + o * 0.25)
                    w.plate(c + o * 8 * m ** 0.7 + v * 27, o, v, (7, 6, 52 - 3 * m), A)
        elif kind == 0:
            w.part = "farm"
            for m in (-1, 1):
                w.plate(c + s * m * 30 + d * 26, s, f, (50, 8, 66), W.BLUE)
                w.plate(c + f * m * 35 + d * 26, f, s, (50, 8, 52), W.BLUE)
                w.part = "roof"
                w.plate(c + s * m * 18 + d * 66, W.unit(d + s * m * 0.85), f, (45, 8, 78), C)
                w.part = "farm"
            g = W.unit(d + f * 0.16)
            person(w, g * (rise(g) + 4), g, turned(g, UP), B, C, (2.7, 0.4), 0.8)
        elif kind == 2 or kind == 4:
            w.part = "trunk"
            w.plate(c + d * 24, f, d, (12, 12, 48), B)
            w.part = "tree"
            hoop(w, c + d * 58, d, f, 26, 7, 32, 14, (A, W.BLUE), 0.1)
            w.plate(c + d * 82, d, f, (40, 12, 40), A)
        else:
            g = c
            for m in range(3):
                e = W.unit(d + s * 0.09 * (m - 1))
                person(w, e * (rise(e) + 4), e, turned(e, UP - F * 0.3), (A, B, W.BLUE)[(i + m) % 3], (B, C, A)[(i + m) % 3], (2.6, 0.5) if m % 2 else (0.4, 2.6), (0.85, 0.55, 0.8)[m])


def land_(w):
    def paint(d, i, h):
        q = d @ F
        river = abs(d @ S - 0.22 * math.sin(4.2 * math.atan2(d @ F, d @ UP))) < 0.055
        if river:
            return ("river", A, False, 0)
        x, y = math.floor(5 * (d @ S) + 0.6 * d @ UP), math.floor(5 * math.atan2(d @ F, d @ UP))
        n = (int(x) * 7 + int(y) * 3) % 5
        if q > 0.0:
            return ("field", (C, W.BLUE, C, W.BLUE, B)[n] if q > 0.12 else (C, W.BLUE, W.BLUE, W.BLUE, W.BLUE)[n], (i + 2 * h) % 3 == 0, 0)
        return ("snow", (W.BLUE, B, W.BLUE, W.BLUE, W.BLUE)[n], (i + 2 * h) % 3 == 0, 0)
    ground(w, rise, 50, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    mother(w)
    below(w)
    land_(w)
    core(w)
    air.fill(w, "plane", "trail", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="feather")
    land.first(w, "mother", "man", "sail", "bar", "engine", "seat", "wheel", "neck", "wing", "crane", "reed", "fir", "trunk", "tree", "roof", "farm", "river", "field", "snow", "core")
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
    "whole": look(S * 720 + UP * 860 - F * 60, UP * 560, 104, UP),
    "behind": look(L(-0.85, 0.0, 330), L(0.20, 0.0, 250), 104, W.unit(L(-0.4, 0))),
    "beside": look(L(0.16, 0.42, 300), L(0.34, 0.0, 270), 104, W.unit(L(0.3, 0.1))),
    "honk": look(L(0.92, 0.10, 270), L(0.30, 0.0, 270), 104, W.unit(L(0.6, 0))),
    "above": look(UP * 1080 - F * 60, UP * 560 - F * 40, 104, F),
    "far": look(-S * 900 - F * 420 + UP * 420, UP * 220, 104, UP),
}
PARTS = {"nucleus": "Kangaroo", "membrane": "Seacliff", "cytoplasm": ("Larder", "streams"), "sky": "Cloudtops"}
FLORA = [
    {"species": "JadeVine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
    {"species": "Maidenhair", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Aphrodita", "Charge", 4), ("LaceBug", "Space", 4), ("Peafowl", "Time", 4), ("Pteridophora", "Mass", 4), ("Caprella", "Charge", 4))]
HIVES = []
