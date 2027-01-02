"""A fire that has begun to turn, and the harder it draws in the faster it goes.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "itsownwind"
SEED = 3123
NAME = "It Makes Its Own Wind"
DESCRIPTION = "When a big fire is burning and the wind comes at it a little crooked, the whole thing can start to turn. The air rushes in at the bottom, and as it is pulled to the middle it has to go faster, the way a skater does with their arms in, and it takes the flames up with it in a rope as tall as a hill. Here it has gathered right round the core. It is hollow. You can fly in between the flames at the bottom and be carried up the middle. It only lasts a few minutes. Everybody has been told where to stand and one person has brought a marshmallow."
ORIGIN = {
    "maker": "a hot day and a wind that came in crooked",
    "today": "what burns here burns straight up",
    "needs": "air that has to go faster the nearer it gets",
}
G0 = 456.0
H = W.frame([0.34, 0.26, 0.90], [-0.18, 0.94, -0.28])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS



def shape(t):
    """How far out and how high the wall of fire is, t from its foot to its top."""
    t = min(max(t, 0.0), 1.0)
    y = -230 + 1330 * t
    if t < 0.42:
        r = 640 - 150 * (t / 0.42) ** 2
    else:
        x = min((t - 0.42) / 0.58, 1.0)
        r = 74 + 416 * (1 - x) ** 2.3
    lean = 46 * max(0, t - 0.4) ** 1.5
    return r, y, X * lean * math.sin(5 * t) * 2 + Z * lean * math.cos(4 * t) * 2


def turned(t):
    """The nearer the middle, the faster: once round at the foot, then again and again."""
    n = 60
    a = 0.0
    for i in range(n):
        r = shape(t * (i + 0.5) / n)[0]
        a += t / n * 3.0 * (640 / r) ** 0.95
    return a


TURN = [turned(i / 90) for i in range(91)]


def flame(k, t, out=0.0, side=0.0):
    t = min(max(t, 0), 1)
    r, y, off = shape(t)
    a = np.interp(t * 90, range(91), TURN) + math.tau * k / 7 + side / max(r, 60)
    if r * r + y * y < 505 ** 2 and t < 0.6:
        r = math.sqrt(max(0, 505 ** 2 - y * y))
    return (X * math.cos(a) + Z * math.sin(a)) * (r + out) + Y * y + off


def fire(w):
    m = 74
    for k in range(7):
        top = (1.0, 0.90, 0.97, 0.80, 0.99, 0.86, 0.94)[k]
        hue = (C, C, B, C, C, B, C)[k]
        for i in range(m):
            t = top * (i + 0.5) / m
            v = flame(k, t + 0.006) - flame(k, t - 0.006)
            long = np.linalg.norm(flame(k, t + 0.5 * top / m) - flame(k, t - 0.5 * top / m))
            r = shape(t)[0]
            wide = 0.46 * min(r, 640) * min(1, 5 * t + 0.25) * min(1, 7 * (1 - i / m) + 0.06)
            c = flame(k, t)
            o = W.unit(c - Y * (c @ Y))
            n = W.unit(o - v * (o @ v) / (v @ v))
            s = W.unit(np.cross(n, v))
            q = max(1, round(wide / 44))
            w.part = "flame"
            for j in range(q):
                x = (j + 0.5) / q - 0.5
                p = c + s * wide * x - n * (0.30 * wide * x * x)
                h = hue if j not in (0, q - 1) or q < 3 else (B if hue == C else A)
                w.plate(p, W.unit(n - s * x * 0.6), v, (wide / q * 0.93, 8, long * 0.95), h)
            if i % 4 == k % 4 and t < 0.85:                       # tongues that lick outward
                w.part = "tongue"
                for g in range(3):
                    e = flame(k, t + 0.012 * g, 26 + 25 * g, wide * 0.5)
                    w.plate(e, s, W.unit(v) + o * 0.8, (15 - 4 * g, 7, 40 - 7 * g), C if g < 2 else B)
    w.part = "spark"
    for i in range(150):
        t = 0.05 + 0.9 * ((i * 0.618) % 1)
        p = flame(i * 0.37, t, 70 + 130 * ((i * 0.382) % 1))
        if np.linalg.norm(p) > 1090:
            continue
        v = flame(i * 0.37, t + 0.01, 70) - flame(i * 0.37, t, 70)
        w.plate(p, W.unit(np.cross(v, p)), v, (5, 5, 17 + 9 * (i % 3)), C)


def draught(w):
    """The air going in along the ground, which is what does it all."""
    w.part = "air"
    for k in range(16):
        last = None
        for i in range(12):
            t = i / 11
            a = math.tau * k / 16 + 1.5 * t * t
            y = -420 + 130 * t
            r = 1000 - 330 * t
            p = (X * math.cos(a) + Z * math.sin(a)) * r + Y * y
            if last is not None:
                v = p - last
                w.plate((p + last) / 2, Y, v, (12 + 14 * t, 7, np.linalg.norm(v) * 0.8), A)
            last = p


def cast(w):
    for k in range(11):                                           # the brigade, under the skirt of it, holding hoses
        a = math.tau * k / 11 + 0.1
        d = W.unit((X * math.cos(a) + Z * math.sin(a)) * 0.62 - Y * 0.80)
        f = W.unit(Y - d * (Y @ d))
        s = np.cross(d, f)
        w.part = "people"
        person(w, d * (G0 + 2), d, f, (A, B)[k % 2] if k != 4 else C, C if k != 4 else A, (1.5, 1.2), 1.35)
        w.part = "hose"
        if k == 4:                                                # and one with a stick
            w.plate(d * (G0 + 104) + f * 66 + s * 22, s, f + d * 0.4, (6, 6, 122), W.BLUE)
            w.plate(d * (G0 + 132) + f * 130 + s * 22, d, f, (25, 25, 32), A)
            continue
        for i in range(5):
            w.plate(d * (G0 + 10) - f * (26 + 27 * i) + s * 12 * math.sin(1.3 * i + k), d, -f + s * 0.4 * math.cos(1.3 * i + k), (10, 8, 28), A)
        for i in range(4):
            w.plate(d * (G0 + 88 + 24 * i - 2 * i * i) + f * (56 + 34 * i), s, f + d * (0.7 - 0.2 * i), (6 + 2 * i, 6 + 2 * i, 30), W.BLUE if i % 2 else A)
    w.part = "engine"
    for k in range(3):
        a = math.tau * k / 3 + 0.9
        d = W.unit((X * math.cos(a) + Z * math.sin(a)) * 0.30 - Y)
        f, s = W.tangent_pair(d)
        P = lambda x, y, z: d * (G0 + 2 + z) + s * x + f * y
        for y in range(4):
            for x in (-1, 1):
                w.plate(P(25 * x, (y - 1.5) * 36, 40), s * x, f, (44, 9, 34), B if y else C)
            w.plate(P(0, (y - 1.5) * 36, 64 if y else 80), d, f, (54, 8, 34), W.BLUE if y % 2 else B)
        for x in (-1, 1):
            for y in (-1, 1):
                for j in range(6):
                    q = math.tau * j / 6
                    o = f * math.cos(q) + d * math.sin(q)
                    w.plate(P(33 * x, 46 * y, 17) + o * 13, o, np.cross(s, o), (9, 6, 14), W.BLUE)
        for g in range(7):
            for x in (-1, 1):
                w.plate(P(12 * x, -50 + 26 * g, 74 + 9 * g), s, f + d * 0.35, (6, 6, 26), A)
            w.plate(P(0, -50 + 26 * g, 74 + 9 * g), f, s, (6, 6, 24), A)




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


def beds(w, r):
    """Room for plants, all over the core."""
    for i, d in enumerate(W.fibonacci(90)):
        d = np.asarray(d, float)
        w.sow(d * r, d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def core(w):
    """Stubble, burnt in a ring where the fire has been."""
    def hue(lat, q):
        if -0.45 < lat < 0.35:
            return (C if (7 * lat + q) % 0.9 < 0.22 else W.BLUE), 0
        return W.BLUE, 0
    ball(w, 34, 12, hue)


def build(w):
    cast(w)
    fire(w)
    draught(w)
    core(w)
    land.first(w, "people", "engine", "hose", "flame", "tongue", "spark", "air", "core")
    beds(w, G0 - 4)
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




SHOTS = {
    "whole": look(Z * 1080 + X * 160 + Y * 120, Y * 190, 110, Y),
    "up": look(Y * 520 + X * 60, Y * 1050 + Z * 20, 108, Z),
    "foot": look(X * 740 - Y * 330 + Z * 420, X * 250 + Y * 180, 104, Y),
    "gap": look(-X * 560 + Y * 60 + Z * 60, -X * 330 + Y * 520 + Z * 420, 108, Y),
    "crew": look(-Y * 720 + X * 420 + Z * 120, -Y * 420 + X * 160 + Z * 60, 98, X),
    "rope": look(X * 470 + Y * 890, Y * 760, 96, Y),
}
PARTS = {"nucleus": "Storm", "membrane": "Itisthatway", "cytoplasm": ("Cinders", "streams"), "sky": "Ladderup"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.3},
    {"species": "Hoodia", "element": "Mass", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.3},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.3},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 5), ("Hare", "Time", 3), ("Swallow", "Space", 4), ("Beetle", "Mass", 3))]
HIVES = []
