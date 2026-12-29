"""On a Thursday, for about an hour.
"""
import math

import numpy as np

import land
import world as W

KEY = "itrainedonce"
SEED = 2357
NAME = "It Rained Once"
DESCRIPTION = "This is a desert, and nothing has happened here for eleven years. Then it rained, on a Thursday, for about an hour. Every seed that was waiting has come up at the same time, and the dunes are covered in flowers, laid out in long bands that follow the shape of the sand, with a few enormous ones that must have had a good place. The cloud is still there, going away. Fly low along the bands. It will all be gone by next week."
ORIGIN = {
    "maker": "one cloud, a little lost",
    "today": "flowers here come one at a time and take turns",
    "needs": "sand, a great many seeds, and an hour of rain",
}
G0 = 456.0
H = W.frame([0.60, 0.74, 0.30], [0.74, -0.66, 0.14])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
GREAT = [(W.unit(H @ np.array(d)), t, r) for d, t, r in (((0.15, 0.95, 0.28), 330, 215), ((-0.92, 0.05, 0.38), 290, 180), ((0.55, -0.62, 0.56), 370, 235),
                                                         ((0.70, 0.12, -0.70), 260, 165), ((-0.30, -0.35, -0.89), 340, 205), ((-0.35, 0.78, -0.52), 240, 150))]
CLOUD = W.unit(H @ np.array((-0.25, 0.42, 0.87)))


def turn(v, k, a):
    return v * math.cos(a) + np.cross(k, v) * math.sin(a) + k * (k @ v) * (1 - math.cos(a))


def face(b, q):
    return Z * math.sin(b) + (X * math.cos(q) + Y * math.sin(q)) * math.cos(b)


def sand(b, q):
    """(how high the dunes stand, how far along the ridge pattern this is)"""
    p = 7 * (q + 0.26 * math.sin(2.6 * b + 2 * q) + 0.10 * math.sin(6 * b - q)) / math.tau
    t = p % 1
    k = math.floor(p) % 7
    rise = 0.5 - 0.5 * math.cos(math.pi * t / 0.72) if t < 0.72 else (1 - (t - 0.72) / 0.28) ** 1.2
    return G0 + 4 + (120 + 46 * math.sin(2.4 * b + 2.3 * k)) * max(0.0, math.cos(b)) ** 0.6 * rise, p


def spot(b, q):
    return face(b, q) * sand(b, q)[0]


def lie(b, q):
    c = spot(b, q)
    s, v = spot(b + 0.02, q) - spot(b - 0.02, q), spot(b, q + 0.02) - spot(b, q - 0.02)
    u = W.unit(np.cross(s, v))
    return c, (u if u @ c > 0 else -u), W.unit(s)


def dunes(w):
    m, n = 44, 66
    for j in range(m):
        b = -math.pi / 2 + math.pi * (j + 0.5) / m
        k = n if math.cos(b) > 0.55 else (n // 2 if math.cos(b) > 0.24 else n // 6)
        for i in range(k):
            q = math.tau * (i + 0.5) / k
            c, u, s = lie(b, q)
            over = np.linalg.norm(spot(b, q + math.pi / k) - spot(b, q - math.pi / k))
            long = np.linalg.norm(spot(b + math.pi / m / 2, q) - spot(b - math.pi / m / 2, q))
            w.part = "sand"
            band = math.floor(sand(b, q)[1] * 5)
            hue = W.BLUE if band % 5 == 4 or band % 5 == 0 or (i * 7 + j * 3) % 11 == 0 else W.TEAMS[band % 3]
            w.plate(c - u * 6, u, s, (over * 0.84, 7, long * 0.96), hue)
            if (3 * i + 5 * j) % 29 == 0:
                w.sow(c, u, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def flower(w, c, u, r, hue, eye, n=5, stem=0.0, cup=0.5, spin=0.0):
    s, f = W.tangent_pair(u)
    if stem:
        w.plate(c + u * stem / 2, s, u, (r * 0.18, r * 0.18, stem), W.BLUE)
    p = c + u * stem
    for i in range(n):
        a = math.tau * i / n + spin
        g = s * math.cos(a) + f * math.sin(a)
        w.plate(p + g * r * 0.60 + u * r * 0.60 * cup * 0.5, W.unit(u - g * cup), W.unit(g + u * cup), (r * 0.62, 5, r * 0.80), hue)
    w.plate(p + u * 3, u, s, (r * 0.36, r * 0.26, r * 0.36), eye)


def carpet(w):
    """Bands of them, each band one colour, following the ridges."""
    w.part = "bloom"
    rng = np.random.default_rng(SEED)
    done = 0
    for d in W.fibonacci(760):
        d = np.array(d)
        b = math.asin(d @ Z)
        q = math.atan2(d @ Y, d @ X)
        p = sand(b, q)[1]
        band = math.floor(p * 5)
        if band % 5 == 4 or any(d @ g > 0.985 for g, _, _ in GREAT):
            continue
        if rng.random() < 0.16:
            continue
        c, u, s = lie(b, q)
        hue = W.TEAMS[band % 3]
        r = 24 + 7 * rng.random() + (6 if band % 5 == 1 else 0)
        flower(w, c, u, r, hue, W.TEAMS[(band + 1) % 3] if band % 2 else W.BLUE, 4, 20 + 12 * rng.random(), 0.45, rng.uniform(0, 2))
        done += 1


def great(w):
    """The ones that had a good place."""
    for k, (d, tall, r) in enumerate(GREAT):
        b, q = math.asin(d @ Z), math.atan2(d @ Y, d @ X)
        base = spot(b, q) - d * 10
        hue, other = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
        s, f = W.tangent_pair(d)
        s, f = turn(s, d, k), turn(f, d, k)
        w.part = "stalk"
        m = 7
        line = lambda t: base + d * tall * t + s * 46 * math.sin(math.pi * t) * (1 if k % 2 else -1)
        for j in range(m):
            c, v = line((j + 0.5) / m), W.unit(line((j + 1) / m) - line(j / m))
            e1 = W.unit(np.cross(v, f))
            for i in range(6):
                a = math.tau * (i + 0.5 * (j % 2)) / 6
                g = e1 * math.cos(a) + np.cross(v, e1) * math.sin(a)
                w.plate(c + g * 15, g, v, (15.5, 7, tall / m * 0.95), W.BLUE)
        for j in range(3):                                       # leaves, low down
            a = 2.1 * j
            g = s * math.cos(a) + f * math.sin(a)
            t = np.cross(d, g)
            for i in range(5):
                x = (i + 0.5) / 5
                p = base + d * (30 + 66 * math.sin(2.2 * x)) + g * (24 + 118 * x)
                v = W.unit(g * 118 + d * 66 * 2.2 * math.cos(2.2 * x))
                wide = 44 * math.sin(math.pi * (0.15 + 0.78 * x))
                for z in (-1, 1):
                    w.plate(p + t * z * wide * 0.5, W.unit(np.cross(v, t) * (1 if np.cross(v, t) @ d > 0 else -1) + t * z * -0.25), v, (wide * 0.9, 6, 26), other if j == 1 else W.BLUE)
        w.part = "petal"
        top = line(1.0)
        n = (7, 5, 8, 6, 9, 5)[k]
        for i in range(n):
            a = math.tau * i / n
            g = s * math.cos(a) + f * math.sin(a)
            t = np.cross(d, g)
            rows = 7
            for j in range(rows):
                x = (j + 0.5) / rows
                rise = lambda y: r * (0.62 * math.sin(1.9 * y) - 0.30 * y * y)
                p = top + g * (26 + (r - 26) * x) + d * rise(x)
                v = W.unit(g * (r - 26) + d * (rise(x + 0.02) - rise(x - 0.02)) / 0.04)
                nrm = np.cross(v, t)
                nrm = nrm if nrm @ d > 0 else -nrm
                wide = min(math.tau * (26 + (r - 26) * x) / n * 0.94, r * 0.86 * math.sin(math.pi * min(1, 0.22 + 0.76 * x)) ** 0.8)
                for z in (-1, 0, 1):
                    w.plate(p + t * z * wide / 3 + d * abs(z) * 5, W.unit(nrm - t * z * 0.22), v, (wide / 3 * 0.94, 7, math.hypot(r - 26, r * 0.4) / rows * 0.93), hue if z or j < rows - 2 else W.BLUE)
        w.part = "heart"
        for i in range(44):
            z = 1 - (i + 0.5) / 44 * 0.95
            a = i * 2.39996
            g = d * z + (s * math.cos(a) + f * math.sin(a)) * math.sqrt(1 - z * z)
            w.plate(top + d * 6 + g * 25, W.tangent_pair(g)[0], g, (8, 8, 26), other)


def cloud(w):
    """On its way."""
    balls = []
    s, f = W.tangent_pair(CLOUD)
    for x, y, h, r in ((0, 0, 960, 74), (92, 14, 952, 60), (-88, -10, 948, 64), (36, 74, 944, 54), (-40, -72, 950, 56), (158, 26, 936, 42), (-156, -28, 938, 44), (-20, 30, 1010, 50)):
        balls.append((CLOUD * h + s * x + f * y, r))
    w.part = "cloud"
    for k, (c, r) in enumerate(balls):
        m = 8
        for j in range(m):
            b = math.pi * (j + 0.5) / m
            n = max(4, round(math.tau * r * math.sin(b) / 28))
            for i in range(n):
                t = math.tau * (i + 0.5 * (j % 2)) / n
                g = CLOUD * math.cos(b) + (s * math.cos(t) + f * math.sin(t)) * math.sin(b)
                p = c + g * r
                if any(np.linalg.norm(p - d) < e + 4 for i2, (d, e) in enumerate(balls) if i2 != k):
                    continue
                w.plate(p, g, np.cross(CLOUD, g), (math.pi * r / m * 0.94, 8, math.tau * r * math.sin(b) / n * 0.93), W.BLUE if j < 5 else A)
    w.part = "rain"
    rng = np.random.default_rng(4)
    for i in range(64):                                          # and the last of it
        x, y = rng.uniform(-150, 150), rng.uniform(-60, 60)
        for j in range(3):
            h = 850 - 76 * j - 30 * rng.random()
            if rng.random() < 0.18 * j:
                continue
            w.plate(CLOUD * h + s * (x + 9 * j) + f * y, f, W.unit(CLOUD - s * 0.14), (4, 4, 44), A)


def stones(w):
    w.part = "stone"
    rng = np.random.default_rng(12)
    for i, d in enumerate(W.fibonacci(19)):
        d = np.array(d)
        if any(d @ g > 0.955 for g, _, _ in GREAT):
            continue
        b, q = math.asin(d @ Z), math.atan2(d @ Y, d @ X)
        c, u, s = lie(b, q)
        d = W.unit(c)
        s, f = W.tangent_pair(d)
        high = 3 + i % 3
        for j in range(high):                                    # worn thin at the waist
            r = 32 * (1 + 0.5 * abs(j - 1.1)) * (1 if j < high - 1 else 1.15)
            for k in range(7):
                a = math.tau * (k + 0.5 * (j % 2)) / 7
                g = s * math.cos(a) + f * math.sin(a)
                w.plate(c + d * (6 + 30 * j) + g * r * 0.8, W.unit(g + d * 0.1 * (j - 1)), np.cross(d, g), (28, 9, math.tau * r * 0.8 / 7 * 0.94), C if j % 2 else W.BLUE)
        w.plate(c + d * (6 + 30 * high - 12), d, s, (56, 11, 56), C)


def build(w):
    great(w)
    cloud(w)
    stones(w)
    carpet(w)
    dunes(w)
    land.first(w, "petal", "heart", "stalk", "cloud", "stone", "bloom", "sand", "rain")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (Y if up is None else np.asarray(up)).tolist()}




def low(b, q, h, db, dq, dh, fov=90):
    c, e = spot(b, q), spot(b + db, q + dq)
    return look(c + W.unit(c) * h, e + W.unit(e) * dh, fov, W.unit(c))


def by(k, side, h, aim, turned=0.0):
    d, tall, r = GREAT[k]
    s, f = W.tangent_pair(d)
    return look(d * (G0 + h) + (s * math.cos(turned) + f * math.sin(turned)) * side, d * (G0 + aim), 86, d)


SHOTS = {
    "whole": look(GREAT[0][0] * 700 + GREAT[2][0] * 640 + CLOUD * 420, CLOUD * 120, 94, CLOUD),
    "band": low(0.10, 0.5, 110, 0.42, 0.10, 20),
    "great": by(0, 420, 260, 330, 0.7),
    "under": by(2, 230, 70, 420, 2.2),
    "cloud": look(CLOUD * 860 + W.tangent_pair(CLOUD)[1] * 470 + W.tangent_pair(CLOUD)[0] * 120, CLOUD * 800, 86, CLOUD),
    "into": by(4, 250, 620, 330, 4.0),
}
PARTS = {"nucleus": "DesertRose", "membrane": "Cuckooclock", "cytoplasm": ("Petal", "streams"), "sky": "Stormfront"}
FLORA = [
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Allium", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
    {"species": "AirPlant", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Time", 5), ("Hummingbird", "Space", 5), ("Jerboa", "Charge", 3), ("Beetle", "Mass", 4))]
HIVES = []
