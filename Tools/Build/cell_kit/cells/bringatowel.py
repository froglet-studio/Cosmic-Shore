"""A ship being launched sideways down greased planks into a river, with an enormous wave.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "bringatowel"
SEED = 4081
NAME = "Did Anybody Bring a Towel"
DESCRIPTION = "The river was not long enough to do it the other way. They did say, on the poster, to stand back."
ORIGIN = {
    "maker": "a river that is not as wide as the ship is long",
    "today": "one ship, a lot of grease, and somebody with a bottle",
    "needs": "everybody on the other side, who came to watch",
}
G0 = 456.0
H = W.frame([0.20, 0.93, 0.32], [0.90, 0.05, 0.42])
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


UP = Y                                                            # the ship lies along S1 and goes in towards S2
S1, S2 = X, Z
R = 474.0


def at(t, y=0.0, r=1.0):
    d = (UP * math.cos(t) + S1 * math.sin(t)) * math.cos(y) + S2 * math.sin(y)
    return W.unit(d) * r


def away(d):
    return math.atan2(d @ S1, d @ UP), math.asin(max(-1.0, min(1.0, d @ S2)))


NEAR, FAR = 0.02, 0.86


def rise(d):
    t, y = away(d)
    if NEAR < y < FAR:
        return R - 34
    return R + (24 if y < 0 else 0)


def ship(w):
    """It has let go of everything, and it is just at the part where it leans."""
    d = at(0.0, 0.10)
    f = turned(d, S1)
    s = np.cross(d, f)
    s = s if s @ S2 > 0 else -s
    a = 0.40
    u = W.unit(d * math.cos(a) + s * math.sin(a))
    x = W.unit(s * math.cos(a) - d * math.sin(a))
    c = d * (R + 56)
    wide = (10, 40, 56, 62, 63, 63, 62, 58, 50, 34)
    n = len(wide)
    for i in range(n):
        z = (i - (n - 1) / 2) * 53
        for m in (-1, 1):
            for h in range(4):
                o = wide[i] * (0.62 + 0.13 * h)
                w.part = "hull"
                w.plate(c + f * z + x * m * o + u * (-18 + 37 * h), W.unit(x * m - u * 0.2), f, (35, 8, 50), C if h < 2 else ((B, W.BLUE)[(i + h) % 2] if h == 2 else B))
        w.part = "deck"
        w.plate(c + f * z + u * 118, u, f, (1.9 * wide[i], 7, 50), W.BLUE if i % 2 else A)
        w.part = "keel"
        w.plate(c + f * z - u * 40, u, f, (1.1 * wide[i], 8, 50), C)
    w.part = "house"
    for h in range(4):
        for m in (-1, 1):
            w.plate(c + f * (118 + 32 * m) + u * (142 + 38 * h), f, x, (35, 8, 88 - 10 * h), W.BLUE)
            w.plate(c + f * 118 + x * m * (43 - 5 * h) + u * (142 + 38 * h), x, f, (35, 8, 56), A if h % 2 else W.BLUE)
    w.plate(c + f * 118 + u * 285, u, f, (76, 8, 84), C)
    for j in range(6):
        o = f * math.cos(math.tau * j / 6) + x * math.sin(math.tau * j / 6)
        w.part = "funnel"
        w.plate(c + f * 118 + u * 325 + o * 20, o, u, (20, 6, 66), C if j % 2 else B)
    w.part = "mast"
    for z in (-60, -170):
        w.plate(c + f * z + u * 190, f, u, (11, 11, 136), A)
        for m in (-1, 1):
            w.plate(c + f * (z + 28 * m) + u * 172, x, W.unit(f * m + u * 1.1), (6, 6, 82), W.BLUE)
    for j in range(17):                                           # with all its flags on
        q = (j + 0.5) / 17
        w.part = "flag"
        w.plate(c + f * (-225 + 320 * q) + u * (128 + 175 * (4 * q * (1 - q)) ** 0.7), x, W.unit(u + f * 0.2), (19, 4, 23), (C, A, B, W.BLUE)[j % 4])


def wave(w):
    """All the water that was where the ship is now."""
    n = 40
    for i in range(n):
        q = (i + 0.5) / n
        t = -0.78 + 1.56 * q
        big = math.sin(math.pi * q) ** 0.75
        H = 340 * big * (0.90 + 0.10 * math.sin(2.7 * i))
        P = []
        for h in range(9):
            z = h / 8
            y = 0.44 + 0.13 * z ** 0.5 + 0.21 * z ** 2.6 + 0.04 * (1 - big)
            P.append(at(t, y) * (R - 24 + H * math.sin(math.pi * 0.62 * z) ** 0.9))
        for h in range(8):
            a, b = P[h], P[h + 1]
            v = W.unit(b - a)
            e = turned(W.unit(a), at(t + 0.01, 0.5) - at(t, 0.5))
            L = np.linalg.norm(b - a)
            if L < 9:
                continue
            w.part = "wave"
            w.plate((a + b) / 2, W.unit(np.cross(v, e)), v, (1.56 * R / n * (1 + 0.28 * h / 8) * 0.92, 8, L * 0.95), (A, A, W.BLUE)[(i + 2 * h) % 3] if h < 6 else W.BLUE)
        for j in range(4):                                        # and it has got as far as the front row
            p = P[-1] + W.unit(P[-1] - P[-2]) * (18 + 21 * j) - W.unit(P[-1]) * (4 + 9 * j * j) + turned(W.unit(P[-1]), S1) * 14 * math.sin(3 * i + 2 * j)
            if np.linalg.norm(p) < R + 20:
                continue
            w.part = "drop"
            w.plate(p, W.unit(p), W.unit(P[-1] - P[-2] - W.unit(p) * 0.5 * j), (13 - 2 * j, 11 - 2 * j, 24 - 3 * j), A if j % 2 else W.BLUE)


def crowd(w):
    for k in range(66):                                           # the poster said to stand back
        r = k % 3
        t = -0.80 + 1.6 * (k // 3 + 0.5 * (r % 2)) / 22
        d = at(t, FAR + 0.045 + 0.075 * r)
        f = turned(d, at(t * 0.6, 0.1) - d)
        s = np.cross(d, f)
        c = d * (R + 5)
        w.part = "person"
        if r == 0:
            person(w, c, d, -f if k % 2 else f, (A, B, C)[k // 3 % 3], (C, A, B)[k // 3 % 3], (2.8, 2.8), 0.9)
        else:
            person(w, c, d, f, (B, C, A)[k // 3 % 3], (C, B, A)[k // 3 % 3], ((1.9, 1.9), (0.6, 2.6))[k // 3 % 2], 0.9)
        if r == 1 and k % 2:                                      # one or two of them had read it
            for j in range(6):
                o = f * math.cos(math.tau * j / 6) + s * math.sin(math.tau * j / 6)
                w.part = "umbrella"
                w.plate(c + d * 128 + o * 25, W.unit(d + o * 0.5), np.cross(d, o), (38, 4, 25), (C, B)[j % 2])
            w.plate(c + d * 100, f, d, (4, 4, 46), W.BLUE)


def yard(w):
    for k in range(11):                                           # the planks, and there is butter on them
        t = -0.50 + 0.10 * k
        for j in range(5):
            d = at(t, -0.30 + 0.105 * j)
            f = turned(d, at(t, 0.5) - d)
            w.part = "plank"
            w.plate(d * (R + 32 - 7 * max(0, j - 2)), d, f, (22, 14, 0.105 * R * 0.95), C if k % 2 else W.BLUE)
    d = at(-0.52, -0.14)                                          # a very small bottle, for how big it was
    f = turned(d, at(-0.2, 0.05) - d)
    c = d * (R + 28)
    w.part = "stand"
    for x in (-1, 1):
        for y in (-1, 1):
            w.plate(c + (f * x + np.cross(d, f) * y) * 34 + d * 42, f, d, (9, 9, 82), B)
    w.plate(c + d * 88, d, f, (86, 8, 86), W.BLUE)
    w.part = "person"
    person(w, c + d * 93 + np.cross(d, f) * 12, d, f, C, A, (2.7, 0.6), 0.9)
    person(w, c + d * 93 - np.cross(d, f) * 26 - f * 16, d, f, B, C, (1.4, 1.4), 0.9)
    for k, t in enumerate((-0.95, 0.95, 2.2, 3.1, 4.0)):          # cranes
        d = at(t, -0.36)
        f = turned(d, at(t, 0.2) - d)
        s = np.cross(d, f)
        c = d * (R + 26)
        w.part = "crane"
        for h in range(6):
            for x in (-1, 1):
                w.plate(c + s * x * (26 - 3 * h) + d * (24 + 46 * h), s, d, (12, 12, 44), B if h % 2 else C)
            w.plate(c + d * (46 + 46 * h), f, s, (9, 9, 2 * (24 - 3 * h)), W.BLUE)
        for j in range(-2, 6):
            w.plate(c + d * 292 + f * j * 40, d, f, (18, 14, 38), C if j % 2 else B)
        w.plate(c + d * 218 + f * 178, s, d, (4, 4, 134), W.BLUE)
        w.plate(c + d * 144 + f * 178, d, s, (30, 13, 40), A)
    for k in range(3):                                            # the next one. It has only got its ribs
        t0 = 2.2 + 0.9 * k
        for i in range(9):
            t = t0 + 0.09 * (i - 4)
            d = at(t, -0.72)
            f = turned(d, at(t + 0.01, -0.72) - d)
            s = np.cross(d, f)
            r = 62 * math.sin(math.pi * (i + 1) / 10) ** 0.5
            for j in range(7):
                g = math.pi * (1 + (j + 0.5) / 7)
                o = s * math.cos(g) + d * math.sin(g)
                w.part = "rib"
                w.plate(d * (R + 112) + o * r * 1.25, o, np.cross(f, o), (9, 9, math.pi * r * 1.25 / 7 * 0.92), (A, C, B)[k])
            w.plate(d * (R + 32), d, f, (20, 14, 40), W.BLUE)


def land_and_water(w):
    def paint(d, i, h):
        t, y = away(d)
        if NEAR < y < FAR:
            return ("river", A if h % 3 else W.BLUE, False, 0)
        if y >= FAR:
            return ("grass", B if (i + h) % 3 else W.BLUE, y > 1.1, 0)
        return ("yard", W.BLUE if (i + h) % 3 else B, (i * 3 + h) % 5 == 0, 0)
    ground(w, rise, 42, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    ship(w)
    wave(w)
    crowd(w)
    yard(w)
    land_and_water(w)
    core(w)
    air.fill(w, "anchor", "flags", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="pillow")
    land.first(w, "person", "flag", "umbrella", "mast", "funnel", "house", "drop", "hull", "deck", "keel", "wave", "stand", "crane", "rib", "plank", "river", "grass", "yard", "core")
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
    "whole": look(at(-0.35, 0.10, 1140), at(0.05, 0.25, 520), 104, UP),
    "side": look(at(-0.92, 0.30, 640), at(0.0, 0.24, 620), 104, at(-0.5, 0.3)),
    "crowd": look(at(0.18, FAR + 0.24, 640), at(0.0, 0.30, 640), 104, at(0.1, 0.9)),
    "under": look(at(0.34, 0.40, 530), at(-0.10, 0.14, 610), 104, at(0.1, 0.35)),
    "bottle": look(at(-0.70, -0.24, 700), at(-0.2, 0.05, 620), 104, at(-0.5, -0.1)),
    "far": look(at(0.75, 0.62, 1120), at(0.0, 0.3, 480), 104, UP),
}
PARTS = {"nucleus": "Signposts", "membrane": "Arkworks", "cytoplasm": ("Joinery", "even"), "sky": "Rightout"}
FLORA = [
    {"species": "WaterNet", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "SeaLily", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TubeSponge", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "MermaidCup", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Shark", "Space", 2), ("HorseshoeCrab", "Charge", 4), ("Tursiops", "Mass", 2), ("Amphiprion", "Time", 4), ("Delphinapterus", "Mass", 2))]
HIVES = []
