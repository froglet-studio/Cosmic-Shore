"""A very deep store for something that must not be opened, and how they hope you will know."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, turned, line

KEY = "ifthecatgoesgreen"
SEED = 4349
NAME = "If the Cat Goes Green"
DESCRIPTION = "Down here there is some rubbish that nobody is allowed to touch for ten thousand years. The trouble was the sign. In ten thousand years there will not be anybody who can read it. So they had a meeting, with a language man, and an artist, and a lady who knew about pyramids. Somebody said a skull, but a skull might mean pirates. Somebody said big thorns. Then two of them said, what about cats. This is true. People have always kept cats. So you make a kind of cat that changes colour when it is near the rubbish, and then you make up a song about it, and a story for bedtime, and you let the cats and the song go off and look after themselves. If the cat goes green then you pack up and move. The core is the cat. It has been very good about it all. It would like you to know that it was orange when you came in."
ORIGIN = {
    "maker": "some rubbish, a meeting and a song that is easy to remember",
    "today": "if you want to be understood for ever then tell it to the children",
    "needs": "a deep round store with rows of fat striped barrels lying in holes all the way round the walls, a landscape of enormous leaning thorns coming out between them, big square signs with worried faces and pointing arrows on that nobody will understand, a table with four people round it still arguing, small cats sitting on the barrels, half of them orange and half of them green, and a cat's face as big as a house in the middle that has started to turn from one side",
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


def turned(d):
    """How far it has got."""
    s = np.cross(UP, FACE)
    return d @ s + 0.12 * math.sin(7 * (d @ UP)) + 0.06 * math.sin(17 * (d @ UP) + 1) > 0.10


def cat(w):
    s = np.cross(UP, FACE)
    w.part = "fur"
    rows = 27
    for i in range(rows):
        la = -math.pi / 2 + math.pi * (i + 0.5) / rows
        n = max(3, int(math.tau * math.cos(la) * 497 / 60))
        for k in range(n):
            d = at(la, math.pi / 2 + math.tau * (k + 0.5 * (i % 2)) / n)
            x, y = d @ s, d @ UP
            if d @ FACE > 0.4:
                if min(math.hypot((x - 0.34 * e) * 0.9, (y - 0.16) * 1.25) for e in (-1, 1)) < 0.20:
                    continue
                if math.hypot(x, (y + 0.24) * 1.25) < 0.24:
                    continue
                stripe = y > 0.40 and abs(x) < 0.42 and int((x + 2.045) / 0.09) % 2 == 0
                stripe = stripe or (abs(x) > 0.62 and int((y + 2) / 0.10) % 3 == 0)
            else:
                stripe = int((y + 0.25 * d[2] + 2) / 0.12) % 3 == 0
            if stripe:
                continue
            w.plate(d * 498, d, W.unit(np.cross(UP, d)), (54, 16, 55), JADE if turned(d) else GOLD)
    w.part = "cateye"
    for e in (-1, 1):
        p, n = spot(FACE, 0.36 * e, 0.17, 500)
        for q, (R, t) in enumerate(((84, RUBY), (58, GOLD if e > 0 else JADE))):
            w.ring(p + n * 6 * q, n, R, 24, 23, max(8, int(R / 5)), t)
        w.rod([p + n * 14 - UP * 46, p + n * 20, p + n * 14 + UP * 46], 17, 14, 32, RUBY, normal=n)
    w.part = "nose"
    p, n = spot(FACE, 0, -0.13, 530)
    for q, wide in enumerate((92, 56, 22)):
        w.plate(p - UP * 21 * q, n, s, (19, 24, wide), RUBY)
    w.part = "muzzle"
    for e in (-1, 1):
        p, n = spot(FACE, 0.13 * e, -0.29, 505)
        ball(w, p, 66, n, W.BLUE, 28, 13, skip=lambda o: o @ n < -0.1)
        arc(w, FACE, UP, [(0.0, -0.36), (0.09 * e, -0.45), (0.20 * e, -0.43), (0.27 * e, -0.36)], 15, 16, RUBY, lift=536)
        for q in range(4):
            a = spot(FACE, 0.24 * e, -0.22 - 0.055 * q, 545)[0]
            w.rod([a, a + s * e * 130 + UP * (22 - 26 * q), a + s * e * 250 + UP * (20 - 50 * q)], 8, 8, 56, W.BLUE, normal=FACE)
    w.part = "ear"
    for e in (-1, 1):
        o = W.unit(UP * 0.80 + s * 0.60 * e + FACE * 0.12)
        side_ = W.unit(s * 0.80 - UP * 0.60 * e)
        for q in range(6):
            wide = 220 * (1 - q / 6.4)
            c = o * (508 + 33 * q)
            m = max(1, round(wide / 46))
            for k in range(m):
                x = (k - (m - 1) / 2) / m
                w.plate(c + side_ * wide * x, FACE, side_, (30, 20, wide / m * 0.92), (JADE if e > 0 else GOLD) if abs(x) > 0.28 or q > 3 or m < 3 else RUBY)


def barrel(w, d, k, t, t2):
    n = -d
    c = d * 1090
    w.part = "barrel"
    for q, R in enumerate((70, 80, 82, 74)):
        w.ring(c + n * (10 + 37 * q), n, R * k, 33, 13, 14, t2 if q == 1 else t)
    e = c + n * (10 + 37 * 3 + 20)
    for R, h, tt in ((56, 0, W.BLUE), (30, 3, t2)):
        w.ring(e + n * h, n, R * k, 8, 24, max(6, int(R * k / 5)), tt)
    w.part = "hatch"
    w.ring(d * 1086, n, 108 * k, 22, 16, 18, W.BLUE)
    return e


def sitting(w, c, u, f, t):
    """A small one. It will let you know."""
    p, f, u, s = loose(c, u, f)
    w.part = "small"
    for q, (R, h) in enumerate(((27, 12), (24, 32), (18, 50))):
        w.ring(p(-6 + 5 * q, h), u, R, 18, 9, max(6, int(R / 3.4)), t)
    ball(w, p(8, 74), 18, u, t, 17, 8)
    for e in (-1, 1):
        w.rod([p(8, 88, 10 * e), p(8, 106, 14 * e)], 13, 7, 18, t, normal=f, taper=lambda x: 1.2 - 0.7 * x)
    w.rod([p(-26, 8), p(-50, 10, 14), p(-58, 30, 26), p(-50, 52, 26)], 9, 9, 24, t, normal=u)


def thorns(w):
    w.part = "thorn"
    r = np.random.default_rng(16)
    for i in range(44):
        d = at(-0.95 + 1.9 * ((i * 0.618 + 0.31) % 1), 2.39996 * i + 0.4)
        if d @ Z > 0.80:
            continue
        a, b = W.tangent_pair(d)
        g = r.uniform(0, math.tau)
        lean = a * math.cos(g) + b * math.sin(g)
        L = r.uniform(230, 400)
        pts = [d * 1100, d * (1100 - 0.42 * L) + lean * 0.12 * L, d * (1100 - 0.76 * L) + lean * 0.38 * L, d * (1100 - 0.92 * L) + lean * 0.74 * L]
        w.rod(pts, 60, 44, 58, RUBY, normal=np.cross(d, lean), taper=lambda t: 1.15 - 1.02 * t)


def signs(w):
    w.part = "sign"
    for i, (a, y) in enumerate(((0.42, 330), (2.72, 330), (4.1, 260), (5.2, -230), (3.35, -320))):
        c = on_(a, y, 850)
        n = W.unit(-c * np.array([1, 0.4, 1]) + Z * 260)
        s = W.unit(np.cross(UP, n))
        u = np.cross(n, s)
        for e in (-1, 1):
            for x, y_, L in ((118 * e, 0, 1), (0, 118 * e, 0)):
                for q in range(5):
                    o = (q - 2) * 47
                    w.plate(c + (s * x + u * o if L else u * y_ + s * o), n, u if L else s, (17, 14, 43), GOLD)
        if i % 2 == 0:                                               # a worried face
            w.ring(c, n, 82, 12, 13, 18, JADE)
            for e in (-1, 1):
                w.plate(c + s * 28 * e + u * 20, n, u, (15, 12, 24), JADE)
            w.rod([c - s * 34 - u * 44, c - u * 20, c + s * 34 - u * 44], 12, 12, 26, JADE, normal=n)
        else:                                                        # and which way to go
            w.rod([c - s * 74, c + s * 40], 24, 12, 36, RUBY, normal=n)
            for e in (-1, 1):
                w.rod([c + s * 82, c + s * 30 + u * 54 * e], 22, 12, 36, RUBY, normal=n)
        w.rod([c - u * 134, c - u * 330], 20, 20, 60, W.BLUE, normal=n)


def meeting(w):
    """Somebody said a skull, but a skull might mean pirates."""
    c = np.array([-330.0, -470.0, 700.0])
    w.part = "table"
    for R in (30, 72, 112):
        w.ring(c + UP * 62, UP, R, 10, 36, max(6, int(R / 5.5)), W.BLUE)
    w.ring(c + UP * 28, UP, 22, 54, 9, 8, W.BLUE)
    w.part = "ledge"
    for i in range(-3, 4):
        for j in range(-3, 4):
            if i * i + j * j < 13:
                w.plate(c + X * 62 * i + Z * 62 * j - UP * 14, UP, X, (58, 20, 58), W.BLUE)
    for i, t in enumerate((RUBY, JADE, GOLD, RUBY)):
        a = 0.5 + math.tau * i / 4
        person(w, c + on_(a, 0, 158), UP, on_(a + math.pi, 0, 1), t, k=1.5, arms=((1.0, 0.1), (0.5, 1.5 if i % 2 else 0.3)))
        w.part = "paper"
        w.plate(c + on_(a, 72, 66), UP, on_(a, 0, 1), (34, 5, 26), GOLD if t != GOLD else JADE)


def store(w):
    i = 0
    for row, la in enumerate((-0.80, -0.38, 0.04, 0.46, 0.86)):
        m = (7, 10, 11, 10, 6)[row]
        for k in range(m):
            d = at(la, math.tau * (k + 0.5 * (row % 2)) / m)
            if d @ Z > 0.84:
                continue
            e = barrel(w, d, 1.0, (JADE, RUBY, JADE)[i % 3], GOLD)
            if i % 2 == 0:
                sitting(w, d * 980 + UP * 90, UP, -d * np.array([1, 0, 1]) + 1e-3, GOLD if (i // 2) % 2 else JADE)
            i += 1


def build(w):
    cat(w)
    signs(w)
    meeting(w)
    store(w)
    thorns(w)
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, base=1156, tall=102, wide=138)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "fur", "cateye", "nose", "muzzle", "ear", "barrel", "small", "thorn", "sign", "paper")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Chromatin", "membrane": "Honeycomb", "cytoplasm": ("Spore", "streams"), "sky": "Murk"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Gecko", "element": "Space", "count": 4},
]
HIVES = []
