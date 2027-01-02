"""A tall wedding cake being carried down a long flight of steps by four people who cannot see their feet.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "nobodysay"
SEED = 4037
NAME = "He Said It Would Be Fine"
DESCRIPTION = "There are seven tiers, on pillars, and they are leaning a little. Everybody on the stairs has gone flat against the wall and is holding their breath. A small dog is coming up."
ORIGIN = {
    "maker": "a baker who said that it would be fine",
    "today": "the longest forty steps in the world",
    "needs": "an uncle, who is about to sneeze",
}
G0 = 456.0
H = W.frame([0.10, 0.96, 0.27], [0.98, -0.06, -0.18])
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


UP = Y                                                            # the stair goes down along S1, over the top
S1, S2 = X, Z
R = 470.0
T0, T1, STEPS = -1.12, 1.12, 34


def spot(t, y=0.0):
    return UP * math.cos(t) + S1 * math.sin(t)


def height(t):
    x = (t - T0) / (T1 - T0)
    return 806 - 312 * x


def stair(w):
    for i in range(STEPS):
        t = T0 + (T1 - T0) * (i + 0.5) / STEPS
        d = spot(t)
        f = np.cross(S2, d)
        f = f if f @ (spot(t + 0.01) - d) > 0 else -f
        r = height(t)
        L = (T1 - T0) / STEPS * r
        for y in range(-3, 4):
            w.part = "carpet" if abs(y) < 2 else "step"
            w.plate(d * r + S2 * y * 50, d, S2, (L * 0.95, 13, 47), (C if abs(y) == 1 else B) if abs(y) < 2 else W.BLUE)
        w.part = "rail"                                           # hold on to it, if you have a hand
        w.plate(d * (r + 36) - S2 * 170, S2, d, (9, 9, 58), W.BLUE)
        w.plate(d * (r + 72) - S2 * 170, d, f, (20, 12, L * 0.98), C)
        w.part = "wall"
        for h in range(3):
            if h == 1 and i % 5 == 2:                             # a picture of somebody's grandmother
                w.part = "picture"
                w.plate(d * (r + 96) + S2 * 170, S2, d, (46, 8, 60), A)
                w.part = "wall"
                continue
            w.plate(d * (r + 32 + 62 * h) + S2 * 178, S2, d, (L * 0.95, 9, 58), B if h == 0 else W.BLUE)
        if i % 4 == 1:
            low = R - 10
            H = r - 14 - low
            k = max(1, round(H / 74))
            for m in (-1, 1):
                for j in range(k):
                    w.part = "post"
                    w.plate(d * (low + H * (j + 0.5) / k) + S2 * m * 130, S2, d, (30, 30, H / k * 0.95), B if j % 2 else W.BLUE)


CAKE = 0.06


def cake(w):
    """It is only leaning a little."""
    d = spot(CAKE)
    f = np.cross(S2, d)
    f = f if f @ S1 > 0 else -f
    c = d * (height(CAKE) + 78) - S2 * 24
    u = W.unit(d + f * 0.05)
    w.part = "board"
    for y in range(-2, 3):
        w.plate(c + S2 * y * 47, u, f, (45, 9, 236), W.BLUE)
    q = c + u * 8
    for h in range(7):
        r = 100 - 13 * h
        H = 40 - 2 * h
        u = W.unit(d + f * (0.05 + 0.05 * h) + S2 * 0.045 * math.sin(1.4 * h))
        x = turned(u, f)
        y = np.cross(u, x)
        n = max(7, 18 - 2 * h)
        w.part = "cake"
        for j in range(n):
            b = math.tau * j / n
            o = x * math.cos(b) + y * math.sin(b)
            w.plate(q + u * H / 2 + o * r, o, np.cross(u, o), (H * 0.96, 10, math.tau * r / n * 0.93), A)
            if j % 2 == 0:
                w.part = "icing"
                w.plate(q + u * (H * 0.72) + o * (r + 11), o, np.cross(u, o), (13, 8, math.tau * r / n * 1.2), C)
                w.part = "cake"
        for k, (rr, m) in enumerate(((r * 0.72, max(5, n // 2 + 2)), (r * 0.27, 4))):
            for j in range(m):
                b = math.tau * j / m
                o = x * math.cos(b) + y * math.sin(b)
                w.plate(q + u * (H - 3) + o * rr, u, np.cross(u, o), (r * 0.42, 7, math.tau * rr / m * 0.82), W.BLUE if k else A)
        q = q + u * H
        if h < 6:
            for j in range(4):
                b = math.tau * (j + 0.5) / 4
                o = x * math.cos(b) + y * math.sin(b)
                w.part = "pillar"
                w.plate(q + u * 13 + o * (r - 26), o, u, (9, 9, 24), W.BLUE)
            q = q + u * 27
    w.part = "couple"                                             # they are all right so far
    person(w, q + S2 * 9, u, turned(u, f), W.BLUE, W.BLUE, (0.4, 0.4), 0.42)
    person(w, q - S2 * 11, u, turned(u, f), B, B, (0.4, 0.4), 0.42)


def bearers(w):
    for x in (-1, 1):
        for y in (-1, 1):
            t = CAKE + x * 0.165
            d = spot(t)
            f = turned(d, spot(CAKE + 0.5) - d)
            w.part = "bearer"
            c = d * (height(t) + 7) + S2 * (y * 74 - 24)
            person(w, c, d, f, B, C, (1.55, 1.55), 1.0)


def guests(w):
    for k in range(13):
        t = T0 + 0.10 + (T1 - T0 - 0.2) * k / 12
        d = spot(t)
        w.part = "guest"
        person(w, d * (height(t) + 7) + S2 * 146, W.unit(d + S2 * 0.05), -S2, (C, A, B)[k % 3], (A, C)[k % 2], (0.9, 0.9) if k % 3 else (2.5, 0.8), 0.92)
    t = CAKE + 0.40                                               # hello
    d = spot(t)
    f = turned(d, spot(CAKE) - d)
    s = np.cross(d, f)
    c = d * (height(t) + 7) - S2 * 30
    w.part = "dog"
    w.plate(c + d * 27, d, f, (24, 20, 52), C)
    for x in (-1, 1):
        for y in (-1, 1):
            w.plate(c + d * 8 + f * x * 19 + s * y * 8, f, d, (8, 8, 17), C)
    w.plate(c + d * 47 + f * 35, d, f, (21, 21, 25), C)
    w.plate(c + d * 43 + f * 54, d, f, (11, 10, 13), W.BLUE)
    for y in (-1, 1):
        w.plate(c + d * 62 + f * 28 + s * y * 11, s, d, (12, 5, 17), A)
    w.plate(c + d * 47 - f * 32, s, W.unit(d - f * 0.6), (7, 7, 30), C)


def garden(w):
    """Everybody else is sitting down and wondering what is keeping them."""
    for k in range(38):
        z = 1 - 2 * (k + 0.5) / 38
        b = 2.399963 * k
        d = UP * z + (S1 * math.cos(b) + S2 * math.sin(b)) * math.sqrt(1 - z * z)
        if abs(d @ S2) < 0.48 and d @ UP > 0.22:
            continue
        x = turned(d, S1 + S2 * 0.3)
        y = np.cross(d, x)
        c = d * (R + 1)
        w.part = "table"
        for j in range(6):
            e = math.tau * j / 6
            o = x * math.cos(e) + y * math.sin(e)
            w.plate(c + o * 24 + d * 40, d, np.cross(d, o), (25, 6, 25), A)
        w.plate(c + d * 18, x, d, (14, 14, 36), W.BLUE)
        w.plate(c + d * 40, d, x, (18, 7, 18), W.BLUE)
        w.part = "bunch"
        w.plate(c + d * 54, d, x, (14, 18, 14), C)
        for j in range(4):
            e = math.tau * (j + 0.5) / 4
            o = x * math.cos(e) + y * math.sin(e)
            q = W.unit(c + o * 62)
            w.part = "guest"
            person(w, q * (R - 12), q, turned(q, -o), (B, C, A)[(j + k) % 3], (C, B)[j % 2], (0.7, 0.7), 0.72)


def lawn(w):
    def paint(d, i, h):
        return ("lawn", (B, W.BLUE, A, W.BLUE)[h % 4], (i * 2 + h) % 5 == 0 and not (abs(d @ S2) < 0.40 and d @ UP > 0.3), 0)
    ground(w, lambda d: R - 5, 38, paint)


def bunting(w):
    for m in (-1, 1):
        for q in range(4):
            b0 = -1.0 + 2.0 * q / 4
            for j in range(11):
                t = b0 + 0.5 * (j + 0.5) / 11
                sag = 70 * 4 * ((j + 0.5) / 11) * (1 - (j + 0.5) / 11)
                d = W.unit(spot(t) + S2 * m * 0.72)
                f = turned(d, S1)
                c = d * (910 - sag)
                w.part = "flag"
                w.plate(c, np.cross(d, f), d, (32, 6, 40), (A, C, B)[j % 3])


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    cake(w)
    bearers(w)
    guests(w)
    stair(w)
    garden(w)
    bunting(w)
    lawn(w)
    core(w)
    air.fill(w, "chair", "steps", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="cup")
    land.first(w, "dog", "bearer", "guest", "couple", "icing", "pillar", "cake", "board", "bunch", "table", "picture", "carpet", "step", "rail", "wall", "post", "flag", "lawn", "core")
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
    "whole": look(S1 * 560 + UP * 1010 - S2 * 560, UP * 560, 104, UP),
    "cake": look(spot(0.46) * 930 - S2 * 130, spot(CAKE) * 1000 - S2 * 20, 104, spot(0.2)),
    "dog": look(spot(0.70) * 690 - S2 * 60, spot(0.10) * 880 - S2 * 20, 104, spot(0.4)),
    "down": look(spot(-0.36) * 1080 - S2 * 60, spot(0.5) * 640, 104, spot(0.1)),
    "under": look(spot(-0.72) * 610, spot(0.2) * 570, 106, spot(-0.2)),
    "far": look(-S1 * 760 + UP * 700 - S2 * 600, UP * 480, 104, UP),
}
PARTS = {"nucleus": "Gramophones", "membrane": "Teacupstorm", "cytoplasm": ("Valentine", "even"), "sky": "Steeples"}
FLORA = [
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cocoa", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "GarlicScape", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Artichoke", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Raphus", "Charge", 4), ("Babirusa", "Mass", 4), ("Myrmecobius", "Space", 4), ("Musca", "Time", 4), ("Helix", "Space", 4))]
HIVES = []
