"""A meteorite sawn in half and polished: iron crystals crossing one another in long bright bars that took a million years a hair's breadth to grow, with green glass beads caught between them.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "dontputitinyourear"
SEED = 2660
NAME = "It Fell Out of the Sky and It Is Still Ringing"
DESCRIPTION = "It was the middle of something. It was the very middle, of a small round place that never got to be a world, and it was hot, and then it was left to cool, and nobody hurried it. One degree, and a thousand years. One more degree. That is how you get crystals as long as your arm. You cannot make it here, nobody has got the patience. Then something hit it and it was not the middle of anything any more. It came down in a field. A man used it to keep a gate open for eighty years, and it was the oldest thing he ever touched."
ORIGIN = {
    "maker": "a small round place that never got to be a world, cooling, a degree in a thousand years",
    "today": "sawn in half, and polished, and looked at",
    "needs": "to be the very middle of something, and not to be hurried",
}
IRON, GLASS, THREAD = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
FACE = W.unit([-0.20, 0.16, -0.97])                                          # the sawn side
X = W.unit(np.cross(UP, FACE))
Y = np.cross(FACE, X)
BEADS = [(-0.62, 0.42, 92), (0.30, 0.66, 104), (0.74, 0.12, 78), (-0.30, -0.66, 98), (0.42, -0.56, 84), (-0.80, -0.16, 70), (-0.14, 0.86, 62), (0.72, -0.40, 52), (-0.62, -0.50, 50), (0.62, 0.52, 54)]
def ball(w, c, r, dom, part, n=12, thick=13, pale=0):
    """A round thing, made of n tiles."""
    for i, q in enumerate(W.fibonacci(n)):
        w.part = part
        w.plate(np.asarray(c, float) + q * r, q, W.tangent_pair(q)[0], (r * 3.0 / math.sqrt(n), thick, r * 3.0 / math.sqrt(n)), W.BLUE if pale and i % pale == 0 else dom)


def edge(f):
    """How far out the lump goes, which is not the same all the way round."""
    return 965 + 62 * math.sin(2 * f + 0.6) + 44 * math.sin(3 * f + 2.0) + 24 * math.sin(7 * f)


def face(w):
    """The sawn face: long bright bars of crystal crossing one another three ways, a thin thread of the other iron down the side of each, and beads of green glass that got caught."""
    for m, turn in enumerate((0.20, 0.20 + math.pi / 3, 0.20 + 2 * math.pi / 3)):
        a = X * math.cos(turn) + Y * math.sin(turn)
        b = -X * math.sin(turn) + Y * math.cos(turn)
        deep = -(470 + 56 * m)
        for i in range(-9, 10):
            off = 104.0 * i + 22 * math.sin(i * 2.7 + m)
            wide = 46 + 20 * math.sin(i * 1.9 + 2 * m)
            start = 620 * math.sin(i * 1.7 + m * 2.1)
            long = 460 + 300 * abs(math.sin(i * 2.9 + m))
            for k in range(-9, 10):
                s = 104.0 * k
                if abs(s - start) > long:
                    continue
                q = a * s + b * off
                u, v = q @ X, q @ Y
                f, r = math.atan2(v, u), math.hypot(u, v)
                p = q + FACE * deep
                if r > edge(f) - 90 or np.linalg.norm(p) > 1115 or any(math.hypot(u - bx * 900, v - by * 900) < br + 62 for bx, by, br in BEADS):
                    continue
                w.part = "bars"
                w.plate(p, FACE, a, (wide, 11, 98), IRON if (i + m) % 4 else W.BLUE)
                w.part = "threads"
                w.plate(p + b * (wide / 2 + 12) + FACE * 5, FACE, a, (11, 30, 98), THREAD)
    for bx, by, br in BEADS:
        c = X * bx * 900 + Y * by * 900 - FACE * 520
        if np.linalg.norm(c) + br < 1130:
            ball(w, c, br, GLASS, "beads", int(12 + br * 0.36), 15)


def crust(w):
    """The outside of it: black, and melted, and pressed all over as though with a thumb, on the way down."""
    for i, d in enumerate(W.fibonacci(520)):
        z = d @ FACE
        if z > -0.50:
            continue
        thumb = 40 * math.sin(6.1 * d[0] + 1) * math.sin(5.7 * d[1] + 2) + 24 * math.sin(9 * d[0] - 6 * d[1])
        w.part = "crust"
        w.plate(d * (1040 + thumb), d + W.tangent_pair(d)[0] * 0.22 * math.sin(6 * d[0]) + W.tangent_pair(d)[1] * 0.22 * math.cos(6 * d[1]), W.tangent_pair(d)[0], (82, 7, 82), IRON if i % 6 else THREAD)
    for i in range(46):                                                      # the rim, where the saw came out
        f = math.tau * i / 46
        o = X * math.cos(f) + Y * math.sin(f)
        r = min(edge(f) - 30, 985)
        w.part = "rim"
        w.plate(o * r - FACE * 500, o, FACE, (math.tau * r / 46 * 0.9, 24, 92), THREAD if i % 5 else W.BLUE)


def gate(w):
    """The gate it kept open, for eighty years."""
    a, up = W.unit([0.93, 0.0, -0.36]), UP
    c = np.array([110.0, -770, -420])
    for h in (0, 62, 124, 186):
        w.part = "gate"
        w.rod([c + a * s + up * (h - 60) for s in np.linspace(-330, 330, 9)], 22, 16, 74, GLASS, normal=np.cross(a, up))
    for s in (-352, 0, 352):
        w.part = "posts"
        w.plate(c + a * s + up * 40 + np.cross(a, up) * 24, np.cross(a, up), up, (30, 20, 300 if s else 250), THREAD)
    for i in range(70):                                                      # the grass
        f = i * W.GOLDEN
        r = 560 * math.sqrt((i + 0.5) / 70)
        p = np.array([110 + r * math.cos(f), -905, -300 + r * 0.8 * math.sin(f)])
        if np.linalg.norm(p) < 1120:
            w.part = "grass"
            w.plate(p, W.unit([math.cos(f), 0.1, math.sin(f)]), UP + np.array([math.sin(i), 0, math.cos(i * 1.7)]) * 0.25, (15, 11, 78 + 30 * math.sin(i)), IRON if i % 3 else W.BLUE)


def build(w):
    face(w)
    crust(w)
    gate(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "beads", "gate", "posts", "bars", "rim", "threads", "crust", "grass")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-420, -420, -980], [40, -190, 60], 108),
    "square": eye([-260, 190, -1100], [0, -20, 100], 100),
    "crust": eye([860, 560, 1130], [0, 0, 300], 100),
    "face": eye([400, 250, -640], [-130, -20, 440], 112),
}
PARTS = {"nucleus": "Telephones", "membrane": "Constellation", "cytoplasm": ("Spark", "streams"), "sky": "Raindrop"}
FLORA = [
    {"species": "PricklyPear", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Banksia", "element": "Charge", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hare", "Time", 3), ("Beetle", "Mass", 3), ("Firefly", "Charge", 4), ("Starling", "Space", 4))]
HIVES = []
