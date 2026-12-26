"""It was only meant to help somebody think.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "sincelunch"
SEED = 2971
NAME = "It Has Been Doing That Since Lunch"
DESCRIPTION = "Five great balls hang in a row, just touching, and one is pulled back and let go. It hits the next one, and the three in the middle do nothing at all, and the last one flies off as if it had been hit itself. Then it comes back and they do it again the other way. Three of these stand round the core. At one, a ball is up on the left. At one, a ball is up on the right. At the third somebody has tried it with two. You can see where they have been by the marks in the air. Nobody has got any work done. Fly along under the row, and out through the gap before it shuts."
ORIGIN = {
    "maker": "somebody with a desk and nothing on it",
    "today": "a thing that is hit here breaks, and does not pass it on",
    "needs": "five balls that are all exactly the same, and string",
}
G0 = 456.0
H = W.frame([0.42, 0.36, 0.83], [-0.20, 0.92, -0.30])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

R = 74.0
LONG = 430.0
OUT = 800.0
#          which balls are up, and which way
UP = [((0,), -1), ((4,), 1), ((0, 1), -1)]


def desk(k):
    a = math.tau * k / 3 + 0.3
    n = X * math.cos(a) + Z * math.sin(a)
    return n, Z * math.cos(a) - X * math.sin(a), Y


def bob(k, i, swing):
    n, s, u = desk(k)
    hang = n * OUT + s * (i - 2) * 2 * R + u * 265
    d = W.unit(-u * math.cos(swing) + s * math.sin(swing))
    return hang + d * LONG, hang, d


def ball_at(w, c, axis, hue, belt):
    s, f = W.tangent_pair(axis)
    m = 8
    for i in range(m):
        q = math.pi * (i + 0.5) / m
        x = (R - 4) * math.sin(q)
        n = max(5, round(math.tau * x / 30))
        for j in range(n):
            a = math.tau * (j + 0.5 * (i % 2)) / n
            o = axis * math.cos(q) + (s * math.cos(a) + f * math.sin(a)) * math.sin(q)
            w.plate(c + o * (R - 4), o, np.cross(axis, o), (math.pi * R / m * 0.88, 6, math.tau * x / n * 0.90), belt if i in (3, 4) else hue)


def cradle(w, k):
    n, s, u = desk(k)
    ups, way = UP[k]
    main, belt, mark = ((A, W.BLUE, C), (B, W.BLUE, A), (C, W.BLUE, B))[k]
    for i in range(5):
        swing = way * 0.92 if i in ups else 0.0
        c, hang, d = bob(k, i, swing)
        w.part = "ball"
        ball_at(w, c, W.unit(s * math.cos(swing) + u * math.sin(swing)), main, belt)
        w.part = "string"
        for z in (-1, 1):
            top = hang + n * z * 128
            end = c - d * R
            v = end - top
            m = 7
            for j in range(m):
                w.plate(top + v * (j + 0.5) / m, W.unit(np.cross(v, s)), v, (6, 6, np.linalg.norm(v) / m * 0.93), W.BLUE)
        if i in ups:                                              # where it has been
            w.part = "mark"
            for g in range(1, 7):
                sw = swing * (1 - g / 6.6)
                c2, _, d2 = bob(k, i, sw)
                along = W.unit(s * math.cos(sw) + u * math.sin(sw))
                y = np.cross(along, d2)
                x = R * (0.92 - 0.02 * g)
                for j in range(12):
                    a = math.tau * j / 12
                    o = d2 * math.cos(a) + y * math.sin(a)
                    if len(ups) == 2 and i == 1 and g % 2:
                        continue
                    w.plate(c2 + o * x, o, np.cross(along, o), (6, 6, math.tau * x / 12 * 0.80), mark)
    w.part = "frame"
    for z in (-1, 1):
        for j in range(11):
            w.plate(n * (OUT + z * 128) + s * (j - 5) * 86 + u * 274, u, s, (17, 17, 82), mark)
        for x in (-1, 1):
            for j in range(6):
                w.plate(n * (OUT + z * 128) + s * x * 473 + u * (222 - 84 * j), n, u, (17, 17, 80), mark)
    for i in range(9):                                            # the base
        for j in range(4):
            w.plate(n * (OUT + (j - 1.5) * 76) + s * (i - 4) * 112 - u * 262, u, s, (72, 11, 107), W.BLUE if (i + j) % 2 else mark)
    w.part = "people"
    for x in ((-250, 0.0), (210, 1.0)):
        c = n * (OUT + 60) + s * x[0] - u * 254
        person(w, c, u, W.unit(-s * math.copysign(1, x[0]) + u * 0.0), (B, C, A)[k], (C, A, B)[k], (2.5, 0.3) if x[1] else (0.3, 0.3), 0.92)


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
    ball(w, 34, 12, lambda lat, q: (W.BLUE, 0))


def build(w):
    for k in range(3):
        cradle(w, k)
    core(w)
    land.first(w, "people", "ball", "frame", "string", "mark", "core")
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


def by(k, far, x, y):
    n, s, u = desk(k)
    return n * far + s * x + u * y


SHOTS = {
    "whole": look(X * 700 + Y * 760 + Z * 200, X * 0, 98, Y),
    "left": look(by(0, 340, 60, 480), by(0, OUT, -60, -60), 100, Y),
    "right": look(by(1, 1060, 260, 90), by(1, OUT, 90, -80), 108, Y),
    "two": look(by(2, 330, 120, 480), by(2, OUT, -60, -60), 100, Y),
    "under": look(by(0, OUT + 20, 455, -190), by(0, OUT, -200, -110), 98, Y),
    "above": look(Y * 1100, X * 0, 92, X),
}
PARTS = {"nucleus": "Peel", "membrane": "Veins", "cytoplasm": ("Ring", "streams"), "sky": "Abyss"}
FLORA = [
    {"species": "AirPlant", "element": "Time", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 4), ("Beetle", "Mass", 4), ("Firefly", "Charge", 4), ("Silkmoth", "Time", 3))]
HIVES = []
