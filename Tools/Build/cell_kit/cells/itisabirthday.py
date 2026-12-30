"""A very long way underneath a sorting office, at ten to four in the morning."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, line

KEY = "itisabirthday"
SEED = 3989
NAME = "One of These Is a Birthday Card"
DESCRIPTION = "There is a railway under the city with nobody on it. There is no driver, and no seats, and it does not stop for people, because it has not been told about people. It has got letters. They come down the slides in bags from the street, and go off along the tunnel in little red trucks, as fast as a horse, all night, and then up in a lift, and somebody puts them in a hole with your road on it. Most of it is about money. One is from a man to his brother, and he has been writing it since March. And one of them is a birthday card with a badge in it that says six. They all know which one it is. You can feel the badge. The core is the parcel that somebody did up with too much string. It does not know what it is. It has been told not to look."
ORIGIN = {
    "maker": "a railway for letters, and somebody who is nearly six",
    "today": "if you put it in the box tonight then it will be there in the morning",
    "needs": "a round brick station deep under a city, with a small train of red trucks full of letters going right round it on rails, spiral slides with mail bags coming down them, a wall of pigeonholes with letters in, envelopes in the air, brass tubes, a man with a long brush asleep on a sack, and a big parcel tied up with string",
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


RAIL = -330.0
R0 = 800.0


def on(a, r=R0, y=RAIL):
    return np.array([r * math.cos(a), y, r * math.sin(a)])


def letter(w, c, n, v, big, team, stamp=GOLD):
    """An envelope, with a flap and a stamp."""
    n = W.unit(n)
    v = W.unit(v - n * float(v @ n))
    s = np.cross(v, n)
    w.plate(c, n, v, (big * 1.5, 11, big), W.BLUE if team != W.BLUE else JADE)
    for e in (-1, 1):
        w.rod([c + n * 11 + v * big * 0.46 + s * big * 0.70 * e, c + n * 11 - v * big * 0.02 + s * big * 0.05 * e], 9, 9, 40, team, normal=n)
    w.plate(c - n * 11 + v * big * 0.24 + s * big * 0.5, n, v, (big * 0.26, 9, big * 0.32), stamp)


def railway(w):
    """There is no driver."""
    w.part = "sleeper"
    n = 60
    for k in range(n):
        a = math.tau * k / n
        w.plate(on(a, R0, RAIL - 74), UP, on(a, 1, 0), (44, 18, 210), W.BLUE)
    w.part = "rail"
    for r in (R0 - 58, R0 + 58):
        w.ring(UP * (RAIL - 57), UP, r, 13, 30, int(math.tau * r / 84), GOLD)
    for i in range(14):                                              # eleven trucks and an engine
        a = -2.92 + 0.292 * i
        d = W.unit(on(a + 0.01) - on(a - 0.01))
        o = W.unit(on(a, 1, 0))
        c = on(a)
        w.part = "truck"
        for e in (-1, 1):
            w.plate(c + o * 72 * e + UP * 22, W.unit(o * e + UP * 0.18), d, (88, 15, 186), RUBY)
            w.plate(c + d * 97 * e + UP * 22, d, UP, (134, 15, 88), RUBY)
            for g in (-1, 1):
                w.ring(c + o * 86 * g + d * 56 * e - UP * 30, o, 20, 16, 13, 8, GOLD)
        w.plate(c - UP * 20, UP, d, (128, 14, 186), W.BLUE)
        w.part = "load"
        r = np.random.default_rng(i)
        if i == 13:
            for q in range(3):
                w.ring(c + UP * (44 + 34 * q), UP, 52 - 9 * q, 31, 24, 10, GOLD if q % 2 else RUBY)
        else:
            for q in range(5):
                letter(w, c + d * (q - 2) * 36 + UP * (72 + 16 * (q % 2)) + o * r.uniform(-14, 14), d + o * r.uniform(-0.3, 0.3), UP + o * r.uniform(-0.5, 0.5), 74, (JADE, GOLD, RUBY, JADE)[(q + i) % 4], (GOLD, RUBY, JADE)[(q + i) % 3])


def slides(w):
    """They come down in bags from the street."""
    for i, (x, z, t0) in enumerate(((-760.0, -230.0, 0.4), (760.0, -230.0, 2.8))):
        w.part = "slide"
        pts = []
        for t in np.linspace(0, 1, 44):
            a = t0 + (1 if i else -1) * 2.4 * math.tau * t
            y = -170 + 800 * t
            q = np.array([x + 118 * math.cos(a), y, z + 118 * math.sin(a)])
            if np.linalg.norm(q) < 1085:
                pts.append(q)
        axis = np.array([x, 0, z])
        w.rod(pts, 96, 14, 52, JADE, normal=lambda q, axis=axis: W.unit(UP + W.unit((axis - q) * np.array([1, 0, 1])) * 0.35))
        w.part = "pole"
        w.rod([axis + UP * -330, axis + UP * 560], 30, 30, 88, GOLD, normal=Z)
        w.part = "bag"
        for q in (5, 13, 21, 29, 37):
            if q < len(pts):
                c = pts[q] + UP * 48
                ball(w, c, 40, UP, RUBY if q % 4 == 1 else GOLD, 24, 12, tall=1.1)
                w.ring(c + UP * 47, UP, 14, 15, 14, 6, W.BLUE)


def holes(w):
    """Somebody puts them in a hole with your road on it."""
    r = np.random.default_rng(7)
    for j in range(6):
        y = -60 + 118 * j
        R = math.sqrt(1062.0 ** 2 - y * y)
        n = int(math.tau * R / 132)
        for k in range(n):
            a = math.tau * k / n
            o = on(a, 1, 0)
            if o @ Z > 0.72 or min(abs(((a - b + math.pi) % math.tau) - math.pi) for b in (-2.85, -0.29)) < 0.17:
                continue
            c = o * R + UP * y
            s = np.cross(UP, o)
            w.part = "hole"
            w.plate(c - UP * 58, UP, o, (124, 12, 74), W.BLUE)
            w.plate(c - s * 65, s, UP, (74, 12, 102), W.BLUE)
            if r.random() < 0.62:
                w.part = "post"
                for q in range(r.integers(1, 4)):
                    w.plate(c - UP * 14 + s * (q * 27 - 30) - o * 8, W.unit(s + o * 0.12), UP, (62, 13, 70 + 10 * (q % 2)), (GOLD, JADE, RUBY)[(k // 5 + j) % 3])


def flying(w):
    """And one of them is a birthday card."""
    w.part = "letter"
    for q in range(17):
        a = 0.9 + 0.60 * q
        c = on(a, 640 + 60 * math.sin(2.1 * q), 90 + 420 * math.sin(0.9 * q + 0.4))
        if c[2] > 520 or not 565 < np.linalg.norm(c) < 940:
            continue
        letter(w, c, W.unit(c) + UP * 0.6 * math.sin(q), UP + X * math.sin(1.7 * q), 92, (RUBY, JADE, GOLD)[q % 3], (GOLD, RUBY, JADE)[q % 3])
    w.part = "card"
    c = np.array([-560.0, 300.0, 470.0])
    n = W.unit(np.array([0.3, -0.1, 1.0]))
    letter(w, c, n, W.unit(UP + X * 0.25), 190, RUBY, JADE)
    g = c + n * 24 - UP * 34
    w.ring(g, n, 38, 28, 13, 11, GOLD)
    v = W.unit(UP - n * float(UP @ n))
    s = np.cross(v, n)
    b = [(0.32, 1.0), (-0.35, 0.45), (-0.5, -0.35), (0.0, -0.8), (0.5, -0.4), (0.1, 0.02), (-0.4, -0.2)]
    w.rod([g + n * 12 + (s * p * -1 + v * q) * 21 for p, q in b], 9, 9, 13, RUBY, normal=n)


def parcel(w):
    """Too much string."""
    w.part = "string"
    for ax in (X, UP, W.unit(X + UP), W.unit(X - UP * 0.8)):
        for off in ((-0.09, 0.09) if ax is UP or ax is X else (0.0,)):
            n = 54
            w.ring(ax * off * 484, ax, 484 * math.cos(off), 50, 17, n, GOLD)
    w.part = "bow"
    s = np.cross(UP, FACE)
    c = FACE * 505
    for e in (-1, 1):
        w.rod([c + (s * e * 128 * math.sin(b) * math.sin(b) + UP * 105 * math.sin(2 * b) * 0.8 + s * e * 14) + FACE * 16 for b in np.linspace(0.1, math.pi - 0.1, 13)], 32, 18, 34, RUBY, normal=FACE)
        w.rod([c - UP * 16 + s * 12 * e, c - UP * 90 + s * 52 * e, c - UP * 172 + s * 60 * e], 28, 16, 40, RUBY, normal=FACE)
    ball(w, c + FACE * 14, 26, UP, RUBY, 18, 8)
    w.part = "label"
    for x, y, r in ((0.52, 0.34, 0), (0.60, -0.36, 1)):
        p, o = spot(FACE, x, y, 486)
        w.plate(p, o, UP, (110, 18, 130), JADE)
        for q in range(3):
            w.plate(p + o * 14 + UP * (30 - 30 * q), o, UP, (76 - 14 * q, 12, 11), RUBY)


def build(w):
    parcel(w)
    railway(w)
    slides(w)
    flying(w)
    holes(w)
    person(w, np.array([-545.0, RAIL - 60, 430.0]), UP, W.unit(np.array([0.6, 0, 0.5])), JADE, k=1.9, arms=((0.7, -0.4), (0.9, 0.3)))
    w.part = "brush"
    w.rod([np.array([-490.0, RAIL - 60, 500.0]), np.array([-470.0, RAIL + 170, 470.0])], 12, 12, 50, GOLD, normal=Z)
    w.plate(np.array([-492.0, RAIL - 54, 506.0]), UP, X, (92, 24, 30), RUBY)
    w.part = "platform"
    for r in range(4, 13):
        m = int(math.tau * r * 84 / 100)
        for k in range(m):
            a = math.tau * (k + 0.5 * (r % 2)) / m
            q = on(a, r * 84.0, RAIL - 96)
            if 540 < np.linalg.norm(q) < 1105:
                w.plate(q, UP, on(a, 1, 0), (94, 16, 78), W.BLUE)
    w.part = "tile"
    courses(w, lambda d, i, k: RUBY if (i in (24, 25) and k % 2 == i % 2) else (GOLD if i == 26 else W.BLUE), base=1142, tall=84, wide=104)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: JADE if d @ Z < -0.35 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "string", "bow", "label", "card", "letter", "truck", "load", "rail", "slide", "bag", "pole", "brush", "post")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Railway", "membrane": "Script", "cytoplasm": ("Mailroom", "streams"), "sky": "Bookpiles"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Earwig", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
