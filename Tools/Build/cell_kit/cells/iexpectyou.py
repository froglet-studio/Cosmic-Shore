"""A cave under a big house, in a storm, with everybody in it who might have done it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, stare, turned

KEY = "iexpectyou"
SEED = 1993
NAME = "I Expect You Are All Wondering"
DESCRIPTION = "The bridge is down, and the lamp keeps going out. The core is the detective. She has asked everybody to come to the cave at nine. The butler is here. The colonel is here, and he is red. There is a lady with a very long necklace, and the cook, who has brought the knife, because it is her knife. There is a parrot, who saw it all, and keeps saying so. She walks up and down. She says that it was not the butler, and the butler sits down. She has a footprint, and half of a ticket, and a feather. She says that one person in this cave is not who they say that they are. Everybody looks at everybody. She has got to the very best part, and she has turned round, and she has pointed. She has no idea at all. She was rather hoping that somebody would just go pale."
ORIGIN = {
    "maker": "a storm, a bridge down, and somebody clever",
    "today": "everybody looks as if they did it, if you look for long enough",
    "needs": "a great head in a deerstalker with a magnifying glass, a ring of guilty people each under a lamp, and clues with labels on",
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


def dirn(x, y):
    """A place on the core's face: x to the side and y up, in radians from the front."""
    s = np.cross(UP, FACE)
    return W.unit((FACE * math.cos(y) + UP * math.sin(y)) * math.cos(x) + s * math.sin(x))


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


def detective(w):
    """She has no idea at all."""
    f, s = FACE, np.cross(UP, FACE)
    w.part = "face"
    stare(w, FACE, UP, -0.31, 0.10, ((22, RUBY, 42), (60, W.BLUE, 32), (84, JADE, 18)))
    for e in (-1, 1):
        limb(w, [dirn(0.12 * e, 0.36 + 0.10 * (e > 0)) * 490, dirn(0.32 * e, 0.42 + 0.12 * (e > 0)) * 496, dirn(0.52 * e, 0.30 + 0.10 * (e > 0)) * 488], 14, RUBY, 38)
    arc(w, FACE, UP, [(-0.18, -0.34), (0, -0.37), (0.20, -0.29)], 26, 22, RUBY)
    turned(w, dirn(0, -0.08) * 446, dirn(0, -0.08), [(0, 48), (40, 44), (82, 34), (92, 10)], lambda t, q: GOLD, course=26, pane=28, thick=11)
    w.part = "glass"                                            # it makes that eye very big
    c = dirn(0.36, 0.10) * 610
    for r, team, wide in ((30, RUBY, 56), (84, W.BLUE, 46), (122, JADE, 24), (154, GOLD, 36)):
        many = int(math.tau * r / 36)
        for i in range(many):
            g = math.tau * i / many
            o = s * math.cos(g) + UP * math.sin(g)
            w.plate(c + o * r + f * (22 if r < 50 else 0 if r < 150 else 8), f, o, (math.tau * r / many * 0.92, 20, wide), team)
    d = W.unit(s * 0.72 - UP * 0.70)
    limb(w, [c + d * 176, c + d * 300], 21, GOLD, 40)
    w.part = "hat"
    turned(w, UP * 250 - Z * 10, UP, [(0, 440), (110, 408), (200, 300), (262, 130), (270, 20)], lambda t, q: JADE if int(q * 16) % 2 == int(t * 5) % 2 else RUBY, course=58, pane=76, thick=18)
    for e, o in ((1, W.unit(f + UP * 0.05)), (-1, W.unit(-f + UP * 0.05))):         # it has a peak at both ends
        for j in range(3):
            for i in range(-3 + j, 4 - j):
                a = o * (470 + 44 * j) + UP * (238 - 20 * j) + s * (62 * i)
                w.plate(a - o * (abs(i) ** 2 * 7), W.unit(UP + o * 0.35), o, (59, 18, 43), JADE)
    for e in (-1, 1):
        ball(w, UP * 540 + s * 30 * e, 28, UP, GOLD, 19, 9)


def person(w, c, look, team, other, k):
    """Everybody looks at everybody."""
    p, f, u, s = loose(c, UP, look)
    w.part = "suspect"
    turned(w, p(0, -178), UP, [(0, 78 if k in (2, 3) else 48), (96, 44), (150, 54), (190, 24)], lambda t, q: team, course=38, pane=40, thick=11)
    h = p(4, 56)
    ball(w, h, 46, UP, other, 26, 10)
    for e in (-1, 1):
        w.plate(h + f * 45 + s * 17 * e + u * 8, f, UP, (13, 10, 16), RUBY if other != RUBY else JADE)
        w.plate(h + f * 44 + s * 18 * e + u * 25, f, W.unit(s + u * 0.4 * e), (7, 9, 22), team)
        limb(w, [p(0, -6, 48 * e), p(26, -56, 66 * e), p(56, -30 if e > 0 else -70, 40 * e)], 13, team, 26)
    return p, f, u, s, h


def everybody(w):
    def spot(la, lo, r):
        c = at(la, lo) * r
        return c, W.unit(-c + UP * c[1] + Z * 420)
    P = person(w, *spot(-0.02, 0.40, 800), RUBY, GOLD, 0)        # the colonel
    p, f, u, s, h = P
    for e in (-1, 1):
        limb(w, [h + f * 46 - u * 10 + s * 6 * e, h + f * 48 - u * 14 + s * 34 * e, h + f * 40 + u * 6 + s * 54 * e], 9, W.BLUE, 22)
    for i in range(3):
        w.plate(p(48, -30, -26 + 24 * i), f, UP, (17, 10, 22), (GOLD, JADE, W.BLUE)[i])
    P = person(w, *spot(-0.02, 2.74, 800), JADE, GOLD, 1)        # the butler
    p, f, u, s, h = P
    turned(w, p(74, 14, -44), UP, [(0, 20), (6, 62)], lambda t, q: W.BLUE, course=26, pane=28, thick=8)
    turned(w, p(74, 26, -44), UP, [(0, 38), (24, 30), (40, 6)], lambda t, q: GOLD, course=20, pane=24, thick=8)
    w.plate(p(50, -14), f, s, (17, 12, 44), RUBY)
    P = person(w, *spot(-0.52, 0.86, 850), RUBY, JADE, 2)        # a very long necklace
    p, f, u, s, h = P
    for i in range(16):
        g = math.pi * i / 15
        ball(w, p(64, 14 - 96 * math.sin(g), 44 * math.cos(g)), 10, UP, GOLD, 10, 6)
    turned(w, h + u * 30, UP, [(0, 74), (8, 40), (40, 34)], lambda t, q: GOLD, course=26, pane=30, thick=8)
    P = person(w, *spot(-0.52, 2.28, 850), GOLD, JADE, 3)        # it is her knife
    p, f, u, s, h = P
    turned(w, h + u * 34, UP, [(0, 40), (34, 44), (44, 66), (74, 50), (88, 10)], lambda t, q: W.BLUE, course=24, pane=30, thick=8)
    w.plate(p(66, 34, 44), s, UP, (34, 8, 104), W.BLUE)
    w.plate(p(66, -34, 44), s, UP, (18, 16, 36), RUBY)
    P = person(w, *spot(-0.02, 5.70, 880), JADE, RUBY, 4)        # somebody who is only here for the bridge
    p, f, u, s, h = P
    turned(w, h + u * 26, UP, [(0, 66), (6, 40), (44, 36), (48, 6)], lambda t, q: GOLD, course=22, pane=28, thick=8)
    box(w, p(20, -150, 90), s, UP, f, (100, 74, 44), GOLD)
    w.part = "parrot"                                           # who saw it all
    c, look = spot(0.46, 0.62, 840)
    p, f, u, s = loose(c, UP, look)
    w.ring(p(0, 10), f, 120, 16, 14, 26, GOLD, fill=0.94)
    limb(w, [p(0, 132), p(0, 240)], 6, GOLD, 40)
    limb(w, [p(0, -40, -112), p(0, -40, 112)], 9, GOLD, 34)
    ball(w, p(0, 8), 42, UP, RUBY, 24, 10, tall=1.35)
    ball(w, p(10, 72), 32, UP, JADE, 20, 9)
    limb(w, [p(38, 74), p(60, 66), p(62, 46)], 12, GOLD, 18, lambda t: 1.2 - 0.6 * t)
    for e in (-1, 1):
        w.plate(p(34, 84, 18 * e), W.unit(f + s * 0.9 * e), UP, (10, 8, 12), W.BLUE)
        limb(w, [p(-6, 30, 38 * e), p(-14, -20, 46 * e), p(-16, -66, 30 * e)], 14, JADE, 26)
    limb(w, [p(-20, -50), p(-26, -120), p(-20, -170)], 13, RUBY, 30)
    w.part = "lamp"                                             # one each, and they keep going out
    for la, lo, r in ((-0.02, 0.40, 800), (-0.02, 2.74, 800), (-0.52, 0.86, 850), (-0.52, 2.28, 850), (-0.02, 5.70, 880)):
        q = at(la, lo) * r + UP * 200
        turned(w, q, UP, [(0, 104), (50, 40), (64, 14)], lambda t, a: GOLD if t < 0.7 else W.BLUE, course=30, pane=36, thick=10)
        limb(w, [q + UP * 64, q + UP * 330], 6, W.BLUE, 44)


def clues(w):
    """And half of a ticket, and a feather."""
    w.part = "clue"
    c = at(0.52, 2.50) * 900                                   # a footprint
    n = W.unit(-c + Z * 300)
    s = W.unit(np.cross(UP, n))
    u = np.cross(n, s)
    for y in range(-3, 4):
        for x in (-1, 0, 1):
            if y == -1 or (abs(x) == 1 and y in (3, -3)):
                continue
            w.plate(c + s * 44 * x + u * 44 * y, n, u, (41, 14, 41), RUBY)
    c = at(0.86, 1.9) * 900                                   # half of a ticket
    n = W.unit(-c + Z * 300)
    s = W.unit(np.cross(UP, n))
    u = np.cross(n, s)
    for y in range(-1, 2):
        for x in range(4 - (y % 2)):
            w.plate(c + s * (54 * x - 90) + u * 52 * y, n, u, (50, 14, 49), GOLD)
    for x in range(3):
        w.plate(c + s * (54 * x - 80) + n * 14, n, u, (14, 8, 60), RUBY)
    c = at(-0.95, 1.57) * 900                                   # and a feather
    n = W.unit(-c + Z * 200)
    s = W.unit(np.cross(UP, n))
    u = np.cross(n, s)
    limb(w, [c - s * 150, c + s * 130 + u * 20], 6, W.BLUE, 40)
    for i in range(9):
        for e in (-1, 1):
            q = c + s * (-80 + 25 * i) + u * (2.2 * i)
            w.plate(q + W.unit(u * e + s * 0.5) * 36, n, W.unit(u * e + s * 0.5), (22, 8, 58 - 3 * abs(i - 4)), JADE)
    w.part = "rain"
    for i in range(70):
        d = at(0.20 + 1.1 * ((i * 0.618) % 1), i * 2.39996)
        if d @ Z > 0.6:
            continue
        w.plate(d * 1075, d, W.unit(UP + X * 0.35), (7, 7, 56), W.BLUE)


def build(w):
    detective(w)
    everybody(w)
    clues(w)
    rock(w, lambda d: False, rows=26, wide=170)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d[1] > -0.35 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.88, -0.92)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "glass", "hat", "suspect", "parrot", "lamp", "clue", "rain", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 40, UP * 40, UP, 118),
    "colonel": eye(at(0.0, 1.22) * 900, at(-0.02, 0.45) * 800, UP, 88),
    "butler": eye(at(0.0, 1.92) * 900, at(-0.02, 2.68) * 800, UP, 88),
    "back": eye(X * 640 - Z * 160 + UP * 120, -Z * 900 + UP * 40, UP, 112),
}
PARTS = {"nucleus": "Shattered", "membrane": "Lightning", "cytoplasm": ("Roost", "clumps"), "sky": "Thunderhead"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Longhorn", "element": "Mass", "count": 4},
    {"species": "Mantid", "element": "Time", "count": 2},
    {"species": "Weaver", "element": "Charge", "count": 4},
    {"species": "Owl", "element": "Space", "count": 4},
    {"species": "BarnOwl", "element": "Mass", "count": 3},
]
HIVES = []
