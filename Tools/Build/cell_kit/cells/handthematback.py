"""One at a time, and wait for the bell.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "handthematback"
SEED = 2671
NAME = "Hand the Mat Back at the Bottom"
DESCRIPTION = "Somebody has built a helter skelter with the core inside it. The slide starts at a little turret right up at the top of the sky and comes down round and round and round, getting wider as it goes, with a wall on the outside so that nobody comes off. Everybody is sitting on a mat. One has stopped half way with both feet out and there is a queue behind. One is walking up it, which is not allowed. One has come off the end already and gone a good deal further than the sand. Fly down the slide from the turret to the bottom, or up it, if nobody is looking."
ORIGIN = {
    "maker": "a seaside town that had one spare core",
    "today": "the ways round the core are flown, and nobody has ever had to queue",
    "needs": "a tall thing to climb, a mat, and somebody small to go first",
}
G0 = 456.0
H = W.frame([0.42, 0.30, 0.86], [0.10, 0.92, -0.38])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
TURNS = 5.0


def slide(t):
    """The middle of the slide, t from the top to the bottom."""
    y = 860 - 1390 * t
    a = math.tau * TURNS * t
    r = 180 + 440 * math.sin(math.pi / 2 * min(1, t / 0.42)) ** 0.9 + 210 * max(0, t - 0.42)
    return (X * math.cos(a) + Z * math.sin(a)) * r + Y * y


def even(step):
    m = 4000
    q = np.array([slide(i / m) for i in range(m + 1)])
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(q[1:] - q[:-1], axis=1))])
    n = int(d[-1] / step)
    return [float(np.interp(d[-1] * (i + 0.5) / n, d, np.arange(m + 1) / m)) for i in range(n)], d[-1] / n


T, STEP = even(47)


def frame(t):
    p, v = slide(t), W.unit(slide(t + 0.0005) - slide(t - 0.0005))
    o = p - Y * (p @ Y)
    o = W.unit(o - v * (o @ v))
    u = np.cross(v, o)
    if u @ Y < 0:
        u = -u
    return p, v, W.unit(o + u * 0.0), u


def trough(w):
    for i, t in enumerate(T):
        p, v, o, u = frame(t)
        w.part = "slide"
        w.plate(p, W.unit(u - o * 0.22), v, (76, 9, STEP * 0.95), A if (i // 4) % 2 else W.BLUE)
        w.part = "wall"
        w.plate(p + o * 48 + u * 24, o, v, (44, 9, STEP * 0.95), C)
        w.plate(p - o * 44 + u * 10, o, v, (22, 9, STEP * 0.95), B)
        if i % 6 == 3:                                           # what is holding it up: a leg to the one below
            w.part = "leg"
            w.plate(p + o * 30 - u * 34, o, u, (11, 11, 50), B)


def turret(w):
    w.part = "turret"
    for i in range(5):                                           # the way up inside, striped
        for j in range(12):
            b = math.tau * (j + 0.5 * (i % 2)) / 12
            q = X * math.cos(b) + Z * math.sin(b)
            w.plate(Y * (500 + 62 * i) + q * 92, q, Y, (45, 11, 58), (B, W.BLUE)[(j + i) % 2])
    for j in range(16):
        b = math.tau * j / 16
        q = X * math.cos(b) + Z * math.sin(b)
        w.plate(Y * 828 + q * 118, Y, q, (43, 11, 60), C)
        if j % 2 == 0 and not 14 <= j:
            w.plate(Y * 884 + q * 126, q, Y, (13, 13, 92), W.BLUE)
    for i in range(5):                                           # the pointed roof
        r = 142 - 29 * i
        n = max(5, 16 - 3 * i)
        for j in range(n):
            b = math.tau * (j + 0.5 * (i % 2)) / n
            q = X * math.cos(b) + Z * math.sin(b)
            w.plate(Y * (944 + 27 * i) + q * r, W.unit(q + Y * 0.9), W.unit(Y - q * 1.05), (math.tau * (r - 8) / n * 0.92, 9, 36), B if i % 2 else A)
    for i in range(3):                                           # the flag
        w.plate(Y * 1094 + X * (15 + 24 * i), Z, X, (26 - 6 * i, 5, 23), C)


def rider(w, p, v, u, o, hue, two, K, arms):
    """Sitting on a mat, going the way v points."""
    s = np.cross(u, v)
    P = lambda a, b, h: p + (s * a + v * b + u * h) * K
    w.part = "people"
    w.plate(P(0, 6, 9), u, v, (44 * K, 5 * K, 74 * K), two)
    w.plate(P(0, -10, 34), v, u, (28 * K, 16 * K, 34 * K), hue)
    w.plate(P(0, -8, 62), v, u, (18 * K, 18 * K, 18 * K), W.BLUE)
    w.plate(P(0, -8, 75), u, v, (22 * K, 7 * K, 24 * K), two)
    for z in (-1, 1):
        w.plate(P(z * 9, 19, 18), u, W.unit(v + s * z * 0.15), (11 * K, 10 * K, 40 * K), W.BLUE)
        w.plate(P(z * 25, -8 + 9 * (1 - arms), 40 + 20 * arms), s, W.unit(u * (arms * 2 - 1) + s * z * 0.4 + v * (1 - arms) * 1.2), (8 * K, 8 * K, 34 * K), hue)


def people(w):
    K = 1.12
    stop = 0.52
    seats = [0.10, 0.17, 0.25, 0.33, 0.40, stop, stop - 0.0215, stop - 0.043, stop - 0.0645, 0.63, 0.71, 0.86, 0.93]
    for k, t in enumerate(seats):
        p, v, o, u = frame(t)
        rider(w, p + u * 6 - o * 2, v, u, o, (A, B, C)[k % 3], (B, C, A)[k % 3], K, 0.1 if t == stop else (1.0, 0.7)[k % 2])
    p, v, o, u = frame(0.79)                                     # not allowed
    person(w, p + Y * 6, Y, W.unit(-(v - Y * (v @ Y))), C, B, (1.3, 0.3), 1.3)
    p, v, o, u = frame(0.999)                                    # rather further than the sand
    w.part = "people"
    q = p + v * 330 + o * 20 + Y * 70
    rider(w, q, W.unit(v + Y * 0.35), W.unit(Y - v * 0.35), o, B, A, 1.5, 1.0)
    w.part = "whoosh"
    for z in (-1, 0, 1):
        for i in range(5):
            w.plate(p + v * (70 + 42 * i) + o * z * 30 + Y * (4 + 10 * i), Y, v, (9, 6, 34), C)


def sand(w):
    """At the bottom, and a pile of mats, and the person who minds them."""
    w.part = "sand"
    p, v, o, u = frame(0.999)
    c = p + v * 90 - Y * 40
    for i in range(46):
        b, q = 2.39996 * i, 15 * math.sqrt(i + 0.5)
        w.plate(c + (v * math.cos(b) + o * math.sin(b)) * q + Y * (18 - q * 0.22), W.unit(Y + v * 0.15 * math.sin(i)), v, (21, 9, 21), C)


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
    """The tower, painted in a stripe that goes round the way the slide does."""
    def hue(lat, q):
        k = (q / math.tau * 1.0 + (lat + 1.6) * 1.15) % 1.0
        return ((B, 4) if k < 0.34 else (W.BLUE, 0))
    ball(w, 34, 24, hue)


def build(w):
    people(w)
    turret(w)
    sand(w)
    trough(w)
    core(w)
    land.first(w, "people", "turret", "slide", "wall", "sand", "whoosh", "leg", "core")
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


def by(t, side, up, back, ahead=0.02, fov=94):
    p, v, o, u = frame(t)
    return look(p + o * side + u * up - v * back, slide(min(0.999, t + ahead)), fov, u)


SHOTS = {
    "whole": look(X * 1040 + Y * 330, Y * 110, 96, Y),
    "top": look(Y * 990 + X * 420 - Z * 170, Y * 800, 90, Y),
    "down": by(0.30, 0, 120, 60, 0.035, 98),
    "stuck": by(0.52, 300, 170, 90, 0.0, 90),
    "bottom": look(slide(0.999) * 1.05 + Y * 210 - frame(0.999)[1] * 180, slide(0.999) + frame(0.999)[1] * 260, 94, Y),
    "above": look(Y * 1130 + X * 260, Y * 200, 92, Z),
}
PARTS = {"nucleus": "Flock", "membrane": "Carillon", "cytoplasm": ("Samara", "streams"), "sky": "Verypatient"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Trumpet", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Lupin", "element": "Time", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 5), ("Firefly", "Charge", 4), ("Hare", "Time", 4), ("Beetle", "Mass", 3))]
HIVES = []
