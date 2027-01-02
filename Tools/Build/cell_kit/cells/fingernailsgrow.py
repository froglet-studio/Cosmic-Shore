"""The floor of an ocean, made along one crack and lost down two others.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "fingernailsgrow"
SEED = 3250
NAME = "About as Fast as Your Fingernails Grow"
DESCRIPTION = "The whole ground is going somewhere. It comes up hot along one crack in the middle of the sea, half of it goes left and half of it goes right, and every so often the north changes its mind and the new piece is striped the other way, so that both sides of the crack have the same stripes, like a book that has been opened. It takes a hundred million years to get to the edge. There it runs into a country that was not looking where it was going, and it goes underneath, and melts, and some of it comes out again at the top of a volcano. A man on the beach says that nothing ever happens round here. Go down through the crack and fly along below, and come up again behind the slab as it goes under."
ORIGIN = {
    "maker": "a hot inside that wants to get out",
    "today": "new ground in the middle and old ground going down at the ends",
    "needs": "a floor that is always on its way",
}
G0 = 456.0
FLOOR = 800.0
H = W.frame([0.22, 0.88, 0.42], [0.93, -0.06, -0.36])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r

EDGE = 1.72                       # how far it is from the crack to where it goes under
BENDS = (-0.09, 0.10, 0.0, 0.14, -0.05)   # the crack has been snapped sideways in four places
SPREAD = 0.86                     # half the width of the world here, as an angle
# how wide each stripe is, going away from the crack: not even, but the same on both sides
STRIPES = (0.09, 0.05, 0.15, 0.07, 0.06, 0.19, 0.08, 0.12, 0.05, 0.10, 0.16, 0.07, 0.09, 0.44, 0.10, 0.16, 0.12, 0.30, 0.2, 0.4)


def crack(t):
    return BENDS[min(4, int((t + SPREAD) / (2 * SPREAD) * 5))]


def slab(s):
    """The way of the floor, s along it from the crack: (round, out)."""
    if s < EDGE:
        return s, FLOOR + 34 * math.exp(-(s / 0.16) ** 2) - 16 * (s / EDGE)
    f = min(1.0, (s - EDGE) / 0.62)
    return EDGE + 0.40 * f - 0.05 * f * f, FLOOR - 16 - 268 * (f ** 1.45)


def floor_(w):
    ends = np.cumsum(STRIPES)
    step = 0.0585
    rows = 26
    for side in (-1, 1):
        for i in range(40):
            s0, s1 = i * step, (i + 1) * step
            if s1 > EDGE + 0.62:
                break
            sm = (s0 + s1) / 2
            band = int(np.searchsorted(ends, sm))
            for j in range(rows):
                t = SPREAD * (2 * (j + 0.5) / rows - 1)
                off = crack(t) * max(0.0, 1 - max(0, s0 - 1.2) / 0.5)
                off1 = crack(t) * max(0.0, 1 - max(0, s1 - 1.2) / 0.5)
                (q0, r0), (q1, r1) = slab(s0), slab(s1)
                if i == 0:
                    q0 += 0.022                                   # the crack itself, open
                a, b = at(side * q0 + off, r0, t), at(side * q1 + off1, r1, t)
                v = b - a
                c = (a + b) / 2
                e = at(side * q0 + off, r0, t + 0.01) - a
                w.part = "floor" if sm < EDGE else "slab"
                hue = (A if band % 2 else W.BLUE) if sm < EDGE + 0.2 else (B if (i + j) % 3 else W.BLUE)
                w.plate(c, np.cross(v, e), v, (2 * SPREAD * r0 / rows * 0.96, 15, np.linalg.norm(v) * 0.97), hue)


def fire(w):
    """What comes up under the crack: a curtain from the core, folded, with the brightest at the top."""
    w.part = "fire"
    for j in range(34):
        t = SPREAD * (2 * (j + 0.5) / 34 - 1)
        off = crack(t)
        for g in range(6):
            r0 = 476 + 52 * g
            q = off * (g / 5) ** 0.8 + 0.055 * math.sin(9 * t + 0.6 * g) * (1 - g / 6)
            c = at(q, r0 + 26, t)
            d = W.unit(at(q, 1, t))
            x = W.unit(at(q, 1, t + 0.01) - d + frame(q)[1] * 0.5 * math.cos(9 * t) * 0.01)
            w.plate(c, np.cross(d, x), d, (2 * SPREAD * r0 / 34 * 0.95, 12 + 3 * g, 50), C if g > 1 else B)
    w.part = "pillow"                                             # and where it meets the water it goes to pillows
    for j in range(46):
        t = SPREAD * (2 * (j + 0.5) / 46 - 1)
        for z in (-1, 1):
            q = crack(t) + z * (0.034 + 0.02 * ((j * 0.618) % 1))
            c = at(q, FLOOR + 48, t)
            w.plate(c, c + frame(q)[1] * z * 300, Y - W.unit(c) * (W.unit(c) @ Y), (28, 16, 32), C if j % 3 else B)


def land_(w):
    """The country at the other end, with a wall of mountains along each of its shores."""
    lo, hi = EDGE + 0.12, math.tau - EDGE - 0.12
    n = 30
    rows = 25
    rng = land.noise(3250, 5.0)

    def high(q, t):
        e = min(q - lo, hi - q)
        ridge = math.exp(-((e - 0.27) / 0.13) ** 2) * (0.72 + 0.28 * math.sin(13 * t + 2 * q))
        return 838 + 150 * ridge + 24 * float(rng(np.array(at(q, 1, t)))) * min(1, e / 0.2)
    for i in range(n):
        q0, q1 = lo + (hi - lo) * i / n, lo + (hi - lo) * (i + 1) / n
        for j in range(rows):
            t = SPREAD * (2 * (j + 0.5) / rows - 1)
            dt = SPREAD / rows
            a, b = at(q0, high(q0, t), t), at(q1, high(q1, t), t)
            v = b - a
            e = at((q0 + q1) / 2, high((q0 + q1) / 2, t + dt), t + dt) - at((q0 + q1) / 2, high((q0 + q1) / 2, t - dt), t - dt)
            c = (a + b) / 2
            h = np.linalg.norm(c)
            w.part = "country"
            w.plate(c, np.cross(v, e), v, (np.linalg.norm(e) * 0.95, 15, np.linalg.norm(v) * 0.95), W.BLUE if h > 942 else C if 880 < h <= 942 else B)
            if h < 866 and (3 * i + j) % 5 == 0:
                u = W.unit(c)
                w.sow(u * (h + 9), u, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])
    w.part = "smoke"
    for side in (0, 1):
        for k in range(4):                                        # the volcanoes, in a row behind the shore
            t = -0.6 + 0.4 * k
            q = lo + 0.27 if side == 0 else hi - 0.27
            p = at(q, high(q, t), t)
            u = W.unit(p)
            x, y = W.tangent_pair(u)
            for g in range(6):
                m = 5 + g
                r = 9 + 7.5 * g
                for i in range(m):
                    z = math.tau * i / m + g
                    o = x * math.cos(z) + y * math.sin(z)
                    if np.linalg.norm(p + u * (14 + 17 * g)) < 1100:
                        w.plate(p + u * (14 + 17 * g) + x * 4 * g + o * r, o, u, (math.tau * r / m * 0.9, 7, 16), C if g < 2 else W.BLUE)


def beach(w):
    lo = EDGE + 0.12
    w.part = "people"
    for k, (q, t, z) in enumerate(((lo + 0.04, 0.05, 0), (lo + 0.05, 0.14, 1), (math.tau - lo - 0.04, -0.2, 2), (math.pi, 0.1, 3), (math.pi + 0.1, 0.0, 4))):
        p = at(q, 860, t)
        person(w, p, W.unit(p), at(0, 1, 0), (B, A, C)[k % 3], (C, B, A)[k % 3], (0.4 if k else 2.2, 0.3), 1.1)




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
    ball(w, 34, 12, lambda lat, q: (C, 0) if math.sin(6 * lat + 2.2 * math.sin(3 * q)) > 0.72 else (W.BLUE, 0))


def build(w):
    beach(w)
    land_(w)
    floor_(w)
    fire(w)
    core(w)
    land.first(w, "people", "smoke", "pillow", "floor", "slab", "country", "fire", "core")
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
    "whole": look(at(0.75, 1140, 0.75), at(0.3, 500, 0.0), 106, Y),
    "crack": look(at(0.05, 960, -0.55), at(0.05, 800, 0.10), 104, at(0.0, 1, 0)),
    "below": look(at(0.75, 610, 0.25), at(0.0, 650, 0.0), 108, at(0.5, 1, 0)),
    "slab": look(at(1.45, 560, -0.25), at(2.0, 700, 0.1), 108, at(1.6, 1, 0)),
    "shore": look(at(1.35, 1010, -0.35), at(2.05, 860, 0.1), 98, at(1.6, 1, 0)),
    "side": look(at(1.8, 900, 1.25), at(1.9, 640, 0.3), 100, at(1.8, 1, 0)),
}
PARTS = {"nucleus": "Peaks", "membrane": "Strata", "cytoplasm": ("Ash", "layers"), "sky": "Hush"}
FLORA = [
    {"species": "CenturyPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "DesertRose", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SpiralAloe", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "TortoisePlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.54},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Fregata", "Mass", 4), ("Wobbegong", "Charge", 4), ("CoconutCrab", "Time", 4), ("Zalophus", "Space", 2), ("Haliclystus", "Space", 4))]
HIVES = []
