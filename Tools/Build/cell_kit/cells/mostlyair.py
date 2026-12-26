"""It is only sugar and it is mostly air.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "mostlyair"
SEED = 2557
NAME = "It Is Mostly Air"
DESCRIPTION = "The core is a hot drum with sugar flying off it, and all over it people are standing with candy floss as big as trees. Each one is a single thread wound round and round a stick, and you can see in between the turns. Somebody has started at the top of one, and there is a bite out of another. One has been left out in the rain, and it is now a stick, with a small sticky puddle at the bottom and somebody looking at it. Fly round inside the threads."
ORIGIN = {
    "maker": "a dentist, as it happens",
    "today": "clouds here are not for eating, and nobody has checked",
    "needs": "sugar, a drum that spins, and a dry day",
}
G0 = 456.0
H = W.frame([0.12, 0.60, 0.79], [0.55, 0.62, -0.55])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
STICKS = [W.unit(X * d[0] + Y * d[1] + Z * d[2]) for d in W.fibonacci(13)]
RAIN, BITE = 6, 3


def floss(w, k):
    d = STICKS[k]
    s, f = W.tangent_pair(d)
    hue = (A, B, C)[k % 3]
    w.part = "stick"
    long = 372
    for i in range(9):
        w.plate(d * (G0 + 4 + long * (i + 0.5) / 9), s, d, (17, 17, long / 9 * 0.96), W.BLUE if i % 2 else C if hue != C else A)
    if k == RAIN:
        w.part = "puddle"
        for j in range(4):
            q = 24 + 26 * j
            n = 6 + 7 * j
            for i in range(n):
                a = math.tau * i / n
                o = s * math.cos(a) + f * math.sin(a)
                p = W.unit(d * G0 + o * q * (1 + 0.24 * math.sin(3 * a)))
                w.plate(p * (G0 + 6), p, np.cross(p, o), (25, 9, math.tau * q / n * 0.9), hue)
        for i in range(4):                                       # and the last of it coming down
            w.plate(d * (G0 + 330 - 74 * i) + s * 15, s, d, (12, 12, 20), hue)
        return
    size = 128 + 24 * (k * 5 % 4) / 3
    c = d * (G0 + 262 + size * 0.45)
    w.part = "floss"
    for lay, (q, turns, m) in enumerate(((1.0, 11, 172), (0.66, 7, 74))):
        fn = []
        for i in range(m + 1):
            t = i / m
            b = math.pi * (0.04 + 0.92 * t)
            a = math.tau * turns * t + lay
            wob = 1 + 0.07 * math.sin(5 * a + 7 * t)
            r = size * q * math.sin(b) * wob * (1 - 0.18 * math.cos(b))
            fn.append(c - d * math.cos(b) * size * 1.12 * q + (s * math.cos(a) + f * math.sin(a)) * r)
        for i in range(m):
            p = (fn[i] + fn[i + 1]) / 2
            if k == BITE and (p - c) @ W.unit(s + d * 0.7) > size * 0.56:
                continue
            v = fn[i + 1] - fn[i]
            o = W.unit(p - c)
            w.plate(p, o, v, (17, 9, np.linalg.norm(v) * 0.94), hue if lay == 0 else W.BLUE)


def eaters(w):
    K = 1.9
    w.part = "people"
    for k, d in enumerate(STICKS):
        s, f = W.tangent_pair(d)
        a = 1.3 * k
        o = s * math.cos(a) + f * math.sin(a)
        u = W.unit(d * G0 + o * 66)
        hue = (B, C, A)[k % 3]
        person(w, u * (G0 - 4), u, -o, hue, (C, A, B)[k % 3], (0.4, 0.5) if k == RAIN else (1.7, 0.3 if k % 2 else 1.5), K)
        if k == RAIN:                                            # an umbrella, too late
            side = np.cross(u, -o)
            top = u * (G0 + 130 * K)
            for i in range(10):
                b = math.tau * i / 10
                q = side * math.cos(b) + o * math.sin(b)
                for j in range(2):
                    w.plate(top + q * (28 + 30 * j) * K - u * (6 + 15 * j) * K, W.unit(u + q * (0.3 + 0.4 * j)), side * -math.sin(b) + o * math.cos(b), (28 * K, 5 * K, math.tau * (28 + 30 * j) / 10 * 0.9 * K), hue)


def threads(w):
    """What is still in the air: long lines leaving the drum and going round."""
    w.part = "thread"
    for k in range(9):
        a0 = math.tau * k / 9
        fn = []
        m = 34
        for i in range(m + 1):
            t = i / m
            a = a0 + 3.4 * t
            r = G0 + 34 + 560 * t ** 1.2
            y = 210 * math.sin(2.0 * a0 + 2.4 * t) * t
            fn.append((X * math.cos(a) + Z * math.sin(a)) * math.sqrt(max(r * r - y * y, 1)) + Y * y)
        for i in range(m):
            p, v = (fn[i] + fn[i + 1]) / 2, fn[i + 1] - fn[i]
            if min(np.linalg.norm(p - d * 780) for j, d in enumerate(STICKS) if j != RAIN) < 185:
                continue
            w.plate(p, W.unit(p), v, (13, 7, np.linalg.norm(v) * 0.94), (A, B, C)[k % 3])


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
    """The drum: a slotted band round the middle, very hot, and a lid."""
    def hue(lat, q):
        if abs(lat) < 0.24:
            return ((C, 8) if int(q / math.tau * 48) % 2 else (B, 0))
        if 0.30 < abs(lat) < 0.40:
            return A, 5
        return W.BLUE, 0
    ball(w, 34, 48, hue)


def build(w):
    eaters(w)
    for k in range(len(STICKS)):
        floss(w, k)
    core(w)
    threads(w)
    land.first(w, "people", "stick", "puddle", "floss", "core", "thread")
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


DR, DB = STICKS[RAIN], STICKS[BITE]
TR, TB = W.tangent_pair(DR)[0], W.tangent_pair(DB)[0]
SHOTS = {
    "whole": look(W.unit(DB + TB * 0.9) * 1060, W.unit(DB) * 160, 92, DB),
    "rain": look(DR * 700 + TR * 330, DR * 560, 88, DR),
    "bite": look(DB * 900 + TB * 420, DB * 740, 88, DB),
    "under": look(STICKS[5] * 520 + W.tangent_pair(STICKS[5])[1] * 260, STICKS[5] * 760, 96, STICKS[5]),
    "round": look(W.unit(STICKS[8] + STICKS[9] * 0.6) * 640, STICKS[10] * 760, 96, STICKS[9]),
    "drum": look(X * 860 + Y * 190, Z * 200, 92),
}
PARTS = {"nucleus": "Windings", "membrane": "Roots", "cytoplasm": ("Snowflake", "clumps"), "sky": "Nursery"}
FLORA = [
    {"species": "Allium", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Blowball", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hummingbird", "Charge", 5), ("Silkmoth", "Time", 5), ("Swallow", "Space", 4), ("Beetle", "Mass", 3))]
HIVES = []
