"""The inside of an escalator, where the steps go when nobody is looking."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, eye, floor, limb, loose, stare

KEY = "roundunderneath"
SEED = 2749
NAME = "It Has to Come Back Up Somehow"
DESCRIPTION = "You see a step. You stand on it, and it carries you up, and then it goes flat, and it goes in at a little gap with teeth, and you jump over that, and you never think about it again. Well, it comes in here. It turns upside down. It goes all the way back to the bottom in the dark, with the rest of them, not talking, and then it comes up at the other end with a clean face on, and says good morning. It has done that since nineteen seventy-three. The core is a button. It was on a coat. It went in at the gap on a Saturday before Christmas, and it has been here ever since, and it knows all of them by name. There are sixty steps. There is one who squeaks. They bring things sometimes, a ticket, a bit of a leaf, a five pence. The nice one always asks it if it wants a lift. It says, maybe tomorrow."
ORIGIN = {
    "maker": "a very great many people who did not want to walk",
    "today": "everything that goes up has a way that it comes back, and somebody ought to say thank you",
    "needs": "a loop of sixty steps running right round the room and upside down underneath, two big toothed wheels to turn them, a comb of light at the gap, and a coat button that has made itself at home",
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

HALF, HIGH = 560.0, 560.0


def belt(t):
    """Up over the top, round the end, and back along underneath. Gives the place, the way it goes and the way out."""
    long = 4 * HALF * 0.98
    round_ = math.pi * HIGH
    walk = (t % 1.0) * (2 * long / 2 + 2 * round_)
    a = long / 2
    if walk < a:
        return np.array([-a / 2 + walk, HIGH, 0]), X, UP
    walk -= a
    if walk < round_:
        g = math.pi / 2 - walk / HIGH
        o = X * math.cos(g) + UP * math.sin(g)
        return X * a / 2 + o * HIGH, X * math.sin(g) - UP * math.cos(g), o
    walk -= round_
    if walk < a:
        return np.array([a / 2 - walk, -HIGH, 0]), -X, -UP
    walk -= a
    g = -math.pi / 2 - walk / HIGH
    o = X * math.cos(g) + UP * math.sin(g)
    return -X * a / 2 + o * HIGH, X * math.sin(g) - UP * math.cos(g), o


def steps(w):
    """There are sixty of them."""
    n = 36
    for k in range(n):
        c, go, out = belt((k + 0.5) / n)
        c = c * 1.0 - Z * 120
        scale = 1.0
        if np.linalg.norm(c) > 1040:
            c = c * 1040 / np.linalg.norm(c)
        top = out @ UP > 0.3
        w.part = "step"
        team = (JADE, W.BLUE)[k % 2] if k != 9 else RUBY
        for i in range(-4, 5):                                  # the ribs that you stand on
            q = c + Z * 52 * i
            if np.linalg.norm(q + out * 30) > 1165 or np.linalg.norm(q) < 505:
                continue
            w.plate(q + out * 12, out, go, (44, 16, 112), team)
            if i % 2 == 0:
                w.part = "riser"
                w.plate(q + go * 60 - out * 34, go, out, (92, 12, 82), W.BLUE if team == JADE else JADE)
                w.part = "step"
        w.part = "edge"
        for e in (-1, 1):
            q = c + go * 44 + Z * 52 * 4.0 * e + out * 26
            if np.linalg.norm(q) < 1165:
                w.plate(q, out, Z, (17, 12, 60), GOLD)


def wheels(w):
    """Somebody ought to say thank you."""
    for e in (-1, 1):
        c = X * e * HALF * 0.98 - Z * 120
        for z in (-250, 250):
            w.part = "wheel"
            o0 = c + Z * z
            for r, wide, team, m in ((400, 52, GOLD, 40), (310, 34, RUBY, 30)):
                for i in range(m):
                    g = math.tau * i / m
                    o = X * math.cos(g) + UP * math.sin(g)
                    q = o0 + o * r
                    if 520 < np.linalg.norm(q) < 1165:
                        w.plate(q, Z, np.cross(Z, o), (wide, 26, math.tau * r / m * 0.94), team)
                        if r == 400 and i % 2 == 0 and np.linalg.norm(q + o * 46) < 1165:
                            w.plate(q + o * 46, Z, o, (34, 24, 40), GOLD)
            for i in range(5):
                g = math.tau * i / 5 + 0.3
                o = X * math.cos(g) + UP * math.sin(g)
                for r in range(5):
                    q = o0 + o * (60 + 50 * r)
                    if 520 < np.linalg.norm(q) < 1165:
                        w.plate(q, Z, o, (42, 20, 47), RUBY)


def gap(w):
    """It goes in at a little gap with teeth."""
    w.part = "comb"
    for i in range(-9, 10):
        for j in range(3):
            q = UP * 870 + X * (380 - 46 * j) + Z * (26 * i - 60)
            w.plate(q - UP * 14 * j, W.unit(UP + X * 0.3), X, (15, 14, 43), GOLD)
    w.part = "daylight"
    for i in range(-4, 5):
        for k in range(6):
            q = UP * (850 - 0 * k) + X * (270 - 62 * k) + Z * (56 * i - 60)
            if np.linalg.norm(q) < 1165 and k < 4:
                w.plate(q + UP * (150 - 10 * k), UP, X, (52, 9, 58), W.BLUE)
    w.part = "shoe"                                             # and you jump over that
    for e, x in ((-1, 130), (1, 10)):
        c = UP * 905 + X * x + Z * (70 * e - 60)
        for i in range(3):
            w.plate(c + X * 34 * (i - 1), UP, X, (46, 14, 32), RUBY)
        limb(w, [c - X * 26 + UP * 14, c - X * 30 + UP * 100], 24, JADE, 26)


def lost(w):
    """They bring things sometimes."""
    w.part = "lost"
    c = np.array([-330.0, -240.0, 620.0])
    for i in range(-2, 3):                                      # a ticket
        for j in range(-1, 2):
            w.plate(c + X * 26 * i + UP * 26 * j, Z, UP, (24, 9, 24), GOLD if abs(i) < 2 or j == 0 else JADE)
    w.ring(np.array([340.0, -300.0, 600.0]), W.unit(Z + X * 0.3), 34, 22, 12, 12, RUBY, fill=0.95)
    w.plate(np.array([340.0, -300.0, 600.0]), W.unit(Z + X * 0.3), UP, (40, 10, 40), RUBY)
    p, f, u, s = loose(np.array([370.0, 280.0, 600.0]), W.unit(Z), W.unit(X + UP))
    for i in range(6):
        w.plate(p(20 * i - 50, 0), u, s, (18.5, 8, 70 * math.sin(math.pi * (i + 0.6) / 6.6)), JADE)


def button(w):
    """It went in on a Saturday before Christmas."""
    w.part = "hole"                                             # it has four, and two of them it looks out of
    for e in (-1, 1):
        stare(w, Z, UP, 0.26 * e, 0.22, ((20, RUBY, 36), (52, W.BLUE, 30), (74, RUBY, 16)))
        p, d = spot(Z, 0.26 * e, -0.26, 476)
        w.ring(p, d, 50, 18, 18, 16, RUBY, fill=0.95)
        arc(w, Z, UP, [(0.10 * e, 0.56), (0.27 * e, 0.58), (0.44 * e, 0.50)], 22, 18, RUBY)
    arc(w, Z, UP, [(-0.17, -0.02), (0.0, -0.08), (0.17, -0.02)], 24, 18, RUBY)
    w.part = "rim"
    for r, team in ((0.92, JADE), (1.06, RUBY)):
        n = 50
        for i in range(n):
            g = math.tau * i / n
            o = X * math.cos(g) + UP * math.sin(g)
            d = Z * math.cos(r) + o * math.sin(r)
            w.plate(d * 480, d, np.cross(d, o), (50, 22, math.tau * math.sin(r) * 480 / n * 0.94), team)
    w.part = "cotton"                                           # with a bit still on
    p, d = spot(Z, 0.26, -0.26, 492)
    limb(w, [p, p + Z * 60 - UP * 40, p + Z * 70 - UP * 120 - X * 40, p + Z * 30 - UP * 190 - X * 20], 8, JADE, 22)


def build(w):
    button(w)
    lost(w)
    gap(w)
    wheels(w)
    steps(w)
    wall(w, hole=lambda d: d @ Z > 0.76 or abs(d[2]) < 0.42 and d[2] < 0.3, rows=26, wide=180)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z > -0.3 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "hole", "rim", "cotton", "lost", "shoe", "comb", "wheel", "edge", "step", "riser")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Stairwell", "membrane": "Columns", "cytoplasm": ("Topofthestairs", "streams"), "sky": "Barometer"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "Haircap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "PixieCup", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
    {"species": "Centipede", "element": "Mass", "count": 2},
]
HIVES = []
