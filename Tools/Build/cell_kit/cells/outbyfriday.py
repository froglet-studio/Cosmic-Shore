"""A great round hole in a desert with fire on every ledge of it, that somebody lit to get rid of a smell.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "outbyfriday"
SEED = 3830
NAME = "They Said It Would Be Out by Friday"
DESCRIPTION = "They were drilling, and the ground fell in. There was a big round hole where the camp had been, and there was gas coming out of it, and it smelled. So one of them said that the thing to do was to set fire to it, and then it would burn for a few days and go out. He was quite sure about it. He threw the match in himself. That was fifty-four years ago. It is on every ledge, all the way down, thousands of little fires and some that are not so little, and it roars. You can see it from forty miles off at night, like a door left open. People drive out with a tent and sit along the edge with their feet hanging over. Somebody has brought marshmallows. They have had to use a very long stick."
ORIGIN = {
    "maker": "a smell, and a box of matches",
    "today": "a ledge, and a fire on it, and another ledge",
    "needs": "a very long stick",
}
G0 = 456.0
H = W.frame([0.22, 0.94, 0.26], [0.95, -0.16, -0.26])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


LEDGES = 7


def hole(q, v):
    """v is 0 at the bottom in the middle and 1 at the lip, and past 1 it is the desert."""
    wob = 1 + 0.045 * math.sin(3 * q + 1) + 0.03 * math.sin(7 * q)
    if v > 1:
        k = v - 1
        return frame(q)[0] * (900 * wob + 420 * k) + Y * (400 - 260 * k ** 1.5 + 26 * math.sin(3 * q) - 9 * math.cos(14 * k))
    s = v * LEDGES
    i = math.floor(s)
    g = s - i                                                     # along a ledge, and then up the face of the next
    step = i + min(1.0, max(0.0, (g - 0.42) / 0.58)) ** 0.8
    flat = i + min(1.0, g / 0.42)
    y = -600 + 1000 * (step / LEDGES) ** 1.15
    r = 300 + 545 * (0.72 * (flat / LEDGES) ** 0.72 + 0.28 * step / LEDGES)
    return frame(q)[0] * (r + 55) * wob + Y * (y + 26 * math.sin(3 * q) * v)


def sheet(w, lo, hi, m, part, hue):
    for h in range(m):
        v = lo + (hi - lo) * (h + 0.5) / m
        p = hole(0.3, v)
        n = max(10, round(math.tau * np.linalg.norm(p - Y * (p @ Y)) / 66))
        for i in range(n):
            q = math.tau * (i + 0.5 * (h % 2)) / n
            a = hole(q + 0.01, v) - hole(q - 0.01, v)
            x, y = hole(q, v - (hi - lo) / m / 2), hole(q, v + (hi - lo) / m / 2)
            b = y - x
            u = W.unit(np.cross(a, b))
            u = u if u @ Y > 0 else -u
            L = np.linalg.norm(hole(q + math.pi / n, v) - hole(q - math.pi / n, v))
            w.part = part
            w.plate((x + y) / 2, u, W.unit(a), (np.linalg.norm(b) * 0.93, 13, L * 0.95), hue(h, i))
            if part == "desert" and h == 1 and i % 5 == 2:
                w.sow((x + y) / 2 + u * 8, u, (W.BED, W.CLIMB, W.LEDGE)[i // 5 % 3])


def flame(w, c, big, k, side):
    """Three tongues, and a bigger one, all leaning in to where the air is going."""
    w.part = "fire"
    o = -W.unit(c - Y * (c @ Y))
    for j in range(4 if big > 1.2 else 3):
        a = 2.1 * j + k
        e = o * math.cos(a) + side * math.sin(a)
        tall = big * (58 if j == 0 else 36 + 8 * math.sin(k + j))
        base = c + e * (0 if j == 0 else 17 * big)
        d = W.unit(Y + o * 0.28 + e * 0.15)
        n = W.unit(np.cross(d, W.unit(np.cross(d, e))))
        w.plate(base + d * tall * 0.36, n, d, (22 * big, 10, tall * 0.70), C)
        w.plate(base + d * tall * 0.94 + o * 5 * big, n, W.unit(d + o * 0.3), (11 * big, 8, tall * 0.42), C)


def fires(w):
    k = 0
    for i in range(LEDGES):
        v = (i + 0.24) / LEDGES
        n = 9 + 5 * i
        for j in range(n):
            q = math.tau * (j + 0.4 * math.sin(3 * j + i)) / n + 0.3 * i
            k += 1
            c = hole(q, v) + Y * 9
            if np.linalg.norm(c) < 470:
                continue
            flame(w, c, 1.0 + 0.65 * math.sin(2.3 * k) ** 2 + (0.5 if i < 2 else 0), k, frame(q)[1])


def rig(w):
    """What they were drilling with. It is still down there, on its side."""
    o, t = frame(2.3)
    a = hole(2.3, 0.18) + Y * 30
    b = hole(2.62, 0.80) + Y * 24 - frame(2.62)[0] * 46
    d = W.unit(b - a)
    x = W.unit(np.cross(d, Y))
    y = np.cross(d, x)
    L = np.linalg.norm(b - a)
    w.part = "rig"
    m = 9
    for h in range(m):
        g = (h + 0.5) / m
        r = 44 - 30 * g
        for i, j in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
            w.plate(a + d * L * g + (x * i + y * j) * r, x, d, (10, 10, L / m * 0.98), B)
        for e, f in ((x, y), (-x, y), (y, x), (-y, x)):
            z = W.unit(d * L / m + f * 2 * r * (1 if h % 2 else -1))
            w.plate(a + d * L * g + e * (r + 3), e, z, (7, 6, math.hypot(L / m, 2 * r) * 0.9), W.BLUE)


def camp(w):
    for k, (q, arms) in enumerate(((0.2, (0.4, 0.4)), (0.29, (1.4, 1.4)), (0.40, (0.4, 0.4)), (1.5, (2.7, 0.3)), (3.7, (0.4, 0.4)), (3.8, (0.4, 1.4)), (4.9, (0.3, 0.3)))):
        o, t = frame(q)
        c = hole(q, 1.04) + Y * 9
        w.part = "people"
        person(w, c, Y, -o, (B, A, B)[k % 3], (A, B, W.BLUE)[k % 3], arms, 0.85)
        if k in (1, 5):                                           # marshmallows
            d = W.unit(-o - Y * 0.42)
            w.part = "stick"
            for j in range(4):
                w.plate(c + Y * 60 + d * (52 + 52 * j), t, d, (6, 6, 50), W.BLUE)
            w.plate(c + Y * 60 + d * 262, t, d, (19, 19, 21), A)
    for q, hue in ((0.62, B), (1.75, A), (3.45, B), (5.2, A)):
        o, t = frame(q)
        c = hole(q, 1.26)
        w.part = "tent"
        for z in (-1, 1):
            for j in (-1, 1):
                w.plate(c + t * z * 30 + o * j * 34 + Y * 38, W.unit(t * z + Y * 0.62), o, (82, 7, 64), hue)
        w.plate(c + o * 68 + Y * 26, o, Y, (54, 6, 54), W.BLUE)
    o, t = frame(2.05)                                            # and the car, with the doors open
    c = hole(2.05, 1.24) + Y * 9
    w.part = "car"
    w.plate(c + Y * 25, Y, t, (54, 24, 116), A)
    w.plate(c + Y * 48, Y, t, (48, 21, 58), W.BLUE)
    for z in (-1, 1):
        w.plate(c + o * z * 52 + Y * 30 + t * 8, W.unit(t + o * z), Y, (38, 5, 34), A)
        for j in (-1, 1):
            w.plate(c + o * z * 29 + t * j * 36 + Y * 10, o, t, (22, 8, 22), B)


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


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if lat > -0.35 + 0.12 * math.sin(5 * q) else (C, 0) if lat < -0.8 + 0.1 * math.sin(4 * q) else (B, 0))


def build(w):
    camp(w)
    rig(w)
    fires(w)
    sheet(w, 0.0, 1.0, LEDGES * 3, "ledge", lambda h, i: W.BLUE if h % 3 != 1 else A if h % 6 < 3 else B)
    sheet(w, 1.0, 1.45, 4, "desert", lambda h, i: W.BLUE if h != 1 else B)
    core(w)
    air.fill(w, "cactus", "trail", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="star")
    land.first(w, "people", "stick", "fire", "rig", "car", "tent", "ledge", "desert", "core")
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
    "whole": look(eye(0.9, 560, 960), Y * -120, 110, X),
    "in": look(eye(0.6, 900, 560), eye(3.5, 560, -330), 108, Y),
    "ledge": look(eye(5.3, 640, 150), eye(6.1, 760, -60), 104, Y),
    "down": look(eye(1.7, 660, 60), eye(2.5, 480, -480), 106, Y),
    "camp": look(eye(0.05, 790, 520), eye(0.4, 930, 420), 98, Y),
    "up": look(eye(3.9, 470, -330), eye(4.4, 800, 200), 108, Y),
}
PARTS = {"nucleus": "Chairs", "membrane": "Onlysomuch", "cytoplasm": ("Kindling", "streams"), "sky": "Threeriddles"}
FLORA = [
    {"species": "QuiverTree", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Aeonium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Welwitschia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Ocotillo", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Litocranius", "Charge", 4), ("Basilisk", "Mass", 4), ("Solifuge", "Space", 4), ("Watusi", "Time", 2), ("Paddlefish", "Mass", 4))]
HIVES = []
