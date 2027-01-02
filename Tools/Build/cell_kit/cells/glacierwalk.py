"""People tied together in a line, crossing ice with a great many holes in it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "glacierwalk"
SEED = 3981
NAME = "Do Not Look at the Blue Bit"
DESCRIPTION = "A line of people on one rope crossing deep cracks in a glacier by ladders laid flat."
ORIGIN = {
    "maker": "snow, sat on by more snow",
    "today": "a river that takes four hundred years to go past",
    "needs": "a longer ladder",
}
G0 = 456.0
H = W.frame([0.94, -0.24, 0.24], [0.24, 0.97, 0.02])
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


def crack(d):
    """How deep it is here. You can tell by the colour."""
    q = -9.0
    for k in range(6):
        c = -0.78 + 0.312 * k
        e = abs(d @ X - c - 0.085 * math.sin(3.1 * (d @ Y) + 1.7 * k) - 0.035 * math.sin(9 * (d @ Y) + k))
        w = 0.092 + 0.022 * math.sin(2.3 * k) + 0.02 * math.sin(4 * (d @ Z) + k)
        long = math.sin(2.6 * math.atan2(d @ Z, d @ Y) + 1.4 * k)
        if long > -0.70:
            q = max(q, 1 - e / w)
    return q


def rise(d):
    top = 560 + 9 * math.sin(7 * (d @ X)) + 7 * math.sin(6 * (d @ Y) + 2 * (d @ Z))
    return 462 if crack(d) > 0 else top


def rows():
    """Every bit of ice, and whether it is there."""
    m = 38
    for h in range(m):
        t = math.pi * (h + 0.5) / m
        n = max(5, round(math.tau * 560 * math.sin(t) / 50))
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            yield h, i, X * math.cos(t) + (Y * math.cos(a) + Z * math.sin(a)) * math.sin(t), math.pi / m, math.tau * math.sin(t) / n


def ice(w):
    for h, i, d, high, wide in rows():
        u = W.unit(X - d * (X @ d))
        s = np.cross(d, u)
        if crack(d) > 0:
            continue
        r = rise(d)
        n = W.unit(d + u * 0.07 * math.sin(3 * i) + s * 0.07 * math.cos(2 * i + h))
        w.part = "snow"
        w.plate(d * r, n, turned(n, u), (wide * r * 0.95, 16, high * r * 0.94), W.BLUE if (i + 2 * h) % 7 else A)
        for g in (-1, 1):                                         # the side of it, going down, and down
            e = W.unit(d + u * g * high)
            if crack(e) > 0:
                for j in range(2):
                    w.part = "wall"
                    w.plate(d * (r - 30 - 41 * j) + u * g * (high * r * 0.44 - 5 * j), W.unit(u * g + d * 0.1), s, (39, 11, wide * r * 0.93), (A, B)[j])


def deep(w):
    """Do not look at that."""
    for h, i, d, high, wide in rows():
        if crack(d) > 0:
            u = W.unit(X - d * (X @ d))
            w.part = "deep"
            w.plate(d * 464, d, u, (wide * 464 * 0.95, 9, high * 464 * 0.94), B if (i + h) % 3 else A)


TRAIL = [W.unit(X * (0.80 - 1.60 * t) + (Y * math.cos(0.5 + 2.3 * t) + Z * math.sin(0.5 + 2.3 * t)) * math.sqrt(1 - (0.80 - 1.60 * t) ** 2)) for t in [i / 60 for i in range(61)]]


def party(w):
    """They are tied together. That is so that if one of them goes, everybody hears about it."""
    last = None
    for k in range(17):
        d = TRAIL[2 + 3 * k + (k // 4)]
        e = TRAIL[min(60, 5 + 3 * k + (k // 4))]
        f = turned(d, e - d)
        r = 572
        w.part = "people"
        hue = (C, B, C, A)[k % 4]
        person(w, d * r, d, f, hue, C if hue != C else W.BLUE, ((0.5, 1.4), (1.4, 0.5), (0.6, 0.6))[k % 3], 0.92)
        g = np.cross(d, f)
        w.part = "pack"
        w.plate(d * (r + 72) - f * 25, f, d, (34, 22, 44), A if hue != A else B)
        w.part = "axe"
        w.plate(d * (r + 40) + g * 36 + f * 12, f, d, (5, 5, 74), W.BLUE)
        w.plate(d * (r + 78) + g * 36 + f * 12, d, f, (6, 6, 32), C)
        q = d * (r + 48)
        if last is not None:
            mid = W.unit(q + last) * (r + 25)
            w.part = "rope"
            bar(w, last, mid, 2, 6, C)
            bar(w, mid, q, 2, 6, C)
        last = q


def ladders(w):
    """It is a ladder. It is lying down. It is quite all right, somebody went over it this morning."""
    on = False
    start = None
    found = []
    for i in range(241):
        t = i / 4
        a, b = TRAIL[int(min(59, t))], TRAIL[int(min(59, t)) + 1]
        d = W.unit(a * (1 - t % 1) + b * (t % 1))
        c = crack(d) > -0.25
        if c and not on:
            start = d
        if on and not c:
            found.append((start, d))
        on = c
    for a, b in found:
        p, q = a * 569, b * 569
        L = np.linalg.norm(q - p)
        if L < 30:
            continue
        v = W.unit(q - p)
        d = W.unit(p + q)
        u = W.unit(d - v * (d @ v))
        g = np.cross(u, v)
        n = max(3, round(L / 19))
        for s in (-1, 1):
            w.part = "ladder"
            bar(w, p + g * s * 19 - v * 14, q + g * s * 19 + v * 14, max(2, round(L / 55)), 8, C)
        for i in range(n):
            w.plate(p + v * L * (i + 0.5) / n, u, g, (6, 6, 31), C)


def flags(w):
    for k in range(9):
        d = TRAIL[4 + 6 * k]
        f = turned(d, TRAIL[5 + 6 * k] - d)
        q = W.unit(d + np.cross(d, f) * 0.13)
        if crack(q) > 0:
            continue
        w.part = "cane"
        w.plate(q * 620, f, q, (6, 6, 96), B)
        w.part = "flag"
        w.plate(q * 655 + f * 20, np.cross(q, f), f, (26, 4, 34), C if k % 2 else A)


def camp(w):
    """A tent, a stove, and somebody who said he would just stay and mind the stove."""
    d = W.unit(X * 0.10 - Y * 0.90 - Z * 0.40)
    if crack(d) > 0:
        d = W.unit(d + X * 0.09)
    f = turned(d, X)
    g = np.cross(d, f)
    c = d * 572
    for i in range(3):
        for s in (-1, 1):
            w.part = "tent"
            w.plate(c + f * (-46 + 46 * i) + g * s * 27 + d * 38, W.unit(g * s + d * 0.62), f, (90, 7, 44), C if i % 2 else B)
    m = c + g * 116
    w.part = "stove"
    w.plate(m + d * 11, d, f, (27, 21, 27), W.BLUE)
    w.plate(m + d * 32, d, f, (33, 18, 33), A)
    for i in range(4):
        w.part = "steam"
        w.plate(m + d * (58 + 30 * i) + f * 12 * math.sin(1.4 * i), g, W.unit(d + f * 0.5 * math.cos(1.4 * i)), (13 + 3 * i, 5, 28), W.BLUE if i % 2 else A)
    q = W.unit(m + f * 58)
    w.part = "people"
    person(w, q * 572, q, turned(q, -f), A, C, (1.4, 1.4), 0.9)


def peaks(w):
    """And the mountains it is trying to get away from."""
    for k in range(7):
        a = math.tau * k / 7 + 0.35
        d = W.unit(X * (0.74 if k % 2 else -0.78) + Y * math.cos(a) + Z * math.sin(a))
        if min(np.linalg.norm(d - t) for t in TRAIL) < 0.42 or d @ W.unit(X * 0.10 - Y * 0.90 - Z * 0.40) > 0.75:
            continue
        x, y = W.tangent_pair(d)
        H = 270 + 60 * math.sin(3 * k)
        for h in range(6):
            t = (h + 0.5) / 6
            R = 108 * (1 - t) ** 0.9 + 5
            n = max(4, round(math.tau * R / 52))
            for i in range(n):
                b = math.tau * (i + 0.5 * (h % 2)) / n
                o = x * math.cos(b) + y * math.sin(b)
                w.part = "peak"
                w.plate(d * (552 + H * t) + o * R * (1 + 0.17 * math.sin(3 * b + k)), W.unit(o + d * 0.42), np.cross(d, o), (H / 6 * 1.02, 15, math.tau * R / n * 0.94), W.BLUE if h > 3 else (B if (i + h) % 2 else C))
    for i, d in enumerate(W.fibonacci(120)):
        if crack(d) <= -0.6 and i % 2 and min(np.linalg.norm(d - t) for t in TRAIL) > 0.2:
            w.sow(d * (rise(d) + 9), d, (W.BED, W.CLIMB, W.LEDGE)[i // 2 % 3])


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    party(w)
    ladders(w)
    flags(w)
    camp(w)
    peaks(w)
    ice(w)
    deep(w)
    core(w)
    air.fill(w, "ladder", "rope", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="flake")
    land.first(w, "people", "pack", "axe", "rope", "ladder", "flag", "cane", "stove", "steam", "tent", "peak", "snow", "wall", "deep", "core")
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
    "whole": look(X * 460 + Y * 830 + Z * 560, Y * 0, 106, X),
    "line": look(TRAIL[8] * 760 + X * 60, TRAIL[18] * 620, 104, TRAIL[12]),
    "blue": look(TRAIL[30] * 690, TRAIL[34] * 480, 106, X),
    "down": look(W.unit(Y * 0.5 - Z * 0.8) * 800, W.unit(Y * 0.5 - Z * 0.8) * 470 + X * 60, 104, X),
    "camp": look(W.unit(X * 0.10 - Y * 0.90 - Z * 0.40) * 860 + Z * 230, W.unit(X * 0.10 - Y * 0.90 - Z * 0.40) * 600, 102, X),
    "far": look(-Y * 860 + Z * 560 - X * 300, Y * 0, 108, X),
}
PARTS = {"nucleus": "Icebloom", "membrane": "Scales", "cytoplasm": ("Longshipweather", "even"), "sky": "Whatisleft"}
FLORA = [
    {"species": "GlacierMouse", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
    {"species": "Poinsettia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Spruce", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
    {"species": "Holly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Saiga", "Charge", 4), ("Smilodon", "Mass", 2), ("Megaloceros", "Space", 2), ("Moose", "Mass", 2), ("Mammuthus", "Time", 2))]
HIVES = []
