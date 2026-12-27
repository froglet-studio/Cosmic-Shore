"""A contact lens landing on an eye: the clear dome with its rim, the ring of the iris with the core for the dark in the middle, lashes above and below, and tears running.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "wronglens"
SEED = 2181
NAME = "Do Not Blink"
DESCRIPTION = "Look up. Not at me, at the ceiling. The core is the dark bit in the middle, and it has got as wide as it can go, because there is a finger coming, and on the end of the finger there is a small wet bowl made of almost nothing. All of the lashes want to shut. They have had one job for four hundred million years, and it is this. Fly round in the gold ring, between the spokes, that is the part that people write songs about. Then up, under the clear edge, before it lands. There is a little film of sea in there. In a second it will let go of the finger and take hold of you, and you will not feel it, and there will be leaves on the trees. Every one. Each with its own edge. You had forgotten that. It is inside out. Start again."
ORIGIN = {
    "maker": "a man in Prague who made the first good ones on his kitchen table, out of a toy building set",
    "today": "the eleventh try",
    "needs": "one great ring with spokes to fly between, and a clear roof just about to touch it",
}
LENS, LASH, IRIS = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
F = W.unit([0.16, 0.14, 0.98])                                               # the way the eye looks
Y = W.unit(UP - F * float(UP @ F))
X = np.cross(Y, F)


def at(x, y, f):
    return X * x + Y * y + F * f


def ok(p, lo=446, hi=1155):
    return lo < np.linalg.norm(p) < hi


def around(g):
    return X * math.cos(g) + Y * math.sin(g)


def iris(w):
    """The iris: fifty-four spokes, wavy, each lifting and dipping, tied by a pale crinkled ring part of the way out."""
    n = 54
    for k in range(n):
        g = math.tau * k / n
        for i in range(6):
            r = 474 + 62 * i
            h = g + 0.030 * math.sin(i * 1.5 + k * 2.1)
            lift = 34 * math.sin(i * 1.1 + k * 1.7) - 44 * (i / 5) ** 2
            p = around(h) * r + F * lift
            if ok(p, 452):
                w.part = "iris"
                w.plate(p, F + around(h) * 0.35 * math.cos(i * 1.1 + k * 1.7), around(h), (math.tau * r / n * 0.80, 14, 57), W.BLUE if i == 2 else IRIS)
    for k in range(66):                                                      # the dark line round the edge of it
        g = math.tau * k / 66
        p = around(g) * 852 - F * 70
        if ok(p):
            w.part = "edge"
            w.plate(p, F + around(g) * 0.4, around(g), (76, 20, 52), LASH)


def lens(w):
    """The lens: a clear shallow bowl, tipped, one side already down, ruled so thinly that you see through it."""
    n = W.unit(F * 0.72 + Y * 0.42 - X * 0.62)
    a = W.unit(X - n * float(X @ n))
    b = np.cross(n, a)
    c = F * 470 - Y * 330 + X * 470
    R = 560.0
    for i in range(1, 9):
        t = i / 8 * 1.02
        r, h = R * math.sin(t), R * (math.cos(t) - math.cos(1.02))
        m = max(6, int(math.tau * r / 84))
        for j in range(m):
            if i < 8 and i not in (1, 4) and (j + i) % 2:                   # clear: every other one is not there
                continue
            g = math.tau * j / m
            d = a * math.cos(g) + b * math.sin(g)
            p = c + n * h + d * r
            if ok(p):
                w.part = "lens"
                w.plate(p, d * math.sin(t) + n * math.cos(t), np.cross(n, d), (68, 20, math.tau * r / m * 0.92), W.BLUE if i in (4, 8) else LENS)


def lashes(w):
    """The lashes: a row above and a shorter one below, each a long bent hair, wet ones stuck together in points; and the lid's edge that they grow from."""
    rng = np.random.default_rng(SEED)
    for s, n, long in ((1, 25, 9), (-1, 17, 5)):
        for k in range(n):
            u = (k + 0.5) / n * 2 - 1
            x = 960 * u
            y0 = s * (640 * math.sqrt(max(0.0, 1 - (u * 0.93) ** 2)) + 60)
            q = at(x * 0.94, y0, 120 - 160 * u * u)
            pair = 0.35 if k % 3 == 0 else -0.35 if k % 3 == 2 else 0.0
            for i in range(long):
                t = i / long
                g = W.unit(F * (1.0 - 0.75 * t) + Y * s * (0.25 + 1.25 * t) + X * (0.55 * u + pair * (1 - t) * 0.6))
                p = q + g * 30
                if ok(p):
                    z = 42 - 30 * t
                    w.part = "lash"
                    w.plate(p, np.cross(g, X), g, (z, z * 0.8, 57), LASH)
                q = q + g * 60
        for k in range(-14, 15):
            u = k / 14.5
            y = s * (640 * math.sqrt(max(0.0, 1 - (u * 0.93) ** 2)) + 60)
            for j in range(3):
                p = at(900 * u, y + s * 62 * j, 70 - 160 * u * u - 34 * j)
                if ok(p):
                    w.part = "lid"
                    w.plate(p, F * 0.75 + Y * s * -0.45, X - Y * s * 0.55 * u, (58, 11, 60), W.BLUE if j == 0 else LASH)


def tears(w):
    """Two tears running down from the corner, each with its tail."""
    for x, y, f, r in ((-430, -790, 420, 66), (560, -700, 330, 52), (-560, -560, 480, 40)):
        c = at(x, y, f)
        for d in W.fibonacci(30):
            k = max(0.0, float(d @ Y))
            p = c + d * r + Y * r * 1.1 * k ** 3 - (d - Y * float(d @ Y)) * r * 0.7 * k ** 2
            if ok(p):
                w.part = "tear"
                w.plate(p, d, W.tangent_pair(d)[0], (r * 0.52, 16, r * 0.52), LENS)


def build(w):
    iris(w)
    lens(w)
    lashes(w)
    tears(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "iris", "lens", "lash", "tear", "edge", "lid")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(at(-60, 60, 1140), at(0, 0, 0), 114),
    "under": eye(at(-760, -160, 700), at(140, -40, 120), 106),
    "lashes": eye(at(330, 330, 1040), at(-100, 560, 260), 100),
    "back": eye(at(-300, 260, -1060), at(0, 0, 0), 110),
}
PARTS = {"nucleus": "Bigtelescope", "membrane": "Bodyworks", "cytoplasm": ("Tenfold", "even"), "sky": "Veil"}
FLORA = [
    {"species": "Hibiscus", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Mistletoe", "element": "Space", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Koi", "Time", 3), ("Moth", "Space", 4), ("Crab", "Charge", 3), ("Gecko", "Mass", 3))]
HIVES = []
