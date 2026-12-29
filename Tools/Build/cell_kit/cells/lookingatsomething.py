"""They were here before the bus.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "lookingatsomething"
SEED = 3119
NAME = "They Are All Looking at Something"
DESCRIPTION = "There are eleven of them, and they are three hundred feet high, and they are all heads. They have long noses and long ears and no opinion. Some have a red hat. They all look the same way, over the top of you, at something that you cannot see, and if you turn round to look there is nothing there, and when you turn back you are not completely sure that they have not moved. One never got up. It is still lying on its back in the quarry, where somebody was called in to dinner. One is being walked along by thirty people with ropes, a corner at a time. Fly along the row at the height of their eyes."
ORIGIN = {
    "maker": "people with a great deal of stone, and something on their minds",
    "today": "big things here have grown, and none of them has a face",
    "needs": "soft rock, long ropes, and a reason",
}
G0 = 456.0
H = W.frame([0.24, 0.42, 0.88], [-0.22, 0.90, -0.37])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

#        how high, how wide, how far the front stands out, how far the back
FORM = [(0.00, 0.66, 0.50, 0.55), (0.10, 0.62, 0.52, 0.55), (0.19, 0.64, 0.64, 0.52), (0.27, 0.70, 0.70, 0.52), (0.35, 0.74, 0.60, 0.52), (0.43, 0.78, 0.56, 0.52), (0.52, 0.80, 0.52, 0.52), (0.61, 0.82, 0.44, 0.52), (0.69, 0.84, 0.44, 0.52), (0.76, 0.86, 0.66, 0.52), (0.84, 0.82, 0.62, 0.52), (0.92, 0.76, 0.56, 0.50), (1.00, 0.68, 0.48, 0.46)]


def head(w, c, u, f, tall, hue, hat):
    s = np.cross(u, f)
    k = tall * 0.34
    P = lambda x, y, z: c + s * x + f * y + u * z
    w.part = "stone"
    for i in range(len(FORM) - 1):
        (h0, a0, b0, c0), (h1, a1, b1, c1) = FORM[i], FORM[i + 1]
        h, a, b, e = (h0 + h1) / 2, (a0 + a1) / 2 * k, (b0 + b1) / 2 * k, (c0 + c1) / 2 * k
        rise = (h1 - h0) * tall
        tip = (b1 - b0) * k / rise
        
        for j in range(4):                                        # the face
            x = (j - 1.5) * a * 0.46
            dent = 26 * tall / 320 if i in (6, 7) else 0
            w.plate(P(x, b - 0.10 * k * abs(j - 1.5) - dent, h * tall), W.unit(f - u * tip + s * (j - 1.5) * 0.22), u, (a * 0.44, 11, rise * 0.95 * math.sqrt(1 + tip * tip)), (C if i in (6, 7) and j in (0, 3) else W.BLUE if i in (8, 9) else hue))
        for z in (-1, 1):
            for j in range(2):
                y = (b + e) * (j - 0.5) * 0.46 + (b - e) / 2 - 0.06 * k
                w.plate(P(z * a * 0.98, y, h * tall), s * z, u, ((b + e) * 0.43, 11, rise * 0.94), hue)
        for j in range(2):
            w.plate(P((j - 0.5) * a * 0.92, -e, h * tall), -f, u, (a * 0.88, 11, rise * 0.94), hue)
    w.part = "nose"
    for i in range(5):
        h = (0.72, 0.65, 0.58, 0.51, 0.445)[i]
        out = (0.60, 0.66, 0.74, 0.84, 0.92)[i] * k
        x = (0.15, 0.17, 0.20, 0.24, 0.33)[i] * k
        w.plate(P(0, out, h * tall), W.unit(f + u * 0.24), u, (x * 2, 13, tall * 0.072), W.BLUE)
        for z in (-1, 1):
            w.plate(P(z * x * 1.05, out - 0.13 * k, h * tall), s * z, u, (0.24 * k, 9, tall * 0.070), W.BLUE)
    for z in (-1, 1):                                             # ears, all the way down
        for i in range(5):
            w.plate(P(z * 0.93 * k, -0.02 * k, (0.76 - 0.085 * i) * tall), W.unit(s * z + f * 0.2), u, (0.30 * k * (0.8 if i in (1, 2) else 1.0), 13, tall * 0.080), C if i > 2 else hue)
    w.part = "mouth"
    for i, h in enumerate((0.325, 0.275)):
        for j in range(2):
            w.plate(P((j - 0.5) * 0.48 * k, 0.74 * k, h * tall), W.unit(f + u * (0.5 if i else -0.4)), s, (tall * 0.032, 12, 0.46 * k), C)
    w.part = "stone"
    for i in range(3):
        for j in range(3):
            w.plate(P((i - 1) * 0.42 * k, (j - 1) * 0.31 * k, tall + 5), u, f, (0.40 * k, 10, 0.29 * k), hue)
    if hat:
        w.part = "hat"
        for i in range(3):
            for j in range(12):
                a = math.tau * (j + 0.5 * (i % 2)) / 12
                o = s * math.cos(a) + f * math.sin(a) * 0.86
                r = (0.70, 0.74, 0.52)[i] * k
                w.plate(c + u * (tall + 24 + 34 * i) + o * r, W.unit(o + u * (0.9 if i == 2 else 0)), np.cross(u, o), (33 if i < 2 else 44, 10, math.tau * r / 12 * 0.95), C)


ROW = [(-1.05, 300, 0), (-0.66, 345, 1), (-0.27, 385, 1), (0.12, 330, 0), (0.50, 372, 1), (0.90, 300, 0)]


def on(a, e):
    return (X * math.cos(a) + Z * math.sin(a)) * math.cos(e) + Y * math.sin(e)


def row(w):
    for i, (a, tall, hat) in enumerate(ROW):
        d = on(a, 0.12)
        f = W.unit(Y - d * (Y @ d))
        head(w, d * (G0 + 14), d, f, tall, A if i % 2 == 0 else B, hat)
        w.part = "plinth"
        s = np.cross(d, f)
        for j in range(3):
            for g in range(3):
                w.plate(d * (G0 + 8) + s * (j - 1) * 82 + f * (g - 1) * 74, d, f, (78, 12, 70), C if (j + g) % 2 else W.BLUE)
    for i, (a, e, tall) in enumerate(((1.75, 0.35, 250), (4.35, 0.42, 280), (2.35, -0.75, 235), (5.05, -0.55, 290))):
        d = on(a, e)
        f = W.unit(Y - d * (Y @ d))
        u = W.unit(d + np.cross(d, f) * (0.22, -0.16, 0.10, -0.26)[i])
        f = W.unit(f - u * (f @ u))
        head(w, d * (G0 - 6), u, f, tall, (A, B, A, B)[i], i > 0)


def lying(w):
    d = on(3.15, 0.0)
    f = W.unit(np.cross(d, Y))
    u = W.unit(Y * 0.96 + f * 0.28)
    head(w, d * (G0 + 105) - u * 165, u, d, 340, B, 0)
    w.part = "chip"
    s = np.cross(d, u)
    for i in range(30):
        a = 2.39996 * i
        r = 205 + 34 * math.sin(2 * i)
        p = W.unit(d * G0 + (s * math.cos(a) + u * math.sin(a) * 1.15) * r)
        g = W.unit(np.cross(p, s) + s * math.sin(i))
        w.plate(p * (G0 + 14 + 8 * (i % 3)), W.unit(p + g * 0.4), g, (26, 13, 34), B if i % 3 else A)
    w.part = "people"                                             # and his dinner is on the nose
    c = d * (G0 + 14) + s * 188
    person(w, c, W.unit(c), W.unit(-s - W.unit(c) * (-s @ W.unit(c))), C, B, (2.6, 0.3), 1.0)


def walked(w):
    """A corner at a time, and everybody has to pull together, and they have not."""
    d = on(4.72, -0.02)
    f = W.unit(np.cross(d, Y))
    s = np.cross(d, f)
    u = W.unit(d + s * 0.16)
    tall = 330
    head(w, d * (G0 + 12), u, W.unit(f - u * (f @ u)), tall, A, 0)
    for z in (-1, 1):
        for g in range(2):
            top = d * (G0 + 12) + u * tall * 0.80 + s * z * 95
            end = W.unit(d * G0 + s * z * (330 + 50 * g) + f * (120 - 210 * g)) * (G0 + 62)
            v = end - top
            w.part = "rope"
            for i in range(8):
                w.plate(top + v * (i + 0.5) / 8, W.unit(np.cross(v, d)), v, (8, 8, np.linalg.norm(v) / 8 * 0.93), C)
            for i in range(4):
                p = W.unit(end + v * (-0.02 + 0.13 * i))
                back = W.unit(v - p * (v @ p))
                w.part = "people"
                person(w, p * (G0 + 2), W.unit(p + back * 0.35), -back, (B, C, W.BLUE, A)[i], (C, A, B, C)[i], (1.5, 1.5), 0.95)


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
    row(w)
    lying(w)
    walked(w)
    core(w)
    land.first(w, "people", "nose", "mouth", "hat", "stone", "rope", "plinth", "chip", "core")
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


def eye(a, r, e=0.12, back=0.0):
    d = on(a, e)
    return d * r + W.unit(Y - d * (Y @ d)) * back


SHOTS = {
    "whole": look(on(-0.05, 0.85) * 1130, on(-0.05, 0.1) * 330, 88, X),
    "row": look(eye(-1.42, 800, back=330), eye(-0.1, 660, back=60), 94, on(-0.9, 0.1)),
    "face": look(eye(-0.20, 700, back=440), eye(-0.27, 670), 84, on(-0.27, 0.1)),
    "lying": look(on(3.15, 0.0) * 830 + np.cross(on(3.15, 0), Y) * 320 - Y * 120, on(3.15, 0) * 560, 92, on(3.15, 0)),
    "walked": look(on(4.72, 0) * 720 + np.cross(on(4.72, 0), Y) * 480, on(4.72, 0) * 600, 96, on(4.72, 0)),
    "behind": look(eye(0.35, 900, back=-430), eye(0.3, 620), 96, on(0.3, 0.1)),
}
PARTS = {"nucleus": "Iris", "membrane": "Score", "cytoplasm": ("Drought", "streams"), "sky": "Leadlight"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.35},
    {"species": "SeaHolly", "element": "Charge", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 5), ("Ram", "Mass", 4), ("Hare", "Time", 3), ("Firefly", "Charge", 3))]
HIVES = []
