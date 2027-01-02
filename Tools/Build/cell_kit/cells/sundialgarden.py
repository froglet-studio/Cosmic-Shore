"""A terrace of giant stone instruments for measuring the sky.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "sundialgarden"
SEED = 3967
NAME = "It Is Two Seconds Slow"
DESCRIPTION = "A king's giant sundial like a staircase to nowhere, with bowls sunk in the ground and people inside them reading the shadow."
ORIGIN = {
    "maker": "a king who wanted to know the time",
    "today": "the largest watch in the world, and you walk up it",
    "needs": "a second opinion",
}
G0 = 456.0
H = W.frame([0.96, 0.10, 0.26], [-0.13, 0.96, 0.25])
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


def round_tree(w, c, u, K, hue):
    x, y = W.tangent_pair(u)
    w.part = "trunk"
    w.plate(c + u * 20 * K, x, u, (10 * K, 10 * K, 40 * K), W.BLUE)
    for h, r, t in ((48, 27, -0.5), (74, 32, 0.1), (100, 20, 0.9)):
        for j in range(6):
            a = math.tau * (j + 0.5 * (h == 74)) / 6
            e = x * math.cos(a) + y * math.sin(a)
            w.part = "leaf"
            w.plate(c + u * h * K + e * r * K, W.unit(e + u * t), np.cross(u, e), (27 * K, 7 * K, math.tau * r / 6 * K * 0.9), hue)


def cottage(w, c, u, f, K, hue, roof):
    s = np.cross(u, f)
    w.part = "house"
    for z in (-1, 1):
        w.plate(c + s * z * 24 * K + u * 22 * K, s, f, (42 * K, 7, 76 * K), hue)
        w.plate(c + f * z * 36 * K + u * 22 * K, f, s, (42 * K, 7, 38 * K), W.BLUE)
    w.part = "roof"
    for z in (-1, 1):
        w.plate(c + s * z * 17 * K + u * 61 * K, W.unit(s * z + u), f, (50 * K, 8, 90 * K), roof)

HIGH = 470.0


def rise(d):
    return 466 + 2 * math.sin(7 * (d @ X))


def dial(w, c, u, f, K, part, big):
    """A staircase up to nothing. The stairs point at the star that does not move, and the shadow does the rest."""
    g = np.cross(u, f)
    top = c + u * HIGH * K + f * 210 * K
    foot = c - f * 260 * K
    v = W.unit(top - foot)
    n = 26 if big else 12
    L = np.linalg.norm(top - foot)
    up = W.unit(u - v * (u @ v))
    for i in range(n):
        p = foot + v * L * (i + 0.5) / n
        w.part = part + "step"
        w.plate(p, W.unit(u * 0.8 + up * 0.2), g, (L / n * 0.80, 8, 34 * K), C if i % 2 else W.BLUE)
        for s in (-1, 1):
            w.part = part + "rail"
            w.plate(p + g * s * 25 * K + up * 14 * K, g, v, (26 * K, 9 * K, L / n * 0.95), A)
    rows = 5 if big else 3                                        # the wall it stands on, with arches in it
    for s in (-1, 1):
        for i in range(n // 2):
            p = foot + v * L * (2 * i + 1) / n
            h = (p - c) @ u
            m = max(1, round(h / (62 * K)))
            for j in range(m):
                if (i % 3 == 1 and j < m - 1 and j < rows) or h < 30 * K:
                    continue
                w.part = part + "wall"
                w.plate(p - u * (h * (j + 0.5) / m + 14 * K) + g * s * 24 * K, g, u, (L * 2 / n * 0.8 * abs(v @ f) * 1.1, 10 * K, h / m * 0.92), B if (i + j) % 3 else W.BLUE)
    axis, mid = v, c + u * 128 * K + f * -20 * K                  # and two arms, to catch the shadow
    a1 = W.unit(np.cross(axis, g))
    for s in (-1, 1):
        for i in range(9 if big else 6):
            e = (i + 0.5) / (9 if big else 6) * 1.38
            o = g * s * math.cos(e) * 1 + (-a1 if a1 @ u > 0 else a1) * -1 * math.sin(e) * 1
            o = g * s * math.sin(e) + (a1 if a1 @ u < 0 else -a1) * math.cos(e)
            p = mid + g * s * 24 * K + o * 206 * K + up * 100 * K
            if big or i % 1 == 0:
                w.part = part + "arm"
                w.plate(p, o, np.cross(axis, o), (92 * K, 11 * K, 206 * K * 1.38 / (9 if big else 6) * 0.95), B if (s > 0 and i in (3, 4)) else (W.BLUE if i % 2 else C))
    return top, foot, v, up, g


def great(w):
    c = Z * 470
    top, foot, v, up, g = dial(w, c, Z, X, 1.0, "", True)
    for j in range(10):                                           # a little house on the top step, for looking out of
        o = X * math.cos(math.tau * j / 10) + Y * math.sin(math.tau * j / 10)
        w.part = "dome"
        w.plate(top + Z * 38 + o * 27, o, Z, (8, 8, 56), A)
        w.plate(top + Z * 74 + o * 24, W.unit(o + Z * 0.7), np.cross(Z, o), (26, 7, 18), C)
    w.plate(top + Z * 92, Z, X, (26, 14, 26), C)
    for k, i in enumerate((4, 11, 18)):
        p = foot + v * np.linalg.norm(top - foot) * (i + 0.5) / 26
        w.part = "people"
        person(w, p + Z * 5, Z, X if k != 1 else -X, (B, C, B)[k], (C, A, C)[k], ((0.5, 1.9), (1.2, 0.5), (0.5, 0.5))[k], 0.85)


def king(w):
    """He is looking at his wrist. It says something else."""
    d = W.unit(X * 0.86 - Y * 0.32 + Z * 0.40)
    f = turned(d, Z)
    f = W.unit(X * 0.2 - Y - d * ((X * 0.2 - Y) @ d))
    g = np.cross(d, f)
    c = d * (rise(d) + 6)
    w.part = "people"
    person(w, c, d, f, C, B, (0.4, 1.35), 1.5)
    for i in range(5):
        o = f * math.cos(math.tau * i / 5) + g * math.sin(math.tau * i / 5)
        w.part = "crown"
        w.plate(c + d * 192 + o * 17, o, d, (15, 5, 27), A)
    for k in range(6):
        e = W.unit(d - f * (0.17 + 0.12 * (k // 2)) + g * (0.12 if k % 2 else -0.12))
        w.part = "people"
        person(w, e * (rise(e) + 5), e, turned(e, f), (B, A, B)[k // 2], C, ((1.3, 1.3), (0.5, 0.5), (1.3, 0.4))[k // 2], 0.92)
    for s in (-1, 1):                                             # an umbrella, which is not helping the experiment
        w.part = "shade"
    m = W.unit(d - f * 0.09)
    bar(w, m * 480, m * 700, 5, 8, B)
    for i in range(10):
        o = f * math.cos(math.tau * i / 10) + g * math.sin(math.tau * i / 10)
        w.plate(m * 694 + o * 44, W.unit(m + o * 0.4), np.cross(m, o), (56, 6, 27), C if i % 2 else A)


def bowls(w):
    """You go down inside and read the sky off the floor."""
    for k, d in enumerate((W.unit(-X * 0.85 + Y * 0.5 + Z * 0.1), W.unit(-X * 0.8 - Y * 0.6 + Z * 0.05))):
        x = turned(d, Z)
        y = np.cross(d, x)
        c = d * 650
        R = 168
        for h in range(5):
            e = 0.24 + 0.272 * h
            n = max(6, round(math.tau * R * math.sin(e) / 58))
            for i in range(n):
                a = math.tau * (i + 0.5 * (h % 2)) / n
                if (i + 3 * k) % 6 == 0 and h > 0:                # gaps, for getting in
                    continue
                o = (x * math.cos(a) + y * math.sin(a)) * math.sin(e) - d * math.cos(e)
                w.part = "bowl"
                w.plate(c + o * R, o, np.cross(d, W.unit(o + d * math.cos(e))), (R * 0.272 * 0.94, 10, math.tau * R * math.sin(e) / n * 0.94), (W.BLUE, C, W.BLUE, B, C)[h])
        for i in range(24):
            o = x * math.cos(math.tau * i / 24) + y * math.sin(math.tau * i / 24)
            w.part = "rim"
            w.plate(c + o * 178 + d * 9, d, o, (43, 11, 24), A if i % 2 else W.BLUE)
        for s in (x, y):
            w.part = "wire"
            for i in range(8):
                w.plate(c + d * (17 if s is x else 26) + s * (-147 + 42 * i), d, s, (5, 5, 37), A)
        for j in range(8):
            w.part = "wire"
        w.plate(c + d * 6, d, x, (18, 6, 18), C)
        w.part = "people"
        person(w, c - d * R * 0.93 + x * 30, d, -x, A, B, (0.4, 2.8), 0.8)


def twelve(w):
    """One each for the twelve signs. Everybody goes to their own and is told it is a good week."""
    for k in range(12):
        a = math.tau * k / 12
        o = X * math.cos(a) + Y * math.sin(a)
        d = W.unit(-Z + o * 0.62)
        f = turned(d, X * math.cos(a + 1.9) + Y * math.sin(a + 1.9))
        dial(w, d * 468, d, f, 0.21 + 0.03 * (k % 2), "small ", False)
    d = -Z
    for r, n in ((36, 8), (84, 18), (132, 26)):
        for i in range(n):
            o = X * math.cos(math.tau * i / n) + Y * math.sin(math.tau * i / n)
            q = W.unit(d * 490 + o * r)
            w.part = "face"
            w.plate(q * 492, q, o, (math.tau * r / n * 0.93, 13, 44), A if r == 84 else (C if i % 2 else W.BLUE))
    w.plate(-Z * 545, X, W.unit(-Z + Y * 0.5), (12, 40, 118), B)
    for k in range(4):
        q = W.unit(d + (X * math.cos(1.6 * k) + Y * math.sin(1.6 * k)) * 0.36)
        w.part = "people"
        person(w, q * (rise(q) + 5), q, turned(q, -(q + Z)), (A, C, B, C)[k], B if k != 2 else A, ((2.8, 1.0), (1.3, 1.3), (0.5, 2.0), (2.7, 2.7))[k], 0.9)


def garden(w):
    for i, d in enumerate(W.fibonacci(210)):
        if d @ Z > 0.45 or d @ Z < -0.72 or i % 2 == 0:
            continue
        if max(d @ W.unit(X * 0.86 - Y * 0.32 + Z * 0.40), d @ W.unit(-X * 0.85 + Y * 0.5 + Z * 0.1) - 0.04, d @ W.unit(-X * 0.8 - Y * 0.6 + Z * 0.05) - 0.04) > 0.87:
            continue
        c = d * (rise(d) + 3)
        if i % 6 == 1:
            w.sow(c, d, (W.BED, W.CLIMB, W.LEDGE)[i // 6 % 3])
        elif i % 6 == 3:
            round_tree(w, c, d, 1.0, A)


def floor(w):
    def paint(d, i, h):
        z = d @ Z
        if abs(d @ Y) < 0.08 or abs(d @ X) < 0.08 or (0.42 < abs(z) < 0.52):
            return ("path", W.BLUE, False, 0)
        return ("lawn", (B, B, C, B, C)[(int(6 * z + 9) + (d @ X > 0) + 2 * (d @ Y > 0)) % 5], False, 0)
    ground(w, rise, 30, paint, Z)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    king(w)
    great(w)
    bowls(w)
    twelve(w)
    garden(w)
    floor(w)
    core(w)
    air.fill(w, "clock", "steps", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="star")
    land.first(w, "people", "crown", "shade", "dome", "step", "rail", "arm", "wall", "wire", "rim", "bowl", "small", "face", "trunk", "leaf", "path", "lawn", "core")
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
    "whole": look(X * 640 - Y * 760 + Z * 760, Z * 590, 106, Z),
    "stairs": look(-X * 420 - Y * 190 + Z * 640, Z * 790 + X * 60, 104, Z),
    "king": look(W.unit(X * 0.86 - Y * 0.32 + Z * 0.40) * 700 - Y * 330 + X * 60, W.unit(X * 0.86 - Y * 0.32 + Z * 0.40) * 580, 102, W.unit(X * 0.86 - Y * 0.32 + Z * 0.40)),
    "bowl": look(W.unit(-X * 0.85 + Y * 0.5 + Z * 0.1) * 930 + Z * 160, W.unit(-X * 0.85 + Y * 0.5 + Z * 0.1) * 600, 100, Z),
    "twelve": look(-Z * 860 + X * 330, -Z * 520, 104, Y),
    "far": look(-X * 960 + Z * 420 + Y * 60, Z * 160, 108, Z),
}
PARTS = {"nucleus": "Ziggurat", "membrane": "Upperiscope", "cytoplasm": ("Waiting", "clumps"), "sky": "Colossi"}
FLORA = [
    {"species": "Clubmoss", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "GhostOrchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "PaperLantern", "element": "Charge", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Duskbat", "Charge", 4), ("Macroglossum", "Space", 4), ("Acherontia", "Time", 4), ("Vipera", "Mass", 4), ("Protoceratops", "Charge", 2))]
HIVES = []
