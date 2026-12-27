"""The inside of a tortoise, who has gone in, and somebody at the door about a race."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, eye, floor, limb, loose, stare, turned

KEY = "tellhimimout"
SEED = 1553
NAME = "Tell Him I Am Out"
DESCRIPTION = "The inside of a tortoise. He has gone in. He can do that. There is a good chair in here, and a lamp, and a shelf with a medal on it. The core is the tortoise. There is a hare at the front door. He would like to talk about the race. He says that he was only resting his eyes. He says that they should do it again, and do it properly, this Saturday, best of three. The tortoise won it once, and it took him until a quarter to nine at night, and he does not intend to win it again. Tell him I am out, he says. There is nobody to tell. Then the hare says that he can hear him breathing. He has been out there for eleven years. The tortoise thinks that is a very long time to be so close to the front."
ORIGIN = {
    "maker": "a good roof, a lamp, and an old medal",
    "today": "some cells pull everything in and shut the door, and wait, and are very hard to beat",
    "needs": "a domed room of shell plates, with five round doors and a pair of long ears at the front one",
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

FRONT = at(0.06, 0.52)
LEGS = [at(-0.50, 2.75), at(-0.48, -0.42), at(-0.50, -1.10), at(-0.48, 3.70)]
SCUTES = W.fibonacci(30)


def tortoise(w):
    """He does not intend to win it again."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.40 * e, 0.20, [(26, RUBY, 38), (66, W.BLUE, 34), (100, GOLD, 28)], lid=0.30, colour=GOLD)
    w.part = "nose"
    for e in (-1, 1):
        q, m = spot(FACE, 0.07 * e, -0.02, 502)
        w.plate(q, m, UP, (22, 26, 34), RUBY)
    w.part = "mouth"                                            # a long flat one, a bit pleased
    arc(w, FACE, UP, [(-0.56, -0.20), (-0.34, -0.32), (0, -0.36), (0.34, -0.32), (0.56, -0.20)], 26, 32, RUBY, lift=504)
    w.part = "wrinkle"
    for j in range(3):
        x = 0.24 + 0.08 * j
        arc(w, FACE, UP, [(-x, 0.52 + 0.10 * j), (0, 0.56 + 0.10 * j), (x, 0.52 + 0.10 * j)], 16, 24, GOLD, lift=500)
    w.part = "neck"                                             # going back a long way
    for j in range(7):
        r = 330 - 16 * j
        y = -FACE * (380 + 62 * j) - UP * (10 + 8 * j)
        many = int(math.tau * r / 62)
        for k in range(many):
            g = math.tau * (k + 0.5 * (j % 2)) / many
            o = side * math.cos(g) + UP * math.sin(g)
            w.plate(y + o * r, W.unit(o - FACE * 0.25 * (-1) ** j), FACE, (math.tau * r / many * 0.95, 30, 58), JADE if j % 2 else GOLD)
    w.part = "scarf"
    for k in range(40):
        g = math.tau * k / 40
        o = side * math.cos(g) + FACE * math.sin(g)
        w.plate(o * 440 - UP * 270, W.unit(o - UP * 0.5), UP, (66, 34, 74), RUBY if k % 3 else GOLD)
    limb(w, [side * 180 - UP * 330 + FACE * 420, side * 200 - UP * 460 + FACE * 440, side * 170 - UP * 600 + FACE * 420], 46, lambda k, n: RUBY if k % 3 else GOLD, 34)


def hare(w):
    """Best of three."""
    c = FRONT * 1010
    look = W.unit(-FRONT + Z * 0.35)
    p, f, u, s = loose(c, UP, look)
    w.part = "hare"
    ball(w, c - UP * 10, 112, UP, RUBY, 36, 18)
    ball(w, p(92, -46), 52, UP, W.BLUE, 26, 14)
    w.plate(p(150, -30), f, s, (26, 14, 36), GOLD)
    for e in (-1, 1):
        for r, n, team in ((0, 1, RUBY), (22, 7, W.BLUE), (40, 12, GOLD)):
            for k in range(n):
                g = math.tau * k / n
                m = W.unit(f + s * 0.46 * e + u * 0.26)
                x = W.unit(np.cross(u, m))
                y = np.cross(m, x)
                o = x * math.cos(g) + y * math.sin(g)
                w.plate(c - UP * 10 + m * 128 + o * r, m, o, (18, 14, 18), team)
        limb(w, [p(-10, 80, 46 * e), p(20, 200, 60 * e), p(70, 300, 84 * e)], 34, RUBY, 34, lambda t: 0.8 + 0.5 * math.sin(math.pi * t))
        limb(w, [p(36, 120, 50 * e), p(62, 210, 64 * e)], 12, GOLD, 30)
        w.plate(p(138, -92, 14 * e), f, u, (25, 14, 34), GOLD)
        limb(w, [p(40, -150, 90 * e), p(110, -130, 96 * e)], 26, RUBY, 28)
    w.part = "door"
    t, v = W.tangent_pair(FRONT)
    many = 30
    for k in range(many):
        g = math.tau * k / many
        o = t * math.cos(g) + v * math.sin(g)
        w.plate(FRONT * 1030 + o * 330, W.unit(FRONT - o * 0.5), o, (math.tau * 330 / many * 0.94, 40, 60), GOLD)
    w.part = "leg"
    for d in LEGS:                                              # the other four are shut
        t, v = W.tangent_pair(d)
        for r, team in ((40, JADE), (100, JADE), (160, GOLD)):
            many = max(5, int(math.tau * r / 60))
            for k in range(many):
                g = math.tau * k / many
                o = t * math.cos(g) + v * math.sin(g)
                w.plate(d * (980 + 0.35 * r) + o * r, W.unit(d - o * 0.35), o, (math.tau * r / many * 0.94, 30, 56), team)


def parlour(w):
    d = at(0, 2.32)
    c = d * 830 - UP * 170
    look = W.unit(-d + Z * 0.8)
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, 2.0)
    w.part = "chair"                                            # a good chair
    for i in range(-2, 3):
        for j in range(-1, 2):
            b.plate(p(22 * j, 0, 21 * i), u, f, (20, 24, 21), RUBY)
        for j in range(5):
            b.plate(p(-44 - 3 * j, 20 + 21 * j, 21 * i), W.unit(f + u * 0.15), u, (20, 20, 20), GOLD if (i + j) % 4 == 0 else RUBY)
    for e in (-1, 1):
        limb(b, [p(-38, 26, 62 * e), p(36, 26, 62 * e)], 13, RUBY, 14)
        for x in (-30, 30):
            limb(b, [p(x, -14, 44 * e), p(x, -40, 46 * e)], 6, GOLD, 12)
    limb(b, [p(52, -34, -26), p(84, -34, -26)], 12, JADE, 13)   # and slippers
    limb(b, [p(52, -34, 26), p(84, -34, 26)], 12, JADE, 13)
    ledge(w, c, d, 98, None, 2, (-1, 2))
    w.part = "lamp"
    q = c - s * 210 - f * 60
    limb(w, [q - UP * 84, q + UP * 330], 9, GOLD, 34)
    turned(w, q + UP * 320, UP, [(0, 92), (50, 74), (104, 42)], lambda t, g: JADE if int(g * 6 / math.pi) % 2 else GOLD, course=32, pane=34, thick=12)
    w.part = "medal"                                            # he won it once
    d1 = at(0.26, -0.98)
    c1 = d1 * 960
    n = W.unit(-d1)
    s1 = np.cross(UP, n)
    v1 = np.cross(n, s1)
    for r in (16, 48, 80, 112):
        many = max(4, int(math.tau * r / 34))
        for k in range(many):
            g = math.tau * k / many
            o = s1 * math.cos(g) + v1 * math.sin(g)
            w.plate(c1 + o * r - v1 * 60, n, o, (math.tau * r / many * 0.94, 20, 30), GOLD if r != 80 else RUBY)
    for e in (-1, 1):
        for j in range(5):
            w.plate(c1 + v1 * (74 + 40 * j) + s1 * e * (16 + 26 * j), n, W.unit(v1 + s1 * e * 0.65), (40, 14, 46), JADE if j % 2 else RUBY)
    w.part = "lettuce"                                          # for later
    for m, lo in enumerate((3.25, -1.75)):
        o = at(0, lo)
        q = o * 880 - UP * 60
        turned(w, q - UP * 100, UP, [(0, 44), (50, 66), (76, 50)], lambda t, g, m=m: (RUBY, GOLD, RUBY)[m], course=26, pane=32, thick=12)
        for k in range(12):
            g = math.tau * k / 12
            h = X * math.cos(g) + Z * math.sin(g)
            a = q - UP * 20 + h * 24
            limb(w, [a, a + h * 46 + UP * 60, a + h * (96 + 20 * (k % 2)) + UP * (76 + 34 * (k % 2))], 19, JADE, 30, lambda t: 0.8 + 0.6 * t)
        ledge(w, q, o, 118, None, 1, (-1, 1))


def build(w):
    tortoise(w)
    hare(w)
    parlour(w)

    def scute(d):
        a = np.sort(SCUTES @ d)[::-1]
        return JADE if a[0] - a[1] < 0.018 else W.BLUE

    wall(w, hole=lambda d: d @ FRONT > math.cos(0.29) or any(d @ q > math.cos(0.11) for q in LEGS), team=scute, rows=46, wide=104)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if d @ FACE > -0.25 else RUBY if d[1] > 0 else GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.74, -0.80)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "nose", "mouth", "wrinkle", "hare", "door", "scarf", "neck", "chair", "lamp", "medal", "lettuce", "leg", "ledge", "wall")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1040 + UP * 60, UP * 10, UP, 122),
    "tortoise": eye(FACE * 1020 + UP * 40, UP * 0, UP, 100),
    "hare": eye(-X * 180 + Z * 960 + UP * 20, FRONT * 960, UP, 92),
    "chair": eye(X * 180 + Z * 970 + UP * 60, at(-0.08, 2.32) * 840, UP, 92),
    "medal": eye(X * 760 + Z * 60 + UP * 60, X * 300 - Z * 880 + UP * 120, UP, 108),
    "round": eye(-X * 620 - Z * 100 + UP * 60, X * 100 - Z * 960, UP, 112),
}
PARTS = {"nucleus": "Shields", "membrane": "Hares", "cytoplasm": ("Prizegiving", "layers"), "sky": "Window"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Clawfish", "element": "Mass", "count": 4},
    {"species": "Hare", "element": "Time", "count": 4},
    {"species": "Crab", "element": "Charge", "count": 4},
    {"species": "Grasshopper", "element": "Space", "count": 4},
    {"species": "Scallop", "element": "Mass", "count": 3},
]
HIVES = []
