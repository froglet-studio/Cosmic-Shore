"""Eleven minutes, it says. It has said that since twenty past.
"""
import math

import numpy as np

import land
import world as W

KEY = "buses"
SEED = 2203
NAME = "Then Three at Once"
DESCRIPTION = "Nothing for an hour, and here they all are. Tall buses with an upstairs come round the inside of a road nose to tail, in threes, with their lights on. Go in at the open platform at the back, up the stairs, along between the seats and out through the front window on the top deck. The people at the stop have been here so long that they have got to know each other. One of the buses is going back to the garage."
ORIGIN = {
    "maker": "a timetable, which was very well meant",
    "today": "things here come when they are ready, and one at a time",
    "needs": "something slow, and two more of them stuck behind it",
}
RW = 1020.0
G0 = 454.0
H = W.frame([0.24, 0.92, 0.30], [0.94, -0.26, 0.04])
X, Y, Z = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def at(e, lat=0.0, h=0.0):
    """(place, up, forward, right). Up is toward the core."""
    g = X * math.cos(e) + Z * math.sin(e)
    f = Z * math.cos(e) - X * math.sin(e)
    return g * (RW - h) + Y * lat, -g, f, np.cross(-g, f)


def person(w, c, u, f, hue, K=1.0, seated=False, arm=None):
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    P = lambda x, y, z: c + (s * x + f * y + u * z) * K
    low = 30 if seated else 0
    if not seated:
        w.plate(P(0, 0, 19), f, u, (21 * K, 14 * K, 36 * K), W.BLUE)
    w.plate(P(0, 0, 54 - low), f, u, (28 * K, 16 * K, 30 * K), hue)
    w.plate(P(0, 1, 81 - low), f, u, (17 * K, 17 * K, 18 * K), W.BLUE)
    for z in (-1, 1):
        a = arm if arm is not None and z > 0 else 0.35
        v = W.unit(-u * math.cos(a) + f * math.sin(a) + s * z * 0.25)
        if not seated or (arm is not None and z > 0):
            w.plate(P(z * 18, 0, 64 - low) + v * 17 * K, s, v, (8 * K, 8 * K, 32 * K), hue)


LONG, HALF, DECK, TOP = 440.0, 76.0, 128.0, 252.0


def bus(w, e, lat, hue, trim, k, empty=False):
    p, u, f, s = at(e, lat, 6)
    P = lambda x, y, z: p + s * x + f * y + u * z
    L = LONG / 2
    w.part = "bus"
    n = 8
    for z in (-1, 1):
        for i in range(n):
            y = -L + LONG * (i + 0.5) / n
            step = LONG / n * 0.95
            if not (z < 0 and i == 0):                           # the platform is open on that corner
                w.plate(P(z * HALF, y, 46), s, f, (52, 8, step), hue)
            w.plate(P(z * HALF, y, DECK + 10), s, f, (58, 8, step), hue if i % 4 else W.BLUE)
            w.plate(P(z * HALF, y, TOP - 5), s, f, (24, 8, step), hue)
            for h, tall in ((92, 40), (DECK + 78, 74)):          # window posts; the glass has been wound down
                w.plate(P(z * HALF, y - step / 2, h), s, u, (10, 9, tall), W.BLUE)
    for q in range(3):
        for i in range(n):
            y = -L + LONG * (i + 0.5) / n
            w.plate(P((q - 1) * 50, y, TOP + 11), u, f, (47, 7, LONG / n * 0.95), hue if q != 1 else trim)
            if not (q == 2 and i in (0, 1)):                     # the hole for the stairs
                w.plate(P((q - 1) * 48, y, DECK), u, f, (45, 6, LONG / n * 0.95), W.BLUE)
            w.plate(P((q - 1) * 48, y, 26), u, f, (45, 6, LONG / n * 0.95), W.BLUE)
    for i in range(6):
        w.plate(P(48, -L + 12 + 17 * i, 36 + 16 * i), u, s, (15, 6, 42), trim)
    for y, back in ((L + 3, False), (-L - 3, True)):             # the two ends
        m = f if not back else -f
        for q in (-1, 0, 1):
            if not back:
                w.plate(P(q * 50, y, 44), m, s, (50, 8, 47), hue)
            w.plate(P(q * 50, y, DECK + 6), m, s, (36, 8, 47), hue)
            w.plate(P(q * 50, y, TOP - 8), m, s, (20, 8, 47), hue)
        w.part = "blind"                                         # where it says it is going
        for q in range(-3, 4):
            w.plate(P(q * 14, y + (9 if not back else -9), DECK + 7), m, u, (11, 5, (17, 25, 12, 25, 20, 25, 15)[q + 3] if not empty else 5), C)
        w.part = "bus"
    for z in (-1, 1):
        w.part = "lamp"
        w.plate(P(z * 54, L + 12, 38), f, u, (25, 9, 25), C)
        w.plate(P(z * 54, -L - 10, 38), f, u, (14, 7, 22), trim)
        w.part = "wheel"
        for y in (-130, 138):
            for i in range(8):
                t = math.tau * (i + 0.5) / 8
                o = f * math.cos(t) + u * math.sin(t)
                w.plate(P(z * (HALF + 11), y, 26) + o * 27, o, s, (19, 9, 20), W.BLUE)
            w.plate(P(z * (HALF + 13), y, 26), s, f, (24, 7, 24), trim)
    w.part = "seat"
    for deck in (32, DECK + 6):
        for i in range(6):
            for z in (-1, 1):
                y = -118 + 56 * i
                if z > 0 and i == 0:
                    continue
                w.plate(P(z * 44, y, deck + 22), u, f, (40, 8, 28), trim)
                w.plate(P(z * 44, y - 17, deck + 44), f, u, (40, 7, 42), trim)
    if empty:
        return
    w.part = "rider"
    for i in range(9):
        j, z, d = (i * 5 + k) % 6, 1 if (i * 3 + k) % 2 else -1, (32, DECK + 6)[(i + k) % 2]
        if z > 0 and j == 0:
            continue
        person(w, P(z * 44, -114 + 56 * j, d + 27), u, f, W.TEAMS[(i + k) % 3], 0.78, True)
    person(w, P(-34, L - 40, 52), u, f, trim, 0.8, True)         # driving
    if k % 3 == 0:
        person(w, P(-54, -L + 20, 30), u, -s, C, 0.8, False, 2.6)     # hanging on by the pole


def stop(w, e, lat):
    p, u, f, s = at(e, lat, 4)
    z0 = 1 if lat > 0 else -1
    P = lambda x, y, z: p + s * x + f * y + u * z
    w.part = "shelter"
    for i in range(5):
        y = -120 + 60 * i
        w.plate(P(z0 * 58, y, 74), s, f, (118, 7, 56), W.BLUE)
        w.plate(P(z0 * 20, y, 142), W.unit(u + s * z0 * 0.18), f, (92, 7, 56), B)
        if i in (0, 4):
            w.plate(P(-z0 * 18, y, 70), f, u, (8, 8, 132), W.BLUE)
    w.plate(P(-z0 * 14, 172, 92), f, u, (9, 9, 180), W.BLUE)
    for q in (0, 1):
        w.plate(P(-z0 * 14, 172, 196 + 30 * q), f, s, (27, 8, 70), C if q else W.BLUE)
    w.part = "queue"
    for i in range(9):
        person(w, P(-z0 * (4 + 9 * (i % 2)), -138 + 34 * i, 0), u, (-f if i % 3 else -s * z0), W.TEAMS[(i * 2 + i // 3) % 3], 0.95, False, 2.5 if i == 8 else 1.3 if i % 4 == 1 else None)


def road(w):
    for j in range(3):
        for i in range(3):
            k = 3 * j + i
            bus(w, math.tau * j / 3 + 0.46 * i + 0.2, -96 if j != 1 else 104, B, (A, C)[0], k, k == 5)
        stop(w, math.tau * j / 3 + 1.62, -262 if j != 1 else 262)
    w.part = "road"
    n = 116
    for i in range(n):
        for j in range(-5, 6):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            kerb = abs(j) >= 4
            p, u, f, s = at(e, 0, 4 if kerb else -8)
            hue = C if j == 0 and i % 4 < 2 else A if abs(j) == 4 and i % 2 else W.BLUE
            w.plate(p + s * j * 58, u, f, (54, 8, math.tau * RW / n * 0.94), hue)
            if abs(j) == 5 and i % 4 == 0:
                w.sow(p + s * j * 58 + u * 7, u, (W.BED, W.CLIMB, W.LEDGE)[(i // 4 + (j > 0)) % 3])


def town(w):
    """Terraces on the core, with somebody at every other window looking at their watch."""
    n = 0
    for i, d in enumerate(W.fibonacci(44)):
        a, b = W.tangent_pair(d)
        t = 1.3 * i
        x, y = a * math.cos(t) + b * math.sin(t), b * math.cos(t) - a * math.sin(t)
        tall = 78 + 34 * (i % 4)
        hue = (A, W.BLUE, C)[i % 3]
        w.part = "house"
        for q in range(4):
            m = (x, y, -x, -y)[q]
            s = np.cross(d, m)
            floors = tall // 38
            for h in range(floors):
                for z in (-1, 1):
                    w.plate(d * (G0 + tall / floors * (h + 0.5)) + m * 42 + s * z * 27, m, d, (24, 8, tall / floors * 0.92), hue)
        for z in (-1, 1):
            w.plate(d * (G0 + tall + 17) + x * z * 23, W.unit(x * z + d), y, (62, 8, 88), B if i % 2 else W.BLUE)
        w.plate(d * (G0 + tall + 44) + y * 26, x, d, (17, 17, 36), W.BLUE)
    w.part = "ground"
    m = 38
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        c = max(4, round(math.tau * r / 50))
        for i in range(c):
            q = math.tau * (i + 0.5 * (j % 2)) / c
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            g = Z * math.cos(q) - X * math.sin(q)
            w.plate(d * (G0 - 14), d, g, (math.pi * G0 / m * 0.90, 8, math.tau * r / c * 0.90), W.BLUE)
            if (3 * i + 5 * j) % 14 == 0:
                w.sow(d * (G0 - 8), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    road(w)
    town(w)
    land.first(w, "rider", "blind", "lamp", "bus", "wheel", "seat", "queue", "shelter", "house", "road", "ground")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (Y if up is None else np.asarray(up)).tolist()}


def see(e, side, h, e2, lat2, h2, fov=90):
    p, u, f, s = at(e, 0, h)
    return look(p + s * side, at(e2, lat2, h2)[0], fov, u)


SHOTS = {
    "whole": look(Y * 960 + X * 420, Y * 60 - X * 60, 86, Z),
    "three": see(1.62, 150, 290, 0.9, -80, 130),
    "stop": see(1.30, 60, 230, 1.62, -250, 70, 84),
    "upstairs": see(-0.05, -96, 205, 0.6, -96, 215, 92),
    "platform": see(-0.22, -300, 200, 0.10, -110, 110, 84),
    "along": see(2.0, 0, 400, 2.9, 80, 130, 96),
}
PARTS = {"nucleus": "Basalt", "membrane": "Gaslights", "cytoplasm": ("Bolt", "streams"), "sky": "Lastoneforthebus"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Rose", "element": "Charge", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 5), ("Beetle", "Mass", 4), ("Firefly", "Charge", 5), ("Silkmoth", "Time", 4))]
HIVES = []
