"""It is not being clever. It is being lazy, very exactly.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "leastitcan"
SEED = 3001
NAME = "It Always Does the Least It Can"
DESCRIPTION = "Somebody has bent some wire into shapes and dipped them in a bucket of soap. A skin of soap is the laziest thing that there is, and it will do whatever takes the smallest amount of soap, and nothing else. Between two rings it pulls itself in at the waist. Up a corkscrew it makes a spiral slide. On a wobbly hoop it makes a saddle for a very large horse. Inside a cube it does not cover the sides at all, as anybody would, but goes in to a little square in the middle. Nobody has worked out why it is always beautiful as well. Fly through the waist, and down the slide, and do not pop anything."
ORIGIN = {
    "maker": "wire, and a bucket",
    "today": "a membrane here is as big as it was made, and does not mind",
    "needs": "a skin that pulls in everywhere at once, as hard as it can",
}
G0 = 456.0
H = W.frame([0.36, 0.44, 0.82], [-0.28, 0.88, -0.38])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

SPOTS = []
for _k in range(8):
    _a = math.tau * _k / 8 + 0.2
    _d = W.unit(X * math.cos(_a) + Z * math.sin(_a) + Y * (0.62 if _k % 2 else -0.52))
    SPOTS.append((_d, 800.0))


def place(k):
    d, r = SPOTS[k]
    s = W.unit(np.cross(Y, d))
    return d * r, d, s, np.cross(d, s)


def patch(w, fn, n, m, hues, wrap=False):
    """A sheet from a map of the unit square, in tiles, with a shimmer of colours running over it."""
    w.part = "film"
    h = 1e-3
    for i in range(n):
        for j in range(m):
            u, v = (i + 0.5) / n, (j + 0.5) / m
            p = fn(u, v)
            e1, e2 = (fn(u + h, v) - fn(u - h, v)) / (2 * h * n), (fn(u, v + h) - fn(u, v - h)) / (2 * h * m)
            l1, l2 = np.linalg.norm(e1), np.linalg.norm(e2)
            if min(l1, l2) < 5:
                continue
            o = W.unit(np.cross(e1, e2))
            band = int(math.floor(2.6 * v + 0.55 * math.sin(math.tau * u * 1.5) + 0.3 * u)) % 3
            w.plate(p, o, W.unit(e2), (l1 * 0.90, 6, l2 * 0.90), hues[band])


def wire(w, fn, n, hue, thick=15):
    w.part = "wire"
    for i in range(n):
        a, b = fn(i / n), fn((i + 1) / n)
        v = b - a
        q = W.unit(v)
        w.plate((a + b) / 2, W.tangent_pair(q)[0], v, (thick, thick, np.linalg.norm(v) * 0.98), hue)


def waist(w, k):
    """Two rings and a catenoid."""
    c, d, s, f = place(k)
    x = W.unit(s + f * 0.5)
    y = np.cross(d, x)
    tall, lean = 118.0, 128.0

    def fn(u, v):
        z = (v - 0.5) * 2 * tall
        r = lean * math.cosh(z / lean)
        a = math.tau * u
        return c + x * z + (d * math.cos(a) + y * math.sin(a)) * r
    patch(w, fn, 26, 7, (A, W.BLUE, B))
    for z in (0.0, 1.0):
        wire(w, lambda t: fn(t, z), 26, C)


def slide(w, k):
    """A pole, a corkscrew and a helicoid."""
    c, d, s, f = place(k)

    def fn(u, v):
        a = math.tau * 1.75 * u
        z = (u - 0.5) * 470
        return c + s * z + (d * math.cos(a) + f * math.sin(a)) * (16 + 172 * v)
    patch(w, fn, 40, 5, (B, A, W.BLUE))
    wire(w, lambda t: fn(t, 1.05), 44, C)
    wire(w, lambda t: c + s * (t - 0.5) * 500, 10, C, 20)


def saddle(w, k):
    """One hoop that goes up and down as it goes round."""
    c, d, s, f = place(k)

    def fn(u, v):
        x, y = (u - 0.5) * 2, (v - 0.5) * 2
        g = math.sqrt(max(0.0, 1 - 0.5 * y * y)), math.sqrt(max(0.0, 1 - 0.5 * x * x))
        x, y = x * g[0], y * g[1]
        return c + (s * x + f * y) * 205 + d * (x * x - y * y) * 105
    patch(w, fn, 12, 12, (A, W.BLUE, B))

    def rim(t):
        a = math.tau * t
        x, y = math.cos(a), math.sin(a)
        return c + (s * x + f * y) * 209 + d * (x * x - y * y) * 108
    wire(w, rim, 40, C)


def cube(w, k):
    """Twelve leaning sheets that all go in to one small square."""
    c, d, s, f = place(k)
    e = 158.0
    axes = (s, f, d)
    corner = lambda q: c + (s * q[0] + f * q[1] + d * q[2]) * e
    small = lambda q: c + s * q[0] * 46 + f * q[1] * 46
    signs = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    for a in signs:
        for i in range(3):
            if a[i] < 0:
                b = tuple(-q if j == i else q for j, q in enumerate(a))
                p, q, r, t = corner(a), corner(b), small(a), small(b)
                wire(w, lambda g, p=p, q=q: p + (q - p) * g, 5, C, 16)
                if i == 2:                                        # an edge that comes in to one corner of the square
                    patch(w, lambda u, v, p=p, q=q, r=r: (p + (q - p) * u) * (1 - v) + r * v, 5, 4, (A, B, W.BLUE))
                else:
                    patch(w, lambda u, v, p=p, q=q, r=r, t=t: (p + (q - p) * u) * (1 - v) + (r + (t - r) * u) * v, 6, 4, (B, W.BLUE, A))
    patch(w, lambda u, v: c + s * (u - 0.5) * 84 + f * (v - 0.5) * 84, 2, 2, (C, C, C))


def bubble(w, k):
    """A bent coat hanger that somebody has just waved."""
    c, d, s, f = place(k)

    def fn(u, v):
        a = math.tau * u
        z = v ** 0.9
        r = 128 * (1 - z ** 2.6) ** 0.5 * (1 + 0.10 * math.sin(6 * z)) if z < 1 else 0.0
        return c - s * 170 + s * z * 390 + (d * math.cos(a) + f * math.sin(a)) * r + d * 34 * math.sin(3.2 * z)
    patch(w, fn, 18, 11, (W.BLUE, A, B))
    wire(w, lambda t: c - s * 172 + (d * math.cos(math.tau * t) + f * math.sin(math.tau * t)) * 132, 24, C)
    wire(w, lambda t: c - s * 172 - f * (138 + 190 * t), 5, C)
    w.part = "people"
    person(w, c - s * 160 - f * 330 - d * 40, d, W.unit(s), B, A, (1.5, 0.4), 1.0)


def bucket(w):
    c = -Y * (G0 + 8)
    w.part = "bucket"
    for i in range(3):
        for j in range(12):
            a = math.tau * (j + 0.5 * (i % 2)) / 12
            o = X * math.cos(a) + Z * math.sin(a)
            w.plate(c - Y * (24 + 44 * i) + o * (72 + 11 * i), W.unit(o + Y * 0.25), Y, (39 + 6 * i, 9, 42), C if i % 2 else B)
    for i in range(16):
        a = 2.4 * i
        o = X * math.cos(a) + Z * math.sin(a)
        w.plate(c - Y * (136 + 14 * math.sin(3 * i)) + o * 82 * math.sqrt((i + 0.5) / 16), W.unit(-Y + o * 0.4), W.tangent_pair(Y)[0], (25, 9, 25), W.BLUE if i % 3 else A)
    w.part = "people"
    for z in (-1, 1):
        d = W.unit(-Y + X * z * 0.34)
        person(w, d * (G0 - 2), d, W.unit(-X * z - d * (-X * z @ d)), (A, C)[z > 0], (C, B)[z > 0], (1.5, 1.5) if z > 0 else (2.8, 0.3), 1.15)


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


FRAMES = (waist, cube, slide, saddle, waist, bubble, cube, slide)


def build(w):
    for k, fn in enumerate(FRAMES):
        fn(w, k)
    bucket(w)
    core(w)
    land.first(w, "people", "wire", "film", "bucket", "core")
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


def by(k, x, y, z):
    c, d, s, f = place(k)
    return c + d * x + s * y + f * z


SHOTS = {
    "whole": look(Y * 640 + X * 860, X * 0, 98, Y),
    "waist": look(by(0, -40, -290, -190), by(0, 0, 0, 0), 92, Y),
    "cube": look(by(1, -120, 250, 200), by(1, 0, 0, 0), 92, Y),
    "slide": look(by(2, 60, 330, 170), by(2, 0, -20, 0), 96, Y),
    "saddle": look(by(3, -230, 190, 200), by(3, 0, 0, 0), 92, Y),
    "waved": look(by(5, -150, -120, 330), by(5, 0, -20, -60), 98, Y),
}
PARTS = {"nucleus": "Peel", "membrane": "Veins", "cytoplasm": ("Ring", "streams"), "sky": "Abyss"}
FLORA = [
    {"species": "AirPlant", "element": "Time", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Calla", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "BubbleCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dragonfly", "Space", 5), ("Silkmoth", "Time", 4), ("Hummingbird", "Charge", 4), ("Beetle", "Mass", 3))]
HIVES = []
