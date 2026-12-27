"""A diabolo in the air: two rubber cups joined at the waist round the core, spinning, the string that threw it making a long bow beneath, and the two sticks held wide.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "lookupthen"
SEED = 2287
NAME = "Now Run Underneath It"
DESCRIPTION = "Up. All the way up, over the roof of the bandstand, and everybody's chin goes with it. The core is in the narrow part, where the string was. It is two cups stuck together by the bottoms, and it can only stay up if it is going round, and the noise that it makes is like a wasp in a jam jar. He has got about two seconds. He could turn right round, or he could skip, or he could take his hat off to that lady, and he is going to try to do all three. The string is just hanging there, look, all loose. Fly round in the cup with the stripes. Out over the edge, and down, and in at the other. It has started to come back. It is not coming back where he is. Well then, do not stand there. Now run underneath it."
ORIGIN = {
    "maker": "some people in China with bamboo to spare, and then everyone in Paris for one summer",
    "today": "the park, a small crowd, a hat with some coins in it",
    "needs": "two cups back to back, a waist to hold them by, and somebody willing to let go",
}
CUP, STRING, STRIPE = (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0])
UP = np.array([0.0, 1.0, 0.0])
A = W.unit([0.83, 0.36, 0.42])                                               # the way through both cups, tipping over
U, V = W.tangent_pair(A)


def ok(p, lo=446, hi=1155):
    return lo < np.linalg.norm(p) < hi


def wall(s):
    """How wide the cup is, s from the waist to the lip."""
    return 452 + 330 * s ** 1.7


def cups(w):
    for e in (-1, 1):
        rows = 9
        for i in range(rows):
            s0, s1 = i / rows, (i + 1) / rows
            s = (s0 + s1) / 2
            r, x = wall(s), e * (70 + 730 * s)
            slope = (wall(s1) - wall(s0)) / (730 / rows)
            long = 730 / rows * math.hypot(1, slope)
            m = int(math.tau * r / 86)
            for j in range(m):
                f = math.tau * j / m
                swirl = (f + e * 1.7 * s) % (math.tau / 6)
                if 0.62 < swirl < 0.92 and 1 < i < 8:                        # long slots in the rubber, which is why it sings
                    continue
                d = U * math.cos(f) + V * math.sin(f)
                p = A * x + d * r
                if ok(p):
                    w.part = "cup"
                    w.plate(p, d - A * e * slope, A * e + d * slope, (math.tau * r / m * 0.92, 9, long * 0.92), STRIPE if swirl < 0.36 else W.BLUE if i == rows - 1 else CUP)
        for k, (r, x) in enumerate(((wall(1) + 22, 815), (wall(1) - 34, 822))):   # the lip, rolled over, scuffed from landing
            m = int(math.tau * r / 70)
            for j in range(m):
                d = U * math.cos(math.tau * j / m) + V * math.sin(math.tau * j / m)
                p = A * e * x + d * r
                if ok(p, 446, 1165):
                    w.part = "lip"
                    w.plate(p, A, d, (math.tau * r / m * 0.92, 18, 40), W.BLUE if k == 0 else CUP)
    m = 30
    for i in (-1, 0, 1):                                                     # the waist, a bright ring that the string runs in
        for j in range(m):
            d = U * math.cos(math.tau * j / m) + V * math.sin(math.tau * j / m)
            p = A * i * 46 + d * (470 if i else 455)
            w.part = "axle"
            w.plate(p, d, A, (math.tau * 460 / m * 0.88, 16, 42), W.BLUE if i == 0 else STRIPE)


def string(w):
    """The string, gone slack in a long bow underneath, and a stick at each end of it with a wrapped grip."""
    X = W.unit([0.92, 0, -0.38])
    Z = np.cross(X, UP)
    a, b = X * -760 - UP * 420 + Z * 240, X * 760 - UP * 470 + Z * 200
    pts = []
    for t in np.linspace(0, 1, 60):
        p = a + (b - a) * t - UP * (430 * 4 * t * (1 - t)) + Z * (120 * math.sin(math.tau * t) + 30 * math.sin(19 * t))
        pts.append(p)
    w.part = "string"
    w.rod([p for p in pts if ok(p, 470, 1130)], 26, 26, 48, STRING)
    for e, q in ((-1, a), (1, b)):
        g = W.unit(X * e * 0.36 - UP * 0.10 + Z * -0.92)
        u, v = W.tangent_pair(g)
        for i in range(14):
            for j in range(5):
                f = math.tau * j / 5
                r = 21 if i < 7 else 30
                d = u * math.cos(f) + v * math.sin(f)
                p = q + g * 52 * (i - 1) + d * r
                if ok(p):
                    w.part = "stick"
                    w.plate(p, d, g, (r * 1.05, 14, 48), W.BLUE if i in (0, 7) else STRING)


def spin(w):
    """The wind off it: thin curls leaving both lips, and the way up that it came, dotted."""
    for e in (-1, 1):
        for k in range(6):
            for i in range(17):
                f = math.tau * k / 6 + 0.075 * i
                r = wall(1) + 58 - 3 * i
                d = U * math.cos(f) + V * math.sin(f)
                p = A * e * (760 - 34 * i) + d * r
                if ok(p):
                    w.part = "wind"
                    w.plate(p, d, -U * math.sin(f) + V * math.cos(f) - A * e * 0.5, (7 + 1.1 * i, 11, 52), W.BLUE if k % 2 else STRING)


def ring(w):
    """The crowd below, only their hats, all tipped back."""
    rng = np.random.default_rng(SEED)
    for k in range(34):
        f = k * 2.39996
        r = 250 + 118 * math.sqrt(k)
        c = np.array([r * math.cos(f) * 0.72, 0, r * math.sin(f) * 0.72])
        y = -math.sqrt(max(0, 1060 ** 2 - float(c @ c)))
        c = c + UP * (y + rng.uniform(0, 40))
        n = W.unit(-c + rng.normal(size=3) * 160)
        u, v = W.tangent_pair(n)
        for j in range(8):
            d = u * math.cos(math.tau * j / 8) + v * math.sin(math.tau * j / 8)
            for q, size in ((c + d * 62, (46, 11, 40)),):
                if ok(q, 700):
                    w.part = "hat"
                    w.plate(q, n, d, size, STRING if k % 3 else STRIPE)
            if j % 2 == 0:
                q = c + d * 32 + n * 34
                if ok(q, 700):
                    w.part = "hat"
                    w.plate(q, d, n, (46, 12, 46), W.BLUE if k % 2 else STRIPE)


def build(w):
    cups(w)
    string(w)
    spin(w)
    ring(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "axle", "string", "stick", "lip", "cup", "wind", "hat")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


_n = W.unit(np.cross(A, UP))
SHOTS = {
    "whole": eye(_n * -1090 + UP * 130 + A * 120, [0, -30, 0], 116),
    "cup": eye(A * 1120 + _n * -120, [0, 0, 0], 112),
    "string": eye(_n * -820 - UP * 760, [0, -120, 0], 112),
    "above": eye(UP * 1090 - _n * 200, [0, 0, 0], 112),
}
PARTS = {"nucleus": "Teacups", "membrane": "Dresser", "cytoplasm": ("Pirouette", "streams"), "sky": "Starfield"}
FLORA = [
    {"species": "Hibiscus", "element": "Space", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Banksia", "element": "Mass", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Tern", "Space", 4), ("Starling", "Time", 4), ("Hare", "Charge", 3), ("Penguin", "Mass", 2))]
HIVES = []
