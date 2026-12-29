"""She is the smallest person in the boat and the only one who can see where it is going.
"""
import math

import numpy as np

import land
import world as W

KEY = "rowing"
SEED = 2039
NAME = "Four Backs and One Voice"
DESCRIPTION = "A river runs round the inside of a great hoop, and six long boats are racing on it, four rowers to a boat and a small person at the back who shouts. Every oar in a boat goes in together, and leaves a ring on the water where it came out. Skim up a lane between the blades, go under the bridges, and look down from the grass in the middle, where everybody who got up early is shouting too."
ORIGIN = {
    "maker": "five people, before breakfast, in the rain",
    "today": "things here move together only when they are one thing",
    "needs": "four strangers who all breathe in when a fifth says so",
}
G0 = 462.0
H = W.frame([0.42, 0.80, 0.42], [0.90, -0.42, -0.08])
Y, X, Z = H[:, 1], H[:, 0], H[:, 2]
RW = 985.0                                                       # the river is a hoop, and the water is on the inside of it
LANES = (-0.205, 0.205)
BANK = 0.40
K = 2.2                                                          # how much bigger than people, these people are
STEP = 47.0 * K                                                  # from one seat to the next
#        lane, where along the river, how far through the stroke
CREWS = ((0, 0.30, 0.02), (1, 1.05, 0.24), (0, 2.30, 0.40), (1, 3.25, 0.62), (0, 4.35, 0.12), (1, 5.55, 0.30))
BRIDGES = (1.68, 4.95)


def at(lat, e, h=0.0):
    """(place, up, the way the river runs, the right hand of somebody going that way). Up is toward the core."""
    g = X * math.cos(e) + Z * math.sin(e)
    f = Z * math.cos(e) - X * math.sin(e)
    return g * (RW - h) + Y * lat * RW, -g, f, np.cross(-g, f)


def boat(w, lane, e0, phase, k):
    lat = LANES[lane]
    r = RW
    A, C = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    P = lambda x, h=0.0: at(lat, e0 + x / r, h)
    n, long_ = 20, 690.0
    Q = K / 1.9
    w.part = "hull"                                              # long, and hardly wider than the people
    for i in range(n):
        t = (i + 0.5) / n
        wide = 40 * Q * math.sin(math.pi * t) ** 0.6
        p, d, f, s = P((t - 0.5) * long_)
        for z in (-1, 1):
            w.plate(p + s * z * (wide + 2) + d * 23 * Q, W.unit(s * z - d * 0.35), f, (36 * Q, 7, long_ / n * 0.93), A)
        if t < 0.17 or t > 0.86:
            w.plate(p + d * 44 * Q, d, f, (wide * 1.5, 7, long_ / n * 0.93), W.BLUE)
    # the stroke: in at the catch, back, out, and forward again. swing is where the hands are, + toward the stern
    drive = phase < 0.45
    swing = math.cos(phase / 0.45 * math.pi) if drive else -math.cos((phase - 0.45) / 0.55 * math.pi)
    for i in range(4):
        p, d, f, s = P((i - 1.5) * STEP + 24)
        z = 1 if i % 2 else -1
        back = -f                                                # they sit with their backs to the finish
        w.part = "rower"
        hip = p + (d * 34 - f * 12 * swing) * Q
        lean = W.unit(d + back * 0.38 * swing)
        w.plate(hip + lean * 40 * Q, np.cross(lean, s), lean, (46 * Q, 23 * Q, 66 * Q), C)
        w.plate(hip + lean * 92 * Q, back, d, (26 * Q, 26 * Q, 28 * Q), W.BLUE)
        w.plate(hip + (lean * 92 + d * 20) * Q, d, f, (30 * Q, 9 * Q, 31 * Q), A)
        w.part = "oar"
        lock = p + (s * z * 62 + d * 64) * Q
        ang = 0.55 * swing                                       # the blade swings the other way from the hands
        v = W.unit(s * z * math.cos(ang) + f * math.sin(ang) + d * (-0.36 if drive else 0.10))
        for j in range(5):
            w.plate(lock + v * (-22 + 32 * j) * Q, d, v, (10 * Q, 10 * Q, 30 * Q), A if j > 2 else W.BLUE)
        tip = lock + v * 158 * Q
        w.plate(tip, W.unit(f - v * (f @ v)) if drive else W.unit(d - v * (d @ v)), v, (44 * Q, 8, 66 * Q), A)
        w.part = "arms"
        for q in (-1, 1):
            a = hip + (lean * 62 + s * q * 31 + back * 6) * Q
            b = hip + (lean * 40 + back * (44 + 22 * swing) + s * z * (14 + 13 * q * z)) * Q
            w.plate((a + b) / 2, W.unit(np.cross(b - a, s)), b - a, (13 * Q, 13 * Q, np.linalg.norm(b - a) * 0.92), C)
        w.part = "legs"
        for q in (-1, 1):
            a, b = hip + (back * 20 + s * q * 14) * Q, hip + (back * 58 + d * 14 + s * q * 14) * Q
            w.plate((a + b) / 2, d, b - a, (15 * Q, 15 * Q, np.linalg.norm(b - a) * 0.9), W.BLUE)
        w.part = "puddle"                                        # where it came out, last time
        pc, pd, pf, ps = P((i - 1.5) * STEP - 190)
        pc = pc + ps * z * 196
        for j in range(12):
            e = math.tau * j / 12
            o = pf * math.cos(e) + ps * math.sin(e)
            w.plate(pc + o * 34 + pd * 6, pd, np.cross(pd, o), (9, 6, 15.5), A)
    p, d, f, s = P(-2.45 * STEP)                                 # and the one who can see
    w.part = "cox"
    w.plate(p + d * 62, f, d, (34, 20, 44), W.TEAMS[2])
    w.plate(p + d * 99, f, d, (25, 25, 27), W.BLUE)
    w.plate(p + d * 118, d, f, (31, 8, 40), W.TEAMS[2])
    for j in range(3):
        w.plate(p + d * 99 + f * (24 + 15 * j), f, d, (15 + 10 * j, 11, 15 + 10 * j), W.TEAMS[2])
    w.part = "wake"
    for j in range(8):
        p, d, f, s = P(-375 - 42 * j)
        for z in (-1, 1):
            w.plate(p + s * z * (22 + 13 * j) + d * 5, d, W.unit(-f + s * z * 0.33), (12, 6, 38), W.BLUE if j % 2 else A)


def water(w):
    w.part = "water"
    n, m = 12, 92
    for j in range(n):
        for i in range(m):
            lat = -BANK + 2 * BANK * (j + 0.5) / n
            e = math.tau * (i + 0.5 * (j % 2)) / m
            p, d, f, s = at(lat, e, 5 * math.sin(9 * e + 12 * lat) - 13)
            w.plate(p, W.unit(d + f * 0.12 * math.cos(9 * e + 12 * lat)), f, (2 * BANK * RW / n * 0.90, 6, math.tau * RW / m * 0.92), W.BLUE)
    w.part = "buoy"
    for i in range(60):
        p, d, f, s = at(0.0, math.tau * i / 60, 6)
        w.plate(p, d, f, (18, 18, 18), W.TEAMS[2] if i % 5 == 0 else W.TEAMS[1])
    w.part = "bank"
    for sign in (-1, 1):
        for i in range(92):
            e = math.tau * i / 92
            p, d, f, s = at(sign * (BANK + 0.024), e, 12)
            w.plate(p, W.unit(d - Y * sign * 0.3), f, (46, 12, math.tau * RW / 92 * 0.93), W.TEAMS[0] if i % 2 else W.BLUE)
            if i % 4 == 1:
                w.sow(p + d * 8, d, (W.CLIMB, W.BED)[(i // 4) % 2])


def green(w):
    """The island in the middle, where everybody who got up for it is standing."""
    w.part = "grass"
    m = 26
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        n = max(4, round(math.tau * r / 60))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            g = X * math.cos(e) + Z * math.sin(e)
            d = g * math.cos(lat) + Y * math.sin(lat)
            f = Z * math.cos(e) - X * math.sin(e)
            w.plate(d * (G0 - 16 + 5 * math.sin(4 * e + 3 * lat)), d, f, (math.pi * G0 / m * 0.94, 8, math.tau * r / n * 0.94), W.TEAMS[0] if abs(lat) > 0.55 and (2 * i + j) % 5 < 2 else W.BLUE)
            if (3 * i + 7 * j) % 23 == 0:
                w.sow(d * (G0 - 8), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])
    for i in range(84):                                          # three deep, shouting
        row = i % 3
        lat = (-0.30, 0.0, 0.30)[row] + 0.05 * math.sin(2.7 * i)
        e = math.tau * (i // 3 + row / 3) / 28
        g = X * math.cos(e) + Z * math.sin(e)
        d = g * math.cos(lat) + Y * math.sin(lat)
        f = Z * math.cos(e) - X * math.sin(e)
        s = np.cross(d, f)
        p = d * (G0 - 8)
        hue = W.TEAMS[(i * 5 + i // 4) % 3]
        w.part = "crowd"
        for z in (-1, 1):
            w.plate(p + d * 21 + s * z * 9, f, d, (13, 13, 40), W.BLUE)
        w.plate(p + d * 62, f, d, (33, 19, 38), hue)
        w.plate(p + d * 93, f, d, (19, 19, 21), W.BLUE)
        for z in (-1, 1):
            w.plate(p + d * 98 + s * z * 25, f, W.unit(d + s * z * 0.35), (9, 9, 46), hue)
        if i % 4 == 2:                                           # flags, waved
            w.part = "flag"
            w.plate(p + d * 152 + s * 34, f, d, (7, 7, 82), W.BLUE)
            for q in range(4):
                w.plate(p + d * 168 + s * (52 + 27 * q), W.unit(f + s * 0.4 * math.cos(1.8 * q)), s, (46, 5, 25), W.TEAMS[(i + q // 2) % 3])
    for i in range(8):                                           # striped tents, for the tea
        sign = 1 if i % 2 else -1
        lat = sign * 0.92
        e = math.tau * (i + 0.35) / 8
        g = X * math.cos(e) + Z * math.sin(e)
        d = g * math.cos(lat) + Y * math.sin(lat)
        f = Z * math.cos(e) - X * math.sin(e)
        s = np.cross(d, f)
        p = d * (G0 - 6)
        w.part = "tent"
        for j in range(12):
            q = math.tau * j / 12
            o = f * math.cos(q) + s * math.sin(q)
            hue = W.TEAMS[(i // 2) % 3] if j % 2 else W.BLUE
            w.plate(p + o * 72 + d * 36, o, d, (34, 6, 66), hue)
            w.plate(p + o * 42 + d * 106, W.unit(o + d * 0.80), W.unit(d - o * 0.8), (20, 6, 82), hue)
        w.plate(p + d * 172, f, d, (8, 8, 60), W.TEAMS[2])


def bridges(w):
    for b, e in enumerate(BRIDGES):
        A = W.TEAMS[1 + b]
        n = 30
        for i in range(n):                                       # one low arch from grass to grass
            lat = -BANK - 0.06 + (2 * BANK + 0.12) * (i + 0.5) / n
            t = (i + 0.5) / n * 2 - 1
            h = 40 + 250 * (1 - t * t)
            p, d, f, s = at(lat, e, h)
            dl, dt = (2 * BANK + 0.12) / n, 2 / n
            v = W.unit(at(lat + dl / 2, e, 40 + 250 * (1 - (t + dt / 2) ** 2))[0] - at(lat - dl / 2, e, 40 + 250 * (1 - (t - dt / 2) ** 2))[0])
            up = W.unit(np.cross(v, f))
            up = up if up @ d > 0 else -up
            L_ = np.linalg.norm(at(lat + (2 * BANK + 0.12) / n, e, 40 + 250 * (1 - (t + 2 / n) ** 2))[0] - p)
            w.part = "bridge"
            for z in (-1, 0, 1):
                w.plate(p + f * z * 33, up, v, (30, 9, L_ * 0.94), W.BLUE if z == 0 else A)
            for z in (-1, 1):
                w.plate(p + f * z * 50 + up * 40, f, v, (7, 7, L_ * 0.94), A)
                w.plate(p + f * z * 50 + up * 20, f, up, (6, 6, 34), W.BLUE)
            if i % 5 == 2 and abs(t) < 0.8:
                w.part = "crowd"
                hue = W.TEAMS[(i + b) % 3]
                w.plate(p + d * 28 - f * 14, f, d, (21, 13, 40), hue)
                w.plate(p + d * 58 - f * 14, f, d, (14, 14, 16), W.BLUE)
        w.part = "pier"
        for lat in (0.0,):
            t = lat / (BANK + 0.06)
            h = 40 + 250 * (1 - t * t)
            for j in range(6):
                p, d, f, s = at(lat, e, 4 + (h - 14) * (j + 0.5) / 6)
                w.plate(p, f, d, (22, 30, (h - 14) / 6 * 0.94), A if j == 5 else W.BLUE)


def build(w):
    for k, (lane, e, phase) in enumerate(CREWS):
        boat(w, lane, e, phase, k)
    bridges(w)
    green(w)
    water(w)
    land.first(w, "cox", "oar", "rower", "hull", "bridge", "crowd", "tent", "arms", "legs", "pier", "flag", "puddle", "wake", "buoy", "bank", "grass", "water")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}


def river(lat, e, h, lat2, e2, h2, fov=84):
    p, d, *_ = at(lat, e, h)
    q, *_ = at(lat2, e2, h2)
    return look(p, q, fov, d)


SHOTS = {
    "whole": {"pos": (at(0.62, 0.42, 60)[0]).tolist(), "target": (at(-0.1, 2.9, 300)[0]).tolist(), "fov": 84, "up": Y.tolist()},
    "crew": river(-0.02, 0.62, 330, -0.20, 0.25, 40),
    "lane": river(-0.02, 1.55, 260, 0.20, 1.02, 60),
    "cox": river(-0.10, -0.32, 260, -0.20, 0.25, 70, 84),
    "bridge": river(-0.02, 2.35, 230, 0.0, 1.68, 150, 88),
    "second": river(-0.02, 3.62, 370, 0.20, 3.2, 30, 84),
}
PARTS = {"nucleus": "Viaducts", "membrane": "Dinghies", "cytoplasm": ("Puddle", "streams"), "sky": "Moonroad"}
FLORA = [
    {"species": "Willow", "element": "Space", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cattail", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dragonfly", "Charge", 6), ("Swallow", "Time", 6), ("Crane", "Space", 3), ("Beetle", "Mass", 4))]
HIVES = []
