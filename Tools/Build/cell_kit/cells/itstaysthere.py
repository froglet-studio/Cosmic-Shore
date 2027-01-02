"""A wave that stays where it is, while the river goes through it.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "itstaysthere"
SEED = 3620
NAME = "The Wave Is Not Going Anywhere"
DESCRIPTION = "In the sea the wave comes along and the water stays where it is. In the river, just here, it is the other way about. The river comes down fast over something on the bottom, and digs itself a hole, and then it has to climb out again, and that is the wave. It stands there. It has been there since March. All of the water goes through it, thirty tons in every second, and it does not move, and you can get on it with a board and be going very fast indeed and be next to the same tree. There is a queue. Everybody gets about a minute, and nobody pushes in, and an old man on the bridge has seen every one of them fall off. Ride up it, and stay there if you can."
ORIGIN = {
    "maker": "a fast river, and a step on the bottom",
    "today": "a hole, and then a wave to get out of it",
    "needs": "somebody's turn",
}
G0 = 456.0
H = W.frame([0.24, 0.93, 0.27], [0.95, -0.17, -0.27])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


HALF = 156.0
WAVES = (0.35, 2.45, 4.55)        # where they stand, in radians round
R = 660.0


def rise(q):
    """How high the water is: down a smooth step, into a hole, up a wave, and then some smaller ones."""
    h = 0.0
    for a in WAVES:
        d = (q - a + math.pi) % math.tau - math.pi
        x = d * R
        h += 92 * math.exp(-(x / 78) ** 2) - 78 * math.exp(-((x + 150) / 90) ** 2)
        if x > 60:
            h += 34 * math.exp(-(x - 60) / 260) * math.cos((x - 0) / 38)
    return h


def ways(q, side=0.0, up=0.0):
    """On the water. The river goes round, and leans a little."""
    tilt = 0.24
    n = Y * math.cos(tilt) + X * math.sin(tilt)
    x = W.unit(X - n * (X @ n))
    y = np.cross(n, x)
    e = x * math.cos(q) + y * math.sin(q)
    return e * (R + rise(q) + up) + n * side


def lie(q):
    a, b = ways(q - 0.004), ways(q + 0.004)
    f = W.unit(b - a)
    s = W.unit(ways(q, 1) - ways(q, 0))
    u = np.cross(f, s)
    if u @ a < 0:
        u = -u
    return u, f, s


def water(w):
    n = 156
    m = 7
    for i in range(n):
        q = math.tau * (i + 0.5) / n
        u, f, s = lie(q)
        L = np.linalg.norm(ways(q + 0.01) - ways(q - 0.01)) / 0.02 * math.tau / n
        near = min(abs((q - a + math.pi) % math.tau - math.pi) for a in WAVES)
        on_wave = near < 0.17
        w.part = "water"
        for j in range(m):
            y = HALF * (2 * (j + 0.5) / m - 1)
            hue = A if on_wave else (W.BLUE if j % 2 else A) if near < 0.42 else (W.BLUE, A, W.BLUE, W.BLUE, A, W.BLUE, W.BLUE)[j]
            w.plate(ways(q, y), u, f, (2 * HALF / m * 0.92, 11, L * 0.98), hue)


def foam(w):
    """Along the top of each, where it is always just about to fall over."""
    w.part = "foam"
    for a in WAVES:
        for i in range(17):
            y = HALF * (2 * (i + 0.5) / 17 - 1)
            for g in range(3):
                q = a + 0.035 + 0.05 * g
                u, f, s = lie(q)
                w.plate(ways(q, y, 20 + 13 * math.sin(2.1 * i + g) - 5 * g), W.unit(u + f * 0.6 * math.sin(3 * i + g)), W.unit(s + f * 0.4 * math.cos(2 * i)), (17, 10, 17), W.BLUE)
        for i in range(9):                                        # the step on the bottom that does it
            y = HALF * (2 * (i + 0.5) / 9 - 1)
            u, f, s = lie(a - 0.33)
            w.part = "step"
            w.plate(ways(a - 0.34, y, -48), W.unit(u + f * 0.3), s, (62, 24, 2 * HALF / 9 * 0.94), B)
            w.part = "foam"


def banks(w):
    n = 84
    for i in range(n):
        q = math.tau * (i + 0.5) / n
        b = R
        for z in (-1, 1):
            p = ways(q, z * (HALF + 26), -rise(q))
            u = W.unit(p)
            _, f, s = lie(q)
            f = W.unit(f - u * (f @ u))
            s = np.cross(u, f)
            s = s if s @ (ways(q, 1) - ways(q, 0)) > 0 else -s
            w.part = "bank"
            w.plate(p + u * 34, W.unit(u - s * z * 1.1), f, (62, 13, math.tau * b / n * 0.96), B)
            w.plate(p + u * 66 + s * z * 58, u, f, (78, 11, math.tau * b / n * 0.98), W.BLUE if i % 4 else B)
            if i % 6 == (0 if z > 0 else 3):
                c = p + u * 72 + s * z * 82
                w.part = "tree"
                for h in range(3):
                    w.plate(c + u * (21 + 42 * h), f, u, (17 - 3 * h, 17 - 3 * h, 41), W.BLUE)
                for h in range(3):
                    r = (46, 54, 30)[h]
                    m = (7, 8, 5)[h]
                    for j in range(m):
                        a = math.tau * (j + 0.5 * h) / m
                        e = f * math.cos(a) + s * math.sin(a)
                        w.plate(c + u * (112 + 33 * h) + e * r, W.unit(e + u * (0.5 * h - 0.3)), np.cross(u, e), (37, 9, math.tau * r / m * 0.88), C)
            if i % 9 == 5:
                w.sow(p + u * 74 + s * z * 54, u, (W.BED, W.CLIMB, W.LEDGE)[i // 9 % 3])


def board(w, p, u, f, s, hue):
    w.part = "board"
    for j, (x, wide, up) in enumerate(((-34, 17, 2), (-12, 22, 0), (12, 22, 0), (35, 15, 5))):
        w.plate(p + f * x + u * up, W.unit(u - f * (0.25 if j == 3 else 0)), f, (wide, 6, 23), hue)


def folk(w):
    for k, a in enumerate(WAVES):
        q = a - 0.085                                             # on the front of it, going nowhere
        y = (-46, 30, 74)[k]
        u, f, s = lie(q)
        c = ways(q, y, 15)
        d = W.unit(-f + s * (0.6, -0.5, 0.4)[k])
        board(w, c, u, d, np.cross(u, d), (C, B, C)[k])
        w.part = "people"
        person(w, c + u * 6, W.unit(u + s * (0.2, -0.2, 0.2)[k]), W.unit(s * (1, -1, 1)[k]), (B, C, B)[k], C if k == 1 else A, (1.45, 1.7), 0.85)
        for i in range(5):                                        # the queue, with a board each
            q2 = a - 0.16 - 0.085 * i
            p = ways(q2, HALF + 74, 72 - rise(q2))
            u = W.unit(p)
            _, f, s = lie(q2)
            f = W.unit(f - u * (f @ u))
            person(w, p + u * 2, u, W.unit(ways(a) - p - u * ((ways(a) - p) @ u)), (A, C, B)[(i + k) % 3], (C, B, A)[(i + k) % 3], (0.3, 0.3), 0.8)
            v = np.cross(u, f)
            w.part = "board"
            for h in range(3):
                w.plate(p + f * 26 + u * (25 + 40 * h), v, u, (22 - 4 * abs(h - 1), 6, 39), (B, A, C)[(i + k) % 3])
            w.part = "people"
    for k, q in enumerate((WAVES[0] + 0.62,)):                    # the bridge, and the old man
        w.part = "bridge"
        n = 17
        for i in range(n):
            y = (HALF + 130) * (2 * (i + 0.5) / n - 1)
            g = y / (HALF + 130)
            u, f, s = lie(q)
            u = W.unit(ways(q))
            p = ways(q, y, 178 - 74 * g * g)
            v = W.unit(s - u * 1.1 * g * 0.5)
            w.plate(p, W.unit(np.cross(v, f)), v, (92, 11, 2 * (HALF + 130) / n * 1.04), C)
            for z in (-1, 1):
                w.plate(p + f * z * 45 + u * 31, f, v, (7, 7, 2 * (HALF + 130) / n * 0.98), W.BLUE)
                if i % 2:
                    w.plate(p + f * z * 45 + u * 15, f, u, (7, 7, 26), W.BLUE)
        u = W.unit(ways(q))
        w.part = "people"
        person(w, ways(q, 20, 186), u, -lie(q)[1], B, W.BLUE, (1.2, 1.2), 0.85)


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
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(5 * lat + 1.3 * math.sin(3 * q)) < 0.45 else (B, 0))


def build(w):
    folk(w)
    foam(w)
    water(w)
    banks(w)
    core(w)
    land.first(w, "people", "board", "foam", "bridge", "water", "step", "bank", "tree", "core")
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
    "whole": look(eye(1.2, 720, 860), Y * 0, 108, Y),
    "wave": look(ways(0.35 - 0.62, -40, 190), ways(0.35, 0, 0), 102, ways(0.1)),
    "rider": look(ways(2.45 - 0.33, 90, 95), ways(2.45, 0, 10), 100, ways(2.3)),
    "behind": look(ways(4.55 + 0.52, 30, 200), ways(4.55, 0, 0), 104, ways(4.8)),
    "queue": look(ways(0.35 - 0.75, 190, 210), ways(0.30, 150, 60), 100, ways(0)),
    "bridge": look(ways(0.35 + 1.2, -60, 170), ways(0.35 + 0.6, 0, 120), 102, ways(1.2)),
}
PARTS = {"nucleus": "Bakes", "membrane": "Breakers", "cytoplasm": ("Surfsup", "even"), "sky": "Gondolas"}
FLORA = [
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "TableCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaPalm", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.42},
    {"species": "SeaHolly", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("FeatherStar", "Space", 4), ("Cowfish", "Charge", 4), ("Mola", "Time", 2), ("BoxJelly", "Mass", 4), ("Cyanea", "Time", 4))]
HIVES = []
