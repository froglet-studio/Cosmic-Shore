"""Three goes. No leaning.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "wrongthing"
SEED = 2693
NAME = "Every One Round the Wrong Thing"
DESCRIPTION = "It is very simple. There are prizes standing on posts all over the core, and if you get a ring over one you can take it home. There are a great many rings in the air. Three have come down over the edge of a prize and stuck, which does not count. Two have gone round the man who runs it. One has gone round another ring. And one, which somebody threw much too hard and with both eyes shut, has gone right round the core, so that is theirs now. Fly through as many rings as you can before they land."
ORIGIN = {
    "maker": "a man with a stall and very wide posts",
    "today": "rings here go round things for ever and nobody shouts",
    "needs": "rings that only just fit, and a big blue bear",
}
G0 = 456.0
H = W.frame([0.48, 0.72, -0.50], [-0.40, 0.68, 0.60])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
POSTS = [X * p[0] + Y * p[1] + Z * p[2] for p in W.fibonacci(18)]
MAN = 0


def ring(w, c, n, r, wide, hue, two=None, parts=None, flat=0.0):
    """A ring with a square edge: a band outside, a band inside and a top and a bottom."""
    s, f = W.tangent_pair(n)
    m = parts or max(14, int(math.tau * r / 34))
    for i in range(m):
        a = math.tau * (i + 0.5) / m
        q, t = s * math.cos(a) + f * math.sin(a), f * math.cos(a) - s * math.sin(a)
        tint = two if two is not None and i % 6 < 2 else hue
        w.plate(c + q * r, W.unit(q + n * flat), t, (wide, wide * 0.8, math.tau * r / m * 0.95), tint)


def prize(w, k, d, f, s, hue, two):
    """What is on the post."""
    top = d * (G0 + 158)
    P = lambda a, b, h: top + s * a + f * b + d * h
    w.part = "prize"
    if k % 4 == 0:                                               # a bear
        for o in W.fibonacci(26):
            q = s * o[0] + f * o[1] + d * o[2]
            w.plate(P(0, 0, 44) + q * 40, q, W.unit(np.cross(q, f + d * 0.2)), (27, 8, 27), hue)
        for o in W.fibonacci(18):
            q = s * o[0] + f * o[1] + d * o[2]
            w.plate(P(0, 0, 106) + q * 28, q, W.unit(np.cross(q, f + d * 0.2)), (24, 8, 24), hue)
        for z in (-1, 1):
            w.plate(P(z * 25, 0, 137), f, d, (21, 9, 21), two)
            w.plate(P(z * 46, 14, 62), s, W.unit(f + d * 0.5 + s * z * 0.4), (17, 17, 38), hue)
            w.plate(P(z * 25, 38, 14), s, W.unit(f + s * z * 0.3), (22, 20, 44), hue)
            w.plate(P(z * 11, 33, 112), f, d, (7, 6, 7), two)
        w.plate(P(0, 34, 98), f, d, (17, 9, 12), two)
    elif k % 4 == 1:                                             # a fish in a bag
        for j in range(5):
            r = (12, 34, 44, 40, 24)[j]
            for i in range(9):
                a = math.tau * (i + 0.5 * (j % 2)) / 9
                q = s * math.cos(a) + f * math.sin(a)
                if i % 3 != 0 or j in (0, 4):
                    w.plate(P(0, 0, 122 - 25 * j) + q * r, q, d, (math.tau * r / 9 * 0.86, 5, 23), W.BLUE)
        w.plate(P(0, 0, 58), f, s, (22, 10, 34), C)
        w.plate(P(-24, 0, 58), f, W.unit(d), (12, 6, 26), C)
    elif k % 4 == 2:                                             # a clock
        for i in range(16):
            a = math.tau * i / 16
            q = s * math.cos(a) + d * math.sin(a)
            w.plate(P(0, 0, 66) + q * 52, q, d * math.cos(a) - s * math.sin(a), (30, 13, 20), hue)
            if i % 4 == 0:
                w.plate(P(0, 13, 66) + q * 36, f, q, (6, 5, 13), two)
        for i in range(-2, 3):
            w.plate(P(17 * i, 0, 66), f, d, (16, 14, 2 * math.sqrt(max(100, 44 ** 2 - (17 * i) ** 2)) * 0.96), W.BLUE)
        w.plate(P(0, 15, 80), f, d, (7, 5, 30), two)
        w.plate(P(11, 15, 66), f, s, (7, 5, 24), two)
    else:                                                        # a box, and you may not ask
        for n, u in ((s, d), (f, d), (d, s)):
            for z in (-1, 1):
                for x in (-1, 0, 1):
                    w.plate(P(0, 0, 50) + n * z * 41 + np.cross(n, u) * x * 27, n, u, (25, 9, 78), two if x == 0 else hue)
        w.plate(P(0, 0, 101), W.unit(d + s * 0.3), W.unit(s - d * 0.3), (18, 8, 46), two)
        w.plate(P(0, 0, 105), W.unit(d - s * 0.3), W.unit(f), (18, 8, 46), two)


def stall(w):
    for k, d in enumerate(POSTS):
        s, f = W.tangent_pair(d)
        hue, two = (A, B, C)[k % 3], (C, A, B)[k % 3]
        if k == MAN:
            w.part = "people"
            K = 2.4
            person(w, d * (G0 - 4), d, f, B, C, (2.7, 2.7), K)
            w.part = "stuck"
            ring(w, d * (G0 + 120), W.unit(d + s * 0.12), 66, 20, C)
            ring(w, d * (G0 + 172), W.unit(d - s * 0.18 + f * 0.1), 68, 20, A)
            continue
        w.part = "post"
        for i in range(4):
            for j in range(6):
                a = math.tau * (j + 0.5 * (i % 2)) / 6
                q = s * math.cos(a) + f * math.sin(a)
                w.plate(d * (G0 + 16 + 36 * i) + q * 24, q, d, (24, 9, 34), W.BLUE if i % 2 else two)
        for j in range(8):
            a = math.tau * j / 8
            q = s * math.cos(a) + f * math.sin(a)
            w.plate(d * (G0 + 150) + q * 32, d, q, (25, 10, 40), two)
        prize(w, k, d, f, s, hue, two)
        if k in (4, 9, 15):                                      # does not count
            w.part = "stuck"
            ring(w, d * (G0 + 262) + s * 52, W.unit(d + s * 1.1), 74, 20, two)


def flying(w):
    w.part = "ring"
    n = 0
    for k, o in enumerate(W.fibonacci(44)):
        d = X * o[0] + Y * o[1] + Z * o[2]
        if abs(d @ BIG) < 0.17:
            continue
        s, f = W.tangent_pair(d)
        r = (86, 112, 74)[k % 3]
        high = 800 + 165 * math.sin(2.3 * k)
        t = W.unit(d * math.cos(1.7 * k) + s * math.sin(1.1 * k + 1) + f * math.cos(0.7 * k))
        c = d * high
        hue, two = (C, A, B)[k % 3], (A, B, C)[k % 3]
        ring(w, c, t, r, 22, hue, two)
        if n == 6:                                               # one round another
            x = W.tangent_pair(t)[0]
            ring(w, c + x * r, W.unit(np.cross(t, x) + t * 0.2), 62, 18, two)
        n += 1


BIG = W.unit(Y * 0.8 + X * 0.6)


def won(w):
    """That is theirs now."""
    w.part = "won"
    s, f = W.tangent_pair(BIG)
    n = 92
    for i in range(n):
        a = math.tau * (i + 0.5) / n
        q, t = s * math.cos(a) + f * math.sin(a), f * math.cos(a) - s * math.sin(a)
        up = BIG * (34 * math.sin(a + 1.0))
        for z, (r, u, wide) in enumerate(((742, 0, 46), (706, 27, 40), (706, -27, 40), (672, 0, 46))):
            w.plate(q * r + up + BIG * u, q if u == 0 else BIG, t, (wide, 11, math.tau * r / n * 0.95), C if i % 12 < 6 else A)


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
    ball(w, 32, 12, lambda lat, q: ((B, 2) if (int((lat + math.pi / 2) / math.pi * 32) + int(q / math.tau * 8)) % 8 == 0 else (W.BLUE, 0)))


def build(w):
    stall(w)
    won(w)
    flying(w)
    core(w)
    land.first(w, "people", "stuck", "prize", "post", "won", "ring", "core")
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


def by(k, a, b, h, th=190, fov=90):
    d = POSTS[k]
    s, f = W.tangent_pair(d)
    return look(d * (G0 + h) + f * a + s * b, d * (G0 + th), fov, d)


SHOTS = {
    "whole": look(W.unit(BIG * 0.5 + np.cross(BIG, Z)) * 1100, X * 0, 92, BIG),
    "man": by(MAN, 380, 120, 210, 150, 86),
    "bear": by(4, 350, 90, 270, 220, 84),
    "clock": by(10, 330, -80, 260, 220, 86),
    "through": look(W.unit(np.cross(BIG, Z) + BIG * 0.4) * 860, W.unit(np.cross(BIG, Z) * 0.4 + BIG * 0.5 + Z) * 760, 98, BIG),
    "won": look(np.cross(BIG, Z) * 930 + BIG * 190, np.cross(BIG, Z) * 300 + Z * 620, 94, BIG),
}
PARTS = {"nucleus": "Scaffold", "membrane": "Veins", "cytoplasm": ("Playroom", "streams"), "sky": "Barometer"}
FLORA = [
    {"species": "Allium", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Orchid", "element": "Time", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 5), ("Firefly", "Charge", 4), ("Hare", "Time", 4), ("Beetle", "Mass", 3))]
HIVES = []
