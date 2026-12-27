"""Some chalk caves on the edge of a city, in a bad year."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, line

KEY = "dancefriday"
SEED = 4049
NAME = "There Is a Dance on Friday"
DESCRIPTION = "You take your blanket and your flask, and you get the train, and it is a penny. There are fifteen thousand people in here every night. They have got a street with a name, and a barber, and a church, and a sign that says no music after nine. You find your number and it is a bunk. There is a lady above you called Mrs Pratt. When it is bad, up there, the chalk comes down a bit, just a bit, like flour, and everybody goes quiet, and then somebody says well, that was not for us. And on Friday they push back the tea urn. There is a man with an accordion and a boy who can play the spoons. The core is the lamp. It went out one time, all of it, the whole lot, in the middle of a waltz. Nobody stopped. You could hear all the feet."
ORIGIN = {
    "maker": "some chalk, a very bad year, and a man with an accordion",
    "today": "if you cannot sleep then you may as well dance",
    "needs": "chalk tunnels with round roofs running off on every side, bunks three high with people and blankets in them, a floor of couples dancing round and round, a band with a drum and an accordion, strings of paper flags and lamps, a tea urn with cups, a small dog, a street sign, and flour coming down off the roof",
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


GROUND = -430.0


def on(a, r, y=GROUND):
    return np.array([r * math.cos(a), y, r * math.sin(a)])


def couple(w, c, turn, k, coat, frock):
    """Nobody stopped."""
    f = np.array([math.cos(turn), 0, math.sin(turn)])
    s = np.cross(UP, f)
    a, b = c - f * 24 * k, c + f * 24 * k
    w.part = "dancer"
    for e in (-1, 1):
        limb(w, [a + s * 9 * e * k, a + s * 8 * e * k + UP * 36 * k], 7 * k, W.BLUE, 18 * k)
    limb(w, [a + UP * 36 * k, a + UP * 72 * k], 14 * k, coat, 18 * k)
    ball(w, a + UP * 90 * k, 11.5 * k, UP, GOLD if coat != GOLD else RUBY, 12 * k, 8)
    limb(w, [b + UP * 40 * k, b + UP * 70 * k], 12 * k, frock, 16 * k)
    ball(w, b + UP * 87 * k, 11.5 * k, UP, GOLD if frock != GOLD else RUBY, 12 * k, 8)
    w.part = "frock"
    for q in range(9):
        g = math.tau * q / 9
        o = f * math.cos(g) + s * math.sin(g)
        w.plate(b + o * 25 * k + UP * 24 * k, W.unit(o + UP * 0.75), UP, (20 * k, 7, 36 * k), frock)
    w.part = "dancer"
    w.rod([a + s * 14 * k + UP * 66 * k, c + s * 44 * k + UP * 72 * k, b + s * 14 * k + UP * 64 * k], 9 * k, 9 * k, 20 * k, coat, normal=UP)
    w.rod([a - s * 15 * k + UP * 64 * k, b - s * 12 * k + UP * 58 * k], 9 * k, 9 * k, 20 * k, coat, normal=UP)


def floorful(w):
    for i in range(11):
        a = 1.00 + 0.5236 * i
        r = 720 + 36 * (i % 2)
        if math.sin(a) > 0.90:
            continue
        couple(w, on(a, r), 1.3 * i, 1.75, (JADE, W.BLUE, RUBY)[i % 3], (RUBY, GOLD, JADE)[i % 3])


def bunks(w):
    """There is a lady above you called Mrs Pratt."""
    r = np.random.default_rng(15)
    for i in range(16):
        a = math.tau * (i + 0.5) / 16 + math.pi / 2
        o = on(a, 1, 0)
        if o @ Z > 0.86 or i % 4 == 1 and o @ Z < 0.5:
            continue
        s = np.cross(UP, o)
        for h in range(3):
            y = GROUND + 58 + 142 * h
            c = o * math.sqrt(1010.0 ** 2 - min(y * y, 500000)) + UP * y
            w.part = "bunk"
            w.plate(c, UP, s, (112, 15, 306), GOLD)
            if r.random() < 0.88:
                w.part = "sleeper"
                t = (JADE, RUBY, W.BLUE, RUBY)[(i + 2 * h) % 4]
                e = 1 if (i + h) % 2 else -1
                ball(w, c + UP * 37 + s * 118 * e, 27, UP, GOLD, 17, 10)
                for q in range(5):
                    w.plate(c + UP * (32 + 15 * math.sin(math.pi * (q + 0.5) / 5)) + s * (58 - 44 * q) * e, W.unit(UP + s * 0.12 * (q - 2)), s, (92, 36, 41), t if q % 2 == 0 else (JADE if t != JADE else GOLD))
        w.part = "bunkpost"
        for e in (-1, 1):
            c = o * 905 + s * 160 * e
            w.rod([c + UP * GROUND, c + UP * (GROUND + 440)], 19, 19, 88, GOLD, normal=o)


def band(w):
    """And a boy who can play the spoons."""
    w.part = "stage"
    for ix in range(-3, 4):
        for iz in range(3):
            w.plate(np.array([ix * 92.0, GROUND + 42, -640.0 - 92 * iz]), UP, X, (86, 50, 86), RUBY if (ix + iz) % 2 else GOLD)
    y = GROUND + 70
    w.part = "drum"
    c = np.array([-190.0, y + 74, -680.0])
    for q in (-1, 0, 1):
        w.ring(c + Z * 26 * q, Z, 74, 25, 16, 15, GOLD if q else RUBY)
    w.ring(c + Z * 30, Z, 34, 62, 10, 10, W.BLUE, face="axis")
    person(w, np.array([-200.0, y, -770.0]), UP, Z, JADE, k=2.1, arms=((0.9, 1.2), (0.9, 0.6)))
    for x, t in ((30.0, RUBY), (240.0, GOLD)):
        person(w, np.array([x, y, -700.0]), UP, W.unit(Z + X * -0.1), t, k=2.0, arms=((0.9, 0.2), (0.9, 0.2)))
    w.part = "accordion"
    for q in range(9):
        g = -0.62 + 0.155 * q
        w.plate(np.array([30.0 + 118 * math.sin(g), y + 92, -716.0 + 118 * math.cos(g)]), np.array([math.cos(g), 0, -math.sin(g)]), UP, (52, 9 if 0 < q < 8 else 26, 74), (GOLD if q % 2 else W.BLUE) if 0 < q < 8 else JADE)
    w.part = "tea"                                                   # on Friday they push it back
    c = on(0.42, 760)
    for q in range(4):
        w.ring(c + UP * (92 + 36 * q), UP, 44 if q < 3 else 26, 34, 17, 12, RUBY if q == 1 else GOLD)
    w.plate(c + UP * 62, UP, X, (170, 16, 120), W.BLUE)
    for q in range(4):
        w.ring(c + UP * 84 + X * (q * 34 - 78) + Z * 48, UP, 11, 17, 7, 7, JADE)


def flags(w):
    """Strings of paper flags."""
    for i in range(9):
        a = math.tau * i / 9 + 0.35
        p = W.unit(UP * 0.62 + FACE * 0.1 + on(a, 0.3, 0)) * 560
        q = on(a, 985, 260)
        if W.unit(q) @ Z > 0.82:
            continue
        w.part = "string"
        pts = [p + (q - p) * t - UP * 86 * math.sin(math.pi * t) for t in np.linspace(0, 1, 13)]
        pts = [v * max(1.0, 548 / np.linalg.norm(v)) for v in pts]
        w.rod(pts, 7, 7, 40, W.BLUE, normal=UP)
        w.part = "flag"
        d = W.unit(q - p)
        n = W.unit(np.cross(d, UP))
        for j in range(1, 12):
            t = (JADE, GOLD, RUBY)[(i + j) % 3]
            w.plate(pts[j] - UP * 23, n, UP, (31, 7, 27), t)
            w.plate(pts[j] - UP * 48, n, UP, (15, 7, 20), t)


def tunnels(w):
    """They have got a street with a name."""
    for i, a in enumerate((-math.pi / 2, 0.02, math.pi - 0.02, -2.34, -0.80)):
        o = on(a, 1, 0)
        s = np.cross(UP, o)
        w.part = "tunnel"
        for j in range(3):
            big = 172 - 22 * j
            base = o * (985 + 44 * j)
            for k in range(13):
                g = math.pi * (k + 0.5) / 13
                c = base + s * big * math.cos(g) + UP * (GROUND + 190 + big * math.sin(g))
                if np.linalg.norm(c) < 1125:
                    w.plate(c, -o, -s * math.sin(g) + UP * math.cos(g), (39, 40, math.pi * big / 13 * 0.93), (JADE, RUBY, JADE, GOLD, RUBY)[i])
            for e in (-1, 1):
                for q in range(3):
                    c = base + s * big * e + UP * (GROUND + 32 + 62 * q)
                    if np.linalg.norm(c) < 1125:
                        w.plate(c, -o, UP, (39, 40, 58), (JADE, RUBY, JADE, GOLD, RUBY)[i])


def lamp(w):
    """It went out one time."""
    w.part = "cage"
    for k in range(10):
        a = math.tau * k / 10 + 0.314
        w.rod([at(la, a) * 484 for la in np.linspace(-0.95, 0.95, 13)], 34, 22, 64, GOLD, normal=lambda q: W.unit(q))
    for la, t in ((0.98, RUBY), (-0.98, RUBY), (0.0, GOLD)):
        w.ring(UP * 490 * math.sin(la), UP, 490 * math.cos(la), 50, 28, 40 if la == 0 else 24, t)
    w.part = "flame"
    s = np.cross(UP, FACE)
    for r, t in ((0.36, RUBY), (0.24, GOLD), (0.11, JADE)):
        pts = []
        for g in np.linspace(0, math.tau, 24):
            y = math.cos(g)
            x = math.sin(g) * (0.60 - 0.34 * y)
            pts.append((r * x, r * 1.25 * y))
        arc(w, FACE, UP, pts, 28, 18, t, lift=482)
    w.part = "handle"
    w.rod([(s * math.cos(g) * 150 + UP * (512 + 150 * math.sin(g))) for g in np.linspace(0.1, math.pi - 0.1, 12)], 24, 20, 40, GOLD, normal=FACE)


def build(w):
    lamp(w)
    band(w)
    floorful(w)
    bunks(w)
    flags(w)
    tunnels(w)
    w.part = "dust"
    r = np.random.default_rng(1)
    for i in range(60):
        a = r.uniform(0, math.tau)
        c = on(a, r.uniform(580, 900), r.uniform(120, 620))
        if 570 < np.linalg.norm(c) < 1050 and c[2] < 520:
            w.plate(c, W.unit(r.normal(0, 1, 3)), UP + X * 0.1, (13, 9, 13), W.BLUE)
    w.part = "ground"
    for q in range(5, 13):
        n = int(math.tau * q * 86 / 98)
        for k in range(n):
            c = on(math.tau * (k + 0.5 * (q % 2)) / n, q * 86.0, GROUND - 14)
            if 560 < np.linalg.norm(c) < 1108:
                w.plate(c, UP, W.unit(c * np.array([1, 0, 1])), (92, 16, 80), JADE if q == 9 and k % 2 else W.BLUE)
    w.part = "chalk"
    skin(w, lambda d: W.BLUE, bump=lambda d: 22 * abs(math.sin(7 * d[1] + 2 * d[0])), count=2400, rough=0.08, base=1146)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "flame", "cage", "handle", "accordion", "drum", "stage", "frock", "dancer", "tea", "flag", "sleeper", "bunk", "tunnel")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Shields", "membrane": "Honeycomb", "cytoplasm": ("Fossils", "clumps"), "sky": "Curtainup"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Ladybird", "element": "Charge", "count": 2},
    {"species": "Hedgehog", "element": "Space", "count": 4},
]
HIVES = []
