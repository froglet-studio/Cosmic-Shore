"""An adrenal gland the moment somebody said boo: a hat of cells round the core, sitting on the top of a kidney, with little balls on the outside, long cords standing in rows and a loose net within, one side torn open, and everything the middle was saving up going out of it at once; and over by the door, a coat on a hook.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "onlyacoat"
SEED = 2579
NAME = "Somebody Said Boo"
DESCRIPTION = "It was only a coat. It was on the back of the door where it always is, with the hat over it, and the light was behind. By the time you knew that, it had gone. This is a small soft hat that sits on top of a kidney and has nothing to do with it. The outside does salt. The long rows do sugar, slowly, on a clock. But the middle, where the core is, does one thing only, and it has a wire of its own straight down from the top, and when the wire goes it does not ask. All of it. Now. Fly out with it if you can keep up. In a quarter of a second your heart has jumped, your hands are cold, your eyes are as wide as they go and you can hear a clock in the next house. You could have run a mile. You could have lifted a car. It was only a coat."
ORIGIN = {
    "maker": "a long line of animals who were not the ones that waited to see what it was",
    "today": "ten past two in the morning, on the landing",
    "needs": "a wire, a full cupboard, and something in the corner that looks like a man",
}
CORD, BALL, DART = (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2])
UP = np.array([0.0, 1.0, 0.0])
TEAR = W.unit([0.30, 0.30, -1.0])


def height(d):
    """How far out the gland goes in a direction: a three-cornered hat, higher in the middle, turned up at two sides."""
    return 800 + 120 * max(0, d[1]) ** 2 + 80 * math.cos(3 * math.atan2(d[2], d[0]) + 0.6) * (1 - abs(d[1]))


def gland(w):
    n = 236
    for i, d in enumerate(W.fibonacci(n)):
        open_ = d @ TEAR
        if d[1] < -0.30 or open_ > 0.70:
            continue
        top = height(d)
        a, b = W.tangent_pair(d)
        torn = open_ > 0.55
        lean = W.unit(d - TEAR * open_) if torn else np.zeros(3)
        m = int((top - 560) / 46)
        for k in range(m):                                                   # a cord: soft blocks in a row, some with a drop of fat in
            r = 560 + 46 * (k + 0.5)
            p = d * r + lean * (0.16 * (r - 500)) + (a * math.sin(k * 1.1 + i) + b * math.cos(k * 1.3 + i)) * 5
            w.part = "cord"
            w.plate(p, a * math.cos(i) + b * math.sin(i), d + lean * 0.16, (37, 33, 41), W.BLUE if (k * 3 + i) % 11 == 0 else CORD)
        c = d * (top + 42) + lean * 0.16 * (top - 460)
        for v in W.fibonacci(10):                                            # and the ball at the end of it
            w.part = "ball"
            w.plate(c + v * 27, v, W.tangent_pair(v)[0], (26, 11, 26), BALL if v @ d < 0.6 else W.BLUE)
    dirs = [d for d in W.fibonacci(120) if d[1] > -0.45 and d @ TEAR < 0.78]
    for i, d in enumerate(dirs):                                             # the net on the inside
        near = sorted(range(len(dirs)), key=lambda j: -(dirs[j] @ d))[1:4]
        for j in near:
            if j > i:
                p, q = d * 492, dirs[j] * 492
                c = (p + q) / 2
                w.part = "net"
                w.plate(c * 492 / np.linalg.norm(c), c, q - p, (17, 17, np.linalg.norm(q - p) * 0.80), W.BLUE)


def burst(w):
    """All of it. Now. Long darts out through the tear, a few finding their own way out between the rows."""
    k = 0
    for i, d in enumerate(W.fibonacci(430)):
        c = d @ TEAR
        out = c > 0.71
        if not out and not (i % 13 == 0 and d[1] > -0.2):
            continue
        k += 1
        far = 560 + 480 * ((k * 0.7549) % 1) if out else height(d) + 130
        if far > 1040:
            far = 1040
        long = 150 + 60 * ((k * 0.31) % 1) if out else 74
        for q in range(4):
            t = q / 3
            r = far - long * t
            if r < 462:
                continue
            w.part = "dart"
            wide = (18, 36, 25, 13)[q]
            w.plate(d * r, W.tangent_pair(d)[0], d, (wide, wide, long / 3 * 0.92), W.BLUE if q == 0 else DART)
        if out and k % 2:
            for e in range(3):
                r = far - long - 34 - 32 * e
                if r > 470:
                    w.part = "trail"
                    w.plate(d * r, d, W.tangent_pair(d)[0], (11 - 2 * e, 11 - 2 * e, 11 - 2 * e), DART)


def kidney(w):
    """The kidney it sits on: the top of a great smooth bean, with the dip on one side where the pipes go in."""
    c = np.array([40.0, -800.0, 40.0])
    for d in W.fibonacci(330):
        r = np.array([690, 290, 430]) * (1 - 0.34 * max(0, d @ W.unit([1, -0.25, -0.2])) ** 3)
        p = c + d * r
        if not 505 < np.linalg.norm(p) < 1130 or d[1] < -0.45:
            continue
        n = W.unit(d / r)
        w.part = "kidney"
        w.plate(p, n, W.tangent_pair(n)[0], (80, 12, 80), BALL if (d[1] > 0.2 or d[0] < 0) else W.BLUE)


def wire(w):
    """The wire of its own, coming straight down from the top, with the message in it as a jag."""
    pts = [np.array(p, float) for p in ((-150, 1120, 210), (-110, 1040, 190), (-60, 960, 150))]
    w.part = "wire"
    w.rod(pts, 62, 62, 44, CORD)
    for k in range(5):
        a = math.tau * k / 5
        e = np.array([math.cos(a), 0, math.sin(a)])
        q = [pts[-1] + e * 20, pts[-1] + e * 120 + UP * 16, pts[-1] + e * 230 - UP * 40]
        w.part = "wire"
        w.rod([x for x in q if np.linalg.norm(x) < 1130], 20, 20, 50, CORD)
    z = [np.array([-150 + 40 * (-1) ** k - 210, 1010 - 62 * k, -90 + 12 * k]) for k in range(6)]
    for a, b in zip(z, z[1:]):
        w.part = "jag"
        w.plate((a + b) / 2, [0, 0, -1], b - a, (22, 22, np.linalg.norm(b - a) * 0.96), DART)


def coat(w):
    """The door, a little open, with the coat on its hook and the hat above."""
    o = np.array([-800.0, -60.0, -470.0])
    n = W.unit([0.72, 0.0, -0.69])
    x = W.unit(np.cross(UP, n))
    for i in range(5):                                                       # the door, in planks with four panels
        for j in range(11):
            p = o + x * (i - 2) * 66 + UP * (j - 5) * 62
            if np.linalg.norm(p) > 1120:
                continue
            panel = i in (1, 3) and j % 5 in (1, 2, 3)
            w.part = "door"
            w.plate(p - n * (12 if panel else 0), n, UP, (62, 13, 58), W.BLUE)
    w.part = "knob"
    for v in W.fibonacci(10):
        w.plate(o + x * 134 - UP * 40 + n * 34 + v * 17, v, W.tangent_pair(v)[0], (17, 9, 17), DART)
    for j in range(9):                                                       # the coat: shoulders, a fall, two empty arms
        t = j / 8
        wide = 62 + 58 * min(1, t * 5) + 34 * t
        for q in range(5):
            v = (q - 2) / 2
            p = o + UP * (150 - 47 * j) + x * v * wide * 0.8 + n * (66 - 34 * v * v + 9 * math.sin(q * 2 + j * 0.6))
            w.part = "coat"
            w.plate(p, n + x * v * 0.7, UP, (wide * 0.38, 15, 44), BALL if q != 2 or j % 3 else DART)
    for e in (-1, 1):
        q = [o + UP * (142 - 52 * k) + x * e * (112 + 20 * math.sin(k * 0.6)) + n * (56 + 8 * k) for k in range(7)]
        w.part = "sleeve"
        w.rod(q, 48, 40, 48, BALL)
    for r, y, z in ((92, 224, 16), (56, 242, 16), (50, 266, 30), (40, 288, 16)):
        m = int(math.tau * r / 30)
        for k in range(m):
            f = math.tau * k / m
            e = x * math.cos(f) + n * math.sin(f)
            w.part = "hat"
            w.plate(o + n * 74 + UP * y + e * r, UP if r != 50 else e, e if r != 50 else UP, (27, z if r != 50 else 13, 30), BALL if r != 56 else DART)


def build(w):
    coat(w)
    burst(w)
    gland(w)
    kidney(w)
    wire(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1000), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "coat", "sleeve", "hat", "dart", "cord", "ball", "net", "wire", "jag", "door", "knob", "kidney", "trail")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, 40, -1160], [-20, 60, 0], 104),
    "coat": eye([-360, 90, -960], [-800, 0, -470], 80),
    "out": eye([720, 420, -760], [60, 60, -80], 96),
    "above": eye([-420, 960, -470], [40, 120, 0], 100),
}
PARTS = {"nucleus": "Andtheotherseven", "membrane": "Bodyworks", "cytoplasm": ("Splinter", "layers"), "sky": "Onetoplease"}
FLORA = [
    {"species": "Banksia", "element": "Charge", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Mistletoe", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hare", "Charge", 3), ("Moth", "Space", 4), ("Hedgehog", "Mass", 2), ("Starling", "Time", 5))]
HIVES = []
