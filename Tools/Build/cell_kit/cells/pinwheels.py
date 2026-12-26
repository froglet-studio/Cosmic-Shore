"""You have to blow from the side. No, the other side. Give it here.
"""
import math

import numpy as np

import land
import world as W

KEY = "pinwheels"
SEED = 1987
NAME = "Blow on It"
DESCRIPTION = "Paper pinwheels on long sticks, planted all over a hill of sand, every one with its corners folded in to a pin and every one going round. The wind comes past in long loose threads. Fly at a wheel from the front, slip into the fold of one sail and out behind it, and follow the wind on to the next."
ORIGIN = {
    "maker": "somebody with coloured paper, a pin and a windy day",
    "today": "the wind here moves whoever is flying, and turns nothing",
    "needs": "a flower that turns to show which way the air is going",
}
G0 = 456.0
H = W.frame([0.30, 0.86, 0.42], [0.92, -0.32, 0.0])
WIND = W.unit([0.55, 0.35, -0.75])
#          how long the stick is, how big the wheel, how many sails
SIZES = ((400, 178, 4), (330, 140, 6), (430, 190, 5), (300, 125, 4), (380, 165, 8), (270, 112, 5), (440, 172, 6), (350, 150, 4))
SPOTS = [d for d in W.fibonacci(17)]


def breeze(p):
    """The way the air goes: round the world, with a wander in it."""
    d = W.unit(p)
    v = np.cross(d, WIND) + 0.45 * np.cross(d, W.unit([math.sin(2.5 * d[1]), 0.4, math.cos(2.1 * d[0])]))
    return W.unit(v - d * (v @ d))


def wheel(w, c, n, up, R, sails, turn, hues):
    """Each sail is a corner of the paper, folded over toward the pin so that it makes a scoop."""
    x = W.unit(np.cross(n, up))
    y = np.cross(x, n)
    step = math.tau / sails
    rows, cols = 6, 6
    for k in range(sails):
        front, back = hues[k % len(hues)], W.BLUE

        def at(t, s):
            """t out from the pin, s from the flat edge over to the folded corner"""
            a = turn + step * k + step * (0.84 * math.sin(2.05 * s) / math.sin(2.05 * 0.766))
            lift = 0.52 * (1 - math.cos(2.6 * s)) / 2 * (0.35 + 0.65 * t)
            r = R * t * (1 - 0.55 * s ** 1.5)
            return c + (x * math.cos(a) + y * math.sin(a)) * r + n * R * lift * min(1, 4 / sails + 0.25)
        for i in range(rows):
            t = 0.12 + 0.88 * (i + 0.5) / rows
            for j in range(cols):
                s = (j + 0.5) / cols
                p = at(t, s)
                du, dv = at(t + 0.02, s) - at(t - 0.02, s), at(t, s + 0.02) - at(t, s - 0.02)
                long = np.linalg.norm(dv) / 0.04 / cols
                if long < 5:
                    continue
                nn = W.unit(np.cross(du, dv))
                w.plate(p, nn, dv, (np.linalg.norm(du) / 0.04 * 0.88 / rows * 0.92, 4, long * 0.93), front if s < 0.55 else hues[(k + 1) % len(hues)] if i > 3 else back)
    for h, r, hue in ((0.60, 0.10, hues[-1]), (0.69, 0.06, W.BLUE)):
        w.plate(c + n * R * h * min(1, 4 / sails + 0.25), n, x, (R * r * 2, 8, R * r * 2), hue)


def wheels(w):
    for k, d in enumerate(SPOTS):
        tall, R, sails = SIZES[k % 8]
        a, b = W.tangent_pair(d)
        v = W.unit(d + 0.16 * (a * math.cos(2.7 * k) + b * math.sin(2.7 * k)))
        root = d * (G0 - 20)
        top = root + v * tall
        n = -breeze(top)                                         # they all face into it
        n = W.unit(n - v * (n @ v) * 0.85)
        A, B, C = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]
        w.part = "sail"
        hues = (A, C) if sails % 2 == 0 else (A, B, C, A, C)[:sails]
        wheel(w, top + n * 26, n, v, R, sails, 0.7 * k, hues)
        w.part = "stick"
        m = round(tall / 38)
        for i in range(m):
            w.plate(root + v * tall * (i + 0.5) / m, n, v, (13, 13, tall / m * 0.96), B if i % 2 else W.BLUE)
        w.plate(top + n * 12, n, v, (9, 28, 9), W.TEAMS[1])
        w.sow(root + a * 42 + d * 9, d, (W.BED, W.CLIMB, W.LEDGE)[k % 3])
        w.sow(root - b * 48 + d * 9, d, (W.CLIMB, W.LEDGE, W.BED)[k % 3])


def wind(w):
    """You can see it, just."""
    w.part = "wind"
    rng = np.random.default_rng(SEED)
    for k in range(34):
        d = W.fibonacci(34)[k]
        p = d * rng.uniform(620, 1060)
        r = np.linalg.norm(p)
        pts = [p]
        for i in range(60):
            q = pts[-1] + breeze(pts[-1]) * 11
            pts.append(W.unit(q) * (r + 26 * math.sin(0.14 * i + k)))
        if k % 3 == 0:                                           # the end curls over
            v = W.unit(pts[-1] - pts[-2])
            u = W.unit(pts[-1])
            for i in range(26):
                a = 0.24 * i
                pts.append(pts[60] + (v * math.sin(a) + u * (1 - math.cos(a))) * (44 - 1.1 * i))
        L = W.resample(np.array(pts), 27)
        m = len(L) - 1
        for i in range(m):
            t = (i + 0.5) / m
            w.plate((L[i] + L[i + 1]) / 2, W.unit(L[i]), L[i + 1] - L[i], (10 * math.sin(math.pi * (0.1 + 0.85 * t)), 4, 22), W.TEAMS[0] if k % 2 else W.BLUE)


def beach(w):
    """Buckets, spades, and what was made with them."""
    spots = [d for d in W.fibonacci(40) if max(d @ q for q in SPOTS) < 0.957][:11]
    for k, d in enumerate(spots):
        a, b = W.tangent_pair(d)
        A, C = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
        root = d * (G0 - 14)
        if k % 3 == 0:                                           # a bucket and spade
            v = W.unit(d + a * 0.35)
            x, _ = W.tangent_pair(v)
            y = np.cross(v, x)
            w.part = "bucket"
            for h in range(3):
                r = 25 + 5 * h
                for i in range(11):
                    e = math.tau * (i + 0.5 * (h % 2)) / 11
                    o = x * math.cos(e) + y * math.sin(e)
                    w.plate(root + v * (13 + 21 * h) + o * r, W.unit(o - v * 0.2), np.cross(v, o), (20, 5, math.tau * r / 11 * 0.95), A if h != 1 else C)
            for i in range(9):
                e = math.pi * (i + 0.5) / 9
                w.plate(root + v * 66 + x * 38 * math.cos(e) + v * 38 * math.sin(e), y, -x * math.sin(e) + v * math.cos(e), (6, 6, 13), W.BLUE)
            s = W.unit(d + b * 0.4)
            c = root + b * 75
            for h in range(3):
                w.plate(c + s * (40 + 26 * h), a, s, (9, 9, 25), C)
            w.plate(c + s * 14, W.unit(np.cross(s, a)), s, (34, 6, 42), C)
            w.plate(c + s * 108, b, a, (10, 10, 38), A)
        else:                                                    # a castle, with a flag
            w.part = "castle"
            for i in range(5):
                e = math.tau * i / 4
                o = np.zeros(3) if i == 4 else (a * math.cos(e) + b * math.sin(e)) * 54
                tall = 3 if i < 4 else 5
                for h in range(tall):
                    r = 21 - 2.2 * h
                    for j in range(7):
                        t = math.tau * (j + 0.5 * (h % 2)) / 7
                        q = a * math.cos(t) + b * math.sin(t)
                        w.plate(root + o + d * (12 + 20 * h) + q * r, W.unit(q + d * 0.1), np.cross(d, q), (19, 6, math.tau * r / 7 * 0.95), W.TEAMS[2])
                    if h == tall - 1:
                        for j in range(4):
                            t = math.tau * j / 4
                            w.plate(root + o + d * (28 + 20 * h) + (a * math.cos(t) + b * math.sin(t)) * r * 0.9, d, a, (9, 11, 9), W.TEAMS[2])
            w.plate(root + d * 132, a, d, (4, 4, 46), W.BLUE)
            w.plate(root + d * 145 + breeze(root) * 15, np.cross(d, breeze(root)), breeze(root), (18, 4, 27), W.TEAMS[1])


def ground(w):
    """Sand, blown into ripples, every ripple across the wind."""
    pts = W.fibonacci(1500)
    for i, d in enumerate(pts):
        v = breeze(d)
        g = np.cross(d, v)
        phase = 14.0 * (d @ W.unit([0.3, 1, 0.2])) + 2.2 * math.sin(3 * d[0] + 2 * d[2])
        h = math.sin(phase)
        w.part = "sand"
        w.plate(d * (G0 - 22 + 7 * h), W.unit(d + v * 0.22 * math.cos(phase)), g, (31, 7, 41), W.TEAMS[2] if h > 0.72 else W.TEAMS[1] if h < -0.93 else W.BLUE)


def build(w):
    wheels(w)
    beach(w)
    wind(w)
    ground(w)
    land.first(w, "sail", "stick", "bucket", "castle", "wind", "sand")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}


def facing(k, away, side, high, fov=80):
    d = SPOTS[k]
    tall = SIZES[k % 8][0]
    c = d * (G0 + tall - 20)
    n = -breeze(c)
    return look(c + n * away + np.cross(d, n) * side + d * high, c, fov, d)


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 24, "radius": 1000, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "wheel": facing(8, 330, 60, 20),
    "eight": facing(4, 300, -70, 30),
    "scoop": facing(2, 170, 130, 10, 88),
    "along": facing(9, 520, 190, -90, 84),
    "sand": facing(5, 360, -130, -40),
}
PARTS = {"nucleus": "DesertRose", "membrane": "Swirl", "cytoplasm": ("Pappus", "streams"), "sky": "Lanterns"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.45},
    {"species": "Blowball", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.45},
    {"species": "Lupin", "element": "Mass", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Time", 6), ("Crane", "Space", 3), ("Beetle", "Mass", 4), ("Firefly", "Charge", 5))]
HIVES = []
