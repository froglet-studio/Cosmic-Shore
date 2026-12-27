"""A burrow dug by a sloth as big as a lorry, who does not see what the hurry is."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, box, eye, floor, limb, loose, stare, turned

KEY = "itfaceseast"
SEED = 1637
NAME = "It Will Be Lovely When It Is Finished"
DESCRIPTION = "A burrow, twelve thousand years ago. It was not made by water, and it was not made by people. The core is a giant sloth, about as big as a lorry, and he is digging it, by hand. His grandfather began it. His father did the bend. He is doing the spare room. It is going to have a window. He does two scoops, and then he has a sit down, and thinks about the next scoop. The marks are all still in the walls. The armadillo next door, who is the size of a car, comes round every hundred years to ask how it is coming on, and he says nearly there. It was an ice age when they started. Somebody has just put a head in to say that it is over, and could he keep the noise down."
ORIGIN = {
    "maker": "long claws, soft rock, and no hurry at all",
    "today": "a cell will go on for lifetimes with a job that one of its great grandparents began",
    "needs": "a wide smooth burrow with claw marks in threes, a heap of earth, and a neighbour with a cup of tea",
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


def ledge(w, c, o, down, team=None, wide=2, deep=(-1, 2)):
    """Somewhere to stand, `down` below c."""
    t = np.cross(UP, o)
    w.part = "ledge"
    for i in range(-wide, wide + 1):
        for j in range(deep[0], deep[1] + 1):
            w.plate(c - UP * down + t * 88 * i + o * 76 * j, UP, o, (82, 28, 70), team if team and (i + j) % 3 == 0 else W.BLUE)


def somebody(w, c, look, coat, size, up=(0, 0), hair=None):
    """A small person. `up` lifts the hands on each side, from 0 (down) to 1 (over the head)."""
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, size)
    limb(b, [p(0, -34), p(2, 10), p(2, 42)], 26, coat, 14, lambda t: 1.15 - 0.3 * t)
    ball(b, p(4, 72), 23, u, GOLD if coat != GOLD else JADE, 13, 10)
    for e, h in zip((-1, 1), up):
        limb(b, [p(4, 36, 24 * e), p(16, 20 + 40 * h, 50 * e), p(34, -6 + 110 * h, 52 * e)], 8, coat, 13)
        b.plate(p(27, 78, 9 * e), f, u, (5, 7, 8), RUBY)
        limb(b, [p(0, -40, 13 * e), p(4, -84, 14 * e)], 10, coat, 14)
    if hair:
        turned(b, p(0, 80), u, [(0, 27), (14, 22), (22, 5)], lambda t, q: hair, course=11, pane=13, thick=7)


def face(w, c, look, r, skin, ring, shut=False, open_=0):
    """A face on a ball: `open_` is how wide the mouth is."""
    p, f, u, s = loose(c, UP, look)
    ball(w, c, r, UP, skin, max(18, r * 0.36), 14)
    for e in (-1, 1):
        m = W.unit(f + s * 0.40 * e + u * 0.24)
        x = W.unit(np.cross(u, m))
        y = np.cross(m, x)
        q = c + m * (r + 9)
        if shut:
            for j in (-2, -1, 0, 1, 2):
                w.plate(q + x * r * 0.085 * j - y * r * 0.02 * j * j, m, x, (r * 0.07, 10, r * 0.085), ring)
            continue
        for a, team in ((0.06, ring), (0.17, W.BLUE), (0.27, ring)):
            many = max(5, int(round(math.tau * a * r / max(13, r * 0.10))))
            for k in range(many):
                g = math.tau * k / many
                o = x * math.cos(g) + y * math.sin(g)
                w.plate(q + o * a * r, m, o, (math.tau * a * r / many * 0.9, 11, r * 0.095), team)
    m = W.unit(f - u * 0.34)
    q = c + m * (r + 9)
    y = np.cross(m, s)
    if open_:
        many = max(6, int(math.tau * open_ / 18))
        for k in range(many):
            g = math.tau * k / many
            o = s * math.cos(g) + y * math.sin(g)
            w.plate(q + o * open_, m, o, (math.tau * open_ / many * 0.9, 16, r * 0.12), ring)
    else:
        for j in (-2, -1, 0, 1, 2):
            w.plate(q + s * r * 0.12 * j - y * r * -0.02 * j * j, m, s, (r * 0.09, 11, r * 0.115), ring)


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


def sloth(w):
    """He does not see what the hurry is."""
    side = np.cross(UP, FACE)
    w.part = "mask"
    for e in (-1, 1):                                           # a dark stripe down through each eye
        arc(w, FACE, UP, [(e * 0.24, 0.30), (e * 0.44, 0.08), (e * 0.68, -0.16), (e * 0.80, -0.34)], 124, 30, RUBY, step=42, lift=486)
    w.part = "eye"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.33 * e, 0.16, [(22, RUBY, 36), (58, W.BLUE, 36), (92, W.BLUE, 30)], lift=506, lid=0.42, colour=GOLD)
    w.part = "nose"
    limb(w, [FACE * 470 - UP * 90, FACE * 570 - UP * 130], 104, GOLD, 40, lambda t: 1.1 - 0.15 * t)
    ball(w, FACE * 590 - UP * 116, 72, UP, RUBY, 32, 15, tall=0.8)
    w.part = "mouth"
    arc(w, FACE, UP, [(-0.44, -0.30), (-0.26, -0.50), (0, -0.58), (0.26, -0.50), (0.44, -0.30)], 32, 34, RUBY, lift=508)
    w.part = "hair"
    for k in range(15):
        x = 0.17 * (k - 7)
        a = W.unit(UP * math.cos(x) + side * math.sin(x) + FACE * 0.18) * 474
        limb(w, [a, a * 1.12 + FACE * 40, a * 1.08 + FACE * 100 + side * 26 * (1 if x > 0 else -1)], 26, GOLD, 34, lambda t: 1.2 - 0.6 * t)
    for e in (-1, 1):                                           # two scoops, and then a sit down
        w.part = "arm"
        b = side * 720 * e + FACE * 250 + UP * (210 if e > 0 else -120)
        limb(w, [side * 440 * e - UP * 210, side * 700 * e - UP * 250 + FACE * 90, b], 74, GOLD, 42, lambda t: 1.1 - 0.25 * t)
        ball(w, b, 80, UP, GOLD, 34, 14)
        w.part = "claw"
        out = W.unit(UP * (1 if e > 0 else 0.25) + FACE * 0.65)
        for i in (-1, 0, 1):
            q = b + side * 50 * i + out * 60
            limb(w, [q, q + out * 120 + side * 16 * i, q + out * 215 - UP * 20 + FACE * 60], 23, W.BLUE, 30, lambda t: 1.25 - 0.95 * t)


def armadillo(w):
    """How is it coming on?"""
    d = at(0, 2.36)
    c = d * 850 - UP * 200
    look = W.unit(-d + Z * 1.1)
    p, f, u, s = loose(c, UP, look)
    w.part = "shell"
    ball(w, c, 158, UP, lambda o: JADE if int((math.asin(max(-1, min(1, o[1]))) + 0.2) * 5) % 2 == 0 else W.BLUE, 42, 15, skip=lambda o: o[1] < -0.12, tall=0.95)
    w.part = "neighbour"
    limb(w, [p(110, -10), p(190, 20)], 52, JADE, 32)
    ball(w, p(222, 34), 66, UP, JADE, 30, 12)
    limb(w, [p(262, 18), p(318, 2)], 32, JADE, 24, lambda t: 1.1 - 0.5 * t)
    for e in (-1, 1):
        m = W.unit(f * 0.7 + s * 0.7 * e + u * 0.35)
        w.plate(p(222, 34) + m * 84, m, UP, (20, 14, 26), RUBY)
        limb(w, [p(196, 84, 30 * e), p(184, 146, 44 * e)], 16, JADE, 28, lambda t: 1.2 - 0.6 * t)
        for x in (-90, 60):
            limb(w, [p(x, -30, 96 * e), p(x, -92, 98 * e)], 30, JADE, 28)
    limb(w, [p(-150, -20), p(-230, -50), p(-290, -20)], 26, JADE, 32, lambda t: 1.2 - 0.8 * t)
    w.part = "tea"
    q = p(300, -70, -70)
    turned(w, q, UP, [(0, 22), (20, 40), (62, 46)], lambda t, a: GOLD, course=22, pane=24, thick=11)
    ledge(w, c + f * 60, d, 118, None, 2, (-1, 2))


def visitor(w):
    """It is over, and could he keep the noise down."""
    d = at(0.06, 0.66)
    w.part = "visitor"
    c = d * 890
    face(w, c, W.unit(-d + Z * 0.7), 92, RUBY, GOLD, False, 26)
    w.part = "tusk"
    p, f, u, s = loose(c, UP, W.unit(-d + Z * 0.7))
    for e in (-1, 1):                                           # a young mammoth
        limb(w, [p(76, -60, 58 * e), p(150, -110, 84 * e), p(210, -70, 72 * e)], 15, GOLD, 26, lambda t: 1.2 - 0.7 * t)
        for a in range(3):
            for b in range(3):
                w.plate(p(-10, 54 - 46 * a, (112 + 40 * b) * e), W.unit(f + s * 0.3 * e), u, (38, 13, 44), RUBY)
    w.part = "trunk"
    limb(w, [p(100, -10), p(170, -80), p(190, -170), p(240, -200)], 24, RUBY, 26, lambda t: 1.2 - 0.5 * t)
    limb(w, [p(-70, -20), p(-180, -40)], 96, RUBY, 44)


def marks(w):
    """They are all still in the walls."""
    w.part = "mark"
    for k in range(34):
        g = 2.39996 * k
        y = 0.72 - 1.44 * (k + 0.5) / 34
        d = at(math.asin(y), g)
        if d @ at(0.06, 0.66) > 0.94:
            continue
        t = np.cross(UP, d)
        v = np.cross(d, t)
        team = (JADE, W.BLUE, JADE, RUBY)[k % 4]
        for i in (-1, 0, 1):
            pts = [W.unit(d + (t * (0.055 * i + 0.05 * q) + v * (0.10 - 0.13 * q)) * 1.0) * 1096 for q in (0, 1, 2)]
            w.rod(pts, 28, 18, 46, team, normal=lambda q: -W.unit(q), fill=0.92)
    w.part = "earth"                                            # out of the spare room
    for k in range(46):
        g = 2.39996 * k
        r = 26 * math.sqrt(k + 0.5)
        c = at(-0.72, 4.5) * 940 + X * math.cos(g) * r + Z * math.sin(g) * r + UP * (170 - r * 0.9)
        n = W.unit(UP + X * math.cos(k) * 0.7 + Z * math.sin(k * 2) * 0.7)
        w.plate(c, n, W.tangent_pair(n)[0], (54, 40, 50), W.BLUE if k % 3 else GOLD)
    w.part = "plan"                                             # it is going to have a window
    d = at(0.10, 3.75)
    box(w, d * 960, -d, UP, np.cross(UP, d), (24, 230, 300), W.BLUE)
    t = np.cross(UP, d)
    for a, b, wide, high in ((0, 80, 250, 18), (0, -80, 250, 18), (-118, 0, 18, 150), (118, 0, 18, 150), (-30, 0, 18, 100), (60, 20, 70, 60)):
        w.plate(d * 932 + t * a + UP * b, -d, UP, (wide, 14, high), RUBY)


def build(w):
    sloth(w)
    armadillo(w)
    visitor(w)
    marks(w)
    rock(w, lambda d: d @ at(0.10, 5.2) > 0.955, rows=30, wide=150)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ FACE > -0.3 else JADE if d[1] > 0.0 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.80, -0.80)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "mask", "nose", "mouth", "hair", "arm", "claw", "neighbour", "shell", "tea", "visitor", "trunk", "tusk", "plan", "mark", "earth", "ledge", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1040 + UP * 20, UP * 20, UP, 124),
    "sloth": eye(FACE * 1010 + UP * 20, UP * 0, UP, 106),
    "armadillo": eye(X * 180 + Z * 940 - UP * 20, at(-0.16, 2.30) * 850, UP, 92),
    "visitor": eye(-X * 180 + Z * 940 + UP * 20, at(0.04, 0.70) * 880, UP, 92),
    "plan": eye(-X * 640 + Z * 40 + UP * 60, -X * 460 - Z * 860, UP, 112),
}
PARTS = {"nucleus": "Mousetrap", "membrane": "Pawprints", "cytoplasm": ("Digging", "clumps"), "sky": "Burrow"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.05},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Badger", "element": "Mass", "count": 4},
    {"species": "Rootvole", "element": "Time", "count": 4},
    {"species": "MoleCricket", "element": "Charge", "count": 4},
    {"species": "Hedgehog", "element": "Space", "count": 4},
    {"species": "Weevil", "element": "Mass", "count": 3},
]
HIVES = []
