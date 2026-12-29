"""The tide is out, and everybody has been left where they were.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "nobodymove"
SEED = 2819
NAME = "Nobody Move Till It Comes Back"
DESCRIPTION = "The sea has gone out and left twelve pools behind it among the rocks, and everybody in them has to manage until it comes back. Each pool is a deep bowl with a ragged edge. In one there is a starfish that thinks it is holding everything together. In another an anemone has every arm out. There are urchins, and a ring of limpets who have not said a word, and a crab who would like it known that this is his. Somebody very small has come with a net and a red bucket. Drop into a pool and go round the inside, under the edge."
ORIGIN = {
    "maker": "the tide, going out",
    "today": "the sea here never leaves, so nobody has had to wait for it",
    "needs": "rock worn into bowls, and half a day",
}
G0 = 456.0
H = W.frame([0.66, 0.30, 0.69], [-0.40, 0.91, 0.02])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
SPOTS = [X * p[0] + Y * p[1] + Z * p[2] for p in W.fibonacci(12)]
WIDE = (150, 176, 138, 182, 156, 170, 144, 178, 160, 148, 172, 154)
KIND = ("star", "anemone", "urchins", "crab", "limpets", "star", "anemone", "crab", "urchins", "anemone", "star", "limpets")
ROCK = (B, W.BLUE, C, B, W.BLUE, A, B, A, B, C, B, C)


def bowl(w, k):
    d = SPOTS[k]
    s, f = W.tangent_pair(d)
    r = WIDE[k]
    deep = 186
    w.part = "bowl"
    rows = 6
    for i in range(rows):
        t = (i + 0.5) / rows
        x = r * (0.52 + 0.48 * math.sin(t * math.pi / 2))
        m = round(math.tau * x / 46)
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            q = s * math.cos(a) + f * math.sin(a)
            wob = 1 + 0.07 * math.sin(3 * a + k)
            rim = 16 * math.sin(3 * a + k) * t * t
            if i == rows - 1 and math.sin(3 * a + 2.1 * k) > 0.72:
                continue                                           # the low places in the edge
            w.plate(d * (G0 + deep * t + rim) + q * x * wob, W.unit(q - d * 0.75 * (1 - t)), W.unit(d + q * 0.75 * (1 - t)),
                    (math.tau * x * wob / m * 0.92, 15, deep / rows * 1.10), W.BLUE if i in (1, 5) and ROCK[k] != W.BLUE else ROCK[k])
    w.part = "water"                                               # a ring of light where the top of the water touches
    m = round(math.tau * r * 0.80 / 36)
    for j in range(m):
        a = math.tau * j / m
        q = s * math.cos(a) + f * math.sin(a)
        for i, x in enumerate((0.80, 0.62)):
            if (j + i) % (2 + i):
                w.plate(d * (G0 + deep * 0.70) + q * r * x * (1 + 0.05 * math.sin(3 * a + k)), d, f * math.cos(a) - s * math.sin(a), (10, 6, 30), A)


def star(w, k):
    d = SPOTS[k]
    s, f = W.tangent_pair(d)
    w.part = "star"
    hue = C if ROCK[k] != C else B
    for z in range(5):
        a = math.tau * z / 5 + 0.3
        for i in range(7):
            t = i / 6
            b = a + 0.28 * t * t * (1 if z % 2 else -1)
            q = s * math.cos(b) + f * math.sin(b)
            p = np.cross(d, q)
            y = 34 + 74 * t ** 2.2
            v = W.unit(q + d * 1.3 * t ** 1.2)
            for x in (-1, 1):
                w.plate(d * (G0 + y) + q * (17 + 112 * t) + p * x * (11 - 6 * t), W.unit(d - q * 1.3 * t ** 1.2 + p * x * 0.5), v, (21 - 11 * t, 12, 21), hue)
            if i in (1, 3, 5):
                w.plate(d * (G0 + y + 13) + q * (14 + 112 * t), W.unit(d - q * t), v, (8, 8, 9), A)


def anemone(w, k):
    d = SPOTS[k]
    s, f = W.tangent_pair(d)
    w.part = "anemone"
    hue = C if ROCK[k] != C else A
    for i in range(2):
        for j in range(8):
            a = math.tau * (j + 0.5 * i) / 8
            q = s * math.cos(a) + f * math.sin(a)
            w.plate(d * (G0 + 24 + 38 * i) + q * (40 - 5 * i), q, d, (28, 11, 35), B if ROCK[k] != B else W.BLUE)
    for j in range(26):
        a = 2.39996 * j
        o = 0.20 + 1.15 * math.sqrt((j + 0.5) / 26)
        q = s * math.cos(a) + f * math.sin(a)
        last = None
        for i in range(6):
            b = o * (0.55 + 0.17 * i)
            p = (d * (G0 + 84) + q * 24 * o) if last is None else last + (d * math.cos(b) + q * math.sin(b)) * 26
            if last is not None:
                v = W.unit(p - last)
                w.plate((p + last) / 2, W.tangent_pair(v)[0], v, (11 - i, 11 - i, 23), hue if i < 5 else A if hue != A else W.BLUE)
            last = p


def urchins(w, k):
    d = SPOTS[k]
    s, f = W.tangent_pair(d)
    w.part = "urchin"
    for z in range(3):
        a = math.tau * z / 3 + 0.5
        c = d * (G0 + 62) + (s * math.cos(a) + f * math.sin(a)) * 64
        for o in W.fibonacci(46):
            v = s * o[0] + f * o[1] + d * o[2]
            if v @ d < -0.55:
                continue
            w.plate(c + v * 46, W.tangent_pair(v)[0], v, (7, 7, 46), (A, C, B)[z] if (A, C, B)[z] != ROCK[k] else W.BLUE)
            w.plate(c + v * 19, v, W.tangent_pair(v)[1], (13, 6, 13), B if ROCK[k] != B else A)


def limpets(w, k):
    """On the wall of the bowl, in a ring, facing in."""
    d = SPOTS[k]
    s, f = W.tangent_pair(d)
    w.part = "limpet"
    for z in range(9):
        a = math.tau * z / 9
        q = s * math.cos(a) + f * math.sin(a)
        c = d * (G0 + 88 + 26 * (z % 2)) + q * WIDE[k] * 0.76
        n = W.unit(-q + d * 0.35)
        g, h = W.tangent_pair(n)
        for j in range(6):
            b = math.tau * j / 6
            e = g * math.cos(b) + h * math.sin(b)
            w.plate(c + e * 25 + n * 14, W.unit(e + n * 0.8), W.unit(n - e * 0.8), (17, 6, 32), A if ROCK[k] != A else C)
        w.plate(c + n * 36, n, g, (15, 9, 15), C if ROCK[k] != C else B)


def crab(w, k):
    """His."""
    d = SPOTS[k]
    s, f = W.tangent_pair(d)
    w.part = "crab"
    c = d * (G0 + 96)
    for i in range(5):
        q = (i - 2) / 2
        for x in (-1, 0, 1):
            w.plate(c + s * q * 58 + f * x * 26 * (1 - 0.25 * q * q) + d * (18 - 11 * q * q - 7 * x * x), W.unit(d + s * q * 0.6 + f * x * 0.5), f, (27, 14, 25), C)
    for z in (-1, 1):
        for i in range(4):
            g = W.unit(s * z + f * (0.62 * i - 1.25))
            w.plate(c + g * 78 - d * 4, d, g, (10, 10, 46), C)
            w.plate(c + g * 112 - d * 32, np.cross(d, g), W.unit(g * 0.45 - d), (9, 9, 56), B if ROCK[k] != B else A)
        g = W.unit(s * z * 0.75 + f)
        w.plate(c + g * 74 + d * 10, d, g, (14, 14, 48), C)
        e = c + g * 106 + d * 34
        w.plate(e, np.cross(d, g), W.unit(d + g * 0.3), (16, 18, 40), C)
        for x in (-1, 1):
            w.plate(e + d * 46 + g * x * 15, np.cross(d, g), W.unit(d + g * x * (0.45 if d @ d else 0)), (13, 15, 48), C if x > 0 else A)
        w.plate(c + f * 36 + s * z * 16 + d * 34, f, d, (7, 7, 28), W.BLUE)
        w.plate(c + f * 38 + s * z * 16 + d * 54, f, d, (15, 13, 15), W.BLUE)


def child(w):
    w.part = "people"
    d = W.unit(SPOTS[3] + SPOTS[KIDS] * 0.72)
    f = W.unit(SPOTS[3] - d * (SPOTS[3] @ d))
    s = np.cross(d, f)
    person(w, d * (G0 - 4), d, f, C, A, (1.9, 0.25), 1.35)
    w.part = "net"
    p = d * (G0 + 104) + f * 52 + s * 38
    v = W.unit(d * 0.75 + f)
    w.plate(p + v * 40, s, v, (7, 7, 128), W.BLUE)
    c = p + v * 136
    for j in range(10):
        a = math.tau * j / 10
        e = v * math.cos(a) + s * math.sin(a)
        w.plate(c + e * 34, np.cross(v, s), v * -math.sin(a) + s * math.cos(a), (7, 7, 20), C)
        w.plate(c + e * 22 - np.cross(s, v) * 26, e, np.cross(s, v), (12, 5, 38), W.BLUE)
    w.part = "bucket"
    b = d * (G0 + 22) - s * 78
    for j in range(8):
        a = math.tau * j / 8
        e = f * math.cos(a) + s * math.sin(a)
        w.plate(b + e * 27 + d * 6, W.unit(e - d * 0.2), W.unit(d + e * 0.2), (20, 8, 44), C)
    for j in range(5):
        a = math.pi * (j + 0.5) / 5
        w.plate(b + d * (30 + 34 * math.sin(a)) + s * 30 * math.cos(a), f, W.unit(-s * math.sin(a) + d * math.cos(a)), (6, 6, 20), W.BLUE)


KIDS = max((k for k in range(12) if k != 3), key=lambda k: SPOTS[k] @ SPOTS[3])


def sand(w):
    """Ripples, and shells along the line the sea got to."""
    w.part = "ripple"
    for i in range(23):
        lat = -1.30 + 2.60 * i / 22
        n = max(6, round(math.tau * 462 * math.cos(lat) / 58))
        for j in range(n):
            a = math.tau * (j + 0.5 * (i % 2)) / n
            e = lat + 0.05 * math.sin(4 * a + i)
            d = (X * math.cos(a) + Z * math.sin(a)) * math.cos(e) + Y * math.sin(e)
            if max(d @ p for p in SPOTS) > 0.952:
                continue
            w.plate(d * (G0 + 7), d, W.unit(np.cross(Y, d)), (12, 8, 48), C if (i + j) % 4 == 0 else W.BLUE)


def pools(w):
    for k, kind in enumerate(KIND):
        bowl(w, k)
        {"star": star, "anemone": anemone, "urchins": urchins, "limpets": limpets, "crab": crab}[kind](w, k)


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
    child(w)
    pools(w)
    sand(w)
    core(w)
    land.first(w, "people", "net", "bucket", "crab", "star", "anemone", "urchin", "limpet", "bowl", "water", "ripple", "core")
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


def into(k, a, h, x, th=60, fov=96):
    d = SPOTS[k]
    s, f = W.tangent_pair(d)
    e = s * math.cos(a) + f * math.sin(a)
    return look(d * (G0 + h) + e * x, d * (G0 + th), fov, d)


SHOTS = {
    "whole": look(W.unit(SPOTS[3] + W.tangent_pair(SPOTS[3])[0] * 0.5) * 1090, X * 0, 92, Y),
    "crab": into(3, 1.6, 330, 190, 80, 90),
    "star": into(0, 0.4, 340, 130, 40, 92),
    "anemone": into(1, 2.0, 300, 220, 110, 92),
    "child": look(W.unit(SPOTS[3] + SPOTS[KIDS]) * 700 + np.cross(SPOTS[3], SPOTS[KIDS]) * 330, W.unit(SPOTS[3] + SPOTS[KIDS] * 0.72) * 570, 92, W.unit(SPOTS[3] + SPOTS[KIDS])),
    "inside": into(4, 0.7, 112, 40, 150, 104),
}
PARTS = {"nucleus": "Chairs", "membrane": "Kelp", "cytoplasm": ("Gull", "layers"), "sky": "Inthecurl"}
FLORA = [
    {"species": "Bladderwrack", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.35},
    {"species": "SeaHolly", "element": "Space", "count": 3, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "TubeWorm", "element": "Mass", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Spoonbill", "Time", 3), ("Beetle", "Mass", 4), ("Firefly", "Charge", 4), ("Swallow", "Space", 5))]
HIVES = []
