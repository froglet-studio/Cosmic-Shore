"""You go and see to the one at the back.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "theoneattheback"
SEED = 2593
NAME = "The One at the Back Is Slowing Down"
DESCRIPTION = "Twenty-two plates are spinning on twenty-two poles, all over the core, and two people are trying to be everywhere. A plate that has just been seen to stands flat on the top of its pole. One that has been left for a while leans, and goes round in a wider and wider wobble. You can see at once which is next. One has already gone, and it is in pieces. Another is on its way down and somebody has both arms out for it. Fly between the poles, under the plates, and count how many you would save."
ORIGIN = {
    "maker": "a variety act, second on the bill",
    "today": "everything here spins, and nothing has ever dropped",
    "needs": "poles, plates, and running shoes",
}
G0 = 456.0
H = W.frame([0.20, 0.52, 0.83], [0.80, 0.40, -0.44])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
POLES = [X * d[0] + Y * d[1] + Z * d[2] for d in W.fibonacci(22)]
GONE, GOING = 9, 13
LONG = (330, 400, 300, 430, 360)


def lean(k):
    """How far each plate has got from flat."""
    return 0.0 if k in (GONE, ) else (0.04, 0.10, 0.22, 0.40, 0.62)[k * 3 % 5]


def disc(w, c, n, turn, hue, two, size=104.0, dish=0.24):
    """A plate: a well, a flat, a painted band and a rim that comes up."""
    w.part = "plate"
    s, f = W.tangent_pair(n)
    rings = 6
    for j in range(rings):
        q = size * (j + 0.5) / rings
        m = (5, 10, 15, 20, 26, 30)[j]
        up = dish * size * max(0.0, (j - 2) / 3) ** 1.3
        for i in range(m):
            a = math.tau * (i + 0.5 * (j % 2)) / m + turn
            d = s * math.cos(a) + f * math.sin(a)
            tint = hue if j in (0, 5) else two if j == 3 and i % 2 else hue if j == 3 else W.BLUE
            w.plate(c + d * q + n * up, W.unit(n - d * 0.34 * (j > 2)), f * math.cos(a) - s * math.sin(a), (size / rings * 0.92, 8, math.tau * q / m * 0.92), tint)


def act(w):
    for k, d in enumerate(POLES):
        hue, two = (A, B, C)[k % 3], (B, C, A)[k % 3]
        s, f = W.tangent_pair(d)
        long = LONG[k % 5]
        bend = 0.0 if k == GONE else 46.0 * lean(k)
        a = 2.4 * k
        o = s * math.cos(a) + f * math.sin(a)
        n = 9
        w.part = "pole"
        fn = lambda t: d * (G0 + long * t) + o * bend * t * t
        for i in range(n):
            p0, p1 = fn(i / n), fn((i + 1) / n)
            w.plate((p0 + p1) / 2, s, p1 - p0, (12, 12, np.linalg.norm(p1 - p0) * 0.96), two if i % 3 == 1 else W.BLUE)
        top = fn(1.0)
        if k == GONE:
            w.part = "bits"
            for i in range(26):
                b = 2.39996 * i
                q = 40 + 26 * math.sqrt(i) * 1.25
                p = W.unit(d * G0 + (s * math.cos(b) + f * math.sin(b)) * q)
                w.plate(p * (G0 + 9 + 5 * (i % 3)), W.unit(p + s * 0.35 * math.sin(3 * i) + f * 0.3 * math.cos(2 * i)), s * math.cos(1.7 * i) + f * math.sin(1.7 * i), (17 + 5 * (i % 3), 8, 24 + 6 * (i % 2)), hue if i % 3 else W.BLUE)
            continue
        if k == GOING:
            disc(w, d * (G0 + long * 0.60) + o * 150, W.unit(d * 0.25 + o), a, hue, two)
            for i in range(5):                                   # the way it came
                t = (i + 0.5) / 5
                w.plate(top + o * 118 * t ** 0.8 - d * long * 0.30 * t * t + d * 34, s, W.unit(o - d * t), (10, 7, 22), hue)
            continue
        t = lean(k)
        n_ = W.unit(d * math.cos(t) + o * math.sin(t))
        disc(w, top + n_ * 9, n_, a, hue, two)
        if t > 0.3:                                              # the wobble
            w.part = "wobble"
            for i in range(18):
                b = math.tau * (i + 0.5) / 18
                q = s * math.cos(b) + f * math.sin(b)
                if abs(q @ o) < 0.90:
                    w.plate(top + q * 128 - d * (22 + 60 * t) * 0.6, q, f * math.cos(b) - s * math.sin(b), (9, 6, 27), two)


def pair(w):
    w.part = "people"
    K = 2.1
    d = POLES[GOING]
    s, f = W.tangent_pair(d)
    a = 2.4 * GOING
    o = s * math.cos(a) + f * math.sin(a)
    u = W.unit(d * G0 + o * 215)
    person(w, u * (G0 - 4), u, -o, C, A, (2.0, 2.0), K)
    d = W.unit(POLES[4] + POLES[7])
    s, f = W.tangent_pair(d)
    v = W.unit(POLES[7] - POLES[4])                              # and the other one, running
    c = d * (G0 - 4)
    P = lambda b, h: c + (v * b + d * h) * K
    for z in (-1, 1):
        q = np.cross(d, v) * z * 8 * K
        w.plate(P(z * 13, 36) + q, np.cross(d, v), W.unit(d - v * z * 0.8), (12 * K, 12 * K, 34 * K), W.BLUE)
        w.plate(P(z * 18 - 12, 14 + 6 * (z < 0)) + q, np.cross(d, v), W.unit(d + v * (0.3 if z > 0 else 1.4)), (11 * K, 11 * K, 28 * K), W.BLUE)
        w.plate(P(10 - z * 12, 74) + q * 2.3, np.cross(d, v), W.unit(v * -z - d * 0.4), (8 * K, 8 * K, 36 * K), A)
    w.plate(P(6, 72), v, W.unit(d + v * 0.35), (28 * K, 16 * K, 34 * K), A)
    w.plate(P(17, 100), v, d, (18 * K, 18 * K, 18 * K), W.BLUE)
    w.plate(P(16, 113), d, v, (24 * K, 8 * K, 28 * K), B)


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
    """The stage, laid in rings, and a star where the good one stands."""
    def hue(lat, q):
        k = int((lat + math.pi / 2) / math.pi * 34)
        return ((A, B, C)[k // 5 % 3], 3) if k % 5 == 2 else (W.BLUE, 0)
    ball(w, 34, 12, hue)


def build(w):
    pair(w)
    act(w)
    core(w)
    land.first(w, "people", "plate", "pole", "wobble", "bits", "core")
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


def by(k, a, b, h, t, fov=90):
    d = POLES[k]
    s, f = W.tangent_pair(d)
    return look(d * (G0 + h) + s * a + f * b, d * (G0 + t), fov, d)


SHOTS = {
    "whole": look(W.unit(POLES[GOING] + POLES[GONE]) * 1090, X * 0, 90, X),
    "catch": by(GOING, 380, 250, 210, 170),
    "gone": by(GONE, 300, -230, 230, 20, 92),
    "under": by(3, 230, 60, 150, 420, 96),
    "over": by(8, -330, 330, 560, 330, 92),
    "poles": look(W.unit(POLES[4] + POLES[7] + POLES[5] * 0.5) * 690 , W.unit(POLES[7]) * 640, 98, POLES[4]),
}
PARTS = {"nucleus": "PuzzleBall", "membrane": "Roots", "cytoplasm": ("Splinter", "clumps"), "sky": "Abyss"}
FLORA = [
    {"species": "Allium", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Lupin", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 5), ("Hummingbird", "Charge", 4), ("Silkmoth", "Time", 4), ("Beetle", "Mass", 3))]
HIVES = []
