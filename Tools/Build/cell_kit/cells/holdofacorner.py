"""A pothole with a grand piano half way down it, on a Saturday."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "holdofacorner"
SEED = 5072
NAME = "Everybody Has Got Hold of a Corner"
DESCRIPTION = "It was Roger's idea. He had been down there with his lamp and he had shouted something, and the cave had said it back so beautifully that he sat down on a rock. So there is going to be a concert. There will be ninety people in good coats and rubber boots, and a lady is coming from Vienna. She has been told that there are some steps. The piano weighs as much as a cow and a half. They took off the legs, and wrapped it in all of Roger's mother's blankets, and forty people have got hold of it, some on top and some underneath. The ones underneath are not saying much. It has gone down two hundred and ten feet in six hours. Every time that it touches the side it plays a note, and everybody shuts their eyes. So far it has been mostly F. The core is the piano. It has been in a front room in Leeds since 1922 and nobody has ever taken it anywhere. It would not say so, but this is the best day it has ever had."
ORIGIN = {
    "maker": "Roger, who shouted something and it sounded lovely",
    "today": "if it plays a note then stop, and say which one",
    "needs": "a deep crooked shaft with ledges and shiny curtains of stone, ropes and pulleys and a wooden frame over the hole at the top, people on ladders and hanging in harnesses all round it with one hand on the same thing, a row of lamps on every helmet, a piano stool coming down after it on a string, a candlestick, three piano legs tied in a bundle, notes that have come out when it bumped, a small stage at the bottom with rows of chairs and one person there early, and in the middle a grand piano with its lid up and its teeth showing, bent round and grinning",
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


def skin(w, team, bump=lambda d: 0.0, count=2600, size=(76, 15, 84), hole=lambda d: d @ Z > 0.80, rough=0.10, seed=1, base=1140):
    """The rock itself, in rough plates."""
    r = np.random.default_rng(seed)
    for d in W.fibonacci(count):
        if not hole(d):
            n = W.unit(d + r.normal(0, rough, 3))
            w.plate(d * (base - bump(d)), n, line(n, 5 * d[0] + 3 * d[1]), size, team(d))


def person(w, foot, up, fwd, coat, legs=W.BLUE, k=1.0, arms=((0.7, -0.5), (0.7, -0.5))):
    """Somebody about ninety tall. arms = (forward, up) of each hand from the shoulder."""
    p, f, u, s = loose(foot, up, fwd)
    for e in (-1, 1):
        limb(w, [p(0, 0, 9 * e * k), p(2 * k, 34 * k, 8 * e * k)], 7 * k, legs, 18 * k)
    limb(w, [p(0, 34 * k, 0), p(0, 68 * k, 0)], 14 * k, coat, 18 * k, lambda t: 1.1 - 0.2 * t)
    ball(w, p(2 * k, 84 * k, 0), 11 * k, up, GOLD if coat != GOLD else RUBY, 13 * k, 6 * k)
    for e, (a, b) in zip((-1, 1), arms):
        limb(w, [p(0, 62 * k, 14 * e * k), p(16 * a * k, (62 + 16 * b) * k, 18 * e * k), p(36 * a * k, (62 + 34 * b) * k, 13 * e * k)], 5 * k, coat, 15 * k)

def courses(w, team, lo=-math.pi / 2, hi=math.pi / 2, base=1126, tall=82, wide=86, thick=16, hole=lambda d: False, bump=lambda d: 0.0):
    """Rock in level courses."""
    rows = max(2, int((hi - lo) * base / tall))
    for i in range(rows):
        la = lo + (hi - lo) * (i + 0.5) / rows
        n = max(4, int(math.tau * math.cos(la) * base / wide))
        for k in range(n):
            d = at(la, math.tau * (k + 0.5 * (i % 2)) / n)
            if d @ Z < 0.80 and not hole(d):
                w.plate(d * (base - bump(d)), d, np.cross(UP, d), (tall * 0.93, thick, wide * 0.93), team(d, i, k))


def on_(a, y, r):
    return np.array([r * math.cos(a), y, r * math.sin(a)])


def round_eye(w, x, y, rings, lift=505):
    """Rings laid on the core's face, from the outside in: (radius, width, team)."""
    p, n = spot(FACE, x, y, lift)
    for R, b, t in rings:
        w.ring(p, n, R, 24, b, max(6, int(math.tau * R / 30)), t)


def coat(w, colour, count=1150, r=496, size=(37, 14, 50), along=lambda d: np.cross(UP, d) + 1e-3 * X):
    """The core's own skin: colour(x, y, d) gives a team or None, x and y in radians on its face."""
    side = np.cross(UP, FACE)
    for d in W.fibonacci(count):
        y = math.asin(max(-1.0, min(1.0, d @ UP)))
        x = math.atan2(d @ side, d @ FACE)
        t = colour(x, y, d)
        if t is not None:
            g = along(d)
            w.plate(d * r, d, W.unit(g - d * (g @ d)), size, t)


def grand(w):
    """This is the best day it has ever had."""
    w.part = "case"
    def skin_(x, y, d):
        if d @ FACE > 0:
            if abs(x) < 0.98 and -0.44 < y + 0.10 * math.cos(1.6 * x) - 0.10 < -0.02:
                return None
            if any(math.hypot(x - 0.36 * e, y - 0.36) < 0.13 for e in (-1, 1)):
                return None
        if abs(d[1] - 0.72) < 0.05 or abs(d[1] + 0.62) < 0.05:
            return GOLD
        return RUBY
    coat(w, skin_, 1300, 490)
    w.part = "key"
    N = 26
    for k in range(N):
        x = -0.92 + 1.84 * (k + 0.5) / N
        y = -0.13 - 0.10 * math.cos(1.6 * x) + 0.0
        down = 14 if k in (9, 10) else 0                             # that one was F
        p, n = spot(FACE, x, y - 0.03, 520 - down)
        w.plate(p, n, UP - n * n[1], (33, 26, 158), W.BLUE)
        if k % 7 not in (2, 6) and k < N - 1:
            p, n = spot(FACE, x + 0.92 / N, y + 0.055, 546)
            w.plate(p, n, UP - n * n[1], (19, 26, 90), JADE)
    for y0, t in ((0.10, GOLD), (-0.36, GOLD)):
        P = [spot(FACE, x, y0 - 0.02 - 0.10 * math.cos(1.6 * x) + 0.06, 528)[0] for x in np.linspace(-0.98, 0.98, 20)]
        w.rod(P, 28, 30, 48, t, normal=lambda v: W.unit(v))
    w.part = "candle"                                                # two of them, and they look like eyes
    for e in (-1, 1):
        round_eye(w, 0.36 * e, 0.36, [(66, 20, GOLD), (42, 20, W.BLUE), (20, 16, JADE)], 512)
    w.part = "lid"
    for q in range(6):
        for k in range(9):
            t = (k + 0.5) / 9
            a = math.pi * (0.10 + 0.80 * t)
            R = 250 + 62 * q
            if q > 2 and k > 6:
                continue                                             # it goes in, on one side
            p = np.array([-R * math.cos(a) * 1.08, 500 + 0.80 * R * math.sin(a), -40 - 0.55 * R * math.sin(a)])
            w.plate(p, W.unit(np.array([0.0, 0.55, 0.80])), W.unit(np.array([math.sin(a), 0.62 * math.cos(a), -0.4 * math.cos(a)])), (52, 18, math.pi * 0.80 * R / 9 * 0.9), RUBY if q < 5 else GOLD)
    w.rod([np.array([330.0, 440.0, 120.0]), np.array([350.0, 700.0, -140.0])], 20, 20, 60, GOLD, normal=X)
    w.part = "strap"
    for a in (-0.80, 0.80):
        for k in range(24):
            la = -1.2 + 2.4 * k / 23
            d = W.unit(X * math.sin(a) * math.cos(la) + UP * math.sin(la) - Z * math.cos(a) * math.cos(la))
            w.plate(d * 514, d, UP - d * d[1], (58, 16, 46), JADE)
    for x, z in ((-300, 210), (300, 210), (-300, -300), (300, -300)):
        w.rod([np.array([x, 470.0, z]) * 1.0, np.array([x * 0.72, 720.0, z * 0.7]), np.array([x * 0.42, 1000.0, z * 0.4])], 17, 17, 66, GOLD, normal=Z)


def shaft(w):
    w.part = "stone"
    rows = 21
    for q in range(rows):
        y = -960 + 1920 * (q + 0.5) / rows
        n = 58
        for k in range(n):
            a = math.tau * (k + 0.5 * (q % 2)) / n
            if math.sin(a) > 0.80 and abs(y) < 560:
                continue
            r = 960 + 70 * math.sin(3 * a + y / 260) + 34 * math.sin(7 * a - y / 170)
            if q % 5 == 2:
                r -= 74                                              # a ledge
            r = min(r, math.sqrt(max(1, 1108 ** 2 - y * y)))
            if r < 330:
                continue
            tilt = 0.35 * math.sin(7 * a - y / 170)
            w.plate(on_(a, y, r), W.unit(on_(a, 0.25 * math.sin(q), 1) + tilt * on_(a + math.pi / 2, 0, 1)), UP, (math.tau * r / n * 0.86, 40 if q % 5 == 2 else 24, 1920 / rows * 0.84), JADE if q % 5 == 2 and k % 3 else RUBY if (k * 3 + q * 7) % 29 == 0 else W.BLUE)
    w.part = "curtain"
    for i in range(9):
        a0 = 2.58 + 0.52 * i
        for j in range(7):
            a = a0 + 0.045 * j
            L = 190 + 90 * math.sin(math.pi * j / 6) + 40 * math.sin(i)
            r = 850 + 22 * math.sin(2.2 * j)
            w.rod([on_(a, 520, r), on_(a, 520 - L * 0.5, r - 6), on_(a, 520 - L, r)], 32, 15, 52, GOLD if j % 3 == 1 else W.BLUE, normal=on_(a, 0, 1), taper=lambda t: 1.1 - 0.5 * t)


def corner(w):
    w.part = "helper"                                                # some on top, and some underneath
    for i in range(15):
        a = 2.40 + (math.tau - 1.66) * i / 14
        y = (-330, 40, 300)[i % 3] + 30 * math.sin(2 * i)
        c = on_(a, y, 730)
        g = -on_(a, 0, 1)
        t = (JADE, GOLD, RUBY)[(i * 2) % 3]
        person(w, c, W.unit(UP + g * 0.25 * (1 if i % 3 else -1)), g, t, legs=(RUBY, JADE, W.BLUE)[i % 3], k=1.9, arms=((1.4, 0.2), (1.4, 0.4)))
        ball(w, c + UP * 214 + g * 60, 17, UP, GOLD, 15, 9)
        w.rod([c + UP * 100 - g * 20, c + UP * 330 - g * 50, on_(a, min(900, y + 560), 640 if y > 200 else 730)], 9, 9, 62, W.BLUE, normal=g)
    w.part = "ladder"
    for a in (2.62, 0.52, 4.71):
        o = on_(a, 0, 1); v = on_(a + math.pi / 2, 0, 1)
        for e in (-1, 1):
            w.rod([on_(a, -640, 840) + v * 34 * e, on_(a, 640, 840) + v * 34 * e], 12, 12, 70, GOLD, normal=o)
        for q in range(21):
            w.plate(on_(a, -610 + 61 * q, 840), o, v, (12, 12, 58), GOLD)
    w.part = "stool"                                                 # coming down after it
    c = np.array([-540.0, 520.0, 420.0])
    w.ring(c, UP, 56, 34, 28, 11, RUBY)
    w.plate(c + UP * 12, UP, X, (60, 20, 60), RUBY)
    w.rod([c - UP * 20, c - UP * 110], 24, 24, 44, GOLD, normal=X)
    for j in range(3):
        f = on_(math.tau * j / 3 + 0.4, 0, 1)
        w.rod([c - UP * 112 + f * 10, c - UP * 150 + f * 66], 17, 17, 36, GOLD, normal=UP)
    w.rod([c + UP * 40, c + UP * 330], 9, 9, 56, W.BLUE, normal=X)
    w.part = "note"                                                  # mostly F
    for i in range(12):
        a = 2.5 + 0.42 * i * 1.02
        c = on_(a, 420 * math.sin(1.9 * i), 660 + 20 * math.sin(i))
        v = on_(a + math.pi / 2, 0, 1); o = on_(a, 0, 1)
        t = (GOLD, JADE, RUBY)[i % 3]
        w.plate(c, o, W.unit(v + UP * 0.4), (32, 18, 46), t)
        w.rod([c + v * 20 + UP * 14, c + v * 20 + UP * 110], 9, 9, 36, t, normal=o)
        w.rod([c + v * 26 + UP * 108, c + v * 56 + UP * 78], 14, 9, 30, t, normal=o)
    w.part = "chair"
    for q in range(3):
        for k in range(7 + 2 * q):
            a = math.pi / 2 + (k - 3 - q) * 0.20
            c = on_(a, -690 - 14 * q, 560 + 104 * q)
            if np.linalg.norm(c) > 1050:
                continue
            f = -on_(a, 0, 1)
            w.plate(c + UP * 34, UP, f, (44, 11, 40), RUBY if (k + q) % 2 else JADE)
            w.plate(c + UP * 62 - f * 22, f, UP, (44, 10, 48), RUBY if (k + q) % 2 else JADE)
            for e in (-1, 1):
                w.rod([c + UP * 26 + np.cross(UP, f) * 17 * e, c - UP * 12 + np.cross(UP, f) * 17 * e], 8, 8, 18, W.BLUE, normal=f)


def build(w):
    grand(w)
    corner(w)
    shaft(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "case", "key", "candle", "lid", "strap", "stone", "curtain", "helper", "ladder", "stool", "note", "chair")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Windings", "membrane": "Columns", "cytoplasm": ("Drop", "streams"), "sky": "Lanterns"}
FLORA = [
    {"species": "FallFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.75},
    {"species": "LanternCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "Flittermouse", "element": "Mass", "count": 4},
    {"species": "Harvestman", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "CaveFish", "element": "Space", "count": 4},
]
HIVES = []
