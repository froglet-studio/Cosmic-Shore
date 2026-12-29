"""It is a very old bit of cheese and somebody is living in the rind, and somebody is living on them.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "therind"
SEED = 2734
NAME = "Do Not Cut That Bit Off, They Live There"
DESCRIPTION = "It was milk on Monday. Then somebody put it in a cellar and they came in by themselves, off the walls and off the man. First a yeast, which ate the sour. Then it was fit for the ones that make it orange, who also live between toes, and that is why. Then the white ones came up like a wood in the snow, and there were mites who came to graze in it, and every week a man turns it over and brushes it, and has no idea. It is a whole country, and it goes very well with a pear."
SUBJECT = "The rind of a ripe cheese, with yeast, bacteria, mould and cheese mites living on it."
ORIGIN = {
    "maker": "whoever came in off the walls",
    "today": "eleven weeks",
    "needs": "to be turned over on a Friday",
}
ORANGE, MITE, MOULD = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
TOP = 330.0


def cut(f):
    """Where the slice has been taken out."""
    d = (f + math.pi / 2 + math.pi) % math.tau - math.pi
    return abs(d) < 0.62


def cheese(w):
    """The cheese, with a slice gone, and the holes where somebody has been breathing out."""
    for m in range(9):                                                       # the rind, round the side
        y = TOP - 40 - 74 * m
        r = 900 + 36 * math.sin(math.pi * (m + 0.5) / 9)
        r = min(r, math.sqrt(1125 ** 2 - y * y))
        n = int(math.tau * r / 88)
        for i in range(n):
            f = math.tau * (i + 0.5 * (m % 2)) / n
            if cut(f):
                continue
            o = np.array([math.cos(f), 0, math.sin(f)])
            patch = math.sin(3 * f + m) + math.sin(5 * f - 1.3 * m) > 0.5
            w.part = "rind"
            w.plate(o * r + UP * y, W.unit(o + 0.05 * UP * (4 - m)), UP, (80, 15, 68), ORANGE if patch else W.BLUE)
    for m in range(8):                                                       # and the top of it
        r = 470 + 58 * m
        n = int(math.tau * r / 82)
        for i in range(n):
            f = math.tau * (i + 0.5 * (m % 2)) / n
            if cut(f):
                continue
            o = np.array([math.cos(f), 0, math.sin(f)])
            patch = math.sin(2 * f + 0.8 * m) + math.sin(5 * f - 0.6 * m) > 0.4
            w.part = "crust"
            w.plate(o * r + UP * (TOP + 9 * math.sin(3 * f + m)), UP, o, (math.tau * r / n - 6, 14, 53), ORANGE if patch else W.BLUE)
    for s in (-1, 1):                                                        # the two cut faces
        f = -math.pi / 2 + 0.65 * s
        o = np.array([math.cos(f), 0, math.sin(f)])
        n = np.cross(UP, o) * -s
        n = n if n @ np.array([0, 0, -1.0]) + n @ np.array([-s, 0, 0]) * 0.5 > 0 else -n
        holes = [(570, 120, 62), (740, -40, 88), (610, -210, 70), (830, 190, 46), (860, -230, 40)]
        for i in range(12):
            for j in range(16):
                a, b = 440 + 40 * i, TOP - 48 - 38.5 * j
                d = min(math.hypot(a - x, b - y) - q for x, y, q in holes)
                if d < 0 or math.hypot(a, b) < 446:
                    continue
                w.part = "paste"
                w.plate(o * a + UP * b, n, UP, (36, 14, 34), MITE if d < 26 else W.BLUE)
        for x, y, q in holes:
            for i in range(14):
                g = math.tau * i / 14
                for k in range(2):
                    p = o * (x + math.cos(g) * q * (0.92 - 0.2 * k)) + UP * (y + math.sin(g) * q * (0.92 - 0.2 * k)) - n * (26 + 40 * k)
                    if fits(p, 440):
                        w.part = "hole"
                        w.plate(p, o * math.cos(g) + UP * math.sin(g), n, (math.tau * q / 14 - 5, 9, 37), MITE)


def wood(w):
    """The white ones, which came up like a wood in the snow."""
    for i in range(74):
        f = -math.pi / 2 + 0.80 + (math.tau - 1.60) * ((i * 0.618) % 1)
        r = 500 + 360 * ((i * 0.7549) % 1)
        tall = 130 + 150 * ((i * 0.5698) % 1)
        c = np.array([math.cos(f) * r, TOP + 14, math.sin(f) * r])
        if np.linalg.norm(c + UP * (tall + 44)) > 1120:
            tall = max(70, math.sqrt(max(1, 1115 ** 2 - r * r)) - TOP - 62)
        k = int(tall / 36)
        for j in range(k):
            w.part = "stalk"
            w.plate(c + UP * (36 * j + 20) + np.array([7 * math.sin(0.6 * j + i), 0, 7 * math.cos(0.6 * j + i)]), [0, 0, -1], UP, (13, 13, 34), MOULD)
        head = c + UP * (36 * k + 28)
        for q in W.fibonacci(16):
            if q[1] > -0.75:
                w.part = "head"
                w.plate(head + q * 27, q, W.tangent_pair(q)[0], (19, 22, 19), MOULD if i % 5 else W.BLUE)


def mite(w, c, look, big):
    """Somebody who came in to graze."""
    f = W.unit(look)
    s = np.cross(UP, f)
    c = np.asarray(c, float)
    for q in W.fibonacci(46):
        p = c + UP * 74 * big + (f * (q @ UP) * 0 + s * q[0] * 62 + UP * q[1] * 50 + f * q[2] * 88) * big
        w.part = "mite"
        w.plate(p, W.unit(s * q[0] / 62 + UP * q[1] / 50 + f * q[2] / 88), f, (30 * big, 14, 36 * big), MITE)
    for i in range(7):
        q = W.fibonacci(7)[i]
        w.part = "mite"
        w.plate(c + UP * 62 * big + f * 104 * big + q * 15 * big, q, W.tangent_pair(q)[0], (17 * big, 9, 17 * big), W.BLUE)
    for e in (-1, 1):
        for k in range(4):
            a = c + UP * 60 * big + f * (54 - 36 * k) * big + s * 52 * e * big
            b = a + (s * e * 66 + UP * 34 + f * (22 - 15 * k)) * big
            g = b + (s * e * 26 - UP * 92 + f * (12 - 8 * k)) * big
            for x, y in ((a, b), (b, g)):
                w.part = "leg"
                d = W.unit(y - x)
                w.plate((x + y) / 2, W.tangent_pair(d)[0], d, (12, 12, np.linalg.norm(y - x) * 0.86), MITE)
    for k in range(5):
        t = W.unit(-f + UP * 0.7 + s * (0.35 * (k - 2)))
        w.part = "leg"
        w.plate(c + UP * 96 * big - f * 66 * big + t * 46 * big, W.tangent_pair(t)[0], t, (7, 7, 74 * big), W.BLUE)


def grazing(w):
    for f, r, turn, big in ((-0.35, 800, 1.0, 1.0), (0.75, 690, 2.6, 0.9), (2.0, 760, 0.3, 1.0), (3.35, 790, 4.4, 1.05), (4.05 - math.tau + 0.0, 640, 1.7, 0.8)):
        if not cut(f):
            mite(w, [math.cos(f) * r, TOP + 16, math.sin(f) * r], [math.cos(turn), 0, math.sin(turn)], big)


def pear(w):
    """And it goes very well with this."""
    c = np.array([-230.0, -620.0, -760.0])
    for m in range(10):
        t = m / 9
        r = 118 * math.sin(math.pi * min(1, 0.12 + 0.74 * t)) ** 0.8 * (1.0 if t < 0.45 else 1.0 - 0.75 * (t - 0.45))
        n = max(6, int(math.tau * r / 38))
        for i in range(n):
            f = math.tau * (i + 0.5 * (m % 2)) / n
            o = np.array([math.cos(f), 0, math.sin(f)])
            w.part = "pear"
            w.plate(c + o * r + UP * 27 * m, W.unit(o + UP * (t - 0.4)), UP, (math.tau * r / n - 4, 13, 26), MOULD if (i + m) % 6 else W.BLUE)
    for i in range(2):
        w.part = "pear"
        w.plate(c + np.array([5.0 * i, 262 + 26 * i, 0]), [0, 0, -1], UP, (11, 11, 24), ORANGE)
    for i in range(-9, 10):                                                  # a board under it all
        for j in range(-7, 8):
            p = np.array([62.0 * i, -700 + 0.0 * i, 74.0 * j - 250])
            if fits(p, far=1120):
                w.part = "board"
                w.plate(p, UP, [0, 0, 1], (56, 16, 70), W.BLUE if i % 3 else ORANGE)


def build(w):
    pear(w)
    grazing(w)
    wood(w)
    cheese(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "pear", "mite", "leg", "head", "stalk", "hole", "paste", "crust", "rind", "board")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, 520, -1000], [0, 40, 0], 112),
    "cut": eye([0, -60, -1130], [0, -40, 0], 106),
    "wood": eye([-640, 700, -480], [240, 330, 160], 104),
    "mite": eye([560, 560, -700], [760, 400, -270], 92),
}
PARTS = {"nucleus": "Tyreswing", "membrane": "Lace", "cytoplasm": ("Tadpole", "layers"), "sky": "Colony"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Cockroach", "Time", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 3))]
HIVES = []
