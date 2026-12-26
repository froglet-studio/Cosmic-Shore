"""It has been doing this all day and it is still pleased with it.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "glop"
SEED = 2843
NAME = "Glop"
DESCRIPTION = "Hot steam comes up here through a great deal of mud, and the mud cannot get out of the way fast enough, so it swells up into a dome, and the dome gets bigger and rounder and shinier, and then it goes glop and throws a crown of blobs up in the air. Then it settles, and the rings go out, and it starts again. There are ten pots, and no two of them are at the same moment. There is a wooden path round the middle for visitors, with a rail, and a sign that says to keep to the path. Somebody has left one boot. Fly in over the path and go through a crown while it is still up."
ORIGIN = {
    "maker": "steam from below, and mud that will not let it past",
    "today": "the ground here keeps still",
    "needs": "hot rock, rain, and clay as thick as porridge",
}
G0 = 456.0
H = W.frame([0.44, 0.62, 0.65], [-0.56, 0.76, -0.34])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
SPOTS = [X * p[0] + Y * p[1] + Z * p[2] for p in W.fibonacci(14)]
SPOTS = [p for p in SPOTS if abs(p @ Y) > 0.24]
STAGE = (4, 1, 3, 0, 4, 2, 5, 3, 1, 4, 2, 5, 3, 4)
MUD = (B, C, A)


def ring(w, d, r, h, n, size, hue, tip, twist=0.0):
    s, f = W.tangent_pair(d)
    for j in range(n):
        a = math.tau * (j + twist) / n
        q = s * math.cos(a) + f * math.sin(a)
        w.plate(d * (G0 + h) + q * r, W.unit(d * math.cos(tip) + q * math.sin(tip)), np.cross(d, q), (size[0], size[1], math.tau * r / n * 0.92), hue)


def dome(w, d, r, tall, hue, cut=0.0):
    """A bubble of mud. cut is how much of the top has gone."""
    rows = max(4, round((r + tall) / 52))
    s, f = W.tangent_pair(d)
    for i in range(rows):
        q = math.pi / 2 * (i + 0.5) / rows
        if i / rows > 1 - cut:
            break
        x, h = r * math.cos(q), tall * math.sin(q)
        m = max(3, round(math.tau * x / 48))
        n0 = W.unit(np.array([math.cos(q) * tall, math.sin(q) * r]))
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            e = s * math.cos(a) + f * math.sin(a)
            n = e * n0[0] + d * n0[1]
            shine = i in (rows - 2, rows - 3) and j in (0, 1)
            w.plate(d * (G0 + 6 + h) + e * x, n, W.unit(d * n0[0] - e * n0[1]), (math.tau * x / m * 0.92, 11, (r + tall) / 2 * math.pi / 2 / rows * 0.93), W.BLUE if shine else hue)


def blob(w, c, v, r, hue):
    s, f = W.tangent_pair(v)
    for i in range(2):
        for j in range(5):
            a = math.tau * (j + 0.5 * i) / 5
            e = s * math.cos(a) + f * math.sin(a)
            w.plate(c + e * r * 0.8 + v * r * (0.45 - 0.95 * i), W.unit(e + v * (0.6 - 1.0 * i)), W.unit(v - e * (0.6 - 1.0 * i)), (r * 0.95, 9, r * 1.05), hue)
    w.plate(c + v * r * 1.12, v, s, (r * 0.7, 8, r * 0.7), hue)


def pots(w):
    for k, d in enumerate(SPOTS):
        hue = MUD[k % 3]
        g = STAGE[k]
        s, f = W.tangent_pair(d)
        w.part = "ring"
        for i in range(4):
            if g == 0 and i == 0:
                continue
            ring(w, d, 118 + 32 * i, 12 - 2 * i, round((118 + 32 * i) / 7.5), (17, 9), W.BLUE if i % 2 else hue, 0.35)
        w.part = "dome"
        if g == 0:
            dome(w, d, 62, 26, hue)
        elif g == 1:
            dome(w, d, 88, 74, hue)
        elif g == 2:
            dome(w, d, 112, 176, hue)
        elif g == 3:                                                # just gone
            dome(w, d, 112, 200, hue, 0.36)
            w.part = "blob"
            for j in range(7):
                a = math.tau * j / 7
                q = s * math.cos(a) + f * math.sin(a)
                blob(w, d * (G0 + 232 + 26 * (j % 2)) + q * 74, W.unit(d + q * 0.7), 19, hue)
        elif g == 4:                                                # the crown
            w.part = "crown"
            for j in range(9):
                a = math.tau * j / 9
                q = s * math.cos(a) + f * math.sin(a)
                t = np.cross(d, q)
                tall = 5 + j % 2
                for i in range(tall):
                    y = i / 6
                    p = lambda u: d * (G0 + 14 + 300 * u - 40 * u * u) + q * (86 + 128 * u ** 1.7)
                    v = W.unit(p(y + 0.12) - p(y))
                    for z in ((-1, 1) if i < 2 else (0,)):
                        w.plate(p(y + 0.06) + t * z * 16, np.cross(t, v), v, ((31, 31, 40, 31, 23, 17)[i], 11, 44), hue)
                w.part = "blob"
                y = tall / 6 + 0.10
                blob(w, d * (G0 + 14 + 300 * y - 40 * y * y) + q * (86 + 128 * y ** 1.7), W.unit(d + q), 21 + 4 * (j % 2), hue if j % 3 else C if hue != C else A)
                w.part = "crown"
            w.part = "blob"
            blob(w, d * (G0 + 392), d, 34, hue)
        else:                                                       # falling back in
            dome(w, d, 74, 30, hue)
            w.part = "blob"
            for j in range(6):
                a = math.tau * j / 6
                q = s * math.cos(a) + f * math.sin(a)
                blob(w, d * (G0 + 88 + 40 * (j % 3)) + q * (102 + 12 * (j % 2)), W.unit(-d + q * 0.4), 18, hue)


def path(w):
    """Keep to it, please."""
    w.part = "path"
    n = 74
    for j in range(n):
        a = math.tau * j / n
        q = X * math.cos(a) + Z * math.sin(a)
        t = np.cross(Y, q)
        w.plate(q * (G0 + 26), q, Y, (math.tau * 482 / n * 0.80, 9, 92), C if j % 2 else W.BLUE)
        if j % 2 == 0:
            for z in (-1, 1):
                w.plate(q * (G0 + 56) + Y * z * 50, t, q, (7, 7, 52), B)
        for z in (-1, 1):
            w.plate(q * (G0 + 87) + Y * z * 50, Y, t, (8, 7, math.tau * 543 / n * 0.95), B)
    w.part = "people"
    for j, (a, z, hue, hat, arms) in enumerate(((0.4, 1, A, C, (1.3, 0.3)), (0.62, 1, B, A, (0.3, 0.3)), (2.2, -1, A, B, (2.6, 0.3)), (3.9, 1, C, A, (1.4, 1.4)), (4.15, 1, A, W.BLUE, (0.3, 1.9)), (5.3, -1, B, C, (0.3, 0.3)))):
        q = X * math.cos(a) + Z * math.sin(a)
        person(w, q * (G0 + 32) - Y * z * 4, q, Y * z, hue, hat, arms, 0.95)
    w.part = "sign"
    a = 1.35
    q = X * math.cos(a) + Z * math.sin(a)
    t = np.cross(Y, q)
    c = q * (G0 + 118) + Y * 78
    w.plate(c - q * 60, t, q, (9, 9, 118), W.BLUE)
    w.plate(c + q * 28, Y, t, (62, 9, 104), C)
    for i, x in enumerate((-17, 0, 17)):
        w.plate(c + q * (28 - x) - Y * 9, Y, t, (8, 5, (78, 78, 46)[i]), B)
    w.part = "boot"
    d = W.unit(q + Y * 0.30 + t * 0.06)
    s, f = W.tangent_pair(d)
    c = d * (G0 + 12)
    for i in range(2):
        for j in range(6):
            b = math.tau * (j + 0.5 * i) / 6
            e = s * math.cos(b) + f * math.sin(b)
            w.plate(c + d * (22 + 31 * i) + e * 21, e, d, (22, 8, 29), A if i == 0 else C)
    w.plate(c + d * 8 + f * 32, d, f, (34, 20, 40), A)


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
    path(w)
    pots(w)
    core(w)
    land.first(w, "people", "sign", "boot", "crown", "dome", "blob", "path", "ring", "core")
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


CROWNS = [k for k in range(len(SPOTS)) if STAGE[k] == 4]


def by(k, a, h, x, th, fov=94):
    d = SPOTS[k]
    s, f = W.tangent_pair(d)
    e = s * math.cos(a) + f * math.sin(a)
    return look(d * (G0 + h) + e * x, d * (G0 + th), fov, d)


SHOTS = {
    "whole": look(W.unit(X + Y * 0.55 + Z * 0.4) * 1100, X * 0, 92, Y),
    "crown": by(CROWNS[0], 0.6, 330, 470, 170),
    "through": by(CROWNS[1], 1.0, 560, 60, 40, 100),
    "path": look((X * math.cos(1.0) + Z * math.sin(1.0)) * 590 + Y * 70, (X * math.cos(1.45) + Z * math.sin(1.45)) * 540 + Y * 30, 98, X * math.cos(1.2) + Z * math.sin(1.2)),
    "gone": by(STAGE.index(3), 2.2, 300, 420, 150),
    "round": by(STAGE.index(2), 0.2, 170, 430, 100),
}
PARTS = {"nucleus": "Splash", "membrane": "Steam", "cytoplasm": ("Bubbles", "clumps"), "sky": "Gauze"}
FLORA = [
    {"species": "Cattail", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.35},
    {"species": "Trumpet", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hippo", "Mass", 3), ("Dragonfly", "Space", 5), ("Spoonbill", "Time", 3), ("Firefly", "Charge", 4))]
HIVES = []
