"""A river of ice coming down a valley round the world, in curved bands, with a row of flags that used to be straight.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "timefortea"
SEED = 3890
NAME = "It Is Coming, but There Is Time for Tea"
DESCRIPTION = "It is a river. It does everything that a river does, it comes down a valley, and goes round bends, and carries things along, and it is fastest in the middle. It is only that it does about a foot a day. For a long time nobody believed it. Then a man put a row of flags right across, from one side to the other, dead straight, and went home, and came back the next summer, and the row was bent like a bow. He was very pleased. There is a hut on it that was built opposite a waterfall and is not opposite the waterfall any more. The cracks are blue all the way down. Those two black stripes are stones that fell off the mountain, going for a ride. It will be here on a Thursday, in about nine hundred years."
ORIGIN = {
    "maker": "a valley, and more snow than it can hold",
    "today": "a river, only slower",
    "needs": "a straight row of flags, and a year",
}
G0 = 456.0
H = W.frame([0.10, 0.96, 0.26], [0.98, -0.05, -0.19])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


WIDE = 0.50                                                       # from the middle of the ice to the side of the valley
NOSE, START = 5.55, 0.25


def bend(q):
    """Where the middle of the ice is: it goes round corners."""
    return 0.13 * math.sin(2 * q + 0.6)


def ice(q, x):
    """x goes from -1 at one side to 1 at the other."""
    fall = 655 - 26 * q + 9 * math.sin(6 * q)
    end = 1 / (1 + math.exp((q - NOSE) / 0.05)) if q > 3 else 1
    return 482 + (fall - 482) * end * (1 - 0.16 * x ** 4) + 5 * math.sin(9 * q + 4 * x)


def speed(x):
    return 1 - 0.92 * x * x


def spot(q, x, up=0.0):
    return at(q, ice(q, x) + up, bend(q) + WIDE * x)


def cracked(q, x):
    """Cracks where it has to go round a corner or over a step, and they open at the sides first."""
    k = math.sin(46 * (q - 0.10 * x * x) + 1.2 * math.sin(5 * x))
    where = math.sin(2.6 * q + 1.0) > 0.15
    return where and k > 0.86 and abs(x) < 0.86


def glacier(w):
    rows = 15
    for h in range(rows):
        x = -1 + 2 * (h + 0.5) / rows
        n = 148
        for i in range(n):
            q = START + (NOSE + 0.12 - START) * (i + 0.5 * (h % 2)) / n
            p = spot(q, x)
            a = spot(q + 0.008, x) - spot(q - 0.008, x)
            b = spot(q, x + 0.02) - spot(q, x - 0.02)
            u = W.unit(np.cross(a, b))
            u = u if u @ p > 0 else -u
            L = np.linalg.norm(a) / 0.016 * (NOSE + 0.12 - START) / n
            H = np.linalg.norm(b) / 0.04 * 2 / rows
            if h in (5, 10):                                      # the stones, going for a ride
                w.part = "stone"
                w.plate(p + u * 7, W.unit(u + W.unit(a) * 0.4 * math.sin(3 * i)), W.unit(a), (H * 0.8, 24, L * 0.86), B)
                continue
            if cracked(q, x):
                w.part = "crack"                                  # you can see a long way down, and it is blue
                w.plate(p - u * 58, u, W.unit(a), (H * 0.95, 10, L * 0.95), A)
                continue
            w.part = "ice"
            band = math.sin(23 * (q - 0.34 * speed(x)))           # one dark band and one pale one for every year
            w.plate(p, u, W.unit(a), (H * 0.95, 15, L * 0.95), A if band > 0.45 else W.BLUE)


def valley(w):
    """The mountains on each side, and what is under the end of it."""
    rows = 40
    for h in range(rows):
        lat = math.pi * ((h + 0.5) / rows - 0.5)
        n = max(5, round(math.tau * math.cos(lat) * 600 / 72))
        for i in range(n):
            q = (math.tau * (i + 0.5 * (h % 2)) / n) % math.tau
            x = (lat - bend(q)) / WIDE
            on_it = abs(x) < 0.99 and START - 0.02 < q < NOSE + 0.08
            if on_it:
                continue
            r = hill(q, lat)
            d = W.unit(at(q, 1, lat))
            t = frame(q)[1]
            v = np.cross(t, d)
            g = [(hill(q + 0.03, lat) - hill(q - 0.03, lat)) / (0.06 * r * max(0.2, math.cos(lat))), (hill(q, lat + 0.03) - hill(q, lat - 0.03)) / (0.06 * r)]
            low = abs(x) < 0.99
            u = W.unit(d - t * g[0] - W.unit(np.cross(d, t)) * g[1] * (1 if np.cross(d, t) @ Y > 0 else -1))
            w.part = "lake" if low else "mountain"
            w.plate(d * r, u, W.unit(t - u * (t @ u)), (math.pi * r / rows * (1.0 if low else 1.12), 13, math.tau * math.cos(lat) * r / n * 0.95), (W.BLUE if i % 3 else A) if low else (W.BLUE if r > 790 or h % 3 else B))
            if low and i % 3 == 1:
                w.sow(d * (r + 8), d, (W.BED, W.CLIMB, W.LEDGE)[i // 3 % 3])
            elif 560 < r < 700 and i % 7 == 2:
                w.sow(d * (r + 14), d, (W.BED, W.CLIMB, W.LEDGE)[i // 7 % 3])


def hill(q, lat):
    x = abs(lat - bend(q)) / WIDE
    if x < 1:
        return 470.0
    k = min(1.0, (x - 1) / 0.75)
    peak = 190 + 60 * math.sin(3 * q + 2 * (1 if lat > 0 else -1)) + 26 * math.sin(7 * q + lat * 3)
    down = max(0.0, 1 - max(0.0, (x - 1.75) / 1.6))
    return 640 + (peak * (k * k * (3 - 2 * k)) if k < 1 else peak * down ** 0.7) - (60 if x > 2.6 else 0)


def flags(w):
    """He put them in dead straight. The ones in the middle have gone the furthest."""
    for row, (q0, year) in enumerate(((1.55, 0.0), (1.55, 0.46), (1.55, 0.92))):
        n = 13
        for i in range(n):
            x = -0.92 + 1.84 * i / (n - 1)
            q = q0 + year * speed(x)
            if row == 0 and i not in (0, n - 1):                  # only a string is left to show you where they were
                continue
            p = spot(q, x, 4)
            u = W.unit(p)
            t = frame(q)[1]
            w.part = "flag"
            for h in range(2):
                w.plate(p + u * (29 + 58 * h), t, u, (11, 11, 56), C)
            w.plate(p + u * 98 + t * 26, W.unit(np.cross(u, t) + t * 0.3), t, (36, 6, 46), C if row != 1 else W.BLUE)
    w.part = "string"
    n = 22
    for i in range(n):
        p, q = spot(1.55, -0.92 + 1.84 * i / n, 34), spot(1.55, -0.92 + 1.84 * (i + 1) / n, 34)
        w.plate((p + q) / 2, W.unit(p), W.unit(q - p), (9, 7, np.linalg.norm(q - p) * 0.95), C)


def hut(w):
    q, x = 3.5, 0.18
    c = spot(q, x, 6)
    u = W.unit(c)
    f = W.unit(frame(q)[1] + np.cross(u, frame(q)[1]) * 0.4)
    f = W.unit(f - u * (f @ u))
    u = W.unit(u + f * 0.12)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    w.part = "hut"
    for z in (-1, 1):
        for j in (-1, 1):
            w.plate(c + s * z * 40 + f * j * 28 + u * 33, s, f, (58, 9, 54), C)
        w.plate(c + f * z * 58 + u * 33, f, s, (58, 9, 70), B if z > 0 else C)
        w.plate(c + s * z * 27 + u * 82, W.unit(u + s * z * 0.8), f, (74, 9, 136), W.BLUE)
    w.plate(c + f * 26 + s * 20 + u * 122, f, u, (17, 17, 44), B)
    w.part = "people"                                             # and it is time for tea
    p = c + f * 128
    person(w, p + s * 34, u, -s, B, C, (1.3, 1.3), 0.85)
    person(w, p - s * 44, u, s, A, B, (1.3, 0.4), 0.85)
    w.part = "table"
    w.plate(p - s * 4 + u * 40, u, f, (44, 6, 44), C)
    w.plate(p - s * 4 + u * 20, f, u, (9, 9, 34), W.BLUE)
    w.plate(p - s * 4 + u * 53, u, f, (17, 17, 17), W.BLUE)
    for q, x, row in ((0.95, -0.35, 0), (1.02, -0.30, 0), (1.09, -0.26, 0), (1.16, -0.21, 0), (4.75, 0.45, 1)):
        p = spot(q, x, 7)                                         # a few of them on a rope, and one looking down a crack
        u, t = W.unit(p), frame(q)[1]
        t = W.unit(t - u * (t @ u))
        w.part = "people"
        person(w, p, u, t, (A, B, C)[int(q * 14) % 3], (C, A, B)[int(q * 14) % 3], (0.8, 1.5), 0.8)
        if not row:
            w.part = "string"
            w.plate(p + u * 44 + t * 24, u, t, (6, 6, 34), C)


def falling(w):
    """The end of it, and what has just come off."""
    for i in range(26):
        q = NOSE + 0.10 + 0.40 * (math.sin(2.4 * i) ** 2)
        x = 0.85 * math.sin(1.7 * i)
        d = W.unit(at(q, 1, bend(q) + WIDE * x))
        s = 34 + 22 * math.sin(3.1 * i) ** 2
        u = W.unit(d + frame(q)[1] * 0.5 * math.sin(i) + Y * 0.4 * math.cos(2 * i))
        a = W.tangent_pair(u)[0]
        b = np.cross(u, a)
        w.part = "berg"
        for e, g in ((u, a), (a, b), (-a, b), (b, u), (-b, u)):
            w.plate(d * (478 + s * 0.4) + e * s * 0.62, e, g, (s, 8, s), A if i % 2 else W.BLUE)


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
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if int((lat + 1.6) * 7) % 2 else (C, 0))


def build(w):
    hut(w)
    flags(w)
    glacier(w)
    falling(w)
    valley(w)
    core(w)
    land.first(w, "people", "flag", "table", "hut", "string", "stone", "ice", "crack", "berg", "mountain", "lake", "core")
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
    "whole": look(eye(2.0, 900, 640), Y * 0, 108, Y),
    "flags": look(spot(1.12, 0.1, 330), spot(2.15, 0.0, 20), 104, spot(1.6, 0)),
    "ice": look(spot(3.0, -0.4, 140), spot(4.0, 0.1, 10), 106, spot(3.4, 0)),
    "hut": look(spot(3.85, 0.55, 170), spot(3.52, 0.15, 40), 96, spot(3.6, 0)),
    "nose": look(at(6.12, 720, 0.1), spot(5.5, 0.0, -40), 104, at(5.8, 1, 0)),
    "rope": look(spot(1.45, -0.62, 130), spot(1.05, -0.28, 30), 96, spot(1.2, 0)),
}
PARTS = {"nucleus": "Icebloom", "membrane": "Hydrodam", "cytoplasm": ("Haunting", "streams"), "sky": "Longwaydown"}
FLORA = [
    {"species": "Llareta", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.9},
    {"species": "WindPine", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Liverwort", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "MonkeyPuzzle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Beaver", "Time", 2), ("Chelodina", "Charge", 4), ("Jacana", "Space", 4), ("Gharial", "Mass", 2), ("Clawfish", "Space", 4))]
HIVES = []
