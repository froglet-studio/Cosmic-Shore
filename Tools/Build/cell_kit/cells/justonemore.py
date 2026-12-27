"""There was something in the parcel as well.
"""
import math

import numpy as np

import land
import world as W

KEY = "justonemore"
SEED = 2347
NAME = "All Right, One More Row"
DESCRIPTION = "The core is something very fine and very old that arrived this morning, and nobody has looked at it, because of what it came wrapped in. The bubble wrap has been hung in a hoop with the bubbles facing in, hundreds of them, each as big as a house. A finger is on one now. A long wandering trail has been popped already, and some people have stopped using their fingers and are jumping. Fly low along a row, over and under."
ORIGIN = {
    "maker": "a careful sender, and then somebody less careful",
    "today": "things here burst when they are hit, and nobody has ever done it for the noise",
    "needs": "a great many bubbles and no self-control",
}
G0 = 456.0
H = W.frame([0.74, 0.46, 0.49], [-0.44, 0.88, -0.16])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]                              # Y is the axle of the hoop
A, B, C = W.TEAMS                                                # bubbles, the thing in the parcel, fingers and people
RL = 1016.0
N, ROWS = 54, 7
R = 53.0
DEEP = 41.0


def at(e, y, h=0.0):
    """(place, up off the sheet, on round the hoop, across it)"""
    g = X * math.cos(e) + Z * math.sin(e)
    return g * (RL - h) + Y * y, -g, Z * math.cos(e) - X * math.sin(e), Y


def spot(i, j):
    return math.tau * (i + 0.5 * (j % 2)) / N, (j - (ROWS - 1) / 2) * 101.0


def trail():
    """Where the fingers have been: along, back, and off sideways, as fingers go."""
    done, i, j = set(), 0, 3
    rng = np.random.default_rng(SEED)
    for n in range(132):
        done.add((i % N, j))
        if rng.random() < 0.62:
            i += 1
        else:
            j = max(0, min(ROWS - 1, j + int(rng.choice([-1, 1]))))
    return done, (i % N, j)


POPPED, PRESSED = trail()
JUMPS = ((31, 2), (33, 5), (36, 1), (39, 4), (43, 3))


def bubble(w, i, j, squash=1.0):
    e, y = spot(i, j)
    p, u, f, s = at(e, y, 6)
    w.part = "bubble"
    for q, (n, a) in enumerate(((9, 0.36), (6, 0.92))):
        for k in range(n):
            t = math.tau * (k + 0.5 * q) / n
            g = f * math.cos(t) + s * math.sin(t)
            r, h = R * math.cos(a), DEEP * squash * math.sin(a) * 1.15
            v = W.unit(-g * R * math.sin(a) + u * DEEP * squash * math.cos(a))
            w.plate(p + g * r + u * h, W.unit(np.cross(np.cross(u, g), v)), v, (math.tau * r / n * 0.94, 6, 31 - 3 * q), A)
    w.plate(p + u * DEEP * squash * 1.16, u, f, (25, 6, 25), W.BLUE)


def burst(w, i, j):
    e, y = spot(i, j)
    p, u, f, s = at(e, y, 7)
    rng = np.random.default_rng(100 * i + j)
    w.part = "flat"
    for k in range(5):
        t = math.tau * k / 5 + rng.uniform(-0.3, 0.3)
        g = f * math.cos(t) + s * math.sin(t)
        w.plate(p + g * 27 + u * rng.uniform(0, 5), W.unit(u + g * rng.uniform(-0.4, 0.25)), np.cross(u, g), (24, 4, 29), W.BLUE)


def sheet(w):
    n = 108
    for i in range(n):
        for k in range(ROWS + 1):
            e = math.tau * (i + 0.5) / n
            y = (k - ROWS / 2) * 101.0
            p, u, f, s = at(e, y, -5)
            w.part = "sheet"
            w.plate(p, u, f, (94, 5, math.tau * RL / n * 0.95), W.BLUE)
            if i % 6 == 2 and k % 2:
                w.sow(p + u * 6, u, (W.BED, W.CLIMB, W.LEDGE)[(i // 6 + k) % 3])


def limb(w, pts, wide, hue, side):
    for a, b in zip(pts, pts[1:]):
        v = b - a
        L = np.linalg.norm(v)
        v = v / L
        n = W.unit(np.cross(v, side))
        for x in (-1, 1):
            w.plate((a + b) / 2 + side * x * wide * 0.25, n, v, (wide * 0.47, wide * 0.9, L * 0.95), hue)


def finger(w):
    """The one that said it was only going to do one."""
    i, j = PRESSED
    e, y = spot(i, j)
    p, u, f, s = at(e, y, 0)
    P = lambda a, b, h: p + s * a + f * b + u * h
    w.part = "hand"
    limb(w, [P(0, 6, 22), P(0, 26, 92), P(0, 86, 168), P(0, 170, 214)], 46, C, s)
    w.plate(P(0, -8, 62), W.unit(-f - u * 0.1), u, (28, 6, 36), W.BLUE)     # its nail
    for k in range(3):                                           # and the others, tucked in
        a = -47 * (k + 1)
        limb(w, [P(a, 150, 126 + 4 * k), P(a, 96, 136), P(a, 100, 196), P(a, 176, 214)], 44, C, s)
    limb(w, [P(44, 88, 96), P(50, 140, 140), P(34, 206, 196)], 46, C, s)
    for b in range(3):
        for k in range(4):
            w.plate(P(23 - 47 * k, 208 + 46 * b, 222 + 12 * b), W.unit(u - f * 0.26), W.unit(f + u * 0.26), (45, 60 - 4 * b, 44), C)
    for b in range(4):
        for a in (-1, 1):
            w.plate(P(-47 + a * 62, 346 + 42 * b, 262 + 14 * b), s, W.unit(f + u * 0.3), (112, 10, 40), B if b % 2 else W.BLUE)
            w.plate(P(-47, 346 + 42 * b, 262 + 14 * b + a * 60), u, W.unit(f + u * 0.3), (112, 10, 40), B if b % 2 else W.BLUE)
    w.part = "pop"
    for k in range(14):
        t = math.tau * (k + 0.5) / 14
        g = f * math.cos(t) + s * math.sin(t)
        w.plate(p + g * (88 + 12 * (k % 2)) + u * 44, s if abs(g @ s) < 0.7 else f, W.unit(g + u * 0.5), (9, 7, 40 if k % 2 else 26), C)


def jumpers(w):
    for k, (i, j) in enumerate(JUMPS):
        e, y = spot(i, j)
        h = (150, 60, 190, 120, 42)[k]
        p, u, f, s = at(e, y, h)
        w.part = "jumper"
        person(w, p, u, f if k % 2 else -f, C, B, (2.5, 2.7), 1.7)


def vase(w):
    """Blue and white, about four hundred years old, one of two."""
    w.part = "china"
    m = 40
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        n = max(6, 6 * round(math.tau * r / 40 / 6))
        for i in range(n):
            q = math.tau * (i + 0.5 * (j % 2)) / n
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            t = Z * math.cos(q) - X * math.sin(q)
            b = abs(lat)
            key = (0.78 < b < 0.86) or (0.52 < b < 0.60)
            wave = abs(lat - 0.20 * math.sin(6 * q)) < 0.07
            u, v = math.remainder(q, math.tau / 6) * 1.0, lat - 0.0
            petal = math.hypot(u * math.cos(lat), v) < 0.30 * abs(math.cos(3 * math.atan2(v, u * math.cos(lat) + 1e-9)))
            cap = b > 1.12 and math.cos(12 * q) > 3.2 * (b - 1.42)
            blue = key and not (0.62 < b < 0.76) or petal or cap
            w.plate(d * (G0 - 12), d, t, (math.pi * G0 / m * 0.94, 8, math.tau * r / n * 0.94), B if blue else (C if wave else W.BLUE))
    w.part = "rim"
    for z in (-1, 1):                                            # a lip at the top and a foot at the bottom
        for k, (r, h, wide) in enumerate(((118, 452, 34), (96, 484, 36), (122, 518, 36)) if z > 0 else ((138, 446, 30), (150, 474, 28))):
            n = 20
            for i in range(n):
                t = math.tau * (i + 0.5 * (k % 2)) / n
                g = X * math.cos(t) + Z * math.sin(t)
                w.plate(g * r + Y * z * h, g, Y, (math.tau * r / n * 0.95, 9, wide), B if k % 2 == 0 else W.BLUE)
    w.part = "label"
    e = 2.4
    g = X * math.cos(e) + Z * math.sin(e)
    t = np.cross(Y, g)
    c = g * 560 + Y * 330
    for a in range(-2, 3):
        w.plate(c + t * a * 34, W.unit(g + Y * 0.3), W.unit(Y - g * 0.3), (32, 7, 88), C if abs(a) == 2 else W.BLUE)
    for i in range(6):
        q = (i + 0.5) / 6
        p0 = Y * 500 + g * 104
        w.plate(p0 + (c + Y * 44 - p0) * q + g * 40 * math.sin(math.pi * q), t, W.unit(c + Y * 44 - p0 + g * 120 * math.cos(math.pi * q)), (5, 5, 82), C)


def build(w):
    finger(w)
    jumpers(w)
    vase(w)
    under = {(i, j) for i, j in JUMPS[4:]}
    for i in range(N):
        for j in range(ROWS):
            if (i, j) in POPPED:
                if (i, j) != PRESSED:
                    burst(w, i, j)
            else:
                bubble(w, i, j, 0.5 if (i, j) in under else 1.0)
    sheet(w)
    land.first(w, "hand", "jumper", "label", "rim", "china", "pop", "bubble", "flat", "sheet")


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


PE, PY = spot(*PRESSED)
SHOTS = {
    "whole": look(Y * 960 + X * 380, Y * 0.0, 96, X),
    "finger": look(at(PE - 0.36, PY - 150, 330)[0], at(PE + 0.10, PY, 130)[0], 88, at(PE, 0)[1]),
    "low": look(at(1.15, 40, 118)[0], at(1.75, 0, 80)[0], 92, at(1.4, 0)[1]),
    "jump": look(at(math.tau * 34.2 / N - 0.34, 250, 330)[0], at(math.tau * 36 / N, -10, 130)[0], 88, at(math.tau * 35 / N, 0)[1]),
    "china": look(X * 860 + Y * 420, Y * 60, 84, Y),
    "trail": look(at(0.05, -200, 420)[0], at(0.75, 40, 0)[0], 90, at(0.4, 0)[1]),
}
PARTS = {"nucleus": "Feast", "membrane": "Labyrinths", "cytoplasm": ("Mailroom", "streams"), "sky": "Edge"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Allium", "element": "Space", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Blowball", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 6), ("Silkmoth", "Time", 4), ("Beetle", "Mass", 4), ("Hummingbird", "Space", 4))]
HIVES = []
