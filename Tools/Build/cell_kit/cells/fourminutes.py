"""A gold mine, two and a half miles down, and the wall is hot."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "fourminutes"
SEED = 4969
NAME = "The Lift Goes Down for Four Minutes"
DESCRIPTION = "A hundred and twenty men get in and somebody pulls the gate across. Then the floor goes away. It is dark, and your ears go pop, and pop, and pop, and it goes on for long enough to think of all the things that you left on. That is only the first lift. At the bottom the rock is too hot to put your hand on. They have to pipe down ice, tons of it, all day, or everybody would be cooked. And what is it all for? It is for that. No, there. It is that line. It is about as thick as a pencil. It goes along the wall, up a bit, down a bit, for forty miles. It used to be a beach. Somebody drew that line three thousand million years ago, with a river, and there was not one living thing with an eye to look at it. So they go after it with drills, and they sing on the way, because the drum is slow to start and it is a long time to stand next to a person. The core is the drum. It has got three miles of rope on it. It has never once let go. It thinks about it, though, every time."
ORIGIN = {
    "maker": "a beach with nobody on it",
    "today": "if your ears pop then you have started",
    "needs": "one thin bright line of gold wandering all the way round dark rock walls and never stopping, a lift cage on three decks packed with men in lamps with their mouths open singing, a rope going up from a huge drum over a wheel at the top and down again, galleries at five levels with drillers in them, fat pipes with ice in them, fans, a gauge with the needle at the end, rock glowing hot in the cracks, a wagon, somebody pointing, and in the middle the great winding drum with its rope laid in rows",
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


def drum(w):
    """It has never once let go."""
    w.part = "rope"
    m = 31
    for i in range(m):                                               # laid in rows, axis across
        la = -math.pi / 2 + math.pi * (i + 0.5) / m
        r, x = math.cos(la) * 490, math.sin(la) * 490
        n = max(5, int(math.tau * r / 66))
        side = abs(la) > 1.02
        for k in range(n):
            g = math.tau * (k + 0.5 * (i % 2)) / n
            o = UP * math.cos(g) + Z * math.sin(g)
            d = W.unit(X * x + o * r)
            t = RUBY if side and i % 2 else JADE if side else GOLD if i % 5 == 0 else W.BLUE
            w.plate(d * 490, d, np.cross(X, o), (45, 22, 57), t)
    w.part = "cheek"
    for e in (-1, 1):
        for R, x, t in ((474, 268, RUBY), (520, 268, GOLD), (300, 430, JADE)):
            w.ring(X * x * e, X, R, 40, 34, int(math.tau * R / 72), t)
        for k in range(8):
            o = UP * math.cos(math.tau * k / 8) + Z * math.sin(math.tau * k / 8)
            w.rod([X * 500 * e + o * 60, X * 470 * e + o * 200, X * 400 * e + o * 330], 44, 26, 60, GOLD, normal=X)
        w.ring(X * 520 * e, X, 54, 60, 30, 9, RUBY)
    w.part = "gauge"
    p, n = spot(FACE, 0, -0.02, 530)
    w.ring(p, n, 132, 26, 22, 27, GOLD)
    for k in range(11):
        g = -0.6 + (math.pi + 1.2) * k / 10
        o = X * math.cos(g) + UP * math.sin(g)
        w.plate(p + o * 102 + n * 14, n, o, (15, 12, 30), RUBY if k == 0 else W.BLUE)
    o = X * math.cos(-0.5) + UP * math.sin(-0.5)
    w.rod([p + n * 26 - o * 26, p + n * 26 + o * 92], 17, 12, 38, RUBY, normal=n, taper=lambda t: 1.2 - 0.7 * t)


CAGE = np.array([-640.0, -150.0, 420.0])


def lift(w):
    w.part = "cage"
    f = W.unit(np.array([0.55, 0, 0.83]))
    s = np.cross(UP, f)
    for q in range(4):
        y = -210 + 140 * q
        w.plate(CAGE + UP * y, UP, f, (190, 17, 230), GOLD)
    for a in (-1, 1):
        for b in (-1, 1):
            w.rod([CAGE + f * 100 * a + s * 118 * b + UP * -210, CAGE + f * 100 * a + s * 118 * b + UP * 224], 17, 17, 48, RUBY, normal=f)
    for e in (-1, 1):
        w.rod([CAGE + UP * 226 + s * 96 * e, CAGE + UP * 306], 15, 15, 40, RUBY, normal=f)
    w.part = "singer"
    for q in range(3):
        for i in range(6):
            for r in range(2):
                c = CAGE + UP * (-196 + 140 * q) + s * (-92 + 36 * i + 14 * r) + f * (62 - 66 * r)
                w.rod([c, c + UP * 66], 27, 24, 31, JADE if (i + q + r) % 2 else W.BLUE, normal=f)
                w.plate(c + UP * 82, f, UP, (24, 24, 25), W.BLUE)
                w.plate(c + UP * 99, UP, f, (28, 11, 27), RUBY)
                if r == 0:
                    w.plate(c + UP * 102 + f * 19, f, UP, (12, 10, 12), GOLD)
                    w.plate(c + UP * 77 + f * 17, f, UP, (10, 8, 12), RUBY)
    w.part = "cable"
    top = np.array([-420.0, 800.0, 330.0])
    w.rod([CAGE + UP * 310, top - X * 84 - UP * 6], 16, 16, 52, GOLD, normal=Z)
    w.rod([top + X * 70 + UP * 10, np.array([-120.0, 540.0, 150.0])], 16, 16, 52, GOLD, normal=Z)
    ax = W.unit(np.array([0.2, 0, 1.0]))
    w.ring(top, ax, 92, 28, 24, 16, RUBY)
    for k in range(6):
        g = math.tau * k / 6
        o = UP * math.cos(g) + np.cross(ax, UP) * math.sin(g)
        w.rod([top + o * 16, top + o * 76], 13, 13, 30, JADE, normal=ax)


def line_y(a):
    """The beach."""
    return 60 + 150 * math.sin(a + 0.4) + 74 * math.sin(3 * a) + 34 * math.sin(7 * a + 1)


def levels(w):
    w.part = "gold"                                                  # about as thick as a pencil
    N = 230
    for i in range(N):
        a = math.tau * i / N
        y = line_y(a)
        r = math.sqrt(max(1, 1066 ** 2 - y * y))
        w.plate(on_(a, y, r), W.unit(on_(a, y, r)), on_(a + math.pi / 2, (line_y(a + 0.02) - line_y(a - 0.02)) / (0.04 * r), 1), (19, 26, math.tau * 1066 / N * 0.95), GOLD)
    n = 0
    for lay, y in enumerate((-560, -330, 370, 600)):
        r = math.sqrt(1040 ** 2 - y * y)
        m = (9, 13, 13, 9)[lay]
        for i in range(m):
            a = 0.2 + math.tau * (i + 0.5 * (lay % 2)) / m
            if math.sin(a) > 0.78 or on_(a, y, r) @ W.unit(CAGE + np.array([0, y - CAGE[1], 0])) > 0.93 * 1040 and lay in (0, 1):
                continue
            o, s = on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
            c = on_(a, y, r)
            w.part = "gallery"
            for k in range(9):
                g = math.pi * k / 8
                w.plate(c + UP * (52 + 72 * math.sin(g)) + s * 78 * math.cos(g), o, s * math.sin(g) - UP * math.cos(g), (26, 42, 26), JADE if lay % 2 else RUBY)
            for e in (-1, 1):
                w.plate(c + s * 78 * e + UP * 22, o, UP, (26, 42, 40), JADE if lay % 2 else RUBY)
            w.plate(c - UP * 10 - o * 20, UP, o, (110, 15, 176), W.BLUE)
            n += 1
            if n % 2:
                w.part = "driller"
                g = W.unit(s * (1 if n % 4 == 1 else -1) - o * 0.4)
                person(w, c - o * 44, UP, g, GOLD if n % 4 == 1 else RUBY, legs=JADE, k=1.15, arms=((1.4, 0.2), (1.4, 0.2)))
                w.rod([c - o * 44 + UP * 62 + g * 30, c - o * 44 + UP * 58 + g * 120], 15, 15, 32, W.BLUE, normal=UP)
    w.part = "ice pipe"
    for i, a in enumerate((0.06, 0.62, 2.98, 4.05, 5.10)):
        for q in range(27):
            y = -640 + 48 * q
            r = min(900, math.sqrt(max(1, 1040 ** 2 - y * y)))
            c = on_(a + 0.05 * math.sin(0.25 * q), y, r)
            w.ring(c, UP, 34, 41, 14, 8, RUBY if q % 6 == 0 else W.BLUE)
    w.part = "fan"
    for a, y in ((0.34, 120), (3.40, 160), (4.60, 140)):
        c = on_(a, y, 940)
        o, s = on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
        w.ring(c, o, 104, 46, 18, 20, JADE)
        for k in range(5):
            g = math.tau * k / 5 + a
            v = s * math.cos(g) + UP * math.sin(g)
            w.rod([c + v * 20, c + v * 84], 44, 10, 32, RUBY, normal=W.unit(o + np.cross(o, v) * 0.6))
    w.part = "hot"
    for i in range(22):
        d0 = at(-0.95 + 0.5 * abs(math.sin(1.7 * i)), 2.399 * i)
        if d0 @ Z > 0.7:
            continue
        a, b = W.tangent_pair(d0)
        P = [W.unit(d0 + a * 0.05 * (q - 2.5) + b * 0.035 * (-1) ** q) * 1080 for q in range(6)]
        w.rod(P, 17, 14, 40, RUBY, normal=d0)
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, lo=-1.42, hi=1.36, base=1146, tall=96, wide=100, bump=lambda d: 16 * math.sin(7 * d[0] + 3 * d[1]) * math.sin(8 * d[2]))


def build(w):
    drum(w)
    lift(w)
    levels(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "rope", "cheek", "gauge", "cage", "singer", "cable", "gold", "gallery", "driller", "ice pipe", "fan", "hot", "rock")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Gears", "membrane": "Mobiles", "cytoplasm": ("Quayside", "rays"), "sky": "Clockface"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Beetle", "element": "Mass", "count": 4},
    {"species": "Isopod", "element": "Time", "count": 2},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
