"""A small ice moon with a sea inside it, coming out through four long cracks.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "warmunderneath"
SEED = 3131
NAME = "It Is Quite Warm Underneath"
DESCRIPTION = "This is a very small moon and it is frozen as hard as iron. But something big goes round with it, and squeezes it, and lets go, and squeezes it, and that keeps the inside warm. There is a whole sea in there with a lid of ice on. At one end the lid has four long cracks in it, and the sea comes out of them in curtains, straight up, and freezes on the way, and falls back as snow so fine that you can not feel it. Fly up inside a curtain. Somebody has sent a little machine to have a taste and see if anybody is in."
ORIGIN = {
    "maker": "a neighbour a thousand times its size, pulling",
    "today": "what is frozen here is frozen all through",
    "needs": "a squeeze that never stops",
}
G0 = 456.0
H = W.frame([0.20, 0.36, 0.91], [-0.12, 0.93, -0.35])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS



def crack(k, t):
    """Four long tears side by side, a little crooked, over the top of the moon. t runs -1 to 1."""
    x = (k - 1.5) * 0.36 + 0.05 * math.sin(4 * t + 2 * k) + 0.03 * math.sin(9 * t + k)
    z = t * (0.86, 1.05, 1.0, 0.80)[k] + 0.06 * k
    return W.unit(Y + X * math.tan(x) + Z * math.tan(z * 0.8))


def curtain(w, k):
    """A wall of spray over the whole length, higher in the middle, folded like cloth and leaning outward."""
    m = 34
    hue = (A, B, A, B)[k]
    for i in range(m):
        t = 2 * (i + 0.5) / m - 1
        d = crack(k, t)
        e = crack(k, t + 0.02) - crack(k, t - 0.02)
        e = W.unit(e)
        s = np.cross(d, e)
        top = (430, 610, 590, 400)[k] * (1 - 0.55 * t * t) * (0.80 + 0.20 * math.sin(5.1 * t + 2 * k))
        n = max(4, round(top / 62))
        for g in range(n):
            y = (g + 0.5) / n
            fold = 30 * y * math.sin(9 * t + 3.2 * y + k)
            lean = ((k - 1.5) * 0.34 * y ** 1.6) * top * 0.9
            c = d * (G0 + 4 + top * y) + s * fold - s * 0 + X * lean
            v = W.unit(d * top + X * (k - 1.5) * 0.34 * 1.6 * y ** 0.6 * top * 0.9)
            w.part = "curtain"
            wide = G0 * np.linalg.norm(crack(k, t + 1 / m) - crack(k, t - 1 / m)) * (1 + 0.8 * y)
            if (i + 2 * g) % 5 == 0 and g > 1:
                continue
            if y > 0.62 and (i + g) % 2:
                continue
            w.plate(c, W.unit(np.cross(v, e)), v, (wide * (0.90 - 0.45 * y), 7, top / n * 0.9), hue if y < 0.72 else W.BLUE)
        if i % 3 == 1:                                            # and the hard jets inside it
            w.part = "jet"
            for g in range(9):
                y = (g + 0.5) / 9
                p = d * (G0 + 6 + (top + 60) * y) + X * ((k - 1.5) * 0.34 * y ** 1.6) * top * 0.9
                if np.linalg.norm(p) < 1105:
                    w.plate(p, s, d, (17 - 9 * y, 17 - 9 * y, (top + 60) / 9 * 0.8), C)
    w.part = "lip"                                                # warm edges, raised a little on each side
    for i in range(44):
        t = (2 * (i + 0.5) / 44 - 1) * 1.04
        d, e = crack(k, t), W.unit(crack(k, t + 0.02) - crack(k, t - 0.02))
        s = np.cross(d, e)
        for z in (-1, 1):
            w.plate(d * (G0 + 14) + s * z * 27, W.unit(d + s * z * 0.6), e, (30, 17, 31), C if i % 4 else W.BLUE)


def snow(w):
    """It comes down all round in one enormous thin ring."""
    w.part = "snow"
    for i in range(420):
        q = 2.39996 * i
        r = 760 + 320 * ((i * 0.618) % 1)
        y = -250 + 34 * math.sin(3 * q) + 26 * math.sin(1.7 * i)
        p = (X * math.cos(q) + Z * math.sin(q)) * r + Y * y
        t = np.cross(Y, W.unit(p))
        w.plate(p, W.unit(Y + t * math.sin(i)), t, (13 + 5 * (i % 3), 6, 26 + 6 * (i % 4)), (W.BLUE, A, B, W.BLUE)[i % 4])


def visitor(w):
    """The little machine, going through at the height of a man on a ladder with its tongue out."""
    c = crack(1, 0.15) * 800 + X * 60
    u = W.unit(c)
    f = W.unit(np.cross(u, X))
    s = np.cross(u, f)
    P = lambda x, y, z: c + s * x + f * y + u * z
    w.part = "visitor"
    for i in range(3):
        for j in range(8):
            a = math.tau * j / 8
            o = s * math.cos(a) + f * math.sin(a)
            w.plate(P(0, 0, (i - 1) * 27) + o * 34, o, u, (26, 9, 25), C if i != 1 else W.BLUE)
    for i, r in enumerate((12, 34, 58, 82)):
        m = (4, 8, 13, 18)[i]
        for j in range(m):
            a = math.tau * j / m
            o = s * math.cos(a) + f * math.sin(a)
            w.plate(P(0, 0, 52 + 4 * i * i) + o * r, W.unit(u - o * 0.2 * i), np.cross(u, o), (23, 6, math.tau * r / m * 0.92), C if i % 2 else B)
    w.plate(P(0, 0, 108), s, u, (6, 6, 62), W.BLUE)
    for z in (-1, 1):
        for g in range(4):
            w.plate(P(z * (58 + 40 * g), 0, 0), f, s, (54, 6, 36), B if g % 2 else W.BLUE)
    for g in range(5):                                            # its tongue
        w.plate(P(0, 44 + 22 * g, -18 - 3 * g * g), s, f - u * 0.25 * g, (15, 6, 22), C)


def cast(w):
    w.part = "people"                                             # somebody is in
    for i in range(12):
        k = i % 4
        d = crack(k, -0.75 + 0.5 * (i // 4) + 0.1 * k)
        e = W.unit(np.cross(d, crack(k, 0.9) - crack(k, -0.9)))
        p = W.unit(d * G0 + e * 74 * (1 if i % 2 else -1))
        f = W.unit(d - p * (d @ p))
        person(w, p * (G0 + 2), p, f, (B, C, A)[i % 3], (C, A, B)[i % 3], ((1.4, 1.4), (2.7, 0.3), (0.3, 0.3))[i % 3], 1.05)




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


def beds(w, r):
    """Room for plants, all over the core."""
    for i, d in enumerate(W.fibonacci(90)):
        d = np.asarray(d, float)
        w.sow(d * r, d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def core(w):
    """Smooth new ice at the warm end, and old craters at the other, with long blue scratches between."""
    pits = [(W.unit(np.asarray(d, float) - Y * 0.9), 0.10 + 0.10 * ((i * 0.618) % 1)) for i, d in enumerate(W.fibonacci(17)) if np.asarray(d, float) @ Y < 0.35]

    def hue(lat, q):
        d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
        for p, r in pits:
            a = math.acos(np.clip(d @ p, -1, 1))
            if a < r + 0.05:
                return (B if a > r - 0.03 else W.BLUE), (10 if a > r - 0.03 else -8)
        if abs(math.sin(2.5 * q + 2.2 * math.sin(2 * lat))) < 0.10 and lat < 0.7:
            return A, 0
        return W.BLUE, 0
    ball(w, 38, 12, hue)


def build(w):
    cast(w)
    visitor(w)
    for k in range(4):
        curtain(w, k)
    snow(w)
    core(w)
    land.first(w, "visitor", "people", "jet", "lip", "curtain", "snow", "core")
    beds(w, G0 - 4)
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
    "whole": look(Z * 1090 + Y * 190 + X * 200, Y * 230, 112, Y),
    "between": look(crack(1, -0.95) * 640 + X * 50, crack(2, 0.5) * 760, 106, Y),
    "visitor": look(crack(1, 0.15) * 900 + X * 200 + Z * 190, crack(1, 0.15) * 800 + X * 60, 88, Y),
    "above": look(Y * 1095 + X * 120, Y * 480, 106, Z),
    "ring": look(-X * 1090 - Y * 130, Y * 60, 108, Y),
    "end": look(Z * 720 + Y * 640, crack(1, 0.0) * 720, 104, Y),
}
PARTS = {"nucleus": "Countdown", "membrane": "Fishofthedayagain", "cytoplasm": ("Overhead", "streams"), "sky": "Backintheday"}
FLORA = [
    {"species": "SeaPen", "element": "Space", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.28},
    {"species": "TubeWorm", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.28},
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.28},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ray", "Mass", 3), ("Firefly", "Charge", 4), ("Dragonfly", "Time", 4), ("Swallow", "Space", 4))]
HIVES = []
