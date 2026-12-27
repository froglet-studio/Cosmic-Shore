"""The cave of the sword in the stone, and the stone has something to say."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, eye, floor, limb, loose, stare, turned

KEY = "turningit"
SEED = 1531
NAME = "Has Anybody Tried Turning It"
DESCRIPTION = "The cave with the sword in the stone. Whoever pulls it out will be king, and there has been a queue since the spring before last. The core is the stone. He would like it known that he is not holding on. He has said so to every one of them. He has offered to show them his hands. There is a very large knight on it now, with both feet off the ground. The next one has brought butter. The one after that has brought his mother, who has written to somebody about it. At the back there is a boy with a broom, who only came in to sweep up. He has been looking at the sword for some time with his head on one side. It has got a thread on it, he says. Like a jar."
ORIGIN = {
    "maker": "old iron, older stone, and a queue",
    "today": "a cell's lock does not mind how hard you pull, it only wants the right turn",
    "needs": "a tall cave with a great sword standing in the core, and knights in line all round the wall",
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


def stone(w):
    """He is not holding on."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.32 * e, 0.10, [(24, RUBY, 38), (62, W.BLUE, 34), (96, GOLD, 30)])
        arc(w, FACE, UP, [(e * 0.12, 0.44), (e * 0.32, 0.38), (e * 0.52, 0.26)], 46, 40, RUBY, lift=506)
    w.part = "mouth"
    arc(w, FACE, UP, [(-0.22, -0.36), (-0.08, -0.31), (0.08, -0.36), (0.22, -0.42)], 34, 32, RUBY, lift=506)
    w.part = "crag"                                             # he is a good deal chipped
    for k, d in enumerate(W.fibonacci(64)):
        if d @ FACE > 0.62 or d[1] > 0.90:
            continue
        r = 46 + 26 * ((k * 0.618) % 1)
        for j in range(4):
            a, b = W.tangent_pair(d)
            g = math.tau * j / 4 + k
            o = a * math.cos(g) + b * math.sin(g)
            w.plate(d * 492 + o * r * 0.60, W.unit(d + o * 0.40), o, (r * 0.90, 18, r * 0.90), JADE)


def sword(w):
    """It has got a thread on it."""
    w.part = "blade"
    for j in range(8):
        y = 486 + 40 * j
        for i in (-1, 0, 1):
            w.plate(UP * y + X * 52 * i, W.unit(Z + X * 0.35 * i), UP, (50, 40 - 14 * abs(i), 38), GOLD)
        for e in (-1, 1):                                       # like a jar
            for i in (-1, 0, 1):
                if j % 2:
                    w.plate(UP * (y + 12 * i * e) + X * 54 * i + Z * e * 34, W.unit(Z * e + X * 0.35 * i), W.unit(X + UP * 0.22 * e), (22, 18, 52), RUBY)
    w.part = "hilt"
    limb(w, [UP * 826 - X * 290, UP * 818, UP * 826 + X * 290], 46, RUBY, 42)
    for e in (-1, 1):
        ball(w, UP * 832 + X * 330 * e, 56, UP, RUBY, 30, 15)
    limb(w, [UP * 884, UP * 1010], 40, lambda k, n: JADE if k % 2 else GOLD, 30)
    ball(w, UP * 1062, 52, UP, RUBY, 28, 14)


def knight(w, c, look, size, coat, plume, hands, legs=None):
    """`hands` and `legs` are where they end, as (forward, up, out) before scaling."""
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, size)
    limb(b, [p(0, -34), p(2, 6), p(2, 38)], 29, lambda k, n: coat if k % 2 else W.BLUE, 15, lambda t: 0.95 + 0.15 * t)
    ball(b, p(4, 70), 25, u, coat, 13, 10)
    for i in (-2, -1, 0, 1, 2):                                 # the slit
        m = W.unit(f + s * 0.26 * i + u * 0.12)
        b.plate(p(4, 70) + m * 33, m, u, (8, 6, 7), RUBY if coat != RUBY else GOLD)
    limb(b, [p(-2, 96), p(-10, 122), p(-34, 126), p(-54, 104)], 9, plume, 13)
    for e in (-1, 1):
        h = p(*[v * (e if n == 2 else 1) for n, v in enumerate(hands)])
        limb(b, [p(2, 32, 31 * e), (p(2, 32, 31 * e) + h) / 2 - u * 6 + s * e * 10, h], 9, coat, 13)
        l = legs or (6, -92, 17)
        k_ = p(l[0], l[1], l[2] * e)
        limb(b, [p(0, -44, 15 * e), (p(0, -44, 15 * e) + k_) / 2 + f * 6, k_], 11, coat, 14)
    return p


def queue(w):
    w.part = "champion"                                         # both feet off the ground
    hold = UP * 936 + Z * 60
    ax = W.unit(Z * 1.0 + UP * 0.10)                            # lying out flat in the air
    top = hold + ax * 110
    limb(w, [top + ax * 70, top + ax * 210], 62, lambda k, n: JADE if k % 2 else W.BLUE, 32)
    ball(w, top + ax * 20 + UP * 60, 48, UP, JADE, 24, 13)
    limb(w, [top + ax * 10 + UP * 110, top + ax * 30 + UP * 160], 16, RUBY, 24)
    for e in (-1, 1):
        limb(w, [top + ax * 76 + X * 58 * e, top + ax * 10 + X * 74 * e - UP * 20, hold + X * 46 * e], 19, JADE, 28)
        limb(w, [top + ax * 215 + X * 32 * e, top + ax * 300 + X * 52 * e - UP * 40, top + ax * 380 + X * 44 * e + UP * 20 * e], 23, JADE, 28)
    for k in range(8):                                          # round by the wall, since the spring
        lo = 0.66 - 0.60 * k
        d = at(0, lo)
        q = d * 880 - UP * (150 - 22 * k)
        t = np.cross(UP, d)
        look = W.unit(t * 0.75 - d * 0.5 + Z * 0.15)
        w.part = "knight"
        coat, plume = ((GOLD, RUBY), (RUBY, JADE), (JADE, GOLD))[k % 3]
        p = knight(w, q, look, 1.75, coat, plume, (34, 0, 34) if k else (44, 14, 20))
        if k == 0:                                              # butter
            c = q + (p(58, 16) - q) * 1.75
            for i in (-1, 0, 1):
                for j in (0, 1):
                    w.plate(c + np.cross(UP, look) * 40 * i + UP * 34 * j, look, UP, (38, 60, 32), GOLD if j else W.BLUE)
        ledge(w, q, d, 176, None, 1, (-1, 1))
    w.part = "boy"                                              # only came in to sweep up
    d = at(0, 2.32)
    q = d * 820 - UP * 130
    look = W.unit(-d + Z * 0.8)
    p, f, u, s = loose(q, UP, look)
    b = Big(w, q, 1.9)
    limb(b, [p(0, -30), p(2, 8), p(2, 34)], 21, GOLD, 13)
    ball(b, p(6, 64) - s * 8, 22, u, GOLD, 12, 9)
    turned(b, p(4, 72) - s * 12, W.unit(u - s * 0.4), [(0, 25), (12, 20), (20, 4)], lambda t, g: RUBY, course=10, pane=12, thick=7)
    for e in (-1, 1):
        b.plate(p(33, 68, 9 * e - 8), f, u, (6, 7, 9), RUBY)
        limb(b, [p(0, -38, 11 * e), p(4, -80, 13 * e)], 8, JADE, 13)
    limb(b, [p(2, 28, 22), p(26, 10, 40), p(40, 24, 44)], 7, GOLD, 12)
    limb(b, [p(2, 28, -22), p(16, 40, -40), p(28, 74, -28)], 7, GOLD, 12)
    limb(b, [p(42, 84, 46), p(42, -56, 46)], 5, JADE, 15)
    for i in range(-2, 3):
        limb(b, [p(42, -58, 46 + 5 * i), p(42 + 2 * i, -88, 46 + 11 * i)], 4, RUBY, 12)
    ledge(w, q, d, 164, None, 2, (-1, 2))


def build(w):
    stone(w)
    sword(w)
    queue(w)
    rock(w, lambda d: d[1] > 0.955 or d @ at(0.42, 1.98) > math.cos(0.22) or d @ at(0.55, -1.0) > math.cos(0.24), rows=30, wide=150)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if d @ FACE > -0.35 else GOLD if d[1] > 0 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.74, -0.74)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "mouth", "blade", "hilt", "champion", "boy", "knight", "crag", "ledge", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1030 + X * 90 + UP * 60, UP * 170, UP, 124),
    "stone": eye(FACE * 1020 - UP * 20, UP * 130, UP, 112),
    "champion": eye(X * 420 + Z * 860 + UP * 330, UP * 860, UP, 96),
    "boy": eye(X * 180 + Z * 970 + UP * 40, at(-0.10, 2.32) * 830, UP, 88),
    "queue": eye(-X * 180 + Z * 970 + UP * 60, at(-0.12, 0.60) * 880, UP, 96),
    "round": eye(X * 620 + Z * 80 + UP * 100, X * 260 - Z * 900 - UP * 40, UP, 112),
}
PARTS = {"nucleus": "Stonecircle", "membrane": "Jousting", "cytoplasm": ("Carpentry", "clumps"), "sky": "Firebreathers"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.05},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Kestrel", "element": "Mass", "count": 4},
    {"species": "Stag", "element": "Time", "count": 4},
    {"species": "Hedgehog", "element": "Charge", "count": 4},
    {"species": "Owl", "element": "Space", "count": 4},
    {"species": "Squirrel", "element": "Mass", "count": 3},
]
HIVES = []
