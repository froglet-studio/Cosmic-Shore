"""The inside of a plaster cast, in the fifth week, with the itch."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, box, eye, floor, limb, loose, mosaic, on_wall, stare, turned

KEY = "bitlower"
SEED = 1627
NAME = "Up a Bit, No, Left a Bit"
DESCRIPTION = "The inside of a plaster cast, in the fifth week. It comes off on Friday. The core is the itch. He moved in on the second day, and he has never been so happy. It is warm, and it is dark, and nobody can get at him. They have tried a ruler. They have tried a fork. Tonight it is one of Grandma's knitting needles, and it has come very close, and he has moved over a bit. He is not a bad sort. He only wants somebody to think about him, and they do, they think about him all day long. Everybody at school has signed it. You can see it all from in here, the wrong way round, with a cat and a rocket and a heart from somebody who will not say who. He has asked if he can keep it."
ORIGIN = {
    "maker": "a broken leg, and somebody to notice",
    "today": "a cell that sends one small signal all day is only asking somebody to look",
    "needs": "a round white wall drawn all over on the other side, and three long things poked in at the top",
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


def itch(w):
    """He has never been so happy."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.30 * e, 0.16, [(26, RUBY, 40), (68, W.BLUE, 36), (104, GOLD, 28)])
        arc(w, FACE, UP, [(e * 0.10, 0.46), (e * 0.30, 0.64), (e * 0.54, 0.52)], 38, 36, GOLD, lift=506)
    w.part = "mouth"                                            # ever such a grin
    arc(w, FACE, UP, [(-0.50, -0.14), (-0.36, -0.34), (-0.14, -0.46), (0.14, -0.46), (0.36, -0.34), (0.50, -0.14)], 34, 34, GOLD, lift=508)
    for i in range(-3, 4):
        a, m = spot(FACE, 0.10 * i, -0.32 + 0.010 * i * i, 502)
        w.plate(a, m, UP, (42, 22, 54), W.BLUE)
    w.part = "tuft"
    for k in range(26):
        g = math.tau * k / 26
        la = 0.72 if k % 2 else 1.12
        a = (UP * math.sin(la) + (X * math.cos(g) + Z * math.sin(g)) * math.cos(la)) * 470
        n = W.unit(a)
        limb(w, [a, a + n * 70 + np.cross(UP, n) * 24, a + n * 130 - np.cross(UP, n) * 16], 24, RUBY, 32, lambda t: 1.2 - 0.95 * t)
    w.part = "hand"                                             # waving
    for e in (-1, 1):
        a = side * 450 * e - UP * 80
        b = side * 660 * e + UP * (150 if e > 0 else -190) + FACE * 170
        limb(w, [a, side * 600 * e - UP * 100 + FACE * 60, b], 32, RUBY, 32)
        for k in range(4):
            g = -0.75 + 0.5 * k
            limb(w, [b, b + (UP * math.cos(g) * (1 if e > 0 else -1) + side * math.sin(g)) * 90], 14, RUBY, 28)


def pokers(w):
    """They have tried a ruler. They have tried a fork."""
    w.part = "needle"
    tip = X * 210 + UP * 480 + Z * 420
    top = X * 620 + UP * 960 + Z * 160
    go = W.unit(top - tip)
    limb(w, [tip, top], 30, JADE, 36, lambda t: min(1.0, 0.3 + 3.2 * t))
    w.part = "ruler"
    a, b = -X * 330 + UP * 470 + Z * 400, -X * 700 + UP * 900 + Z * 40
    g = W.unit(b - a)
    n = W.unit(Z - g * float(Z @ g))
    s = np.cross(g, n)
    for k in range(12):
        c = a + g * 48 * k
        for e in (-1, 1):
            w.plate(c + s * 31 * e, n, g, (58, 18, 45), GOLD)
        w.plate(c - s * 38 + n * 17, n, s, (13, 14, 44 if k % 2 else 26), RUBY)
    w.part = "fork"
    a, b = -Z * 520 + UP * 330 - X * 120, -Z * 660 + UP * 850 - X * 60
    limb(w, [a + (b - a) * 0.3, b], 20, JADE, 34)
    for i in range(-2, 3):
        limb(w, [a + (b - a) * 0.3 + X * 10 * i, a + (b - a) * 0.2 + X * 34 * i, a + X * 34 * i], 11, JADE, 30)


CAT = ["g.....g", "gg...gg", "ggggggg", "gjgggjg", "ggggggg", "gggrggg", ".ggggg."]
HEART = [".rr.rr.", "rrrrrrr", "rrrrrrr", ".rrrrr.", "..rrr..", "...r..."]
ROCKET = ["...j...", "..jjj..", "..jgj..", "..jjj..", "..jjj..", ".rjjjr.", "rr.j.rr", "...g..."]
SMILE = [".ggggg.", "g.....g", "g.r.r.g", "g.....g", "gr...rg", "g.rrr.g", ".ggggg."]
FLOWER = [".rr.rr.", ".rrgrr.", "..ggg..", ".rrgrr.", ".rr.rr.", "...j...", ".j.j...", "..jj...", "...j..."]
BALL = [".jjjj.", "jjrrjj", "jrjjrj", "jrjjrj", "jjrrjj", ".jjjj."]


def signed(w):
    """Everybody at school has signed it."""
    ink = {"g": GOLD, "j": JADE, "r": RUBY}
    w.part = "picture"
    for lo, la, pic in ((0.62, 0.02, CAT), (2.52, 0.04, HEART), (3.30, 0.20, ROCKET), (4.05, -0.02, SMILE), (4.85, 0.10, FLOWER), (5.62, 0.02, BALL), (0.02, 0.24, HEART)):
        mosaic(w, on_wall(at(la, lo), 1080, UP), pic, 52, ink, 16)
    w.part = "name"                                             # and their names, the wrong way round
    for k in range(15):
        lo = math.tau * (k + 0.4) / 15
        la = -0.46 if k % 2 else 0.60
        d = at(la, lo)
        t = np.cross(UP, d)
        u = np.cross(d, t)
        pts = [d * 1080 + t * (34 * j - 130) + u * (34 * math.sin(j * 1.9 + k)) for j in range(9)]
        w.rod(pts, 18, 15, 40, (RUBY, JADE, GOLD)[k % 3], normal=lambda q: -W.unit(q), fill=0.9)


def lodgers(w):
    """What the ruler pushed in."""
    w.part = "toe"                                              # five of them, at the far end
    for i in range(5):
        c = -UP * 760 + X * (150 * i - 290) + Z * (330 - 34 * (i - 1) ** 2 * 0.6)
        r = (64, 72, 84, 94, 118)[i]
        limb(w, [c - Z * 170 - UP * 70, c], r * 0.92, GOLD, 40)
        ball(w, c, r, Z, GOLD, 34, 13, skip=lambda o: o[2] < -0.1)
        m = W.unit(UP + Z * 0.5)
        for a in (-1, 0, 1):
            w.plate(c + m * (r + 13) + X * r * 0.36 * a, m, Z, (r * 0.34, 15, r * 0.8), RUBY)


def bandage(w):
    """Round and round."""
    w.part = "bandage"
    for a in range(26):
        la = -math.pi / 2 + math.pi * (a + 0.5) / 26
        n = max(4, int(round(math.tau * math.cos(la) * WALL / 122)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if d[1] > 0.90:
                continue
            t = W.unit(np.cross(UP, d) + UP * 0.10)
            w.plate(d * (WALL + 10), W.unit(d + UP * 0.16), t, (math.pi * WALL / 26 * 0.93, 22, math.tau * math.cos(la) * WALL / n * 0.95), W.BLUE)


def build(w):
    itch(w)
    pokers(w)
    signed(w)
    lodgers(w)
    bandage(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: RUBY if d @ FACE > -0.5 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.80, -0.74)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "mouth", "needle", "ruler", "fork", "tuft", "hand", "picture", "name", "toe", "bandage")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1030 + UP * 20, UP * 90, UP, 124),
    "itch": eye(FACE * 1000 + UP * 10, UP * 30, UP, 104),
    "needle": eye(-X * 160 + Z * 900 + UP * 120, X * 360 + UP * 700, UP, 104),
    "drawn": eye(X * 640 + Z * 40 + UP * 60, X * 200 - Z * 950 + UP * 60, UP, 112),
    "toes": eye(Z * 900 - UP * 260, -UP * 760 + Z * 100, UP, 104),
}
PARTS = {"nucleus": "Shattered", "membrane": "Labyrinths", "cytoplasm": ("Ash", "streams"), "sky": "Frost"}
FLORA = [
    {"species": "FallFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.75},
    {"species": "LanternCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "Chameleon", "element": "Mass", "count": 4},
    {"species": "Weaver", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Gecko", "element": "Space", "count": 4},
    {"species": "Toucan", "element": "Mass", "count": 3},
]
HIVES = []
