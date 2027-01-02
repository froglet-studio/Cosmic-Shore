"""Long boats with a drummer in front and twenty people paddling.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "dragonboats"
SEED = 3978
NAME = "After the Drum, Not on the Drum"
DESCRIPTION = "Boats with dragon heads racing with drummers, one turning in circles."
ORIGIN = {
    "maker": "a long thin boat and nineteen friends",
    "today": "forty arms, all at once, nearly",
    "needs": "somebody to steer",
}
G0 = 456.0
H = W.frame([0.96, 0.14, -0.23], [-0.12, 0.97, 0.20])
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


CREW = 9


def rise(d):
    q = math.atan2(d @ Y, d @ X)
    return 470 + 8 * math.sin(14 * (d @ Z) + 1.2 * math.sin(3 * q))


def boat(w, d, f, hue, beat, bend=0.0, K=1.0, crew=True):
    """A head at one end, a tail at the other, and a great deal of shouting."""
    M = 13

    def on(i):
        a = (i - (M - 1) / 2) * 0.088 * K
        e = W.unit(d * math.cos(a) + f * math.sin(a))
        g0 = np.cross(d, f)
        e = W.unit(e + g0 * bend * a * a)
        n = turned(e, f * math.cos(a) - d * math.sin(a) + g0 * 2 * bend * a)
        return e * 478, e, n, np.cross(e, n)
    for i in range(M):
        c, u, v, g = on(i)
        R = (9, 17, 23, 26, 27, 28, 28, 28, 27, 26, 23, 17, 10)[i] * K
        w.part = "hull"
        for s in (-1, 1):
            w.plate(c + g * s * R + u * 19 * K, W.unit(g * s - u * 0.35), v, (31 * K, 6, 40 * K), hue if i % 2 else W.BLUE)
        w.plate(c + u * 4, u, v, (2 * R * 0.86, 6, 40 * K), hue)
        if crew and 1 < i < 2 + CREW:
            for s in (-1, 1):
                w.part = "people"
                lean = W.unit(u + v * (0.42 if beat else -0.10))
                p = c + g * s * 13 * K + u * 12 * K
                person(w, p, lean, turned(lean, v), hue, W.BLUE if hue != W.BLUE else A, (1.9, 1.9) if beat else (1.3, 1.3), 0.55 * K)
                w.part = "paddle"
                a = p + u * 46 * K + v * (30 if beat else 8) * K + g * s * 10 * K
                b = p + g * s * 64 * K + v * (26 if beat else -28) * K - u * 9 * K
                x = W.unit(b - a)
                w.plate((a + b) / 2, W.unit(np.cross(x, g)), x, (6 * K, 5, np.linalg.norm(b - a)), W.BLUE)
                w.plate(b, W.unit(v - x * (v @ x)), x, (17 * K, 5, 25 * K), C if hue != C else A)
    c, u, v, g = on(1)                                            # the one at the back, with the long oar
    w.part = "people"
    if crew:
        person(w, c + u * 14 * K, u, v, B if hue != B else C, hue, (1.7, 1.7), 0.66 * K)
    w.part = "paddle"
    bar(w, c + u * 60 * K + v * 20 * K, c - v * 118 * K + g * 26 * K - u * 6, 4, 7 * K, W.BLUE, hue)
    c, u, v, g = on(M - 2)
    if crew:                                                      # and the one at the front, with the drum
        w.part = "people"
        person(w, c + u * 14 * K + v * 7, u, -v, B if hue != B else C, hue, (2.8, 1.2) if beat else (1.2, 2.8), 0.62 * K)
        w.part = "drum"
        q = c - v * 30 * K + u * 27 * K
        for j in range(8):
            o = v * math.cos(math.tau * j / 8) + g * math.sin(math.tau * j / 8)
            w.plate(q + o * 16 * K, o, u, (13 * K, 5, 28 * K), C if hue != C else A)
        w.plate(q + u * 17 * K, u, v, (30 * K, 5, 30 * K), W.BLUE)
    c, u, v, g = on(M - 1)
    p, x = c + u * 24 * K, W.unit(v + u * 0.9)
    w.part = "dragon"
    for h in range(4):
        w.plate(p, W.unit(np.cross(g, x)), x, (27 * K, 24 * K, 33 * K), hue)
        w.plate(p - np.cross(x, g) * -20 * K, g, W.unit(np.cross(g, x) + x * 0.4), (13 * K, 5, 22 * K), C if hue != C else A)
        p = p + x * 31 * K
        x = W.unit(x + (u if h < 2 else v * 1.3) * 0.40)
    w.plate(p + v * 14 * K + u * 8 * K, u, v, (36 * K, 26 * K, 46 * K), hue)
    w.plate(p + v * 48 * K + u * 12 * K, W.unit(u + v * 0.1), v, (30 * K, 13 * K, 40 * K), hue)
    w.plate(p + v * 42 * K - u * 13 * K, W.unit(u + v * 0.5), W.unit(v - u * 0.5), (26 * K, 8 * K, 40 * K), C if hue != C else A)
    w.plate(p + v * 74 * K - u * 2 * K, u, v, (9 * K, 5, 34 * K), B if hue != B else C)
    for s in (-1, 1):
        w.plate(p + v * 26 * K + g * s * 17 * K + u * 27 * K, W.unit(g * s + u), v, (16 * K, 13 * K, 16 * K), W.BLUE)
        w.plate(p - v * 14 * K + g * s * 15 * K + u * 40 * K, g, W.unit(u - v * 0.9), (9 * K, 9 * K, 48 * K), C if hue != C else A)
        w.plate(p - v * 10 * K + g * s * 27 * K, W.unit(v + g * s * 0.4), W.unit(g * s - v * 0.4), (27 * K, 5, 30 * K), B if hue != B else A)
    c, u, v, g = on(0)
    p, x = c + u * 20 * K, W.unit(u - v * 0.6)
    for h in range(5):
        w.plate(p, W.unit(np.cross(g, x)), x, ((22 - 3 * h) * K, (18 - 3 * h) * K, 28 * K), hue if h % 2 else W.BLUE)
        p = p + x * 27 * K
        x = W.unit(x + (-v if h < 2 else v) * 0.34)


LANES = ((0.44, C, 1), (0.0, B, 0), (-0.44, A, 1))


def boats(w):
    for k, (z, hue, beat) in enumerate(LANES):
        for j in range(2):
            a = math.pi * j + 0.62 * k + 0.3
            m = math.sqrt(1 - z * z)
            d = X * m * math.cos(a) + Y * m * math.sin(a) + Z * z
            boat(w, d, -X * math.sin(a) + Y * math.cos(a), hue if j == 0 else (B, A, C)[k], (beat + j) % 2, 0.0, 1.5)


def lost(w):
    """Everybody on the left was paddling and everybody on the right was looking at a duck."""
    d = W.unit(-Z * 0.97 + X * 0.1)
    boat(w, d, turned(d, X + Y), A, 1, 1.5, 1.3)
    x, y = W.tangent_pair(d)
    for i in range(44):
        a = math.tau * i / 44 * 1.6
        r = 250 + 7 * i / 4
        q = W.unit(d * 470 + (x * math.cos(a) + y * math.sin(a)) * r)
        w.part = "wake"
        w.plate(q * (rise(q) + 10), q, turned(q, -x * math.sin(a) + y * math.cos(a)), (11, 7, 40), W.BLUE if i % 3 else A)
    q = W.unit(d * 470 + x * 150 - y * 110)
    c = q * (rise(q) + 8)                                         # the duck
    f = turned(q, y)
    w.part = "duck"
    w.plate(c + q * 14, q, f, (26, 22, 40), C)
    w.plate(c + q * 36 + f * 19, q, f, (18, 18, 18), C)
    w.plate(c + q * 33 + f * 33, q, f, (13, 5, 13), B)
    w.plate(c + q * 24 - f * 24, W.unit(q + f * 0.5), f, (15, 6, 17), C)


def wakes(w):
    for k, (z, hue, beat) in enumerate(LANES):
        for j in range(2):
            a0 = math.pi * j + 0.62 * k + 0.3
            m = math.sqrt(1 - z * z)
            for i in range(17):
                for s in (-1, 1):
                    a = a0 - (0.98 + 0.062 * i) / m
                    t = z + s * (0.055 + 0.0062 * i)
                    n = math.sqrt(1 - t * t)
                    d = X * n * math.cos(a) + Y * n * math.sin(a) + Z * t
                    w.part = "wake"
                    w.plate(d * (rise(d) + 9), d, turned(d, -X * math.sin(a) + Y * math.cos(a) - Z * s * 0.10), (8, 7, 29), W.BLUE if i % 2 else A)


def crowd(w):
    """There are lanterns, and dumplings, and somebody's uncle with a flag."""
    d0 = Z
    for i in range(24):
        a = math.tau * i / 24
        o = X * math.cos(a) + Y * math.sin(a)
        q = W.unit(Z * 0.86 + o * 0.50)
        w.part = "quay"
        w.plate(q * 500, W.unit(o + Z * 0.5), np.cross(Z, o), (50, 16, 58), B if i % 2 else W.BLUE)
        if i % 2 == 0:
            p = W.unit(Z * 0.90 + o * 0.43)
            w.part = "people"
            person(w, p * 512, p, turned(p, o), (C, A, B)[i // 2 % 3], (A, C, C)[i // 2 % 3], ((2.8, 2.8), (2.9, 0.7), (1.6, 2.8), (2.6, 2.6))[i // 2 % 4], 0.92)
        elif i % 4 == 1:
            p = W.unit(Z * 0.93 + o * 0.37)
            w.part = "post"
            bar(w, p * 508, p * 730, 5, 9, C)
            w.part = "lantern"
            for h in range(3):
                for j in range(7):
                    e = o * math.cos(math.tau * j / 7) + np.cross(Z, o) * math.sin(math.tau * j / 7)
                    R = (17, 25, 17)[h]
                    w.plate(p * (742 + 21 * h) + e * R, W.unit(e + p * (h - 1) * 0.5), p, (math.tau * R / 7 * 0.92, 5, 20), C if h != 1 else B)
    for h in range(4):                                            # where the judges are. They are all asleep
        for i in range(6 if h < 3 else 0):
            o = X * math.cos(math.tau * i / 6) + Y * math.sin(math.tau * i / 6)
            w.part = "pagoda"
            w.plate(Z * (560 + 84 * h) + o * (60 - 13 * h), o, Z, (12, 12, 56), B)
            w.part = "roof"
            w.plate(Z * (604 + 84 * h) + o * (71 - 13 * h), W.unit(Z + o * 0.45), np.cross(Z, o), (62 - 8 * h, 9, 76 - 13 * h), C if h % 2 else A)
    w.part = "roof"
    w.plate(Z * 812, X, Z, (13, 13, 66), C)
    for i in range(70):
        d = W.fibonacci(70)[i]
        if d @ Z > 0.80 or abs(d @ Z) < 0.62 and i % 3:
            continue
        if min(abs(d @ Z - z) for z, _, _ in LANES) > 0.12 and d @ Z > -0.75:
            w.sow(d * (rise(d) + 3), d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def floor(w):
    def paint(d, i, h):
        if d @ Z > 0.80:
            return ("bank", C if (i + h) % 2 else W.BLUE, False, 0)
        r = rise(d)
        return ("water", A if r > 473 else (B if r < 464 else W.BLUE), False, 0)
    ground(w, rise, 40, paint, Z)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    lost(w)
    boats(w)
    crowd(w)
    wakes(w)
    floor(w)
    core(w)
    air.fill(w, "drum", "flags", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="fish")
    land.first(w, "drum", "people", "duck", "dragon", "paddle", "hull", "lantern", "post", "pagoda", "roof", "quay", "wake", "bank", "water", "core")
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
    "whole": look(X * 760 + Z * 660 - Y * 420, Z * 60, 106, Z),
    "race": look(X * 700 + Y * 480 + Z * 330, X * 380 + Y * 300 + Z * 130, 104, Z),
    "head": look(W.unit(X * 0.35 + Y * 0.9 + Z * 0.40) * 640, W.unit(X * 0.8 + Y * 0.55 + Z * 0.30) * 540, 104, W.unit(X * 0.6 + Y * 0.7 + Z * 0.5)),
    "lost": look(-Z * 860 + X * 120, -Z * 480, 104, Y),
    "quay": look(Z * 860 + X * 420 - Y * 60, Z * 640, 104, Z),
    "far": look(-X * 960 - Y * 330 + Z * 100, Y * 0, 108, Z),
}
PARTS = {"nucleus": "Drums", "membrane": "Goldenallover", "cytoplasm": ("Halfabeatbehind", "clumps"), "sky": "Doyouneedahand"}
FLORA = [
    {"species": "Flytrap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TorchLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SpiderLily", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Theraphosa", "Space", 4), ("Centrocercus", "Mass", 4), ("Opisthocomus", "Time", 4), ("Carassius", "Charge", 4), ("Pipa", "Space", 4))]
HIVES = []
