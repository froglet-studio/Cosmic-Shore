"""A round brick room in Massachusetts, in 1901, with half a million glass plates in it, and somebody has sat on one."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "sortedthestars"
SEED = 5181
NAME = "She Could Do Three Stars a Minute"
DESCRIPTION = "The telescope took photographs, all night, every night that there was no cloud, and each one was a sheet of glass, and it had hundreds of stars on it. Each star had been spread out, by a prism, into a small grey smudge with lines across. Somebody had to look at them. The professor had some young men for that, and he shouted at them that his cook could do it better. So he asked his cook. She was very good indeed. She found ten exploding stars and the shape of a horse's head. Then he got some more ladies in, at twenty-five cents an hour, with a magnifying glass each. One of them could not hear much, and she could do three stars in a minute. She did not measure them. She just looked, and said a letter, and her friend wrote it down, and she was nearly always right. She did a quarter of a million. It had been A, B, C to begin with, but she put them in order of how hot they were, and so they came out as O, B, A, F, G, K, M, and it is still like that, all over the world, and people who are learning it say, Oh, be a fine girl, kiss me. One of the others found out how to measure how far away everything is. That was in her lunch hour, more or less. The core is a star, spread out so that you can read it. It is a G. So is ours."
ORIGIN = {
    "maker": "a cook who turned out to be good at it",
    "today": "if you can see the lines then say the letter",
    "needs": "a round room with shelves up to the roof full of thin glass plates standing on edge, ladders on rails, a dome with a slot open and the end of a telescope sticking through it, long desks with ladies in high collars and big sleeves bent over glass frames lit from behind, magnifying glasses, one writing down letters, seven letters on the wall, a clock, a cat on a warm lamp box, a broken plate, a tea tray, and in the middle an enormous round star with dark lines straight down it, thick and thin, and flames round the edge",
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

def man(w, c, fwd, coat_, k=1.0, face=W.BLUE, hands=((0.9, 0.2), (0.9, 0.2)), legs=W.BLUE, bare=False):
    """Three hundred tall, and stout."""
    p, f, u, s = loose(c, UP, fwd)
    for e in (-1, 1):
        w.rod([p(0, 6 * k, 30 * e * k), p(0, 116 * k, 26 * e * k)], 48 * k, 48 * k, 40 * k, legs, normal=f); w.plate(p(18 * k, 9 * k, 32 * e * k), u, f, (44 * k, 18 * k, 78 * k), RUBY if not bare else legs)
    for j in range(4):
        for e in (-1, 1):
            w.plate(p(24 * k, (138 + 32 * j) * k, 27 * e * k), f, u, (50 * k, 40 * k, 29 * k), coat_); w.plate(p(-22 * k, (138 + 32 * j) * k, 27 * e * k), f, u, (50 * k, 40 * k, 29 * k), coat_)
    ball(w, p(4 * k, 296 * k), 42 * k, u, face, 22 * k, 12 * k)
    for e in (-1, 1):
        w.plate(p(46 * k, 304 * k, 15 * e * k), f, u, (11 * k, 9 * k, 14 * k), GOLD if face == RUBY else RUBY)
    w.plate(p(50 * k, 290 * k), f, u, (13 * k, 14 * k, 14 * k), coat_)
    for e, (a, b) in zip((-1, 1), hands):
        w.rod([p(0, 240 * k, 66 * e * k), p(52 * a * k, (240 + 52 * b) * k, 74 * e * k), p(120 * a * k, (240 + 120 * b) * k, 46 * e * k)], 30 * k, 30 * k, 34 * k, coat_, normal=u + 0.3 * f)
    return p, f, u, s



def pan(w, c, n, a, la, lb, team, s=74, thick=16):
    """A flat side of something, in panels: la along a, lb across."""
    n = W.unit(n); a = W.unit(a); b = np.cross(n, a); i = max(1, round(la / s)); j = max(1, round(lb / s))
    for x in range(i):
        for y in range(j):
            w.plate(np.asarray(c, float) + a * la * ((x + 0.5) / i - 0.5) + b * lb * ((y + 0.5) / j - 0.5), n, a, (lb / j * 0.93, thick, la / i * 0.93), team(x, y) if callable(team) else team)



FL = -690.0


def star(w):
    """It is a G. So is ours."""
    lines = ((-0.86, 0.030, RUBY), (-0.70, 0.014, RUBY), (-0.61, 0.045, RUBY), (-0.40, 0.012, RUBY), (-0.33, 0.012, RUBY), (-0.12, 0.028, RUBY), (0.05, 0.012, RUBY), (0.22, 0.050, RUBY), (0.31, 0.012, RUBY), (0.50, 0.020, RUBY), (0.66, 0.012, RUBY), (0.83, 0.034, RUBY))
    w.part = "star"
    n = 54
    for i in range(n):
        x = -0.985 + 1.97 * (i + 0.5) / n; R = math.sqrt(1 - x * x); near = any(abs(x - a) < b + 0.012 for a, b, _t in lines)
        if near:
            continue
        m = max(4, int(math.tau * R * 495 / 54)); g0 = 0.5 * (i % 2)
        for k in range(m):
            g = math.tau * (k + g0) / m; d = np.array([x, R * math.sin(g), R * math.cos(g)]); w.plate(d * 495, d, np.cross(X, d), (17, 14, math.tau * R * 495 / m * 0.92), GOLD if abs(x) < 0.74 or i % 2 else JADE)
    w.part = "dark line"
    for a, b, t in lines:
        R = math.sqrt(1 - a * a); m = max(8, int(math.tau * R * 512 / 58))
        for k in range(m):
            g = math.tau * k / m; d = np.array([a, R * math.sin(g), R * math.cos(g)]); w.plate(d * 512, d, np.cross(X, d), (b * 900 + 5, 28, math.tau * R * 512 / m * 0.94), t)
    w.part = "flame round the star"
    for k in range(34):
        g = math.tau * k / 34; o = X * math.cos(g) + UP * math.sin(g); t = np.cross(Z, o); h = 90 + 70 * (k % 2) + 30 * math.sin(3.1 * k); w.rod([o * (525 + h * z) + t * 26 * math.sin(3 * z) for z in np.linspace(0, 1, 5)], 34, 11, 36, GOLD if k % 2 else JADE, normal=Z, taper=lambda z: 1.15 - 0.9 * z)


LET = {"O": ("111", "101", "101", "101", "111"), "B": ("110", "101", "110", "101", "110"), "A": ("010", "101", "111", "101", "101"), "F": ("111", "100", "110", "100", "100"), "G": ("111", "100", "101", "101", "111"), "K": ("101", "101", "110", "101", "101"), "M": ("101", "111", "111", "101", "101")}


def library(w):
    n = 32
    for k in range(n):
        a = math.tau * (k + 0.5) / n; o = on_(a, 0, 1); t = np.cross(UP, o)
        if math.sin(a) > 0.74:
            continue
        for j in range(9):
            y = -610 + 122 * j; R = min(1010, math.sqrt(1120 ** 2 - (abs(y) + 64) ** 2) - 34); wide = math.tau * R / n
            w.part = "back of the shelves"; w.plate(on_(a, y, R + 26), o, UP, (wide * 0.96, 10, 114), W.BLUE)
            w.part = "shelf"; w.plate(on_(a, y - 58, R - 6), UP, t, (62, 10, wide * 0.95), RUBY)
            if j == 5:
                continue
            w.part = "glass plate"
            for q in range(5):
                if (3 * k + 5 * j + q * q) % 7 == 0:
                    continue
                w.plate(on_(a, y - 8, R - 8) + t * wide * (q - 2) / 5.4, t + o * 0.14 * math.sin(k + q), UP, (50, 7, 84 - 10 * ((k + q) % 3)), JADE if (k + 2 * j + q) % 4 == 0 else W.BLUE)
    w.part = "letter"
    for q, ch in enumerate("OBAFGKM"):
        a = -math.pi / 2 + 0.52 * (q - 3); a = -math.pi / 2 - 0.47 * (q - 3) * -1.0; o = -on_(a, 0, 1); t = np.cross(UP, o); c = on_(a, 0, 940) + UP * 6
        for i, row in enumerate(LET[ch]):
            for j, z in enumerate(row):
                if z == "1":
                    w.plate(c + UP * (44 - 22 * i) - t * 22 * (1 - j) * -1.0, o, UP, (19, 12, 19), GOLD)
    w.part = "dome"
    for j in range(5):
        la = 0.58 + 0.17 * j; m = max(6, int(34 * math.cos(la)))
        for k in range(m):
            g = math.tau * (k + 0.5) / m; d = np.array([math.cos(la) * math.cos(g), math.sin(la), math.cos(la) * math.sin(g)])
            if abs(d[0]) < 0.16 and d[2] < 0.35 or d[2] > 0.60:
                continue
            w.plate(d * 1105, d, np.cross(UP, d), (170, 14, math.tau * 1105 * math.cos(la) / m * 0.94), W.BLUE)
    w.part = "telescope"
    ax = W.unit(np.array([0.0, 0.80, -0.62])); c0 = np.array([0.0, 520.0, -330.0])
    for j in range(8):
        R = 74 + 5 * j + (16 if j in (0, 4, 7) else 0); c = c0 + ax * 62 * j
        if float(np.linalg.norm(c)) + R < 1130:
            w.ring(c, ax, R, 56, 20, 14, RUBY if j in (0, 4, 7) else W.BLUE)
    w.part = "board floor"
    for i in range(-9, 10):
        h = math.sqrt(max(0, 860 ** 2 - (92 * i) ** 2)); m = max(1, int(h / 122))
        for j in range(-m, m):
            w.plate(np.array([92.0 * i, FL - 13, 122.0 * (j + 0.5)]), UP, Z, (87, 14, 116), W.BLUE)


def ladies(w):
    for q, (x, z, t, a) in enumerate(((500, 600, RUBY, 2.7), (-500, 600, JADE, 0.45), (740, 270, JADE, 3.0), (-740, 270, RUBY, 0.15), (740, -110, RUBY, 3.2), (-740, -110, JADE, -0.1))):
        c = np.array([float(x), FL, float(z)]); f = W.unit(-on_(math.atan2(z, x), 0, 1) + Z * 0.35); s = np.cross(UP, f); w.part = "lady with a magnifying glass"
        for j in range(4):
            w.ring(c + UP * (22 + 40 * j), UP, (84, 72, 56, 42)[j], 37, 15, (14, 13, 11, 10)[j], t)
        w.ring(c + UP * 178 + f * 8, UP, 40, 38, 20, 10, W.BLUE); ball(w, c + UP * 252 + f * 22, 34, UP, GOLD, 19, 11); ball(w, c + UP * 296 - f * 2, 24, UP, RUBY if t == JADE else JADE, 16, 10); w.ring(c + UP * 212 + f * 14, UP, 25, 15, 11, 8, t)
        for e in (-1, 1):
            ball(w, c + UP * 190 + s * 58 * e + f * 6, 27, UP, t, 18, 10); w.rod([c + UP * 172 + s * 66 * e + f * 28, c + UP * 158 + s * 40 * e + f * 98], 17, 17, 36, t, normal=UP)
        w.part = "desk with a lit frame"; d = c + f * 150
        w.plate(d + UP * 124, UP, s, (110, 12, 230), W.BLUE)
        for e in (-1, 1):
            for b in (-1, 1):
                w.rod([d + s * 102 * e + f * 42 * b + UP * 4, d + s * 102 * e + f * 42 * b + UP * 114], 13, 13, 50, W.BLUE, normal=f)
        g = W.unit(UP - f * 0.85); v = W.unit(np.cross(s, g)); k = d + UP * 178 + f * 12; w.plate(k, g, s, (104, 10, 132), JADE)
        for e in (-1, 1):
            w.plate(k + v * 58 * e, g, s, (13, 18, 150), GOLD); w.plate(k + s * 74 * e, g, v, (13, 18, 104), GOLD)
        for i in range(7):
            w.plate(k + g * 12 + s * (-48 + 16 * i) + v * 22 * math.sin(2.3 * i + q), g, v, (6, 8, 20), RUBY)
        m = c + UP * 222 + f * 84 + s * 12; w.ring(m, W.unit(f + UP * 0.4), 24, 9, 8, 10, GOLD); w.rod([m - UP * 28 + s * 8, m - UP * 72 + s * 26], 9, 9, 22, GOLD, normal=f)
    w.part = "cat on a warm box"
    c = np.array([150.0, FL, 770.0]); pan(w, c + UP * 60, UP, X, 130, 100, GOLD, 60, 12)
    for e in (-1, 1):
        w.plate(c + UP * 28 + X * 60 * e, X, UP, (94, 11, 52), GOLD); w.plate(c + UP * 28 + Z * 46 * e, Z, UP, (112, 11, 52), GOLD)
    w.rod([c + UP * 92 + X * 46 * math.cos(g) + Z * 34 * math.sin(g) for g in np.linspace(0, 5.0, 9)], 38, 34, 28, RUBY, normal=UP); ball(w, c + UP * 108 + X * 52, 24, UP, RUBY, 15, 10)
    for e in (-1, 1):
        w.plate(c + UP * 136 + X * 52 + X * 13 * e, Z, UP, (13, 8, 20), RUBY)
    w.part = "broken plate"
    c = np.array([-160.0, FL + 3, 760.0])
    for q in range(7):
        g = 0.9 * q; w.plate(c + on_(g, 4, 28 + 9 * q), W.unit(UP + on_(g, 0, 0.2)), on_(2 * g, 0, 1), (30, 6, 46), JADE)


def build(w):
    star(w)
    ladies(w)
    library(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "star", "dark line", "flame round the star", "back of the shelves", "shelf", "glass plate", "letter", "dome", "telescope", "board floor", "lady with a magnifying glass", "desk with a lit frame", "cat on a warm box", "broken plate")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Radiolarian", "membrane": "Constellation", "cytoplasm": ("Snowflake", "rings"), "sky": "Starfield"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Firefly", "element": "Time", "count": 4},
    {"species": "MoonMoth", "element": "Charge", "count": 3},
    {"species": "Lacewing", "element": "Space", "count": 4},
]
HIVES = []
