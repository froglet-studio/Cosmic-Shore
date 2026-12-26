"""A cave cut in soft white rock, in October, with everything hung up to dry."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, box, eye, floor, limb, loose, stare, line

KEY = "hanginguptodry"
SEED = 4153
NAME = "Do Not Touch Your Eyes"
DESCRIPTION = "It has got a door and a blue number on it, and an aunt. It never rains in here and it is never cold, so everything comes in here in the autumn, and gets hung up. There are four thousand peppers. They are on strings, with a knot between each one, and when the wind comes in at the door they rattle, like somebody going through a box of beads. There is garlic in plaits, and corn, and tobacco, and there are lemons in the back room, in the dark, that will not be ready until June. A cousin came last year, from the city. He helped with the peppers all morning, and he was very good at it, and then he rubbed his eye. The core is the onion. It has not done anything. It has only been sitting here. Everybody who comes near it bursts into tears and it has started to take it personally."
ORIGIN = {
    "maker": "some soft rock, a dry wind and an aunt",
    "today": "if you hang it up in October then there will be soup in March",
    "needs": "a big round cave house with white walls, hundreds of long strings of peppers hanging from the roof in curtains, plaits of garlic, bunches of corn and big tobacco leaves on racks, arched niches with jars and pumpkins and lemons in them, a ladder, a table with a cat under it, an aunt with a needle and thread, a cousin holding his eye, a doorway with sun in it, and a very large onion that is upset",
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


G = -470.0


def onion(w):
    """Everybody who comes near it bursts into tears."""
    s = np.cross(UP, FACE)
    for e in (-1, 1):
        stare(w, FACE, UP, 0.25 * e, 0.06, [(15, JADE, 30), (45, W.BLUE, 27), (75, GOLD, 25)])
        w.part = "brow"
        arc(w, FACE, UP, [(0.10 * e, 0.33), (0.25 * e, 0.28), (0.40 * e, 0.17)], 26, 20, RUBY, lift=496)
    w.part = "mouth"
    arc(w, FACE, UP, [(-0.18, -0.31), (-0.09, -0.24), (0.0, -0.22), (0.09, -0.24), (0.18, -0.31)], 26, 20, RUBY, lift=490)
    w.part = "skin"                                                  # skin after skin
    for k in range(14):
        a = math.pi / 2 + 0.62 + (math.tau - 1.24) * k / 13
        pts = [at(la, a) * 497 for la in np.linspace(-1.25, 1.22, 19)]
        w.rod(pts, 78, 20, 66, RUBY if k % 2 else GOLD, normal=lambda q: W.unit(q), taper=lambda t: 0.30 + 0.85 * math.sin(math.pi * min(0.98, t + 0.01)))
    w.part = "top"
    for k in range(9):
        g = math.tau * k / 9
        o = X * math.cos(g) + Z * math.sin(g)
        pts = [UP * 478 + o * 96, UP * 546 + o * 44, UP * 620 + o * 30, UP * 700 + o * (64 + 20 * (k % 2)), UP * 746 + o * (118 + 26 * (k % 2))]
        w.rod(pts, 44, 14, 50, GOLD if k % 3 else JADE, normal=o, taper=lambda t: 1.15 - 0.6 * t)
    for k in range(11):
        g = math.tau * k / 11
        o = X * math.cos(g) + Z * math.sin(g)
        w.rod([-UP * 486 + o * 60, -UP * 540 + o * 88, -UP * 590 + o * (76 + 40 * (k % 2))], 11, 11, 40, W.BLUE, normal=o)


def strings(w):
    """There are four thousand peppers."""
    r = np.random.default_rng(10)
    n = 0
    for i in range(150):
        a = 2.39996 * i
        m = 250 + 780 * math.sqrt(i / 150)
        o = np.array([m * math.cos(a), 0, m * math.sin(a)])
        top = math.sqrt(1105 ** 2 - m * m) - 24
        low = max(math.sqrt(max(0, 600 ** 2 - m * m)), 210 - 250 * (m > 760) + 90 * math.sin(1.7 * a))
        if W.unit(o + UP * low) @ Z > 0.66 or top - low < 90:
            continue
        kind = i % 5
        h = W.unit(o)
        if kind < 3:
            w.part = "pepper"
            t = RUBY if kind < 2 else GOLD
            rows = min(13, int((top - low) / 38))
            for q in range(rows):
                y = top - 30 - 38 * q
                for e in range(2):
                    g = 2.4 * q + math.pi * e
                    d = X * math.cos(g) + Z * math.sin(g)
                    w.plate(o + UP * y + d * 19, W.unit(d + UP * 0.35), W.unit(d * 0.75 - UP), (19, 15, 49), t)
        elif kind == 3:                                              # garlic in plaits
            for q in range(min(8, int((top - low) / 60))):
                c = o + UP * (top - 50 - 60 * q)
                w.part = "garlic"
                ball(w, c, 27, UP, W.BLUE if q % 2 else JADE, 20, 8)
        else:                                                        # and tobacco
            w.part = "leaf"
            for q in range(3):
                g = 0.4 * i + 2.1 * q
                d = X * math.cos(g) + Z * math.sin(g)
                w.rod([o + UP * (top - 20) + d * 10, o + UP * (top - 110) + d * 40, o + UP * (top - 210) + d * 48, o + UP * (top - 300) + d * 26], 88, 9, 58, JADE, normal=d, taper=lambda t: 0.35 + 0.85 * math.sin(math.pi * min(0.95, t + 0.08)))
    w.part = "beam"
    for y, r_ in ((640.0, 860), (880.0, 610)):
        for k in range(int(math.tau * r_ / 90)):
            g = math.tau * k / int(math.tau * r_ / 90)
            d = np.array([math.cos(g), 0, math.sin(g)])
            q = d * r_ + UP * y
            if W.unit(q) @ Z < 0.72:
                w.plate(q, UP, np.cross(UP, d), (30, 26, 86), GOLD)


def niches(w):
    r = np.random.default_rng(6)
    for j, (y, m) in enumerate(((-210.0, 13), (100.0, 14))):
        for k in range(m):
            a = math.tau * (k + 0.5 * j) / m + math.pi / 2 + (0.5 if j == 0 else 0) * math.tau / m
            o = np.array([math.cos(a), 0, math.sin(a)])
            R = math.sqrt(1085 ** 2 - y * y)
            c = o * R + UP * y
            if W.unit(c) @ Z > 0.78:
                continue
            s = np.cross(UP, o)
            w.part = "arch"
            for q in range(9):
                g = math.pi * q / 8
                w.plate(c - o * 14 + s * 112 * math.cos(g) + UP * (40 + 96 * math.sin(g)), -o, -s * math.sin(g) + UP * math.cos(g), (30, 34, 40), GOLD if j else JADE)
            for e in (-1, 1):
                w.plate(c - o * 14 + s * 112 * e - UP * 32, -o, UP, (30, 34, 92), GOLD if j else JADE)
            w.plate(c - o * 40 - UP * 88, UP, s, (92, 16, 250), W.BLUE)
            kind = (2 * k + j) % 4
            if kind == 0:                                            # pumpkin
                w.part = "pumpkin"
                p = c - o * 52 - UP * 26
                for q in range(9):
                    g = math.tau * q / 9
                    d = X * math.cos(g) + Z * math.sin(g)
                    w.rod([p + UP * 46 + d * 14, p + UP * 30 + d * 48, p + d * 60, p - UP * 34 + d * 44], 34, 14, 34, GOLD if q % 2 else RUBY, normal=d)
                w.rod([p + UP * 46, p + UP * 80 + s * 10], 15, 15, 30, JADE, normal=o)
            elif kind == 1:                                          # lemons, in the dark
                w.part = "lemon"
                for x, h in ((-1.5, 0), (-0.5, 0), (0.5, 0), (1.5, 0), (-1, 1), (0, 1), (1, 1), (-0.5, 2), (0.5, 2)):
                    ball(w, c - o * 50 + s * 46 * x + UP * (-56 + 39 * h), 20, s, GOLD if (h + int(2 * x)) % 3 else JADE, 16, 7, tall=1.2)
            elif kind == 2:
                w.part = "jar"
                for x, t in ((-62, RUBY), (0, JADE), (62, GOLD)):
                    for q, big in enumerate((22, 29, 29, 21)):
                        w.ring(c - o * 48 + s * x + UP * (-66 + 27 * q), UP, big, 25, 12, 9, t if q != 3 else W.BLUE)
            else:                                                    # corn
                w.part = "corn"
                for x in range(-2, 3):
                    p = c - o * 50 + s * 42 * x + UP * 54
                    w.rod([p, p - UP * 118], 29, 29, 27, GOLD, normal=o, taper=lambda t: 1.1 - 0.5 * t)
                    for e in (-1, 1):
                        w.rod([p + UP * 8, p + UP * 24 + s * 15 * e - UP * 50], 17, 8, 36, JADE, normal=o)


def people(w):
    w.part = "floorstone"
    for ix in range(-12, 13):
        for iz in range(-12, 13):
            q = np.array([ix * 90.0 + (iz % 2) * 45, G - 18, iz * 90.0])
            if np.linalg.norm(q) < 1105:
                w.plate(q, UP, X, (84, 18, 84), W.BLUE if (2 * ix + iz) % 9 else RUBY)
    c = np.array([-430.0, G, 660.0])                                 # an aunt with a needle and thread
    person(w, c, UP, W.unit(np.array([0.6, 0, 0.2])), JADE, k=2.7, arms=((0.8, 0.9), (0.9, 0.5)))
    w.part = "thread"
    p = c + UP * 190 + X * 90
    pts = [p + X * 40 * q - UP * (70 * math.sin(math.pi * q / 6)) for q in range(7)]
    w.rod(pts, 7, 7, 40, W.BLUE, normal=Z)
    w.part = "pepper"
    for q in range(1, 6):
        w.plate(pts[q] - UP * 26, Z, -UP + X * 0.2, (19, 15, 46), RUBY)
    c = np.array([440.0, G, 690.0])                                  # and then he rubbed his eye
    person(w, c, UP, W.unit(np.array([-0.4, 0, 0.8])), GOLD, k=2.7, arms=((0.5, 1.5), (0.9, -0.4)))
    w.part = "table"
    t = np.array([610.0, G + 120, 380.0])
    for q in range(4):
        w.plate(t + X * (q - 1.5) * 50, UP, Z, (46, 16, 250), GOLD)
    for x in (-1, 1):
        for z in (-1, 1):
            w.rod([t + X * 84 * x + Z * 108 * z - UP * 12, t + X * 84 * x + Z * 108 * z - UP * 118], 18, 18, 48, GOLD, normal=Z)
    w.part = "bowl"
    for z in (-70, 40):
        w.ring(t + Z * z + UP * 26, UP, 42, 26, 13, 11, JADE)
    w.part = "ladder"
    a, b = np.array([-600.0, G, -480.0]), np.array([-740.0, 330.0, -560.0])
    s = W.unit(np.cross(b - a, X * 0.4 + Z))
    for e in (-1, 1):
        w.rod([a + s * 46 * e, b + s * 46 * e], 16, 16, 60, GOLD, normal=s)
    for q in range(12):
        m = a + (b - a) * (q + 0.5) / 12
        w.rod([m - s * 40, m + s * 40], 13, 13, 72, GOLD, normal=UP)


def build(w):
    onion(w)
    people(w)
    niches(w)
    strings(w)
    w.part = "stone"
    courses(w, lambda d, i, k: W.BLUE, base=1148, tall=92, wide=126)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "brow", "mouth", "skin", "top", "thread", "pepper", "garlic", "leaf", "corn", "lemon", "pumpkin", "jar", "bowl", "table", "ladder", "beam", "arch")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Vault", "membrane": "Plumage", "cytoplasm": ("Petal", "even"), "sky": "Hearth"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Beetle", "element": "Mass", "count": 4},
    {"species": "Lacewing", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Gecko", "element": "Space", "count": 4},
]
HIVES = []
