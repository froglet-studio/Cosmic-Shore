"""A rock shelter in the middle of a desert, painted all round with people swimming."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor

KEY = "notadrop"
SEED = 1759
NAME = "Not a Drop for Six Thousand Years"
DESCRIPTION = "The nearest sea is five hundred miles off. The nearest puddle is not much better. There is sand outside, and there is sand outside that. But somebody has painted the walls in here, with a finger, and everybody in the pictures is swimming. They have their arms out in front and their legs out behind. One is showing off. Some are only small, and are being held up under the tummy by somebody bigger. There are cattle, too, and a giraffe, and fish. For a long time people said it must be a dream, or that they were flying. Then someone dug down in the sand, and found the shells. The core is where the lake was. It is mostly dune. It remembers every one of them."
ORIGIN = {
    "maker": "a wet summer that went on for three thousand years",
    "today": "what a place was is written in the life that was painted there",
    "needs": "long bodies stretched out flat round the wall at every size, all going the same way, over a floor of rippled sand",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
TEAM = {"J": JADE, "R": RUBY, "G": GOLD, "B": W.BLUE}
FLOOR = 440.0
UP = np.array([0.0, 1.0, 0.0])
X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
WALL = 1130.0


def at(la, lo):
    return UP * math.sin(la) + (X * math.cos(lo) + Z * math.sin(lo)) * math.cos(la)


def spot(front, x, y, r):
    """A place on the core's face: x to one side and y up, in radians, and the way out from there."""
    side = np.cross(UP, front)
    o = W.unit((front * math.cos(y) + UP * math.sin(y)) * math.cos(x) + side * math.sin(x))
    return o * r, o


def wall(w, team=lambda d: W.BLUE, hole=lambda d: False, rows=40, wide=118):
    w.part = "wall"
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / wide)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if not hole(d):
                w.plate(d * (WALL + 12), d, W.unit(np.cross(UP, d)), (math.pi * WALL / rows * 0.92, 14, math.tau * math.cos(la) * WALL / n * 0.95), team(d))

FACE = W.unit(Z + UP * 0.06)


def rock(w, open_, rows=28, wide=164):
    """The cave itself: big plates, none of them quite straight."""
    w.part = "rock"
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / wide)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if open_(d):
                continue
            j = math.sin(a * 3.1 + b * 1.7)
            t = W.unit(np.cross(UP, d) + UP * 0.10 * j)
            w.plate(d * (WALL + 6 + 16 * j), W.unit(d + t * 0.20 * j + UP * 0.12 * math.cos(b * 2.3 + a)), t, (math.pi * WALL / rows * 0.88, 24, math.tau * math.cos(la) * WALL / n * 0.90), W.BLUE)

RED = 1010


class Wall:
    """A place on the wall to paint on: x along the way they are all going, y up."""

    def __init__(self, w, la, lo, size, tilt=0.0, flip=1):
        self.w, self.k = w, size
        self.d = at(la, lo)
        s = W.unit(np.cross(UP, self.d)) * flip
        self.s = W.unit(s * math.cos(tilt) + W.unit(np.cross(self.d, s)) * flip * math.sin(tilt))
        self.u = W.unit(np.cross(self.d, self.s)) * flip

    def at(self, x, y):
        return W.unit(self.d * 1000 + (self.s * x + self.u * y) * self.k)

    def stroke(self, pts, wide, team, taper=None):
        """One finger, dipped once."""
        P = [self.at(x, y) * RED for x, y in pts]
        P = W.resample(P, max(24, 30 * self.k))
        n = len(P) - 1
        for i, (a, b) in enumerate(zip(P, P[1:])):
            c = (a + b) / 2
            t = (i + 0.5) / n
            w_ = wide * self.k * (taper(t) if taper else 1.0)
            self.w.plate(c, W.unit(c), W.unit(b - a), (max(9, w_), 16, float(np.linalg.norm(b - a)) * 0.95), team)

    def dab(self, x, y, r, team):
        """And a thumb for the head."""
        c = self.at(x, y)
        a, b = self.s, self.u
        many = max(6, int(r * self.k / 6))
        self.w.plate(c * RED, c, a, (r * self.k * 0.8, 28, r * self.k * 0.8), team)
        for i in range(many):
            g = math.tau * i / many
            o = a * math.cos(g) + b * math.sin(g)
            self.w.plate(W.unit(c * RED + o * r * self.k * 0.72) * RED, c, o, (math.tau * r * 0.72 * self.k / many * 0.92, 28, r * self.k * 0.55), team)


def swimmer(p, team, pose):
    """Arms out in front, and legs out behind."""
    body = lambda t: 0.62 + 0.55 * math.sin(math.pi * min(1, t * 1.25))         # noqa: E731
    p.stroke([(62, 8), (10, 14), (-52, 0), (-86, -6)], 46, team, body)
    p.dab(104, 24, 25, team)
    if pose == 0:                                               # both arms out
        p.stroke([(58, 12), (112, -18), (176, -6)], 16, team)
        p.stroke([(50, 20), (104, 66), (172, 70)], 16, team)
        p.stroke([(-84, 2), (-140, 26), (-206, 14)], 20, team, lambda t: 1.15 - 0.5 * t)
        p.stroke([(-84, -10), (-136, -40), (-200, -40)], 20, team, lambda t: 1.15 - 0.5 * t)
    elif pose == 1:                                             # a frog kick
        p.stroke([(56, 10), (96, -34), (52, -78)], 16, team)
        p.stroke([(52, 22), (84, 72), (36, 104)], 16, team)
        p.stroke([(-82, 4), (-124, 60), (-178, 34)], 20, team, lambda t: 1.15 - 0.5 * t)
        p.stroke([(-82, -12), (-122, -66), (-180, -46)], 20, team, lambda t: 1.15 - 0.5 * t)
    else:                                                       # showing off
        p.stroke([(58, 14), (128, 60), (190, 116)], 16, team)
        p.stroke([(50, 6), (14, -52), (-40, -84)], 16, team)
        p.stroke([(-82, 0), (-146, -24), (-204, -74)], 20, team, lambda t: 1.15 - 0.5 * t)
        p.stroke([(-84, 4), (-150, 20), (-214, 6)], 20, team, lambda t: 1.15 - 0.5 * t)


def cow(p, team):
    p.stroke([(-96, 10), (0, 14), (92, 16)], 82, team, lambda t: 0.80 + 0.25 * math.sin(math.pi * t))
    p.stroke([(100, 26), (150, 44), (176, 20)], 36, team, lambda t: 1.1 - 0.4 * t)
    p.stroke([(142, 60), (146, 104), (112, 128)], 12, team)
    p.stroke([(156, 58), (186, 96), (224, 98)], 12, team)
    for x in (-88, -56, 56, 86):
        p.stroke([(x, -26), (x + 4, -72), (x, -112)], 17, team)
    p.stroke([(-106, 34), (-138, 6), (-134, -56)], 9, team)


def giraffe(p, team):
    p.stroke([(-70, 0), (0, 10), (58, 26)], 70, team, lambda t: 0.8 + 0.25 * t)
    p.stroke([(56, 40), (92, 130), (112, 232)], 32, team, lambda t: 1.2 - 0.5 * t)
    p.stroke([(106, 240), (140, 236), (166, 220)], 26, team, lambda t: 1.1 - 0.4 * t)
    p.stroke([(106, 252), (102, 280)], 9, team)
    for x in (-66, -40, 36, 60):
        p.stroke([(x, -24), (x + 3, -90), (x, -160)], 15, team)
    p.stroke([(-78, 16), (-104, -10), (-104, -50)], 8, team)


def fish(p, team):
    p.stroke([(-60, 0), (0, 0), (70, 0)], 58, team, lambda t: 0.45 + 0.75 * math.sin(math.pi * (0.10 + 0.80 * t)))
    p.stroke([(-64, 6), (-104, 40)], 18, team)
    p.stroke([(-64, -6), (-104, -40)], 18, team)


def hand(p, team):
    p.dab(0, 0, 40, team)
    for g, long in ((0.15, 74), (0.95, 88), (1.40, 96), (1.80, 90), (2.25, 72)):
        o = (math.cos(g), math.sin(g))
        p.stroke([(o[0] * 40, o[1] * 40), (o[0] * long, o[1] * long)], 19, team)


def paint(w):
    w.part = "swimmer"
    for k, (la, lo, size, tilt, pose, team) in enumerate((
            (0.24, 0.52, 2.05, 0.10, 0, GOLD), (0.24, 2.62, 2.05, -0.10, 2, JADE), (0.22, 3.68, 2.6, 0.08, 0, RUBY),
            (0.26, 4.74, 2.7, -0.04, 2, GOLD), (0.22, 5.78, 2.4, 0.08, 1, RUBY),
            (1.0, 1.45, 1.50, 0.0, 0, RUBY), (1.0, 2.75, 1.50, 0.1, 1, GOLD), (1.0, 3.90, 1.50, 0.1, 2, JADE), (1.0, 5.05, 1.50, -0.1, 0, GOLD), (1.0, 6.20, 1.50, 0.1, 0, JADE))):
        if size:
            swimmer(Wall(w, la, lo, size, tilt), team, pose)
    w.part = "small"                                            # held up under the tummy by somebody bigger
    for k in range(12):
        lo = math.tau * (k + 0.5) / 12
        if abs(lo - 1.57) > 0.42:
            swimmer(Wall(w, 0.78 + 0.03 * math.sin(k * 2.4), lo, 0.95, 0.1 * math.sin(k * 1.7)), (RUBY, GOLD, JADE)[k % 3], k % 2)
    w.part = "herd"
    for la, lo, size, team in ((-0.46, 0.66, 1.45, JADE), (-0.46, 2.46, 1.45, RUBY), (-0.46, 3.48, 1.4, GOLD), (-0.46, 4.06, 1.3, RUBY), (-0.46, 5.02, 1.4, GOLD), (-0.46, 6.10, 1.4, RUBY)):
        cow(Wall(w, la, lo, size), team)
    giraffe(Wall(w, -0.46, 5.55, 1.2), JADE)
    giraffe(Wall(w, -0.46, 2.98, 1.15), JADE)
    giraffe(Wall(w, -0.46, 4.54, 1.15), JADE)
    w.part = "fish"
    for k in range(12):
        lo = math.tau * (k + 0.2) / 12
        if abs(lo - 1.57) > 0.4:
            fish(Wall(w, -0.16 + 0.03 * (k % 2), lo, 1.0), (JADE, GOLD, RUBY)[k % 3])
    for k in range(5):
        fish(Wall(w, 1.22, math.tau * k / 5, 0.85), (RUBY, JADE, GOLD)[k % 3])
    w.part = "hand"
    for k in range(20):
        lo = math.tau * (k + 0.5) / 20
        hand(Wall(w, -0.86 - 0.09 * (k % 2), lo, 0.85, 0.25 * math.sin(k * 2.2)), (RUBY, JADE, GOLD)[k % 3])


def water(w):
    """Three wavy lines, which is how you draw it."""
    w.part = "water"
    for j, (la, high, many) in enumerate(((0.60, 0.050, 11), (0.545, 0.050, 11), (-0.045, 0.055, 9), (-0.70, 0.040, 13))):
        n = 92
        for i in range(n):
            a, b = (at(la + high * math.sin(many * g + j), g) * 1052 for g in (math.tau * i / n, math.tau * (i + 1) / n))
            if float(a @ Z) > 1000:
                continue
            w.plate((a + b) / 2, W.unit(a + b), W.unit(b - a), (26, 14, float(np.linalg.norm(b - a)) * 0.95), JADE)


def dunes(w):
    """There is sand outside that."""
    w.part = "dune"
    for a in range(22):
        la = -1.35 + 2.75 * a / 21
        n = max(8, int(round(math.tau * math.cos(la) * 500 / 74)))
        for b in range(n):
            g = math.tau * b / n
            wave = math.sin(3 * g + 2.2 * la) + 0.6 * math.sin(5 * g - 3 * la)
            d = at(la + 0.05 * wave, g)
            if wave < 0.42:
                continue
            r = 478 + 30 * max(0, wave)
            t = np.cross(UP, d)
            w.plate(d * r, W.unit(d + W.unit(np.cross(d, t)) * 0.55), W.unit(t + UP * 0.12 * math.cos(3 * g + 2.2 * la)), (24, 16, 66), GOLD)
    for k in range(26):                                         # and found the shells
        d = at(-0.5 + 1.2 * ((k * 0.618) % 1), k * 2.4)
        u, v = W.tangent_pair(d)
        for i in range(5):
            g = math.pi * (i + 0.5) / 5
            o = u * math.cos(g) + v * math.sin(g)
            w.plate(d * 524 + o * 18, W.unit(d + o * 0.5), o, (12, 8, 30), JADE)


def build(w):
    paint(w)
    water(w)
    dunes(w)
    rock(w, lambda d: False, rows=26, wide=170)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: RUBY if abs(d[1]) < 0.17 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.74, -0.58)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "swimmer", "small", "herd", "hand", "fish", "water", "dune", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1040 + UP * 20, UP * 30, UP, 118),
    "wall": eye(at(0.05, 1.25) * 760, at(0.05, 0.36) * 1000, UP, 100),
    "back": eye(X * 560 - Z * 220 + UP * 60, -Z * 900 + UP * 60, UP, 110),
    "up": eye(Z * 700 - UP * 200, UP * 900 + X * 80, UP, 110),
}
PARTS = {"nucleus": "Stonecircle", "membrane": "Mudflat", "cytoplasm": ("Overboard", "streams"), "sky": "Raindrop"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Gazelle", "element": "Mass", "count": 4},
    {"species": "Ostrich", "element": "Time", "count": 4},
    {"species": "Giraffe", "element": "Charge", "count": 3},
    {"species": "Jerboa", "element": "Space", "count": 4},
    {"species": "Moloch", "element": "Mass", "count": 2},
]
HIVES = []
