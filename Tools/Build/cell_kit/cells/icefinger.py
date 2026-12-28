"""It is coming down about as fast as the hand of a clock, so there is time.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "icefinger"
SEED = 3011
NAME = "The Starfish Has Plenty of Time"
DESCRIPTION = "Under the ice, at the bottom of the world, there is a cold that is heavier than water. It drips out of the roof and it sinks, and whatever it touches on the way freezes round it, so it comes down inside a long pipe of ice that it is making for itself as it goes. A finger, they call it. Eleven of them hang from the roof here, and some have got to the bottom. Where one gets to the bottom it does not stop. It runs along the floor, and the floor goes white behind it. There are starfish. They have been told, and they are leaving, as fast as a starfish can. Fly up between the fingers, and up the inside of a big one."
ORIGIN = {
    "maker": "salt, squeezed out of the sea as it freezes",
    "today": "the wall and the core here never reach for one another",
    "needs": "a cold that is heavier than what it is in, and a floor with something on it",
}
G0 = 456.0
H = W.frame([0.24, 0.50, 0.83], [-0.34, 0.86, -0.38])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

#        where, how far down it has got (0 roof to 1 floor), how wide at the roof
FINGERS = [((0.20, 0.25), 1.0, 98), ((1.10, -0.30), 1.0, 84), ((1.75, 0.42), 0.62, 70), ((2.55, 0.02), 1.0, 104), ((3.20, -0.50), 0.45, 62), ((3.75, 0.45), 1.0, 86), ((4.50, -0.15), 0.72, 92), ((5.25, 0.35), 0.36, 58), ((5.65, -0.45), 1.0, 78), ((0.90, 1.05), 0.55, 74), ((3.9, -1.15), 1.0, 90)]
ROOF = 1085.0


def on(a, e):
    return (X * math.cos(a) + Z * math.sin(a)) * math.cos(e) + Y * math.sin(e)


def axis(k, t):
    """Down the middle of a finger, 0 at the roof."""
    (a, e), _, _ = FINGERS[k]
    d = on(a, e)
    s, f = W.tangent_pair(d)
    r = ROOF - (ROOF - G0 - 12) * t
    b = 5.0 * t + 1.7 * k
    return d * r + (s * math.cos(b) + f * math.sin(b)) * 30 * t * (1.2 - t)


def finger(w, k):
    (a, e), far, wide = FINGERS[k]
    d = on(a, e)
    s, f = W.tangent_pair(d)
    rows = max(5, round(far * 17))
    w.part = "finger"
    for i in range(rows):
        t = far * (i + 0.5) / rows
        g = i / rows
        c = axis(k, t)
        x = wide * (1.30 * math.exp(-9 * t) + 0.92 - 0.50 * t) * (1 - 0.86 * g ** 5 if far < 1 else 1.0)
        x *= 1 + 0.10 * math.sin(2.4 * i + k)
        n = max(5, round(math.tau * x / 40))
        for j in range(n):
            y = math.tau * (j + 0.5 * (i % 2)) / n + 0.16 * i
            o = s * math.cos(y) + f * math.sin(y)
            if i in (rows // 2, rows // 2 + 1) and j < 2 and wide > 80:       # a window, for flying in
                continue
            hue = W.BLUE if (j + i) % 5 == 0 or (i // 2) % 2 else A
            w.plate(c + o * x, W.unit(o - d * 0.24), W.unit(d + np.cross(d, o) * 0.5), (math.tau * x / n * 0.88, 9, (ROOF - G0) * far / rows * 0.98), hue)
        if i % 2 and i > 1:                                       # flakes that stand off it like feathers
            for j in range(3):
                y = math.tau * j / 3 + 0.9 * i
                o = s * math.cos(y) + f * math.sin(y)
                w.plate(c + o * (x + 27) - d * 8, np.cross(d, o), W.unit(o - d * 0.8), (23, 7, 46), C)
    if far < 1:                                                   # the drip that is doing it
        w.part = "drip"
        for i in range(6):
            p = axis(k, min(0.98, far + 0.02 + 0.045 * i))
            if np.linalg.norm(p) > G0 + 40:
                w.plate(p, s, d, (16 - 2 * i, 16 - 2 * i, 22), C)


def white(w):
    """Where one has got down, the floor has gone, in long fingers of its own."""
    w.part = "white"
    for k, ((a, e), far, wide) in enumerate(FINGERS):
        if far < 1:
            continue
        d = on(a, e)
        s, f = W.tangent_pair(d)
        for j in range(9):
            y = math.tau * j / 9 + 0.4 * k
            long = 5 + (j * 5 + k * 3) % 4
            for i in range(long):
                q = y + 0.24 * math.sin(1.1 * i + j)
                o = s * math.cos(q) + f * math.sin(q)
                r = 78 + 36 * i
                p = W.unit(d * G0 + o * r)
                w.plate(p * (G0 + 17), W.unit(p + np.cross(p, o) * 0.2 * (-1) ** i), W.unit(o - p * (o @ p)), (54 * (1 - 0.75 * i / long) + 6, 10, 35), A if i % 3 else W.BLUE)
                if i % 2 and i < long - 1:
                    z = np.cross(p, o)
                    for g in (-1, 1):
                        w.plate(p * (G0 + 15) + z * g * 31, p, W.unit(z * g + o * 0.7), (11, 8, 30), W.BLUE)


def star(w, a, e, turn, size, hue, stiff):
    d = on(a, e)
    s, f = W.tangent_pair(d)
    c = d * (G0 + 24)
    w.part = "star"
    for j in range(5):
        for i in range(4):
            y = math.tau * j / 5 + turn + (0.0 if stiff else 0.13 * i * math.sin(2 * j + turn * 5))
            o = s * math.cos(y) + f * math.sin(y)
            r = size * (0.30 + 0.27 * i)
            w.plate(c + o * r + d * (10 - 4 * i), W.unit(d + o * 0.22), o, (size * (0.36 - 0.07 * i), 11, size * 0.25), hue)
            if i < 3:
                w.plate(c + o * r + d * (19 - 4 * i), d, o, (size * 0.10, 8, size * 0.15), W.BLUE if hue != W.BLUE else A)
    w.plate(c + d * 13, d, s, (size * 0.36, 12, size * 0.36), hue)


def stars(w):
    for k in range(26):
        a, e = 2.39996 * k + 0.7, math.asin(max(-0.95, min(0.95, 0.88 - 1.76 * (k + 0.5) / 26)))
        d = on(a, e)
        near = max((d @ on(*q[0]), i) for i, q in enumerate(FINGERS) if q[1] == 1.0)
        if near[0] > 0.93:
            continue
        caught = near[0] > 0.86
        star(w, a, e, 1.3 * k, 74 + 26 * ((k * 0.618) % 1), W.BLUE if caught else C, caught)


def roof(w):
    w.part = "roof"
    for k, ((a, e), far, wide) in enumerate(FINGERS):
        d = on(a, e)
        s, f = W.tangent_pair(d)
        for i in range(3):
            r = wide * 1.5 + 44 + 58 * i
            n = max(8, round(math.tau * r / 66))
            for j in range(n):
                y = math.tau * (j + 0.5 * (i % 2)) / n
                o = s * math.cos(y) + f * math.sin(y)
                p = W.unit(d * ROOF + o * r)
                w.plate(p * (ROOF + 14 + 8 * math.sin(3 * j + i)), W.unit(p + o * 0.2 * math.sin(2 * j)), W.unit(np.cross(p, o)), (54, 10, math.tau * r / n * 0.90), C if (i + j) % 4 == 0 else W.BLUE)


def floor(w):
    w.part = "core"
    m = 22
    for i in range(m):
        e = math.pi * (i + 0.5) / m - math.pi / 2
        n = max(6, round(math.tau * G0 * math.cos(e) / 66))
        for j in range(n):
            d = on(math.tau * (j + 0.5 * (i % 2)) / n, e)
            t = W.unit(np.cross(Y, d))
            b = math.sin(6 * d[0] + 2.0) * math.sin(7 * d[1]) * math.sin(5 * d[2] + 1.0)
            w.plate(d * (G0 - 12), d, t, (math.pi * G0 / m * 0.90, 9, math.tau * G0 * math.cos(e) / n * 0.90), B if b > 0.16 else W.BLUE)


def beds(w, r):
    """Room for plants, all over the core."""
    for i, d in enumerate(W.fibonacci(90)):
        d = np.asarray(d, float)
        w.sow(d * r, d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def build(w):
    for k in range(len(FINGERS)):
        finger(w, k)
    white(w)
    stars(w)
    roof(w)
    floor(w)
    land.first(w, "finger", "drip", "star", "white", "roof", "core")
    beds(w, G0 + 6)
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


def beside(k, t, back, side):
    d = on(*FINGERS[k][0])
    s, f = W.tangent_pair(d)
    return axis(k, t) + f * back + s * side, axis(k, t), d


def by(k, t, back, side, to, fov=96):
    p, c, d = beside(k, t, back, side)
    return look(p, axis(k, to), fov, d)


SHOTS = {
    "whole": look(on(0.65, 0.05) * 1010, X * 0, 100, Y),
    "down": by(0, 0.62, 330, 60, 0.85),
    "reaching": by(6, 0.55, 310, 90, 0.72),
    "between": look(on(2.15, -0.1) * 760, on(2.9, 0.0) * 740, 104, on(2.5, 0)),
    "inside": look(axis(3, 0.90), axis(3, 0.2), 100, Y),
    "stars": by(8, 0.78, 270, -170, 0.98, 98),
}
PARTS = {"nucleus": "Icebloom", "membrane": "Cuckooclock", "cytoplasm": ("Thaw", "streams"), "sky": "Notthefishone"}
FLORA = [
    {"species": "SeaPen", "element": "Space", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.35},
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
    {"species": "TubeWorm", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ray", "Mass", 4), ("Silkmoth", "Time", 3), ("Firefly", "Charge", 4), ("Swallow", "Space", 3))]
HIVES = []
