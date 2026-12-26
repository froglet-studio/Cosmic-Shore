"""They always say golf balls. Nobody has ever said walnuts.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "golfballs"
SEED = 2897
NAME = "The Size of Golf Balls"
DESCRIPTION = "A hailstone starts as something no bigger than a grain of sugar. The storm throws it up and it gets a coat of ice, and it falls, and the storm throws it up again, and every trip leaves another coat, one clear and one white, so if you cut one in half there are rings, like a tree. These have been up a great many times. A few have been cut in half so that you can see. Down below they are bouncing. Somebody is walking home with a saucepan on. The car had been washed this morning. Fly down with them, in and out, and look for the ones that show their rings."
ORIGIN = {
    "maker": "a storm that will not let go of anything until it is too heavy to hold",
    "today": "what falls here has always just been made, and has no history",
    "needs": "a tall storm, a very small grain, and a lot of trips",
}
G0 = 456.0
H = W.frame([0.50, 0.28, 0.82], [-0.20, 0.96, -0.20])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
COATS = (C, W.BLUE, B, W.BLUE, A, W.BLUE, B)
STONES = []
for _k, _o in enumerate(W.fibonacci(23)):
    _d = X * _o[0] + Y * _o[1] + Z * _o[2]
    STONES.append((_d, 690 + 300 * ((_k * 0.618) % 1), 62 + 44 * abs(math.sin(2.1 * _k + 0.5)), _k))


def shell(w, c, up, r, hue, cut=None):
    """A lumpy ball of plates, or the half of one that is left behind a cut."""
    s, f = W.tangent_pair(up)
    rows = max(5, round(math.pi * r / 40))
    for i in range(rows):
        q = math.pi * (i + 0.5) / rows
        x = r * math.sin(q)
        m = max(3, round(math.tau * x / 40))
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            n = W.unit(up * math.cos(q) + (s * math.cos(a) + f * math.sin(a)) * math.sin(q))
            if cut is not None and n @ cut > -0.06:
                continue
            bump = 1 + 0.055 * math.sin(4 * a + 3 * q) + 0.04 * math.sin(7 * q)
            t = W.unit(np.cross(n, np.cross(up, n) if abs(n @ up) < 0.99 else s))
            w.plate(c + n * r * bump, n, t, (math.tau * x / m * 0.90, 11, math.pi * r / rows * 0.90), hue)


def rings(w, c, n, r):
    """What it looks like inside."""
    s, f = W.tangent_pair(n)
    k = max(3, round(r / 19))
    for i in range(k):
        x = r * (i + 0.35) / k
        m = max(4, round(math.tau * x / 27))
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            q = s * math.cos(a) + f * math.sin(a)
            w.plate(c + q * x, n, f * math.cos(a) - s * math.sin(a), (r / k * 0.84, 9, math.tau * x / m * 0.90), COATS[i % len(COATS)])


def stones(w):
    for d, h, r, k in STONES:
        half = k % 3 == 1
        big = r * (1.35 if half else 1.0)
        h = min(h, 1085 - big)
        side = W.unit(W.tangent_pair(d)[0] * math.cos(1.9 * k) + W.tangent_pair(d)[1] * math.sin(1.9 * k) + d * 0.35)
        w.part = "stone"
        shell(w, d * h, d, big, (A, B, W.BLUE, C, A, C, B)[k % 7], side if half else None)
        if half:
            w.part = "ring"
            rings(w, d * h, side, big * 0.93)
        w.part = "streak"
        s, f = W.tangent_pair(d)
        for j in range(5):
            a = math.tau * j / 5 + k
            q = s * math.cos(a) + f * math.sin(a)
            for i in range(2):
                y = h + big * 0.9 + 32 + 62 * i + 14 * (j % 2)
                if y < 1120:
                    w.plate(d * y + q * big * 0.72, q, d, (7, 6, 50), A if j % 2 else W.BLUE)


def bounce(w):
    w.part = "bounce"
    for k, o in enumerate(W.fibonacci(74)):
        d = X * o[0] + Y * o[1] + Z * o[2]
        if d @ CAR > 0.955 or d @ HOME > 0.965:
            continue
        s, f = W.tangent_pair(d)
        g = s * math.cos(2.4 * k) + f * math.sin(2.4 * k)
        t = np.cross(d, g)
        for i in range(5):                                       # where it has been
            u = (i + 0.5) / 5
            v = W.unit(g + d * (1.6 - 3.2 * u) * 1.1)
            w.plate(d * (G0 + 8 + 260 * u * (1 - u)) + g * (110 * u - 55), t, v, (6, 5, 20), W.BLUE)
        c = d * (G0 + 26) + g * 68
        for i in range(3):
            for j in range((4, 5, 4)[i]):
                a = math.tau * (j + 0.5 * i) / (4, 5, 4)[i]
                q = math.pi * (i + 0.5) / 3
                n = W.unit(d * math.cos(q) + (s * math.cos(a) + f * math.sin(a)) * math.sin(q))
                w.plate(c + n * 15, n, W.unit(np.cross(n, g + d * 0.3)), (15, 7, 15), (A, C, B)[k % 3])


CAR = W.unit(X * 0.4 + Z * 0.86 + Y * 0.12)
HOME = W.unit(X * 0.80 + Z * 0.44 + Y * 0.34)


def car(w):
    """It had been washed this morning."""
    w.part = "car"
    d = CAR
    f = W.unit(Y - d * (Y @ d))
    s = np.cross(d, f)
    c = d * (G0 - 2)
    for i in range(5):
        for x in (-1, 1):
            dent = 7 * math.sin(2.7 * i + x)
            w.plate(c + f * (i - 2) * 41 + s * x * (47 + dent * 0.4) + d * 38, W.unit(s * x + f * 0.12 * math.sin(3 * i)), f, (36, 11, 39), C)
        for x in (-1, 0, 1):
            y = (58, 62, 98, 98, 60)[i]
            w.plate(c + f * (i - 2) * 41 + s * x * 30 + d * (y - 5 * (i + x) % 3), W.unit(d + f * (0.0, 0.7, 0.05, -0.05, -0.5)[i] * -1 + s * 0.14 * math.sin(2 * i + 3 * x)), f, (28, 9, 38), C if i in (0, 2, 3) else W.BLUE)
    for x in (-1, 1):
        for z in (-1, 1):
            for j in range(6):
                a = math.tau * j / 6
                q = f * math.cos(a) + d * math.sin(a)
                w.plate(c + f * z * 66 + s * x * 60 + d * 19 + q * 15, q, np.cross(s, q), (15, 7, 15), B)
        for i in range(2):
            w.plate(c + f * (i * 41) + s * x * 44 + d * 78, W.unit(s * x + d * 0.3), f, (26, 7, 34), W.BLUE)


def walker(w):
    d = HOME
    f = W.unit(CAR - d * (CAR @ d))
    w.part = "people"
    person(w, d * (G0 - 4), d, f, A, W.BLUE, (0.3, 2.7), 1.7)
    w.part = "pan"                                               # on the head, handle to the back
    s = np.cross(d, f)
    c = d * (G0 + 178)
    for i in range(2):
        for j in range(8):
            a = math.tau * (j + 0.5 * i) / 8
            q = s * math.cos(a) + f * math.sin(a)
            w.plate(c + q * 34 + d * 24 * i, q, d, (25, 7, 23), C)
    for j in range(5):
        a = math.tau * j / 5
        w.plate(c + d * 40 + (s * math.cos(a) + f * math.sin(a)) * 18, d, s, (21, 7, 21), C)
    w.plate(c + d * 24 - f * 72, d, f, (13, 9, 66), B)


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
    walker(w)
    car(w)
    stones(w)
    bounce(w)
    core(w)
    land.first(w, "people", "pan", "car", "ring", "stone", "bounce", "streak", "core")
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


HALF = [q for q in STONES if q[3] % 3 == 1]


def cut(i, x):
    d, h, r, k = HALF[i]
    r *= 1.35
    h = min(h, 1085 - r)
    side = W.unit(W.tangent_pair(d)[0] * math.cos(1.9 * k) + W.tangent_pair(d)[1] * math.sin(1.9 * k) + d * 0.35)
    return look(d * h + side * x + W.tangent_pair(side)[0] * 60, d * h, 84, d)


SHOTS = {
    "whole": look(W.unit(X * 0.7 + Z * 0.8) * 1120 + Y * 160, X * 0, 98, Y),
    "rings": cut(2, 330),
    "car": look(CAR * 660 + W.unit(np.cross(CAR, Y)) * 230 + Y * 120, CAR * 490, 84, CAR),
    "pan": look(HOME * 640 + W.unit(CAR - HOME) * 250, HOME * 560, 84, HOME),
    "down": look(HALF[4][0] * 1080, W.tangent_pair(HALF[4][0])[0] * 420, 100, W.tangent_pair(HALF[4][0])[1]),
    "low": look(W.unit(X * 0.95 - Z * 0.3) * 540, W.unit(X * 0.6 - Z * 0.9 - Y * 0.3) * 640, 100, W.unit(X * 0.95 - Z * 0.3)),
}
PARTS = {"nucleus": "Peel", "membrane": "Veins", "cytoplasm": ("Drop", "streams"), "sky": "Abyss"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.35},
    {"species": "Lupin", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Rose", "element": "Charge", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 4), ("Hare", "Time", 4), ("Firefly", "Charge", 4), ("Beetle", "Mass", 3))]
HIVES = []
