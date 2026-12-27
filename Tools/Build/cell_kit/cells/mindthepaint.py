"""One ship going through a frozen sea, by climbing on to it and sitting down.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "mindthepaint"
SEED = 3133
NAME = "You Climb Up and Then You Sit on It"
DESCRIPTION = "People think that she cuts through the ice. She does not. She runs up on top of it, because of the shape of her front, and stands there for a moment looking surprised, and then she is too heavy and goes through. Then she does it again. She has been doing it one and a half times round the core, and behind her there is a road of black water with the broken ice stood up on both sides of it as tall as houses. Fly up the road, between the slabs, and over the ship. A bear has come to see who is making all that noise."
ORIGIN = {
    "maker": "a very heavy ship with a round chin",
    "today": "what freezes here stays shut",
    "needs": "ice that bends, and bends, and then does not",
}
G0 = 456.0
H = W.frame([0.36, 0.34, 0.87], [-0.22, 0.90, -0.37])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

LONG = math.tau * 1.45


def track(t):
    """Where she has been; t is 0 at the ship's bow and runs back round the core."""
    q = -t
    lat = 0.62 * (t / LONG) * 1.55 - 0.18 + 0.10 * math.sin(2.2 * t)
    d = (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat) + Y * math.sin(lat)
    return d


def way(t):
    d = track(t)
    v = track(t - 0.01) - track(t + 0.01)
    v = W.unit(v - d * (v @ d))
    return d, v, np.cross(d, v)


ROAD = np.array([track(LONG * i / 400) for i in range(401)])


def away(d):
    """How far from the road, and how far back along it."""
    g = ROAD @ d
    i = int(np.argmax(g))
    return G0 * math.acos(min(1, g[i])), LONG * i / 400


def slabs(w):
    """What was a floor, on edge."""
    m = 84
    for i in range(m):
        t = 0.10 + (LONG - 0.10) * (i + 0.5) / m
        d, v, s = way(t)
        old = t / LONG
        for z in (-1, 1):
            for g in range(3):
                h = (112, 92, 70)[g] * (0.74 + 0.42 * (((i * 7 + 3 * g + (z > 0)) * 0.618) % 1)) * (1 - 0.35 * old)
                tilt = (0.30, 0.72, 1.12)[g] + 0.16 * math.sin(2.3 * i + g)
                u = W.unit(d * math.cos(tilt) + s * z * math.sin(tilt) + v * 0.16 * math.sin(1.7 * i + 2 * g))
                side = W.unit(np.cross(u, v))
                c = d * (G0 + 26) + s * z * (66 + 34 * g) + u * h * 0.42
                w.part = "slab"
                hue = (A, W.BLUE, B)[g]
                wide = LONG * G0 / m * (0.95 + 0.4 * (g % 2))
                w.plate(c, side, u, (wide, 10, h), hue)
    w.part = "water"
    for i in range(120):
        t = 0.05 + (LONG - 0.05) * (i + 0.5) / 120
        d, v, s = way(t)
        if i % 3 == 1:
            for z in (-1, 0, 1):
                w.plate(d * (G0 + 4) + s * 34 * z + v * 9 * z * z, d, v + s * 0.4 * z, (9, 5, 36), W.BLUE)
        if i % 7 == 3:                                            # bits that have bobbed up again
            w.part = "brash"
            w.plate(d * (G0 + 12) + s * 30 * math.sin(i), W.unit(d + s * 0.4 * math.sin(3 * i)), v + s * math.sin(i), (30, 11, 38), A)
            w.part = "water"


def ship(w):
    d, v, s = way(0.0)
    c = d * (G0 + 40)
    u = W.unit(d + v * -0.10)                                     # nose up
    v = W.unit(v + d * 0.10)
    K = 1.32
    P = lambda x, y, z: c + (s * x + v * y + u * z) * K
    n = 15
    L = 470.0
    w.part = "hull"
    for i in range(n):
        t = (i + 0.5) / n
        y = L * (t - 0.60)
        full = min(1, 2.6 * t + 0.35) * math.sqrt(max(0.0, 1 - max(0, (t - 0.62) / 0.40) ** 2))
        for g in range(5):
            z = 14 + 27 * g
            r = 66 * full * (0.72 + 0.085 * g)
            rake = max(0, t - 0.55) * 3.2 * (g - 4) * 13
            for x in (-1, 1):
                w.plate(P(x * r, y + rake, z), W.unit(s * x + v * max(0, t - 0.6) * 1.9 - u * 0.25), v, (25 * K, 18, L / n * 1.06 * K), B if g == 4 else W.BLUE if g == 3 else C)
        r = 66 * full * 1.06
        w.plate(P(0, y, 142), u, v, (max(12, 2 * r - 14) * K, 8, L / n * 0.95 * K), W.BLUE if i % 2 else A)
    w.part = "house"
    for g in range(2):
        h, k = 166 + 40 * g, 1 - 0.22 * g
        for x in (-1, 1):
            for j in range(4):
                w.plate(P(x * 50 * k, -120 + (j - 1.5) * 38 * k, h), s, v, (34 * K, 12, 34 * k * K), C if g % 2 == 0 else (B if j % 2 else W.BLUE))
        for y in (-1, 1):
            for j in range(3):
                w.plate(P((j - 1) * 33 * k, -120 + y * 78 * k, h), v, s, (34 * K, 12, 30 * k * K), (C if g % 2 == 0 else (W.BLUE if j % 2 else B)))
        w.plate(P(0, -120, h + 20), u, v, (112 * k * K, 7, 166 * k * K), W.BLUE)
    w.part = "funnel"
    for g in range(4):
        for j in range(8):
            q = math.tau * j / 8
            o = s * math.cos(q) + v * math.sin(q)
            w.plate(P(0, -160, 244 + 25 * g) + o * 38, o, u, (27, 10, 32), B if g != 2 else C)
    for g in range(9):
        a = 0.5 * g
        for x in (-1, 0, 1):
            w.plate(P(16 * math.sin(a) + x * (17 + 3 * g), -178 - 34 * g, 352 + 10 * g + 9 * (x == 0)), u + s * x * 0.7, v + s * math.cos(a) * 0.4, (26 + 5 * g, 12, 48), W.BLUE)
    w.part = "mast"
    for g in range(4):
        w.plate(P(0, 70, 164 + 44 * g), s, u, (14, 14, 56), C)
    for g in range(3):
        w.plate(P(0, 70 - 0 * g, 236 + 30 * g), v, s, (10, 10, 100 - 26 * g), C)
    w.part = "crack"                                              # what she is about to go through
    for k in range(7):
        a = (k - 3) * 0.42
        p = P(0, 190, 0)
        p = W.unit(p) * (G0 + 27)
        for g in range(6):
            o = v * math.cos(a) + s * math.sin(a)
            e = W.unit(p)
            o = W.unit(o - e * (o @ e))
            q = W.unit(p + o * (28 + 3 * g)) * (G0 + 27)
            w.plate((p + q) / 2, e, q - p, (13 - 1.6 * g, 9, np.linalg.norm(q - p)), C)
            p = q
            a += 0.35 * math.sin(2.7 * g + 1.9 * k)
    w.part = "people"
    for k in range(6):
        person(w, P((-38, 38, -30, 32, 0, 14)[k], (10, 40, 120, 100, 168, -30)[k], 147), u, v, (A, B, A, C, B, A)[k], (C, C, B, A, C, B)[k], ((0.3, 0.3), (1.5, 0.3), (2.7, 0.4))[k % 3], 0.9)


def bear(w):
    d, v, s = way(-0.62)
    c = W.unit(d * G0 + s * 95)
    f = W.unit(-v - s * 0.35)
    f = W.unit(f - c * (f @ c))
    s = np.cross(c, f)
    K = 1.55
    P = lambda x, y, z: c * (G0 + 24) + (s * x + f * y + c * z) * K
    w.part = "bear"
    for x in (-1, 1):
        for y in (-1, 1):
            w.plate(P(15 * x, 28 * y, 15), f, c, (15 * K, 15 * K, 32 * K), A)
    for g in range(4):
        r = (23, 26, 24, 18)[g]
        for j in range(7):
            q = math.tau * j / 7
            o = s * math.cos(q) + c * math.sin(q)
            w.plate(P(0, -30 + 21 * g, 46 + g) + o * r * K, o, f, (r * 0.9 * K, 8 * K, 20 * K), A)
    w.plate(P(0, 48, 56), f, c, (17 * K, 25 * K, 21 * K), A)
    w.plate(P(0, 66, 53), f, c, (11 * K, 17 * K, 11 * K), A)
    w.plate(P(0, 76, 55), f, c, (7 * K, 5 * K, 6 * K), C)
    for x in (-1, 1):
        w.plate(P(8 * x, 44, 69), f, c, (7 * K, 5 * K, 7 * K), A)
        w.plate(P(5 * x, 61, 61), f, c, (4 * K, 4 * K, 4 * K), C)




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


def ice(w):
    """Floes: every place belongs to the nearest of a few hundred points, and the edges are left open."""
    w.part = "ice"
    P = np.asarray(W.fibonacci(330), float)
    P = np.array([W.unit(p + 0.035 * np.array([math.sin(7.1 * i), math.sin(5.3 * i + 1), math.sin(9.7 * i + 2)])) for i, p in enumerate(P)])
    size = 2 * G0 * math.sqrt(math.pi / 330) * 0.80
    for i, d in enumerate(P):
        far, t = away(d)
        if far < 96:
            continue
        s, f = W.tangent_pair(d)
        a = 1.9 * i
        e = s * math.cos(a) + f * math.sin(a)
        g = np.cross(d, e)
        wob = 0.05 * math.sin(3.3 * i)
        for k in range(3):                                        # three strips to a floe, the middle one longest
            w.plate(d * (G0 + 14 + 5 * (i % 3)) + e * (k - 1) * size * 0.31, W.unit(d + e * wob), g, (size * 0.30, 20, size * (0.94 if k == 1 else 0.66)), W.BLUE if i % 9 else A)
        if i % 6 == 0:                                            # a ridge of old ice
            for k in range(4):
                w.plate(d * (G0 + 32) + g * (k - 1.5) * size * 0.2, W.unit(e + d * 0.5 * math.sin(k + i)), d + e * 0.4, (size * 0.19, 9, 26 + 13 * (k % 3)), B)
        if i % 3 == 0:
            w.sow(d * (G0 + 24), d, (W.BED, W.CLIMB, W.LEDGE)[i // 3 % 3])


def core(w):
    """The black water, and it goes a long way down."""
    ball(w, 32, 12, lambda lat, q: (W.BLUE, -6))


def build(w):
    ship(w)
    bear(w)
    slabs(w)
    ice(w)
    core(w)
    land.first(w, "people", "bear", "mast", "house", "funnel", "hull", "crack", "slab", "brash", "ice", "water", "core")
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




def back(t, r, off, t2, r2, off2, fov):
    d, v, s = way(t)
    e, _, z = way(t2)
    return look(d * r + s * off, e * r2 + z * off2, fov, d)


SHOTS = {
    "whole": back(1.1, 1020, -420, 0.1, 470, 0, 96),
    "road": back(1.55, 560, 0, 0.5, 590, 0, 104),
    "ship": back(0.42, 760, 330, -0.02, 560, 0, 94),
    "bear": back(-1.02, 640, 180, -0.30, 580, 30, 96),
    "bow": back(-0.62, 700, -190, 0.0, 560, 0, 94),
    "old": back(5.2, 800, -300, 6.4, 480, 0, 104),
}
PARTS = {"nucleus": "Flotilla", "membrane": "Icebergtall", "cytoplasm": ("Moorings", "streams"), "sky": "Rookery"}
FLORA = [
    {"species": "SeaPen", "element": "Space", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.24},
    {"species": "Bladderwrack", "element": "Mass", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.24},
    {"species": "SeaHolly", "element": "Charge", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.24},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 4), ("Ray", "Mass", 3), ("Hare", "Time", 3), ("Firefly", "Charge", 4))]
HIVES = []
