"""A flea circus, in the evening, with a full house."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, stare, turned

KEY = "lookveryclosely"
SEED = 2633
NAME = "You Will Have to Look Very Closely"
DESCRIPTION = "Ladies and gentlemen. The core is the ringmaster. He has the hat, and he has the moustache, and he asks for complete silence. High on that wire, without a net, is Mister Leopold. You can see the wire go down a bit where his feet are. There. Now he is on one leg. On the swing is Little Anna, who is four, and who is going to let go. She has let go. Did you see her? She has caught the other one. The chariot is going round by itself, and that is Horace, who is very strong. There has not been a flea in here since nineteen sixty-two. The man knows that. He moves the wire with his foot. But a lady in the front row has put her hand over her mouth, and the little boy by her is pointing, and he is pointing at the right place. And when they all clapped, just now, there was somebody very small, on the swing, who took a bow."
ORIGIN = {
    "maker": "a man with a suitcase, and a very good foot",
    "today": "it is there if everybody holds their breath at once",
    "needs": "a striped tent, a high wire that bends in the middle with no one on it, a swing, a hoop on fire, a chariot and a cannon as small as your thumb, all empty, and a ringmaster with a wonderful moustache",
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


def tent(w):
    """With a full house."""
    w.part = "tent"
    rows = 30
    for a in range(rows):
        la = -0.62 + (math.pi / 2 + 0.62) * (a + 0.5) / rows
        n = max(16, 32 * max(1, int(round(math.cos(la) * 1.9))))
        for i in range(n):
            g = math.tau * (i + 0.5) / n
            d = at(la, g)
            if d @ Z > 0.76:
                continue
            k = int(g / math.tau * 32) % 4
            sag = 26 * abs(math.sin(16 * g))
            w.plate(d * (1100 + sag * 0.6), d, W.unit(np.cross(UP, d)), ((math.pi / 2 + 0.62) * 1110 / rows * 0.93, 12, math.tau * math.cos(la) * 1110 / n * 0.93), (RUBY, W.BLUE, GOLD, W.BLUE)[k])
    w.part = "frill"
    for i in range(64):
        g = math.tau * (i + 0.5) / 64
        d = at(0.60, g)
        if d @ Z < 0.72:
            for j in range(3 if i % 2 else 2):
                w.plate(d * 1030 - UP * 34 * j, W.unit(d - UP * d[1]), UP, (76 - 16 * j, 12, 32), JADE)


def seats(w):
    """The little boy is pointing at the right place."""
    for r in range(4):
        la = -0.52 - 0.17 * r
        n = 34 - 4 * r
        for i in range(n):
            g = math.tau * (i + 0.5 * (r % 2)) / n
            d = at(la, g)
            if d @ Z > 0.80:
                continue
            c = d * (1010 - 26 * r)
            look = W.unit(Z * 140 + UP * 330 - c)
            k = (i * 7 + r * 3) % 5
            w.part = "crowd"
            ball(w, c, 40, UP, (JADE, GOLD, RUBY, JADE, GOLD)[k], 25, 9)
            s = W.unit(np.cross(UP, look))
            for e in (-1, 1):
                w.plate(c + look * 46 + s * 14 * e + UP * 8, look, UP, (15, 8, 19), W.BLUE)
            w.plate(c + look * 45 - UP * 16, look, s, (13, 8, 15), RUBY if k in (1, 4) else GOLD if k == 2 else RUBY)


def rod(w, a, b, r, team, step=34):
    limb(w, [a, b], r, team, step)


def acts(w):
    """Did you see her?"""
    p0 = lambda x, y, z: np.array([-x, y, z], float)             # noqa: E731
    w.part = "wire"                                             # Mister Leopold, on one leg
    posts = (p0(-860, 330, 60), p0(-560, 330, 330))
    a, b = posts
    m = (a + b) / 2 - UP * 46
    w.rod([a, (a + m) / 2 + UP * -4, m, (b + m) / 2 + UP * -4, b], 7, 7, 26, GOLD, normal=lambda q: UP, fill=0.95)
    for q in posts:
        rod(w, q + UP * 18, q - UP * 330, 11, JADE)
        w.plate(q + UP * 30, UP, X, (58, 12, 58), RUBY)
    ball(w, m + UP * 30, 7, UP, RUBY, 7, 5)                     # only his ball
    w.part = "swing"                                            # Little Anna
    top = p0(620, 640, 60)
    for k, lean in enumerate((-0.62, 0.55)):
        o = W.unit(np.array([-lean, -1.0, 0.25]))
        t = top + X * (110 * (1 if k == 0 else -1))
        q = t + o * 330
        for e in (-1, 1):
            rod(w, t + Z * 34 * e, q + Z * 34 * e, 5, GOLD, 30)
        rod(w, q - Z * 46, q + Z * 46, 9, RUBY, 24)
    for i in range(7):                                          # the way that she went
        t = i / 6
        w.plate(p0(520 + 210 * t, 330 + 90 * math.sin(math.pi * t), 130), Z, UP, (9, 9, 9), GOLD)
    w.part = "hoop"
    c = p0(760, -120, 220)
    n = W.unit(-c + UP * -80)
    w.ring(c, n, 92, 15, 15, 24, GOLD, fill=0.94)
    u, v = W.tangent_pair(n)
    for i in range(18):
        g = math.tau * i / 18
        o = u * math.cos(g) + v * math.sin(g)
        w.plate(c + o * (122 + 8 * (i % 2)), n, W.unit(o + UP * 0.6), (15, 9, 38 + 14 * (i % 2)), RUBY)
    rod(w, c - UP * 104, c - UP * 260, 9, JADE)
    w.part = "cart"                                             # and that is Horace
    c = p0(-700, -190, 260)
    p, f, u, s = loose(c, UP, W.unit(np.array([-0.9, 0, 0.4])))
    for e in (-1, 1):
        w.ring(p(0, 0, 46 * e), s, 54, 12, 13, 18, GOLD, fill=0.95)
        for i in range(4):
            g = math.pi * i / 4
            w.plate(p(0, 0, 46 * e), s, W.unit(f * math.cos(g) + u * math.sin(g)), (7, 7, 88), GOLD) if i == 0 else None
    for i in range(4):
        w.plate(p(-40 + 26 * i, 62 + 10 * abs(i - 0), 0), u, f, (62, 11, 24), RUBY)
        w.plate(p(56, 50 + 24 * i, 0), f, u, (62 - 6 * i, 11, 22), RUBY)
    rod(w, p(60, 10), p(180, -14), 6, JADE)
    w.ring(p(196, -14), u, 15, 7, 8, 9, JADE, fill=0.95)
    w.part = "cannon"
    c = p0(330, -560, 420)
    d = W.unit(np.array([-0.6, 0.75, -0.25]))
    turned(w, c, d, [(0, 20), (12, 44), (150, 34), (160, 42), (180, 40)], lambda t, a: JADE if t < 0.86 else GOLD, 26, 26, 9)
    for e in (-1, 1):
        w.ring(c + UP * -8 + np.cross(d, UP) * 56 * e, W.unit(np.cross(d, UP)), 40, 12, 12, 14, RUBY, fill=0.95)


def ring(w):
    """And a light on the place where somebody is."""
    w.part = "ring"
    for k in range(46):
        g = math.tau * k / 46
        o = X * math.cos(g) + Z * math.sin(g)
        w.plate(o * 700 - UP * 520, o, UP, (90, 34, 58), RUBY if k % 2 else GOLD)
        w.plate(o * 700 - UP * 484, UP, W.unit(np.cross(UP, o)), (46, 12, 92), JADE)


def master(w):
    """He asks for complete silence."""
    w.part = "face"
    for e in (-1, 1):
        stare(w, Z, UP, 0.34 * e, 0.14, ((20, RUBY, 36), (54, W.BLUE, 32), (76, JADE, 16)))
        arc(w, Z, UP, [(0.14 * e, 0.40), (0.32 * e, 0.50), (0.52 * e, 0.40)], 30, 20, RUBY)
        w.part = "moustache"                                    # it is a wonderful moustache
        pts = [W.unit(Z * 1.0 - X * 0.06 * e - UP * 0.16) * 500, W.unit(Z * 1.0 - X * 0.30 * e - UP * 0.24) * 520, W.unit(Z * 0.9 - X * 0.62 * e - UP * 0.14) * 545,
               W.unit(Z * 0.8 - X * 0.82 * e + UP * 0.10) * 560, W.unit(Z * 0.8 - X * 0.70 * e + UP * 0.24) * 545, W.unit(Z * 0.8 - X * 0.60 * e + UP * 0.12) * 535]
        limb(w, pts, 32, RUBY, 32, lambda t: 1.15 - 0.80 * t)
        w.part = "face"
    ball(w, W.unit(Z - UP * 0.02) * 490, 38, UP, RUBY, 24, 10)
    arc(w, Z, UP, [(-0.10, -0.42), (0.0, -0.38), (0.10, -0.42)], 24, 18, JADE)
    w.part = "hat"
    w.ring(UP * 415, UP, 262, 150, 18, 40, JADE, face="up") if 0 else None
    turned(w, UP * 372, UP, [(0, 330), (12, 336), (18, 240), (30, 214), (250, 232), (262, 226)], lambda t, a: RUBY if 0.44 < t < 0.56 else JADE, 44, 50, 14)
    turned(w, UP * 632, UP, [(0, 214), (6, 30)], lambda t, a: JADE, 46, 50, 12)
    w.part = "bow"
    for e in (-1, 1):
        for i in range(4):
            w.plate(W.unit(Z * 0.62 - UP * 0.80) * 486 - X * e * (24 + 27 * i), W.unit(Z - UP * 0.5), UP, (25, 18, 34 + 26 * i), GOLD)


def build(w):
    master(w)
    acts(w)
    ring(w)
    seats(w)
    tent(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z > -0.4 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "moustache", "hat", "bow", "wire", "swing", "hoop", "cart", "cannon", "ring", "crowd", "frill")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Trampoline", "membrane": "Canopy", "cytoplasm": ("Filament", "clumps"), "sky": "Everybodysball"}
FLORA = [
    {"species": "PixieCup", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.4},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Haircap", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Grasshopper", "element": "Mass", "count": 4},
    {"species": "Midge", "element": "Time", "count": 2},
    {"species": "Ladybird", "element": "Charge", "count": 2},
    {"species": "Weevil", "element": "Space", "count": 4},
    {"species": "Horsefly", "element": "Mass", "count": 3},
]
HIVES = []
