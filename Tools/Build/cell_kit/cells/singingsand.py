"""A tall dune that hums when anybody slides down it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "singingsand"
SEED = 3965
NAME = "It Does That When You Sit on It"
DESCRIPTION = "A great dune that booms like an organ, with people sliding down it on trays and somebody with an ear to the sand."
ORIGIN = {
    "maker": "every grain of it the same size, and very dry",
    "today": "one note, and it is a low one",
    "needs": "nobody to sit down for a minute",
}
G0 = 456.0
H = W.frame([0.94, 0.25, -0.24], [-0.27, 0.95, 0.14])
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


TALL = 560.0


def rise(d):
    q = math.atan2(d @ Y, d @ X)
    a = math.acos(max(-1, min(1, float(d @ Z))))
    return 472 + 13 * math.sin(11 * a + 1.2 * math.sin(3 * q)) + 4 * math.sin(4 * q)


def reach(t, a):
    """How wide the dune is, at this height, that way. It has three arms, and the wind has twisted them."""
    return 0.97 * (1 - t) ** 0.94 * (1 + 0.44 * math.cos(3 * a + 2.1 * t) + 0.05 * math.sin(9 * a)) + 0.012


def ring(a):
    return X * math.cos(a) + Y * math.sin(a), -X * math.sin(a) + Y * math.cos(a)


def on(t, a, up=0.0):
    q = reach(t, a)                                               # it goes down over the edge of the world, as it should
    return (Z * math.cos(q) + ring(a)[0] * math.sin(q)) * (458 + TALL * t) + ring(a)[0] * up


def dune(w):
    m = 17
    for h in range(m):
        t = (h + 0.5) / m
        n = max(7, round(math.tau * (458 + TALL * t) * math.sin(min(1.4, 0.97 * (1 - t) ** 0.94)) / 54))
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            u = W.unit(on(t + 0.02, a) - on(t - 0.02, a))
            s = W.unit(on(t, a + 0.04) - on(t, a - 0.04))
            nn = W.unit(np.cross(s, u))
            wide = np.linalg.norm(on(t, a + math.pi / n) - on(t, a - math.pi / n))
            high = np.linalg.norm(on(t + 0.5 / m, a) - on(t - 0.5 / m, a))
            lit = math.sin(3 * a + 2.1 * t) > 0
            w.part = "sand"
            w.plate(on(t, a), nn, u, (wide * 0.96, 13, high * 0.95), (C if h % 3 else W.BLUE) if lit else (B if h % 3 else W.BLUE))


def note(w):
    """That is the sound, coming out. They heard it in the next country and thought it was a lorry."""
    for k in range(6):
        t = 0.30 + 0.115 * k
        n = 44 - 4 * k
        for i in range(n):
            a = math.tau * i / n
            o, s = ring(a)
            q = 1.40 * (1 - t) + 0.24 + 0.03 * math.sin(6 * a + 1.4 * k)
            e = Z * math.cos(q) + o * math.sin(q)
            r = 500 + TALL * t + 17 * math.sin(6 * a + 1.4 * k + 1)
            w.part = "note"
            w.plate(e * r, e, s, (17, 9, math.tau * r * math.sin(q) / n * 0.74), A if k % 2 else W.BLUE)


def sliders(w):
    """You sit on a tray. Then you wait. Then the whole hill goes ooooooh."""
    for k in range(9):
        a = (2.0 * math.pi / 3) * (k % 3) + 0.62 + 0.18 * (k // 3)
        t = 0.76 - 0.21 * (k // 3) - 0.05 * (k % 3)
        c = on(t, a, 11)
        u = W.unit(on(t + 0.02, a) - on(t - 0.02, a))
        nn = W.unit(np.cross(W.unit(on(t, a + 0.04) - on(t, a - 0.04)), u))
        w.part = "tray"
        w.plate(c + nn * 6, nn, u, (44, 7, 66), A)
        w.part = "people"
        person(w, c + nn * 12, W.unit(nn + u * 0.3), W.unit(np.cross(np.cross(W.unit(nn + u * 0.3), -u), W.unit(nn + u * 0.3))), (B, A, W.BLUE)[k % 3], C if k % 3 else B, ((2.7, 2.7), (2.9, 1.0), (2.2, 2.2))[k % 3], 0.75)
        for i in range(5):
            tt = t + 0.055 + 0.036 * i
            if tt < 0.95:
                for s in (-1, 1):
                    w.part = "track"
                    p = on(tt, a, 9)
                    w.plate(p + W.unit(np.cross(nn, u)) * s * 17, nn, u, (7, 6, 21), A)


def band(w):
    """These four came to play along. They have been told it only knows one."""
    d0 = W.unit(X * 0.95 - Z * 0.14 + Y * 0.1)
    for k in range(4):
        d = W.unit(d0 + Y * (0.30 * k - 0.46) + Z * 0.05 * (k % 2))
        c = d * (rise(d) + 6)
        f = turned(d, Z)
        g = np.cross(d, f)
        w.part = "people"
        person(w, c, d, f, (B, C, A, C)[k], (C, B, B, A)[k], (1.6, 1.9), 1.1)
        w.part = "horn"
        m = c + d * 108 + f * 34
        v = W.unit(f * (0.9 if k % 2 else 0.35) + d * (0.45 if k % 2 else 0.95))
        x, y = W.tangent_pair(v)
        for h in range(4):
            R = (6, 9, 17, 33)[h]
            n = 4 if h < 2 else 8
            for i in range(n):
                o = x * math.cos(math.tau * i / n) + y * math.sin(math.tau * i / n)
                w.plate(m + v * (10 + 27 * h) + o * R, W.unit(o - v * (0.1, 0.1, 0.4, 0.8)[h]), W.unit(v + o * (0, 0.1, 0.4, 0.8)[h]), (math.tau * R / n * 0.94, 5, 27), A if h % 2 else W.BLUE)


def listener(w):
    """He is trying to find out where it keeps it."""
    d = W.unit(-X * 0.84 + Y * 0.1 + Z * 0.50)
    f = turned(d, Y)
    c = d * (rise(d) + 16)
    w.part = "people"
    u = W.unit(f + d * 0.10)
    person(w, c - f * 60, u, W.unit(-d + u * (d @ u)), B, C, (0.5, 0.5), 1.15)
    for k in range(3):
        e = W.unit(d - f * (0.05 + 0.29 * k) - Z * (0.62 + 0.10 * k))
        q = turned(e, f)
        g = np.cross(e, q)
        m = e * (rise(e) + 6)
        w.part = "camel"
        for i in range(3):
            w.plate(m + e * (72 + (18 if i == 1 else 0)) + q * (-27 + 27 * i), e, q, (30, 38 if i == 1 else 30, 25), C if i == 1 else A)
        for a in (-1, 1):
            for b in (-1, 1):
                w.plate(m + e * 28 + q * a * 29 + g * b * 9, g, e, (9, 9, 54), A)
        for i in range(3):
            w.plate(m + e * (84 + 21 * i) + q * (52 + 10 * i), q, e, (13, 14, 21), A)
        w.plate(m + e * 145 + q * 88, e, q, (16, 17, 34), C)


def small(w):
    for i, d in enumerate(W.fibonacci(66)):
        if d @ Z > -0.05 or max(d @ W.unit(X * 0.95 - Z * 0.14), d @ W.unit(-X * 0.93 + Z * 0.3)) > 0.86:
            continue
        if i % 3 == 0:
            w.sow(d * (rise(d) + 4), d, (W.BED, W.CLIMB, W.LEDGE)[i // 3 % 3])
            continue
        x, y = W.tangent_pair(d)
        for j in range(7):                                        # grass. It does not sing
            o = x * math.cos(math.tau * j / 7 + i) + y * math.sin(math.tau * j / 7 + i)
            w.part = "grass"
            w.plate(d * (rise(d) + 25) + o * 25, o, W.unit(d + o * 0.6), (7, 4, 50), A if j % 2 else B)


def floor(w):
    def paint(d, i, h):
        r = rise(d)
        return ("ripple", C if r > 478 else (W.BLUE if r > 466 else B), False, 0)
    ground(w, rise, 40, paint, Z)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    sliders(w)
    band(w)
    listener(w)
    dune(w)
    note(w)
    small(w)
    floor(w)
    core(w)
    air.fill(w, "note", "trail", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="camel")
    land.first(w, "people", "horn", "camel", "tray", "track", "sand", "note", "grass", "ripple", "core")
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
    "whole": look(X * 940 + Z * 640 - Y * 380, Z * 560, 106, Z),
    "ride": look(on(0.80, 0.72, 150), on(0.36, 0.80, 20), 104, Z),
    "band": look(X * 840 + Z * 60 + Y * 160, X * 560 + Z * 30, 102, Z),
    "over": look(Z * 1140 + X * 200, Z * 700 - X * 60, 108, X),
    "ear": look(-X * 800 + Z * 300 + Y * 330, -X * 460 + Z * 230, 102, Z),
    "far": look(-Z * 760 + X * 760 + Y * 200, Y * 0, 108, Z),
}
PARTS = {"nucleus": "Ziggurat", "membrane": "Caravan", "cytoplasm": ("Saltroad", "streams"), "sky": "Sunburst"}
FLORA = [
    {"species": "Saguaro", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.6},
    {"species": "Ocotillo", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "Welwitschia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Aeonium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Myrmeleon", "Space", 4), ("Ceratotherium", "Time", 2), ("Heloderma", "Charge", 4), ("Camel", "Mass", 2), ("Fennec", "Space", 3))]
HIVES = []
