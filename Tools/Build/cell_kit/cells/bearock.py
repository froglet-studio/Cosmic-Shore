"""A cave on the moon, with an astronaut looking into it, and forty rocks holding their breath."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, eye, floor, limb, loose, stare, turned

KEY = "bearock"
SEED = 1459
NAME = "Everybody Be a Rock"
DESCRIPTION = "A cave on the moon. An astronaut has just put his head in to see if there is anybody here. There is not. There are some rocks. The core is the biggest one, and it is holding its breath. They have a drill for this. Somebody shouts, and then everybody is a rock until it has gone away. They did it beautifully the last time, and the time before that, and got a flag out of it. He has a hammer, and a little bag. He says to somebody a very long way off that there is nothing here, and that it is the loneliest place he ever saw. One of the small ones has always been bad at this. He has one eye open. He is waving. The astronaut has just waved back, and has not worked out why."
ORIGIN = {
    "maker": "dust, quiet, and a very old drill",
    "today": "some cells keep completely still when the guards go by, and are never found",
    "needs": "a grey cratered cave where the rocks have eyes, and a round helmet at the door",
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

DOOR = at(0.06, 2.30)


def biggest(w):
    """Holding its breath."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):                                           # squeezed shut
        for h in (-1, 1):
            arc(w, FACE, UP, [(e * 0.16, 0.18), (e * 0.44, 0.18 + 0.15 * h)], 30, 32, RUBY, lift=504)
    w.part = "cheek"
    for e in (-1, 1):
        ball(w, W.unit(FACE * 0.86 + side * 0.60 * e - UP * 0.34) * 452, 126, UP, JADE, 42, 22)
    w.part = "mouth"
    stare(w, FACE, UP, 0, -0.34, [(14, RUBY, 30), (42, RUBY, 28)], lift=502)
    w.part = "arm"                                              # over its ears
    for e in (-1, 1):
        s = W.unit(side * e * 0.78 - UP * 0.60 + FACE * 0.12) * 490
        h = side * e * 520 + UP * 150 + FACE * 90
        limb(w, [s, side * e * 690 - UP * 280 + FACE * 160, h], 56, JADE, 42, lambda t: 1.1 - 0.25 * t)
        for j in range(3):
            limb(w, [h, h + UP * (60 - 34 * j) - side * e * 40 + FACE * (30 + 26 * j)], 22, JADE, 28)
    w.part = "crater"
    for x, y, r in ((0.05, 0.62, 74), (-0.62, 0.52, 50), (0.80, 0.46, 58), (0.30, -0.78, 60)):
        q, m = spot(FACE, x, y, 490)
        a = W.unit(np.cross(UP, m))
        b = np.cross(m, a)
        many = int(math.tau * r / 34)
        for k in range(many):
            g = math.tau * k / many
            o = a * math.cos(g) + b * math.sin(g)
            w.plate(q + o * r, W.unit(m + o * 0.5), o, (math.tau * r / many * 0.92, 24, 30), W.BLUE)


def rocks(w):
    """They have a drill for this."""
    n = 0
    for k in range(38):
        la = 0.62 * math.sin(k * 2.399 * 1.7)
        lo = k * 2.39996
        d = at(la, lo)
        if d @ DOOR > 0.80 or d @ Z > 0.82:
            continue
        r = 58 + 46 * ((k * 0.618) % 1)
        c = d * (1040 - r * 0.6)
        w.part = "rock"
        peep = k % 6 == 3
        face(w, c, W.unit(-d + np.cross(UP, d) * 0.3 * math.sin(k)), r, W.BLUE if k % 3 else JADE, RUBY if k % 3 == 0 else GOLD, shut=not peep)
        n += 1
    w.part = "waver"                                            # always been bad at this
    c = at(-0.20, 1.98) * 830
    look = W.unit(DOOR * 0.8 + Z * 0.5 - at(0, 1.98) * 0.6)
    face(w, c, W.unit(Z * 0.6 + X * 0.5), 84, RUBY, GOLD)
    for e in (-1, 1):
        a = c + X * 70 * e
        limb(w, [a, a + X * 70 * e + UP * (90 if e < 0 else -30), a + X * (84 if e > 0 else 60) * e + UP * (190 if e < 0 else -90)], 19, RUBY, 28)
        limb(w, [c + X * 34 * e - UP * 70, c + X * 40 * e - UP * 140], 22, RUBY, 30)
    q = c - X * 130 + UP * 200
    for j in range(4):
        limb(w, [q, q + UP * 50 - X * (30 - 22 * j)], 9, RUBY, 20)
    ledge(w, c, at(0, 1.98), 166, None, 1, (-1, 2))


def astronaut(w):
    """There is nothing here."""
    c = DOOR * 930 + UP * 20
    look = W.unit(-DOOR + Z * 0.35)
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, 2.2)
    w.part = "astronaut"
    ball(b, p(6, 62), 46, u, W.BLUE, 17, 12)
    for a in range(4):                                          # the visor
        many = (1, 6, 11, 15)[a]
        for k in range(many):
            g = math.tau * k / many
            m = W.unit(f + (u * math.sin(g) * 0.8 + s * math.cos(g)) * 0.24 * a)
            b.plate(p(6, 62) + m * 57, m, W.unit(u + s * 0.01), (13, 9, 13), GOLD if a < 3 else RUBY)
    limb(b, [p(0, -62), p(0, -20), p(0, 18)], 40, lambda k, n: W.BLUE if k % 3 else RUBY, 17, lambda t: 1.05 - 0.15 * t)
    for i in (-1, 0, 1):
        for j in range(3):
            b.plate(p(-50, -10 + 24 * j, 24 * i), f, u, (22, 30, 22), JADE)
    for e in (-1, 1):
        hand = p(30, 100, 86) if e > 0 else p(58, -20, -64)     # has just waved back
        limb(b, [p(0, 14, 38 * e), p(14, 10 + 24 * (e > 0), 70 * e), hand], 15, W.BLUE, 15)
        ball(b, hand, 16, u, RUBY, 10, 8)
        limb(b, [p(0, -66, 20 * e), p(4, -112, 22 * e)], 19, W.BLUE, 16)
        limb(b, [p(-4, -122, 22 * e), p(28, -124, 22 * e)], 17, RUBY, 14)
    q = p(58, -20, -64)
    limb(b, [q - u * 26, q + u * 60], 5, GOLD, 15)
    for i in (-1, 0, 1):
        b.plate(q + u * 64 + f * 16 * i, u, f, (15, 20, 15), GOLD)
    ledge(w, c, at(0, 2.30), 310, None, 1, (-1, 2))
    w.part = "flag"                                             # got a flag out of it
    d = at(-0.10, 2.92)
    a = d * 900
    limb(w, [a - UP * 170, a + UP * 260], 11, GOLD, 36)
    t = np.cross(UP, d)
    for i in range(5):
        for j in range(4):
            w.plate(a + UP * (232 - 42 * j + 8 * math.sin(i)) - t * (32 + 44 * i), W.unit(d + t * 0.2 * math.sin(i * 1.4)), UP, (42, 13, 40), RUBY if j % 2 else JADE)


def moon(w):
    w.part = "pit"
    spots = [(0.62, 0.30, 150), (0.42, -0.62, 190), (0.90, -1.9, 170), (0.50, 3.70, 180), (-0.45, 0.62, 170), (-0.62, -0.42, 190), (-0.40, -1.45, 150), (-0.55, 3.60, 180), (0.15, -1.15, 130), (-0.75, 1.75, 150)]
    for la, lo, r in spots:
        d = at(la, lo)
        a, b = W.tangent_pair(d)
        many = int(math.tau * r / 54)
        for k in range(many):
            g = math.tau * k / many
            o = a * math.cos(g) + b * math.sin(g)
            w.plate(d * 1070 + o * r, W.unit(-d + o * 0.7), o, (math.tau * r / many * 0.95, 34, 62), GOLD)
    return [(at(la, lo), r / 1100) for la, lo, r in spots]


def build(w):
    biggest(w)
    astronaut(w)
    rocks(w)
    pits = moon(w)
    wall(w, hole=lambda d: d @ DOOR > math.cos(0.30) or any(d @ p > math.cos(r * 0.45) for p, r in pits[:4]), rows=42, wide=116)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if d @ FACE > 0.20 else GOLD if d[1] > -0.1 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.28, -0.28)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "mouth", "cheek", "crater", "arm", "astronaut", "waver", "flag", "rock", "pit", "ledge", "wall")
    room.open_starts(w)


CUT = ("cheek",)

SHOTS = {
    "whole": eye(Z * 1040 + X * 40 + UP * 60, UP * 0, UP, 122),
    "biggest": eye(FACE * 1020 + UP * 20, UP * 10, UP, 96),
    "astronaut": eye(X * 160 + Z * 980 + UP * 40, DOOR * 920, UP, 88),
    "rocks": eye(X * 520 + Z * 360 + UP * 60, X * 500 - Z * 900, UP, 112),
    "round": eye(-X * 560 - Z * 330 - UP * 40, X * 200 - Z * 960, UP, 112),
    "back": eye(-Z * 860 - X * 60 + UP * 60, UP * 0, UP, 118),
}
PARTS = {"nucleus": "Countdown", "membrane": "Moons", "cytoplasm": ("Pinewood", "clumps"), "sky": "Cavemouth"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Tardigrade", "element": "Mass", "count": 4},
    {"species": "MoleCricket", "element": "Time", "count": 4},
    {"species": "Isopod", "element": "Charge", "count": 2},
    {"species": "Comet", "element": "Space", "count": 4},
    {"species": "AntLion", "element": "Mass", "count": 3},
]
HIVES = []
