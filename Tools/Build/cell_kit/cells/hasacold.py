"""The cave where the four winds live, on a morning when one of them ought to stay in bed."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, eye, floor, limb, loose, stare, turned

KEY = "hasacold"
SEED = 1481
NAME = "The West Wind Has a Cold"
DESCRIPTION = "The cave where the winds live, all four of them, with their mother's rules still up on the wall. No blowing indoors. The core is the West Wind. He is the gentle one, who does the blossom, and the washing, and he has a cold. He says that he is perfectly all right. The North Wind has said that he can do it, he does not mind. Nobody wants the North Wind to do the blossom. The South Wind has made him something hot, and the East Wind has gone and stood on the other side of the room. It has been building up since breakfast. The hats have gone up on the high shelf. There is a small town out there, with its windows open, and its sheets on the line, and not the least idea."
ORIGIN = {
    "maker": "weather, four brothers, and a germ",
    "today": "a cell with a cold can send its neighbours further than it meant to",
    "needs": "a windy cave with a great face at each side, and everything in the room going round and round",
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


def west(w):
    """He says that he is perfectly all right."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.34 * e, 0.22, [(20, RUBY, 34), (54, W.BLUE, 32), (86, RUBY, 30)])
        arc(w, FACE, UP, [(e * 0.10, 0.58), (e * 0.32, 0.52), (e * 0.54, 0.38)], 30, 30, JADE, lift=504)
        for j in range(3):                                      # it is only his eyes watering
            q, m = spot(FACE, 0.42 * e, -0.02 - 0.11 * j, 494)
            w.plate(q, m, UP, (22, 18, 34), W.BLUE)
    w.part = "nose"
    ball(w, FACE * 520 - UP * 66, 74, UP, RUBY, 36, 18)
    w.part = "mouth"                                            # it has been building up
    stare(w, FACE, UP, 0, -0.50, [(26, RUBY, 42), (60, W.BLUE, 28), (84, RUBY, 24)], lift=498)
    w.part = "hair"
    for k in range(15):
        x = 0.19 * (k - 7)
        a = W.unit(UP * math.cos(x) + side * math.sin(x) - FACE * 0.12 * (k % 2)) * 476
        o = W.unit(a)
        t = W.unit(np.cross(FACE, o)) * (1 if k % 2 else -1)
        limb(w, [a, a + o * 90 + t * 30, a + o * 150 + t * 100, a + o * 110 + t * 160, a + o * 60 + t * 130], 27, JADE, 36, lambda q: 1.2 - 0.6 * q)
    w.part = "hanky"
    h = -side * 40 - UP * 470 + FACE * 660
    for i in range(-3, 4):
        for j in range(5):
            q = side * (300 + 44 * i) - UP * (290 + 46 * j - 10 * math.sin(i * 1.3 + j)) + FACE * (610 + 16 * math.sin(i * 1.5))
            w.plate(q, W.unit(FACE + side * 0.3 * math.cos(i * 1.5)), UP, (42, 16, 43), W.BLUE if (i + j) % 2 else JADE)
    w.part = "arm"
    for e in (-1, 1):
        s = W.unit(side * e * 0.82 - UP * 0.55 + FACE * 0.12) * 492
        h = side * 300 - UP * 250 + FACE * 580 if e > 0 else -side * 480 - UP * 470 + FACE * 480
        limb(w, [s, side * e * 640 - UP * 480 + FACE * 260, h], 46, GOLD, 40, lambda t: 1.15 - 0.35 * t)
    w.part = "scarf"
    for a in range(3):
        many = 26
        for k in range(many):
            g = math.tau * (k + 0.5 * (a % 2)) / many
            o = X * math.cos(g) + Z * math.sin(g)
            r = 270 + 30 * (a == 1)
            w.plate(o * r - UP * (420 + 48 * a), W.unit(o - UP * 0.2), UP, (math.tau * r / many * 0.95, 30, 46), RUBY if (k // 2) % 2 else JADE)


def brother(w, lo, la, skin, ring, k):
    """One at each side."""
    d = at(la, lo)
    c = d * 900
    look = W.unit(-d + Z * 0.55)
    w.part = "brother"
    face(w, c, look, 150, skin, ring, open_=34)
    p, f, u, s = loose(c, UP, look)
    for e in (-1, 1):
        ball(w, p(112, -50, 92 * e), 52, UP, skin, 26, 13)
    if k == 0:                                                  # North: icicles
        for j in range(-4, 5):
            a = p(100 - 5 * j * j, -92 - 2 * abs(j), 27 * j)
            limb(w, [a, a - UP * (170 - 20 * abs(j))], 19, W.BLUE, 30, lambda t: 1.2 - 1.0 * t)
        for j in range(-3, 4):
            a = p(20, 146 - 7 * abs(j), 40 * j)
            limb(w, [a, a + UP * (110 - 14 * abs(j)) + s * 12 * j], 22, W.BLUE, 30, lambda t: 1.2 - 1.0 * t)
    elif k == 1:                                                # South: a straw hat, and something hot
        turned(w, p(0, 112), UP, [(0, 236), (12, 236), (20, 128), (92, 112), (110, 20)], lambda t, g: RUBY if 0.42 < t < 0.56 else GOLD, course=34, pane=42, thick=14)
        turned(w, p(190, -190, 60), UP, [(0, 34), (8, 40), (70, 48)], lambda t, g: RUBY, course=22, pane=26, thick=11)
        limb(w, [p(190, -110, 60), p(200, -60, 74), p(184, -20, 50), p(196, 30, 66)], 9, W.BLUE, 26)
    else:                                                       # East: as far away as he can get
        for j in range(7):
            x = 0.32 * (j - 3)
            a = c + (UP * math.cos(x) + s * math.sin(x)) * 148
            limb(w, [a, a + UP * 60 - s * 80, a + UP * 70 - s * 170], 25, GOLD, 32, lambda t: 1.2 - 0.9 * t)


def gale(w):
    w.part = "gust"                                             # no blowing indoors
    for k in range(5):
        y = (-420, -150, 150, 390, 560)[k]
        for j in range(74):
            g = math.tau * j / 74 * (0.80 if k % 2 else 0.72) + 1.3 * k
            r = min(1000 - 0, math.sqrt(1010 ** 2 - y * y)) - 24 * math.sin(3 * g + k) - 20
            o = X * math.cos(g) + Z * math.sin(g)
            t = np.cross(UP, o)
            if o @ Z > 0.80 and abs(y) < 200:
                continue
            w.plate(o * r + UP * (y + 34 * math.sin(4 * g + k)), W.unit(o + UP * 0.4), t, (22, 11, math.tau * r / 74 * 0.70), (W.BLUE, JADE, W.BLUE, GOLD, W.BLUE)[k])
    w.part = "washing"
    for k in range(7):                                          # and not the least idea
        o = at(0, -0.10 - 0.62 * k)
        c = o * 860 + UP * (290 + 60 * math.sin(k * 2.0))
        t = np.cross(UP, o)
        tilt = 0.5 * math.sin(k * 1.7)
        a, b = W.unit(t * math.cos(tilt) + UP * math.sin(tilt)), W.unit(UP * math.cos(tilt) - t * math.sin(tilt))
        team = (RUBY, JADE, GOLD)[k % 3]
        if k % 2:                                               # a shirt
            for i in range(-2, 3):
                for j in range(-2, 3):
                    if abs(i) == 2 and j < 1:
                        continue
                    w.plate(c + a * 40 * i + b * 40 * j, W.unit(o + a * 0.2 * math.sin(i + k)), b, (38, 13, 38), team)
            for e in (-1, 1):
                w.plate(c + a * 122 * e + b * 62, o, a, (62, 13, 52), team)
        else:                                                   # an umbrella, or a hat
            turned(w, c, W.unit(b + o * 0.4), [(0, 116), (10, 118), (16, 62), (74, 54), (86, 8)], lambda q, g: RUBY if 0.40 < q < 0.60 and team != RUBY else team, course=28, pane=34, thick=12)


def build(w):
    west(w)
    brother(w, 0.42, 0.06, JADE, RUBY, 0)
    brother(w, 2.72, 0.02, GOLD, RUBY, 1)
    brother(w, 4.60, 0.12, RUBY, GOLD, 2)
    gale(w)
    rock(w, lambda d: d @ at(0.30, 1.95) > math.cos(0.26) or d[1] > 0.90)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ FACE > 0.0 else RUBY if d[1] > -0.15 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.72, -0.70)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "nose", "mouth", "hanky", "arm", "hair", "scarf", "brother", "washing", "gust", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1040 - X * 20 + UP * 50, -UP * 10, UP, 122),
    "west": eye(FACE * 1020 + UP * 20, -UP * 10, UP, 96),
    "north": eye(-X * 160 + Z * 980 + UP * 20, at(0.04, 0.42) * 900, UP, 88),
    "south": eye(X * 160 + Z * 980 + UP * 20, at(0.02, 2.72) * 900, UP, 92),
    "round": eye(X * 560 - Z * 260 + UP * 60, -X * 200 - Z * 940 + UP * 60, UP, 112),
    "back": eye(-Z * 800 + X * 360 + UP * 60, UP * 0, UP, 118),
}
PARTS = {"nucleus": "Storm", "membrane": "Lightning", "cytoplasm": ("Pappus", "streams"), "sky": "Lookout"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Swift", "element": "Mass", "count": 4},
    {"species": "Swallow", "element": "Time", "count": 4},
    {"species": "Albatross", "element": "Charge", "count": 3},
    {"species": "Starling", "element": "Space", "count": 4},
    {"species": "LeafInsect", "element": "Mass", "count": 3},
]
HIVES = []
