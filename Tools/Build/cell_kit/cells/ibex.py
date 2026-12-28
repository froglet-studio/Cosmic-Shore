"""An ibex halfway up the face of a dam, all four feet on one stone and the core in the curve of its horns.

They do this. The stones have salt in them, and the view is no trouble to anybody with feet like that.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import Bigger, skin
import room
import world as W

KEY = "ibex"
SEED = 673
NAME = "Quite Comfortable Up Here"
DESCRIPTION = "An ibex has walked up the front of a dam to lick the salt out of the stones, and is standing on one of them with all four feet. Its horns go up over the core and down the other side. Fly along the ridges of the horns, under its chin, and between the wall and the little one, who is learning."
PARTS = {"nucleus": "Notanotherstep", "membrane": "Canyon", "cytoplasm": ("Tracks", "even"), "sky": "Lookout"}
ORIGIN = {
    "maker": "a living ibex, its kid, and the people who built a wall a hundred metres high and thought that would be the end of it",
    "today": "every creature floats, and nothing in the cell is steep",
    "needs": "a grip: a creature that can stand on any prism bigger than its own foot, and goes up walls for a kind of crystal that only grows in them",
}
Y = W.unit(np.array([0.0, 0.99, 0.10]))
Z = W.unit(np.array([0.16, 0.0, -0.98]) - Y * (np.array([0.16, 0.0, -0.98]) @ Y))
X = np.cross(Y, Z)
HORN, HIDE, STONE = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


class Goat:
    """Side on, nose toward -X. `o` is the middle of the body and `k` the size; `horn` is a path in the goat's own numbers."""

    def __init__(self, w, o, k, horn, knobs):
        self.w, self.o, self.k = w, np.asarray(o, float), k
        self.body()
        self.legs()
        self.head()
        for m in (-1, 1):
            self.horn(horn, m, knobs)

    def p(self, x, y, z=0.0):
        return self.o + at(x, y, z) * self.k

    def tube(self, P, wide, tall, n, pane, look):
        k = self.k
        b = B.Body(B.path(B.bezier([self.p(*q) for q in P], 40), 30), [(s, v * k) for s, v in wide], [(s, v * k) for s, v in tall], back=Y)
        skin(self.w, b, n, max(26, pane * k), 22 * (0.4 + 0.6 * k), look)
        return b

    def body(self):
        self.tube([(420, 20), (240, 70), (-120, -10), (-330, 40)], [(0, 104), (0.25, 160), (0.6, 170), (1, 120)], [(0, 100), (0.25, 158), (0.6, 176), (1, 140)], 18 if self.k > 0.6 else 11, 44,
                  lambda s, f, i, q: ("belly", W.BLUE) if abs(f) > 2.35 else ("body", STONE if abs(f) < 0.22 else HIDE))
        self.tube([(-280, 60), (-470, 170), (-590, 380), (-620, 580)], [(0, 128), (0.5, 92), (1, 74)], [(0, 150), (0.5, 112), (1, 84)], 12 if self.k > 0.6 else 7, 42, lambda s, f, i, q: ("neck", HIDE))
        self.w.part = "tail"
        self.w.rod([self.p(430 + e, 96 + 0.9 * e) for e in (0, 40, 80)], 40 * self.k, 22 * self.k, 38 * self.k, STONE, normal=X)

    def legs(self):
        for m in (-1, 1):
            for hip, knee, foot in ((330, 410, 96), (-250, -205, -60)):
                self.tube([(hip, -50, m * 86), (knee - 60, -190, m * 88), (knee, -260, m * 70), ((knee + foot) / 2, -330, m * 60), (foot + m * 14, -412, m * 46)],
                          [(0, 74), (0.35, 48), (0.6, 28), (1, 27)], [(0, 96), (0.35, 56), (0.6, 32), (1, 28)], 13 if self.k > 0.6 else 8, 32,
                          lambda s, f, i, q: ("shank", STONE) if s > 0.55 and abs(f) < 1.6 else ("leg", HIDE))
                self.w.part = "hoof"
                for t in (-1, 1):
                    self.w.plate(self.p(foot + m * 14 - 12, -440, m * 46 + t * 17), Y - X * 0.2, X, (28 * self.k, 34 * self.k, 58 * self.k), W.BLUE)

    def head(self):
        k = self.k
        shift = self.p(-215, 60, 50) - self.p(0, 0, 0)
        w, whole = Bigger(self.w, self.p(-430, 610), 1.42), self.w
        p = lambda x, y, z=0.0: self.p(x, y, z) + shift
        w.c = w.c + shift
        b = B.Body(B.path(B.bezier([w.c + (p(*q) - w.c) * 1.42 for q in ((-370, 640), (-450, 610), (-560, 500), (-630, 390))], 40), 30), [(s, v * k * 1.42) for s, v in ((0, 92), (0.35, 96), (0.7, 60), (1, 52))], [(s, v * k * 1.42) for s, v in ((0, 100), (0.35, 112), (0.7, 74), (1, 58))], back=Y)
        skin(whole, b, 13 if k > 0.6 else 8, max(26, 36 * k), 17 * (0.4 + 0.6 * k), lambda s, f, i, q: ("muzzle", STONE) if s > 0.76 else ("head", W.BLUE if 0.5 < s < 0.76 and abs(f) < 0.4 else HIDE))
        w.part = "muzzle"
        w.plate(p(-644, 372), -X * 0.8 - Y * 0.7, Y, (84 * k, 16, 76 * k), STONE)
        for m in (-1, 1):
            w.part = "eye"
            e = p(-524, 580, m * 92)
            n = W.unit(Z * m - X * 0.25 + Y * 0.1)
            w.plate(e + n * 16 * k, n, X, (17 * k + 3, 14, 46 * k), W.BLUE)
            w.ring(e + n * 6 * k, n, 37 * k, 20 * k, 14, 9, HORN, face="axis")
            w.part = "nostril"
            w.plate(p(-634, 420, m * 58), Z * m - X * 0.6, X + Y * 0.6, (15 * k, 12, 30 * k), W.BLUE)
            w.part = "ear"
            d = W.unit(Z * m * 0.75 + X * 0.55 - Y * 0.12)
            for i, wd in enumerate((38, 54, 44, 22)):
                w.plate(p(-370, 640, m * 88) + d * (26 + 40 * i) * k, W.unit(Y * 0.4 - X * 0.8 + Z * m * 0.4), d, (wd * k, 13, 37 * k), HIDE)
        w.part = "beard"
        for j in range(5):
            for i in range(3 if j % 2 else 4):
                w.plate(p(-566 + 18 * j, 384 - 46 * i - 6 * j, (j - 2) * 13), X * 0.4 + Z, Y, (22 * k, 13, 42 * k), STONE)

    def horn(self, path, m, knobs):
        w, k = self.w, self.k
        P = B.bezier([self.p(x, y, m * z) for x, y, z in path], 60)
        b = B.Body(B.path(P, 60), [(0, 58 * k), (0.4, 50 * k), (1, 15 * k)], [(0, 88 * k), (0.4, 72 * k), (1, 17 * k)], back=-X * 0.3 + Y)
        n = max(9, int(b.length(60) / (42 * (0.45 + 0.55 * k))))
        skin(w, b, n, max(26, 36 * k), 26 * (0.4 + 0.6 * k), lambda s, f, i, q: ("horn", W.BLUE if i % 8 == 7 else HORN))
        w.part = "ridge"
        for i in range(knobs):                                             # one ridge for every year, on the leading side
            s = 0.03 + 0.86 * ((i + 0.5) / knobs) ** 1.05
            c, g, u, v = b.frame(s)
            o = b.out(s, 0)
            for q in (-1, 0, 1):
                f = q * 0.62
                if 480 < np.linalg.norm(b.at(s, f, 20)) < 1130:
                    w.plate(b.at(s, f, 24 * k), b.out(s, f), g, (b.wide(s) * 0.66, 34 * k, 30 * k + 4), STONE)


def dam(w):
    """Courses of cut stone, a few of them left proud, and one of those is where it is standing."""
    for j in range(-13, 13):
        y = 38 + 76 * j
        for i in range(-9, 10):
            x = (i + 0.5 * (j % 2)) * 132
            z = -560 + 0.00016 * x * x - 0.10 * y
            p = at(x, y, z)
            if not 600 < np.linalg.norm(p) < 1125 or (i * 7 + j * 5) % 19 == 0:
                continue
            proud = 60 if (i * 3 + j * 11) % 13 == 0 else 0
            w.part = "wall"
            w.plate(p + Z * proud / 2, Z + Y * 0.10 + X * 0.0003 * x, X, (66, 20 + proud, 119), W.BLUE if (i + 2 * j) % 7 == 0 else STONE)
    w.part = "stone"
    for z in range(-430, 90, 74):                                          # the one it chose
        for x in (-64, 64):
            p = at(x + 16, -1064 + 0.0001 * z * z, z)
            if np.linalg.norm(p) < 1135:
                w.plate(p, Y, Z, (120, 46, 68), STONE)
    for z in range(-400, 120, 74):                                         # and the kid's
        for x in (-46, 46):
            w.plate(at(772 + x, -508, z), Y, Z, (86, 40, 68), STONE)


def build(w):
    Goat(w, at(0, -592, 0), 1.0, ((-615, 780, 100), (-640, 1330, 150), (-60, 1700, 210), (720, 1430, 260), (900, 700, 320)), 17)
    Goat(w, at(790, -322, 30), 0.40, ((-615, 780, 90), (-630, 980, 110), (-520, 1110, 130)), 3)
    dam(w)
    B.first(w, "eye", "nostril", "hoof", "muzzle", "ear", "beard", "ridge", "horn", "head", "tail", "shank", "leg", "belly", "neck", "body", "stone", "wall")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(-230, 60, 1135).tolist(), "target": at(-20, 10, 0).tolist(), "fov": 110},
    "face": {"pos": at(-860, 160, 740).tolist(), "target": at(-420, 0, 0).tolist(), "fov": 92},
    "horns": {"pos": at(620, 760, 720).tolist(), "target": at(-100, 700, 0).tolist(), "fov": 100},
    "kid": {"pos": at(700, -300, 960).tolist(), "target": at(700, -320, 0).tolist(), "fov": 86},
}
FLORA = [
    {"species": "Gentian", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Edelweiss", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Saxifrage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "MapLichen", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Kestrel", "Time"), ("Ladybird", "Mass"), ("Silverfish", "Charge"), ("Mouse", "Space"))]
HIVES = []
