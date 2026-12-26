"""They were told not to go any nearer, so they have brought a longer stick.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "doneonthisside"
SEED = 2999
NAME = "Nearly Done on This Side"
DESCRIPTION = "The core is a lake of melted rock. It has a skin on it, black and wrinkled, broken into great rafts, and in between them runs a crooked bright line that never stays where it is. Every so often it spits, and something the size of a cow goes up and over and comes down again with a slap. All round the rim people are standing where the sign says, and looking, with their hats on fire a little. One has a sausage on the end of the longest stick in the world. Fly down between the rafts along the bright cracks, up with a fountain and over, and mind the sausage."
ORIGIN = {
    "maker": "a hole that goes all the way down",
    "today": "a nucleus here is a solid thing, and stays the temperature it is",
    "needs": "rock that runs, a cold wind to put a skin on it, and lunch",
}
G0 = 470.0
H = W.frame([0.28, 0.40, 0.87], [-0.26, 0.90, -0.34])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

RAFT = [np.array(q) for q in W.fibonacci(46)]
SPIT = [(0.5, 0.35), (1.9, -0.30), (3.0, 0.55), (4.1, -0.10), (5.3, 0.20)]


def on(a, e):
    return (X * math.cos(a) + Z * math.sin(a)) * math.cos(e) + Y * math.sin(e)


def lake(w):
    m = 40
    for i in range(m):
        e = math.pi * (i + 0.5) / m - math.pi / 2
        n = max(6, round(math.tau * G0 * math.cos(e) / 40))
        for j in range(n):
            a = math.tau * (j + 0.5 * (i % 2)) / n
            d = on(a, e)
            bent = W.unit(d + 0.10 * np.sin(5 * d[[1, 2, 0]] + np.array([0.3, 1.7, 2.9])))
            near = sorted(((q @ bent, k) for k, q in enumerate(RAFT)), reverse=True)[:2]
            gap = near[0][0] - near[1][0]
            t = W.unit(np.cross(Y, d))
            size = (math.pi * G0 / m, math.tau * G0 * math.cos(e) / n)
            if gap < 0.030:
                w.part = "crack"
                w.plate(d * (G0 - 22), d, t, (size[0] * 0.90, 8, size[1] * 0.92), C)
            else:
                w.part = "raft"
                mid = RAFT[near[0][1]]
                away = W.unit(d - mid * (mid @ d)) if abs(mid @ d) < 0.9999 else t
                edge = max(0.0, 1 - (gap - 0.030) / 0.055)
                wr = 0.16 * math.sin(62 * (mid @ d) + near[0][1])
                w.plate(d * (G0 + 5 + 20 * edge), W.unit(d - away * (0.52 * edge + wr)), t, (size[0] * 0.93, 9, size[1] * 0.93), B if edge > 0.35 else W.BLUE)


def fountains(w):
    for k, (a, e) in enumerate(SPIT):
        d = on(a, e)
        s, f = W.tangent_pair(d)
        tall = (400, 300, 350, 430, 280)[k]
        w.part = "spit"
        for j in range(11):
            b = math.tau * j / 11 + 0.3 * k
            o = s * math.cos(b) + f * math.sin(b)
            reach = 120 + 95 * (0.5 + 0.5 * math.sin(2.7 * j + k))
            top = tall * (0.55 + 0.45 * (0.5 + 0.5 * math.sin(1.9 * j + 2 * k)))
            last = None
            m = 13
            for i in range(m + 1):
                u = i / m * 0.93
                p = d * (G0 - 6 + 4 * top * u * (1 - u)) + o * (12 + reach * u)
                if last is not None:
                    v = p - last
                    x = 9 + 13 * math.sin(math.pi * u) ** 2 + (10 if i == m else 0)
                    w.plate((p + last) / 2, W.unit(np.cross(v, np.cross(d, o))), v, (x, x * 0.7, np.linalg.norm(v) * (0.92 if i < 7 else 0.62)), C if i < 10 else A if i < 12 else B)
                last = p
        w.part = "lip"
        for j in range(14):
            b = math.tau * j / 14
            o = s * math.cos(b) + f * math.sin(b)
            w.plate(d * (G0 + 26) + o * 62, W.unit(o + d * 0.7), np.cross(d, o), (40, 9, 25), B if j % 2 else C)


RIM = 905.0


def rim(w):
    """A cliff all the way round, and it is not even at the top."""
    w.part = "rim"
    n = 74
    for i in range(n):
        a = math.tau * i / n
        q = X * math.cos(a) + Z * math.sin(a)
        v = Z * math.cos(a) - X * math.sin(a)
        for j in range(5):
            y = -70 - 58 * j
            r = RIM - 14 * j + 24 * math.sin(4.0 * a + 1.3 * j) + 17 * (((i * 7 + j * 3) % 5) / 5 - 0.5)
            w.plate(q * r + Y * y, W.unit(-q + v * 0.35 * math.sin(3 * i + j)), v, (55, 14, math.tau * RIM / n * 0.90), (W.BLUE, B, A, B, C)[j])
        for j in range(2):
            w.plate(q * (RIM + 42 + 62 * j) - Y * 40, W.unit(Y + q * 0.1 * math.sin(i)), v, (58, 9, math.tau * RIM / n * 0.95), W.BLUE if (i // 2 + j) % 2 else A)


def lookers(w):
    for k in range(15):
        a = math.tau * k / 15 + 0.05 * math.sin(3 * k)
        q = X * math.cos(a) + Z * math.sin(a)
        c = q * (RIM + 45) - Y * 34
        w.part = "people"
        size = 1.0 if k % 5 != 3 else 0.68
        person(w, c, Y, -q, (A, B, A, B)[k % 4], (W.BLUE, A, C, B)[k % 4], ((0.3, 0.3), (2.3, 0.4), (1.3, 1.3))[k % 3] if k else (1.45, 1.45), size)
        if k % 4 == 2:                                            # a little on fire
            w.part = "flame"
            for j in range(3):
                w.plate(c + Y * (122 + 13 * j) * size + q * 5 * math.sin(2 * j), q, W.unit(Y + q * 0.3 * (-1) ** j), (15 - 4 * j, 7, 17), C)
    q = X
    w.part = "stick"
    a0 = q * (RIM + 18) + Y * 42
    a1 = q * (G0 + 62) + Y * 96
    v = a1 - a0
    for i in range(8):
        w.plate(a0 + v * (i + 0.5) / 8, Y, v, (7, 7, np.linalg.norm(v) / 8 * 0.94), A if i % 2 else W.BLUE)
    for i in range(3):
        for j in range(6):
            b = math.tau * j / 6
            o = Y * math.cos(b) + q * math.sin(b)
            x = (15, 19, 15)[i]
            w.plate(a1 + Z * (i - 1) * 31 + o * x, o, Z, (x * 1.05, 6, 29), B if i != 1 or j % 3 else C)
    w.part = "sign"
    for k in (4, 11):
        a = math.tau * (k + 0.5) / 15
        q = X * math.cos(a) + Z * math.sin(a)
        v = Z * math.cos(a) - X * math.sin(a)
        for i in range(2):
            w.plate(q * (RIM + 70) + Y * (-10 + 54 * i), q, Y, (10, 10, 52), W.BLUE)
        w.plate(q * (RIM + 70) + Y * 104, q, v, (62, 9, 92), C)
        w.plate(q * (RIM + 80) + Y * 113, q, Y, (13, 7, 34), B)
        w.plate(q * (RIM + 80) + Y * 86, q, Y, (13, 7, 10), B)


def beds(w, r):
    """Room for plants, all over the core."""
    for i, d in enumerate(W.fibonacci(90)):
        d = np.asarray(d, float)
        w.sow(d * r, d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def build(w):
    lookers(w)
    fountains(w)
    rim(w)
    lake(w)
    land.first(w, "people", "flame", "stick", "sign", "spit", "lip", "rim", "crack", "raft")
    beds(w, G0 + 34)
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
    "whole": look(Y * 830 + X * 480 + Z * 360, X * 0, 96, Y),
    "spit": look(on(0.95, 0.30) * 800 + Y * 30, on(0.5, 0.35) * 640, 98, on(0.7, 0.35)),
    "low": look(on(2.45, -0.02) * 585, on(1.9, -0.28) * 545, 104, on(2.2, -0.1)),
    "rim": look(on(3.6, 0.02) * 800 + Y * 60, on(4.35, 0.0) * 900 - Y * 60, 100, Y),
    "sausage": look(X * 700 + Z * 230 + Y * 150, X * 680 + Y * 70, 92, Y),
    "above": look(Y * 1100, X * 0, 90, X),
}
PARTS = {"nucleus": "Peel", "membrane": "Roots", "cytoplasm": ("Ash", "streams"), "sky": "Abyss"}
FLORA = [
    {"species": "Hoodia", "element": "Mass", "count": 3, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "DevilsClaw", "element": "Charge", "count": 3, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Stapelia", "element": "Time", "count": 3, "cap": 6, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Beetle", "Mass", 4), ("Firefly", "Charge", 5), ("Swallow", "Space", 4), ("Jerboa", "Time", 3))]
HIVES = []
