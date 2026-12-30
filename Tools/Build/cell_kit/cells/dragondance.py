"""The one at the back has no idea what is going on, and has not had for twenty minutes.
"""
import math

import numpy as np

import land
import world as W

KEY = "dragondance"
SEED = 2087
NAME = "Thirty Pairs of Feet"
DESCRIPTION = "A dragon of paper and silk is out in the street, half as long again as the way round the world, held up on poles by thirty people who can see nothing but the person in front. It is after the pearl, which is on a stick, and somebody is running with it. The dragon is hollow all the way through. Fly in at the mouth, over the tongue, and see how long it takes to come out at the tail."
ORIGIN = {
    "maker": "a street, all winter, with bamboo and glue",
    "today": "the long creatures here have their own legs",
    "needs": "one animal that thirty people can agree to be",
}
G0 = 456.0
H = W.frame([0.28, 0.90, 0.32], [0.94, -0.30, 0.06])
X, Y, Z = H[:, 0], H[:, 1], H[:, 2]
LAPS = 1.62
BODY = 74.0


def spine(t):
    """t runs from the tail to the head."""
    e = math.tau * LAPS * t
    lat = -0.86 + 1.60 * t + 0.13 * math.sin(math.tau * 5 * t)
    r = 722 + 62 * math.sin(math.tau * 8.5 * t + 0.6) + 95 * max(0, t - 0.90) / 0.10
    return (X * math.cos(e) + Z * math.sin(e)) * math.cos(lat) * r + Y * math.sin(lat) * r


def dragon(w):
    L = W.resample(np.array([spine(t) for t in np.linspace(0, 1, 900)]), 41)
    n = len(L) - 1
    for j in range(n):
        t = (j + 0.5) / n
        c, v = (L[j] + L[j + 1]) / 2, W.unit(L[j + 1] - L[j])
        u = W.unit(c - v * (c @ v))
        s = np.cross(u, v)
        r = BODY * min(1, 0.22 + 2.8 * t) * (1 if t < 0.95 else 1 - 2.2 * (t - 0.95))
        m = 12
        band = (j // 6) % 2
        for i in range(m):
            e = math.tau * (i + 0.5) / m
            o = u * math.cos(e) + s * math.sin(e)
            low = math.cos(e) < -0.6
            w.part = "belly" if low else "scale"
            hue = W.TEAMS[2] if low else W.TEAMS[0] if (i + j) % 2 else (W.TEAMS[1] if band else W.BLUE)
            w.plate(c + o * r, W.unit(o - v * (0.0 if low else 0.20)), v, (math.tau * r / m * 0.92, 5, 41 * (0.93 if low else 0.90)), hue)
        w.part = "fin"
        tall = 46 * min(1, 0.4 + 2 * t) * (1 if j % 2 else 0.72)
        w.plate(c + u * (r + tall * 0.52), s, W.unit(u - v * 0.55), (30, 6, tall), W.TEAMS[2])
        if j % 14 == 9 and t < 0.97:                             # a frill at every joint
            for i in range(9):
                e = -1.9 + 3.8 * i / 8
                o = u * math.cos(e) + s * math.sin(e)
                w.plate(c + o * (r + 15), W.unit(v + o * 0.35), W.unit(o - v * 0.8), (22, 4, 34), W.TEAMS[1] if i % 2 else W.TEAMS[2])
    tail = L[0]                                                  # and a tail like a flame
    v = W.unit(L[0] - L[1])
    u = W.unit(tail - v * (tail @ v))
    s = np.cross(u, v)
    w.part = "fin"
    for i in range(9):
        a = 0.24 * (i - 4)
        g = W.unit(v * math.cos(a) + u * math.sin(a))
        for q in range(3):
            w.plate(tail + g * (38 + 38 * q), s, W.unit(g + u * 0.2 * math.sin(2 * q + i)), (18 - 4 * q, 6, 36), W.TEAMS[2] if i % 2 else W.TEAMS[1])
    head(w, L[-1], W.unit(L[-1] - L[-2]))


def head(w, c, v):
    u = W.unit(c - v * (c @ v))
    s = np.cross(u, v)
    q = 1.72
    P = lambda x, y, z: c + (s * x + v * y + u * z) * q
    w.part = "head"
    for j in range(7):                                           # the skull, and the top jaw running out of it
        y = 6 + 17 * j
        wide = (46, 52, 50, 43, 37, 34, 30)[j]
        top = (40, 46, 42, 31, 25, 25, 28)[j]
        for i in (-2, -1, 0, 1, 2):
            a = i * 0.50
            o = s * math.sin(a) + u * math.cos(a)
            w.plate(P(wide * math.sin(a), y, top * math.cos(a) + 6), W.unit(s * math.sin(a) * top + u * math.cos(a) * wide), v, (wide * 0.47 * q, 6, 16.2 * q), W.TEAMS[1] if j == 6 or abs(i) == 2 else W.TEAMS[0] if (i + j) % 2 else W.BLUE)
    for j in range(6):                                           # the jaw, hanging open
        y, z = 14 + 16 * j, -32 - 8.0 * j
        for i in (-1, 0, 1):
            w.plate(P(i * (22 - 1.5 * j), y, z + 4 * abs(i)), W.unit(u + v * 0.45 - s * i * 0.35), W.unit(v - u * 0.5), ((21 - 1.5 * j) * q, 6, 17 * q), W.TEAMS[1] if i else W.TEAMS[2])
    w.part = "tooth"
    for j in range(5):
        for z in (-1, 1):
            w.plate(P(z * (36 - 2.0 * j), 52 + 15 * j, 5), s, u, (7 * q, 6 * q, (20 if j == 3 else 12) * q), W.BLUE)
            w.plate(P(z * (25 - 1.6 * j), 34 + 15 * j, -28 - 8 * j), s, u, (6 * q, 5 * q, 12 * q), W.BLUE)
    for z in (-1, 1):
        w.part = "eye"
        e = P(z * 40, 44, 50)
        g = W.unit(s * z + v * 0.7 + u * 0.35)
        x, y = W.tangent_pair(g)
        w.plate(e + g * 17, g, x, (17 * q, 8, 17 * q), W.TEAMS[1])
        for i in range(10):
            o = x * math.cos(math.tau * i / 10) + y * math.sin(math.tau * i / 10)
            w.plate(e + g * 12 + o * 15 * q, W.unit(g + o * 0.5), np.cross(g, o), (11 * q, 6, math.tau * 15 * q / 10 * 0.92), W.BLUE)
        w.part = "horn"
        pts = [P(z * (24 + 26 * t + 10 * math.sin(3 * t)), 18 - 78 * t, 48 + 62 * math.sin(1.5 * t)) for t in np.linspace(0, 1, 20)]
        R = W.resample(np.array(pts), 25)
        for i, (a, b) in enumerate(zip(R[:-1], R[1:])):
            w.plate((a + b) / 2, s, b - a, (24 - 2.4 * i, 24 - 2.4 * i, np.linalg.norm(b - a) * 0.95), W.TEAMS[2])
            if i in (3, 5):
                w.plate((a + b) / 2 + u * 24, s, W.unit(u + v * 0.6), (12, 12, 40), W.TEAMS[2])
        w.part = "mane"
        for i in range(8):
            a = -0.9 + 0.36 * i
            o = W.unit(s * z * math.cos(a) + u * math.sin(a))
            for k in range(3):
                w.plate(P(0, 2 - 17 * k, 2) + o * (55 + 9 * k) * q, W.unit(v + o * 0.4), W.unit(o - v * 1.1), (16 * q, 5, 26 * q), (W.TEAMS[2], W.TEAMS[1], W.TEAMS[2])[k])
        w.part = "whisker"
        pts = [P(z * (30 + 72 * t), 112 + 24 * math.sin(5 * t), 18 + 26 * math.sin(4.2 * t) - 60 * t) for t in np.linspace(0, 1, 24)]
        R = W.resample(np.array(pts), 24)
        for i, (a, b) in enumerate(zip(R[:-1], R[1:])):
            w.plate((a + b) / 2, u, b - a, (9 - 0.6 * i, 9 - 0.6 * i, np.linalg.norm(b - a) * 0.95), W.TEAMS[2])
        w.part = "head"
        w.plate(P(z * 13, 124, 36), W.unit(v + u * 0.5), u, (17 * q, 12 * q, 15 * q), W.TEAMS[1])
    w.part = "tongue"
    for i in range(6):
        w.plate(P(0, 44 + 15 * i, -26 - 5 * i + 3 * math.sin(1.4 * i)), W.unit(u + v * 0.3), W.unit(v - u * 0.3), (19 * q, 5, 14 * q), W.TEAMS[2])
    w.part = "beard"
    for i in range(7):
        w.plate(P((i - 3) * 7, 92 - 2 * abs(i - 3), -98 - 3 * (i % 2)), v, W.unit(-u + v * 0.25), (6 * q, 5, 38 * q), W.TEAMS[2] if i % 2 else W.TEAMS[1])


def person(w, base, u, f, tall, hue, trim, stride, reach, part="dancer"):
    s = np.cross(u, f)
    q = tall / 100.0
    P = lambda x, y, z: base + (s * x + f * y + u * z) * q
    w.part = part
    w.plate(P(0, 0, 63), f, u, (25 * q, 14 * q, 28 * q), hue)
    w.plate(P(0, 0, 46), f, u, (21 * q, 15 * q, 7 * q), trim)
    w.plate(P(0, 1, 89), f, u, (14 * q, 14 * q, 16 * q), W.BLUE)
    w.plate(P(0, 0, 98), u, f, (16 * q, 5 * q, 16 * q), trim)
    for x, z in ((7, 1), (-7, -1)):
        v = W.unit(-u * math.cos(stride) + f * math.sin(stride) * z)
        w.plate(P(x, 0, 44) + v * 21 * q, np.cross(v, s), v, (11 * q, 11 * q, 39 * q), trim)
    for x, a in ((16, reach[0]), (-16, reach[1])):
        v = W.unit(-u * math.cos(a) + f * math.sin(a) - s * np.sign(x) * 0.25)
        w.plate(P(x, 0, 73) + v * 17 * q, np.cross(v, s), v, (8 * q, 8 * q, 32 * q), hue)
    return P


def dancers(w):
    for i in range(30):
        t = 0.030 + 0.925 * i / 29
        c = spine(t)
        v = W.unit(spine(t + 0.002) - spine(t - 0.002))
        u = W.unit(c)
        f = W.unit(v - u * (v @ u))
        r = np.linalg.norm(c)
        P = person(w, u * (G0 - 4), u, f, 128, W.TEAMS[1] if i % 2 else W.TEAMS[0], W.TEAMS[2], 0.55 * (1 if i % 2 else -1), (1.9, 2.3))
        w.part = "pole"
        a, b = u * (G0 + 74) + f * 30, c - u * BODY * min(1, 0.22 + 2.8 * t) * 1.06
        n = max(2, round(np.linalg.norm(b - a) / 34))
        for j in range(n):
            w.plate(a + (b - a) * (j + 0.5) / n, f, b - a, (8, 8, np.linalg.norm(b - a) / n * 0.95), W.BLUE if j % 2 else W.TEAMS[2])
    e = spine(1.0)                                               # the one with the pearl
    v = W.unit(spine(1.0) - spine(0.996))
    u0 = W.unit(e)
    f = W.unit(v - u0 * (v @ u0))
    d = W.unit(u0 * math.cos(0.60) + f * math.sin(0.60))
    f = W.unit(f - d * (f @ d))
    person(w, d * (G0 - 4), d, f, 150, W.TEAMS[2], W.TEAMS[1], 0.62, (2.6, 2.4), "runner")
    pearl = d * 850 - f * 40
    w.part = "pearl"
    for i, o in enumerate(W.fibonacci(70)):
        w.plate(pearl + o * 62, o, W.tangent_pair(o)[0], (22, 7, 22), W.TEAMS[2] if i % 3 else W.BLUE)
    x, y = W.tangent_pair(d)
    for i in range(12):                                          # on fire, traditionally
        a = math.tau * i / 12
        o = x * math.cos(a) + y * math.sin(a)
        for q in range(2):
            w.plate(pearl + W.unit(o + d * 0.35) * (84 + 30 * q), np.cross(d, o), W.unit(o + d * (0.5 + 0.5 * q) + np.cross(d, o) * 0.4), (20 - 7 * q, 6, 32), W.TEAMS[2] if q else W.TEAMS[1])
    a, b = d * (G0 + 105) + f * 20, pearl - d * 66
    w.part = "pole"
    for j in range(7):
        w.plate(a + (b - a) * (j + 0.5) / 7, f, b - a, (9, 9, np.linalg.norm(b - a) / 7 * 0.95), W.BLUE if j % 2 else W.TEAMS[2])


def street(w):
    path = [spine(t) for t in np.linspace(0, 1, 160)]
    path = [p / np.linalg.norm(p) for p in path]
    w.part = "street"
    m = 38
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        n = max(3, round(math.tau * r / 52))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            d = Y * math.sin(lat) + (X * math.cos(e) + Z * math.sin(e)) * math.cos(lat)
            g = Z * math.cos(e) - X * math.sin(e)
            w.plate(d * (G0 - 12), d, g, (math.pi * G0 / m * 0.92, 8, math.tau * r / n * 0.92), W.TEAMS[2] if (i * 5 + j * 3) % 23 == 0 else W.BLUE)
            near = max(float(d @ p) for p in path)
            if near < math.cos(0.30) and (3 * i + 5 * j) % 7 == 0:
                w.sow(d * (G0 - 6), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])
    n = 0
    for i, d in enumerate(W.fibonacci(150)):                     # those who came to look, with lanterns, and drums
        near = max(range(len(path)), key=lambda q: path[q] @ d)
        ang = math.acos(max(-1, min(1, float(path[near] @ d))))
        if not 0.24 < ang < 0.95:
            continue
        g = W.unit(path[near] - d * (path[near] @ d))
        n += 1
        hue = W.TEAMS[n % 3]
        if n % 7 == 3:                                           # a drum
            w.part = "drum"
            person(w, d * (G0 - 6) - g * 46, d, g, 104, hue, W.TEAMS[(n + 1) % 3], 0.2, (1.9, 1.3), "crowd")
            w.part = "drum"
            for q in range(12):
                a = math.tau * q / 12
                x, y = W.tangent_pair(d)
                o = x * math.cos(a) + y * math.sin(a)
                w.plate(d * (G0 + 24) + g * 30 + o * 38, o, d, (18.4, 6, 48), W.TEAMS[1] if q % 2 else W.TEAMS[2])
            w.plate(d * (G0 + 50) + g * 30, d, g, (54, 6, 54), W.BLUE)
            continue
        person(w, d * (G0 - 6), d, g, 96, hue, W.TEAMS[(n + 1) % 3], 0.15, (2.4, 0.4), "crowd")
        if n % 2 == 0:                                           # a lantern on a stick
            w.part = "lantern"
            s = np.cross(d, g)
            for q in range(4):
                w.plate(d * (G0 + 84 + 34 * q) + s * 14 + g * 14, s, d, (6, 6, 32), W.BLUE)
            c = d * (G0 + 236) + s * 14 + g * 14
            for h, r in ((-19, 21), (0, 27), (19, 21)):
                for q in range(8):
                    a = math.tau * (q + 0.5) / 8
                    o = s * math.cos(a) + g * math.sin(a)
                    w.plate(c + d * h + o * r, W.unit(o + d * h * 0.02), d, (math.tau * r / 8 * 0.90, 4, 17.5), hue if h else W.TEAMS[2])
            for q in range(3):
                w.plate(c - d * (38 + 11 * q) + s * (q - 1) * 7, s, d, (5, 5, 20), W.TEAMS[2])


def build(w):
    dragon(w)
    dancers(w)
    street(w)
    land.first(w, "eye", "tooth", "horn", "tongue", "whisker", "head", "beard", "pearl", "runner", "dancer", "mane", "scale", "belly", "fin", "pole", "drum", "lantern", "crowd", "street")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}


def along(t, side, ahead, h, look_t, lift=0, fov=86):
    c = spine(t)
    v = W.unit(spine(min(1, t + 0.004)) - spine(t - 0.004))
    u = W.unit(c)
    return look(c + np.cross(u, v) * side + v * ahead + u * h, spine(look_t) + u * lift, fov, u)


SHOTS = {
    "whole": {"azimuth": 60, "elevation": 26, "radius": 1000, "distance": 0.95, "centreOrigin": True, "fov": 64},
    "head": along(0.985, 300, 330, 60, 0.997, 30),
    "side": along(0.60, -330, 120, 60, 0.57, -60),
    "under": along(0.42, 170, -170, -150, 0.46, -60, 92),
    "inside": along(0.75, 0, 0, 8, 0.785, 0, 96),
    "tail": along(0.03, 290, -190, 90, 0.05, -40),
}
PARTS = {"nucleus": "Masks", "membrane": "Goldenallover", "cytoplasm": ("Fireworks", "streams"), "sky": "Doyouneedahand"}
FLORA = [
    {"species": "Lotus", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Orchid", "element": "Charge", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Tendril", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 7), ("Crane", "Space", 3), ("Beetle", "Mass", 4), ("Swallow", "Time", 6))]
HIVES = []
