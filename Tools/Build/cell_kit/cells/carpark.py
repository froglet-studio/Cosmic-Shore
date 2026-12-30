"""It is a blue one. They are all blue ones, in this light.
"""
import math

import numpy as np

import land
import world as W

KEY = "carpark"
SEED = 2239
NAME = "Level Four, I Think"
DESCRIPTION = "One long road winds up round the core and is a car park the whole way, with a low roof and painted lines and a pillar exactly where you would want to open the door. Go up it as fast as you like. Every place is taken, and then there is one that is not, and then you see the very small car in it. Somebody is walking about holding a key up in the air and pressing it. Somewhere below, one of them is flashing its lights."
ORIGIN = {
    "maker": "an architect who had never had to come back for anything",
    "today": "you always know where you are here, because you can see all of it",
    "needs": "a floor that is also the ceiling, and no windows to speak of",
}
G0 = 452.0
H = W.frame([0.30, 0.34, 0.89], [0.90, 0.22, -0.38])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
TURNS, RISE = 4.0, 300.0
IN, OUT = 540.0, 900.0
E1 = math.tau * TURNS


def wide(e):
    """The outside edge. It draws in toward the ends, because the wall of the world does."""
    y = height(e)
    return min(OUT, math.sqrt(1108.0 ** 2 - (abs(y) + 110) ** 2))


def height(e):
    return (e / math.tau - TURNS / 2) * RISE


def at(e, r, h=0.0):
    """(place, up, up the ramp, outward)"""
    g = X * math.cos(e) + Z * math.sin(e)
    t = Z * math.cos(e) - X * math.sin(e)
    f = W.unit(t * r + Y * RISE / math.tau)
    u = np.cross(g, f)
    u = u if u @ Y > 0 else -u
    return g * r + Y * (height(e) + h), u, f, g


def car(w, p, u, f, hue, trim, small=1.3, flash=False):
    """f is the way the bonnet points."""
    s = np.cross(u, f)
    K = small
    P = lambda x, y, z: p + (s * x + f * y + u * z) * K
    w.part = "car" if not flash else "found"
    for m in (-1, 1):
        w.plate(P(m * 29, 0, 25), s, f, (22, 7, 118), hue)
        w.plate(P(m * 23, -8, 48), W.unit(s * m + u * 0.35), f, (22, 6, 56), W.BLUE)
        for y in (-37, 37):
            w.plate(P(m * 31, y, 11), s, f, (21, 9, 22), trim)
        w.plate(P(m * 20, 61, 27), f, s, (11, 6, 13), C)
        w.plate(P(m * 20, -61, 27), f, s, (10, 6, 13), B)
    w.plate(P(0, 44, 37), W.unit(u + f * 0.12), s, (32, 7, 54), hue)
    w.plate(P(0, -48, 38), W.unit(u - f * 0.12), s, (25, 7, 54), hue)
    w.plate(P(0, -8, 59), u, f, (42, 6, 50), hue)
    w.plate(P(0, 59, 18), f, s, (15, 7, 50), trim)
    w.plate(P(0, -59, 18), f, s, (15, 7, 50), trim)
    if flash:
        w.part = "flash"
        for y, m in ((64, 1), (64, -1), (-64, 1), (-64, -1)):
            for i in range(5):
                a = (i - 2) * 0.42
                v = W.unit(f * np.sign(y) * math.cos(a) + s * m * 0.3 + u * math.sin(a) * 0.8)
                w.plate(P(m * 22, y * 1.05, 28) + v * 27, np.cross(v, s), v, (5, 5, 36), C)


def person(w, c, u, f, hue, K=1.0, key=False):
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    P = lambda x, y, z: c + (s * x + f * y + u * z) * K
    w.part = "person"
    w.plate(P(0, 0, 19), f, u, (21 * K, 14 * K, 36 * K), W.BLUE)
    w.plate(P(0, 0, 54), f, u, (28 * K, 16 * K, 30 * K), hue)
    w.plate(P(0, 1, 81), f, u, (17 * K, 17 * K, 18 * K), W.BLUE)
    for m in (-1, 1):
        v = W.unit(-u + s * m * 0.3 + f * 0.3) if not (key and m > 0) else W.unit(u + f * 0.45)
        w.plate(P(m * 18, 0, 64) + v * 18 * K, s, v, (8 * K, 8 * K, 34 * K), hue)
        if key and m > 0:
            w.plate(P(m * 18, 0, 64) + v * 42 * K, s, v, (12 * K, 7 * K, 16 * K), C)


def ramp(w):
    n = 230
    for i in range(n):
        e = E1 * (i + 0.5) / n
        out = wide(e)
        w.part = "deck"
        bands = 5
        for j in range(bands):
            r = IN + (out - IN) * (j + 0.5) / bands
            p, u, f, g = at(e, r)
            w.plate(p, u, f, ((out - IN) / bands * 0.95, 9, E1 * r / n * 0.96), W.BLUE)
        w.part = "wall"                                          # high enough to be no use, low enough to see over
        for r in (IN - 8, out + 8):
            p, u, f, g = at(e, r, 26)
            w.plate(p, g, f, (42, 9, E1 * r / n * 0.95), (A, B, C, A, B, C)[int(e / math.tau) % 6] if i % 3 else W.BLUE)
        w.part = "arrow"
        if i % 7 == 4:
            p, u, f, g = at(e, (IN + out) / 2, 8)
            w.plate(p, u, f, (12, 4, 52), C)
            for m in (-1, 1):
                w.plate(p + f * 26 + g * m * 11, u, W.unit(f - g * m), (10, 4, 34), C)
    w.part = "pillar"
    for i in range(int(TURNS * 9)):
        e = math.tau * i / 9 + 0.12
        if e > E1 - math.tau:
            break
        for r in (IN + 26, wide(e) - 26):
            p, u, f, g = at(e, r)
            q = at(e + math.tau, r)[0] if e + math.tau < E1 else p + u * RISE
            for j in range(3):
                w.plate(p + (q - p) * (j + 0.5) / 3, g, q - p, (24, 24, np.linalg.norm(q - p) / 3 * 0.93), C if j == 0 else W.BLUE)


def places(w):
    k = 0
    for side in (-1, 1):
        e = 0.16
        while e < E1 - 0.16:
            out = wide(e)
            r = IN + 84 if side < 0 else out - 84
            step = 122.0 / r
            k += 1
            p, u, f, g = at(e, r, 5)
            w.part = "line"
            q, u2, f2, g2 = at(e - step / 2, r, 7)
            w.plate(q, u2, g2, (8, 4, 150), W.BLUE if k % 2 else C)
            nose = g * side
            lap = int(e / math.tau)
            if k % 13 == 5:                                      # nearly
                car(w, p + nose * 26, u, nose, C, W.BLUE, 0.7)
            elif (side, lap) == (1, 1) and e > math.tau * 1.1 and not getattr(places, "done", False):
                places.done = True
                car(w, p, u, nose, C, W.BLUE, 1.3, True)
            elif k % 17 != 0:
                hue = (A, B, W.BLUE, A, C, B, W.BLUE)[(k * 3 + lap) % 7]
                car(w, p, u, nose if (k * 7) % 5 else -nose, hue, W.BLUE if hue is not W.BLUE else A)
            e += step
    places.done = False


def people(w):
    for e, r, key in ((math.tau * 2.30, 716, True), (math.tau * 1.6, 700, False), (math.tau * 3.2, 690, False), (math.tau * 0.7, 730, False)):
        p, u, f, g = at(e, r, 6)
        person(w, p, u, f if key else -f, C if key else B, 1.5, key)
    p, u, f, g = at(0.05, 700, 6)                                # and the barrier, down
    w.part = "barrier"
    w.plate(p - g * 128 + u * 34, f, u, (34, 30, 66), B)
    for i in range(7):
        w.plate(p + g * (-96 + 37 * i) + u * 58, f, g, (13, 9, 35), C if i % 2 else W.BLUE)


def ground(w):
    w.part = "ground"
    m = 38
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        c = max(4, round(math.tau * r / 50))
        for i in range(c):
            q = math.tau * (i + 0.5 * (j % 2)) / c
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            t = Z * math.cos(q) - X * math.sin(q)
            w.plate(d * (G0 - 14), d, t, (math.pi * G0 / m * 0.90, 8, math.tau * r / c * 0.90), A if (i + 2 * j) % 11 == 0 else W.BLUE)
            if (3 * i + 5 * j) % 11 == 0:
                w.sow(d * (G0 - 8), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    places(w)
    people(w)
    ramp(w)
    ground(w)
    land.first(w, "found", "flash", "person", "barrier", "car", "arrow", "line", "pillar", "wall", "deck", "ground")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (Y if up is None else np.asarray(up)).tolist()}


def drive(turn, r=720.0, h=96.0, on=0.62):
    e = math.tau * turn
    return look(at(e, r, h)[0], at(e + on, r, 60)[0], 94, at(e, r)[1])


SHOTS = {
    "whole": look(X * 760 + Y * 830, Y * 60, 88, Y),
    "up": drive(2.02, h=150),
    "key": drive(2.21, 742, 140, 0.50),
    "flash": look(at(math.tau * 1.1 + 0.62, 690, 150)[0], at(math.tau * 1.1 + 0.10, 830, 40)[0], 90),
    "side": look(X * -1120 + Y * 40, Y * 0.0, 92),
    "inside": look(at(math.tau * 2, 500, 0)[0], at(math.tau * 2 + 1.3, 540, 150)[0], 104),
}
PARTS = {"nucleus": "Basalt", "membrane": "Drizzle", "cytoplasm": ("Tracks", "streams"), "sky": "Hehasntgotalicence"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.35},
    {"species": "AirPlant", "element": "Charge", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Beetle", "Mass", 5), ("Firefly", "Charge", 6), ("Swallow", "Space", 4), ("Silkmoth", "Time", 4))]
HIVES = []
