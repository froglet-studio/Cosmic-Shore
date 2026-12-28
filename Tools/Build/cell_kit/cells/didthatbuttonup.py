"""The king of Norway's guard, standing very straight at a zoo in Edinburgh, because the general is coming."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "didthatbuttonup"
SEED = 5155
NAME = "He Would Like to Know Who Did That Button Up"
DESCRIPTION = "In 1972 some soldiers from Norway came to play their trumpets in Scotland, and one of them had an afternoon off, and he went to the zoo. He rather liked the penguins. He thought that they walked like the sergeant. So he asked if the soldiers could have one. The zoo said that they could, but that he would have to live here. They made him a corporal, to start with, because you cannot just come in at the top. Every few years they come back, and they look into how he has been getting on, and he has always been getting on very well, so they put him up one. He has been a sergeant, and he has been a colonel. The king made him a knight. They read out a letter that said he was in every way qualified. He stood quite still for nearly all of it. Now he is a general. Fifty men in tall hats have come over on an aeroplane, and they have to stand in two rows and look at nothing, while he goes along. He takes his time. He stops at one of them for no reason. He looks at a shoe. Nobody is allowed to laugh. It is the hardest thing that they do. The core is the general. He has a medal on his flipper, and he outranks nearly everybody. He did something on the carpet in 2008, and they all saluted."
ORIGIN = {
    "maker": "a soldier with an afternoon off",
    "today": "if you stand up straight for long enough then they put you up one",
    "needs": "a round parade ground cut into the rock of a penguin house, two long curved rows of soldiers in tall fur hats with plumes and white gloves, all exactly the same but for one who is trying not to laugh and one whose button is done up wrong, trumpets and a big drum, flags hanging down, a red carpet, a pool with a slide, other penguins on the rocks who used to know him, a bucket of fish on a cushion, a man with a scroll, and in the middle an enormous king penguin's head, very serious, with bright gold patches at the sides and a long bill, and a medal under it",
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



FL = -700.0


def general(w):
    """He outranks nearly everybody."""
    w.part = "general"
    def skin_(x, y, d):
        if ((abs(x) - 0.82) / 0.26) ** 2 + ((y - 0.02) / 0.34) ** 2 < 1:
            return GOLD                                              # the patch at the side of his head
        if y < -0.46 + 0.10 * math.cos(2 * x) and d @ FACE > -0.1:
            return GOLD if y > -0.72 else W.BLUE
        return JADE
    coat(w, skin_, 1600, 490)
    w.part = "edge of the patch"
    for e in (-1, 1):
        for k in range(28):
            g = math.tau * k / 28; p, n = spot(FACE, e * (0.82 + 0.28 * math.cos(g)), 0.02 + 0.36 * math.sin(g), 514); q = spot(FACE, e * (0.82 + 0.28 * math.cos(g + 0.1)), 0.02 + 0.36 * math.sin(g + 0.1), 514)[0]; w.plate(p, n, q - p, (15, 22, 33), RUBY)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.30 * e, 0.24, ((56, 18, W.BLUE), (36, 16, RUBY), (14, 12, GOLD)), 512)
        w.rod([spot(FACE, e * (0.16 + 0.30 * t), 0.36 + 0.02 * math.sin(math.pi * t), 524)[0] for t in np.linspace(0, 1, 7)], 26, 26, 26, RUBY, normal=FACE)
    w.part = "bill"
    for j in range(8):
        t = j / 7; c = spot(FACE, 0, 0.10 - 0.02 * j, 505)[0] + FACE * 24 * j - UP * 7 * j; w.ring(c, W.unit(FACE - UP * 0.25), 66 * (1 - t) ** 0.8 + 11, 26, 20, max(6, int(18 - 11 * t)), W.BLUE if j < 2 else RUBY if j < 7 else W.BLUE)
    for e in (-1, 1):
        w.rod([spot(FACE, 0.10 * e, 0.045, 520)[0], spot(FACE, 0.05 * e, -0.01, 600)[0], spot(FACE, 0.02 * e, -0.06, 660)[0]], 26, 13, 44, GOLD, normal=X)
    w.part = "medal"
    p, n = spot(FACE, -0.34, -0.62, 520)
    for q in range(3):
        w.plate(p + UP * (76 - 26 * q), n, UP, (52, 13, 25), RUBY if q != 1 else W.BLUE)
    w.ring(p, n, 44, 18, 18, 14, JADE); w.ring(p, n, 19, 22, 17, 8, RUBY)
    for k in range(8):
        g = math.tau * k / 8; w.plate(p + (UP * math.cos(g) + X * math.sin(g)) * 62, n, UP * math.cos(g) + X * math.sin(g), (15, 14, 24), JADE)


def soldier(w, c, f, k, m):
    f = W.unit(f); s = np.cross(UP, f)
    w.part = "soldier"
    for e in (-1, 1):
        w.rod([c + s * 24 * k * e + UP * 14 * k, c + s * 22 * k * e + UP * 130 * k], 40 * k, 40 * k, 40 * k, W.BLUE, normal=f); w.plate(c + s * 28 * k * e + f * 14 * k + UP * 8 * k, UP, f, (36 * k, 15 * k, 70 * k), JADE)
        w.plate(c + s * 24 * k * e + UP * 72 * k + f * 24 * k, f, UP, (9 * k, 7, 100 * k), GOLD)
    for j in range(3):
        for e in (-1, 1):
            w.plate(c + UP * (152 + 40 * j) * k + s * 25 * k * e, f, UP, (47 * k, 62 * k, 38 * k), RUBY)
        w.plate(c + UP * (154 + 40 * j) * k + s * (0 if (m, j) != (9, 1) else 17) * k + f * 36 * k, f, UP, (13 * k, 9, 13 * k), GOLD)
    w.plate(c + UP * 136 * k, UP, s, (72 * k, 13 * k, 106 * k), GOLD)
    for e in (-1, 1):
        w.rod([c + UP * 256 * k + s * 60 * k * e, c + UP * 190 * k + s * 68 * k * e, c + UP * 132 * k + s * 62 * k * e], 25 * k, 25 * k, 40 * k, RUBY, normal=f); w.plate(c + UP * 112 * k + s * 62 * k * e, f, UP, (25 * k, 27 * k, 26 * k), W.BLUE); w.plate(c + UP * 272 * k + s * 58 * k * e, UP, s, (44 * k, 11, 40 * k), GOLD)
    ball(w, c + UP * 304 * k, 38 * k, UP, JADE, 22 * k, 12)
    w.part = "tall hat"
    for j in range(4):
        w.ring(c + UP * (338 + 34 * j) * k, UP, (46, 50, 47, 34)[j] * k, 33 * k, 17, (11, 12, 11, 8)[j], W.BLUE)
    w.plate(c + UP * 470 * k, UP, f, (40 * k, 12, 40 * k), W.BLUE); w.rod([c + UP * 356 * k + s * 50 * k, c + UP * 420 * k + s * 66 * k, c + UP * 476 * k + s * 62 * k], 22 * k, 20 * k, 40 * k, GOLD, normal=f)


def little(w, c, f, k, t=GOLD):
    """Somebody who used to know him."""
    w.part = "penguin who used to know him"
    f = W.unit(f); s = np.cross(UP, f); w.rod([c + UP * 14 * k, c + UP * 100 * k], 62 * k, 56 * k, 30 * k, W.BLUE, normal=f, taper=lambda q: 1.1 - 0.25 * q); w.plate(c + UP * 54 * k + f * 33 * k, f, UP, (44 * k, 9, 76 * k), JADE); ball(w, c + UP * 124 * k, 25 * k, UP, W.BLUE, 16 * k, 9); w.plate(c + UP * 122 * k + f * 34 * k, UP, f, (11 * k, 11 * k, 32 * k), RUBY)
    for e in (-1, 1):
        w.plate(c + UP * 120 * k + s * 24 * k * e, s, UP, (18 * k, 8, 28 * k), t); w.rod([c + UP * 92 * k + s * 34 * k * e, c + UP * 40 * k + s * 50 * k * e], 24 * k, 9, 28 * k, W.BLUE, normal=s)


def ground(w):
    w.part = "rock"
    r = np.random.default_rng(4); n = 44
    for j in range(13):
        y = -640 + 96 * j
        for k in range(n):
            a = math.tau * (k + 0.5 * (j % 2)) / n
            if math.sin(a) > 0.72:
                continue
            R = min(1035, math.sqrt(1108 ** 2 - (abs(y) + 50) ** 2) - 20) - 34 * abs(math.sin(1.9 * k + j)); w.plate(on_(a, y, R), W.unit(on_(a, 0, 1) + 0.13 * r.normal(0, 1, 3)), UP, (math.tau * R / n * 0.95, 18, 91), W.BLUE)
    w.part = "ledge"
    m = 0
    for y, R in ((60, 960), (420, 900)):
        for k in range(40):
            a = math.tau * (k + 0.5) / 40
            if math.sin(a) < 0.68:
                w.part = "ledge"; w.plate(on_(a, y, R), UP, on_(a + math.pi / 2, 0, 1), (100, 22, math.tau * R / 40 * 0.94), W.BLUE)
                if (k * 7 + y) % 5 < 2:
                    m += 1; little(w, on_(a, y + 14, R - 6), -on_(a, 0, 1) + on_(a + 1.5, 0, 1) * 0.6 * math.sin(m), 1.0 + 0.2 * math.sin(3 * m))
    w.part = "flag"
    for q, a in enumerate((-0.30, math.pi + 0.30, -0.95, math.pi + 0.95, -math.pi / 2)):
        o = on_(a, 0, 1); t = on_(a + math.pi / 2, 0, 1)
        for i in range(-2, 3):
            for j in range(6):
                bar = GOLD if i == -1 or j == 2 else (RUBY, JADE)[q % 2]; w.plate(on_(a, 700 - 62 * j - (0 if a > -0.5 or a > 3 else 0), 800) + t * 44 * i - o * 10 * math.sin(1.5 * j + i), o, UP, (41, 9, 58), bar)
        w.rod([on_(a, 744, 800) - t * 130, on_(a, 744, 800) + t * 130], 15, 15, 52, GOLD, normal=o)
    w.part = "ground"
    for q in range(60, 880, 88):
        c_ = max(5, int(math.tau * q / 100))
        for k in range(c_):
            a = math.tau * (k + 0.5 * ((q // 88) % 2)) / c_; w.plate(on_(a, FL - 12, q), UP, on_(a, 0, 1), (94, 14, 83), W.BLUE)
    w.part = "red carpet"
    for k in range(9):
        for e in (-1, 0, 1):
            w.plate(np.array([72.0 * e, FL + 6, 330.0 + 62 * k]) if 330 + 62 * k < 850 else np.array([72.0 * e, FL + 6, 268.0]), UP, X, (58, 9, 68), RUBY if e == 0 else GOLD if False else RUBY)
        for e in (-1, 1):
            w.plate(np.array([118.0 * e, FL + 6, 330.0 + 60 * min(k, 8)]), UP, Z, (14, 10, 56), GOLD)


def parade(w):
    m = 0
    for k in range(26):
        a = math.pi / 2 + 0.60 + (math.tau - 1.20) * (k + 0.5) / 26; m += 1; soldier(w, on_(a, FL, 760), -on_(a, 0, 1), 1.0, m)
    w.part = "big drum"
    c = np.array([-420.0, FL + 130, 610.0]); f = W.unit(Z + X * 0.4)
    for z in (-1, 0, 1):
        w.ring(c + f * 46 * z, f, 118, 42, 15, 24, GOLD if z else RUBY)
    w.ring(c + f * 60, f, 60, 10, 90, 16, W.BLUE)
    for k in range(10):
        g = math.tau * k / 10; s = np.cross(UP, f); d = UP * math.cos(g) + s * math.sin(g); w.rod([c + d * 130 - f * 56, c + (UP * math.cos(g + 0.3) + s * math.sin(g + 0.3)) * 130 + f * 56], 8, 8, 54, JADE, normal=d)
    for e in (-1, 1):
        w.rod([c - UP * 128 + np.cross(UP, f) * 60 * e, c - UP * 100 + np.cross(UP, f) * 40 * e], 26, 26, 20, GOLD, normal=f)
    w.part = "bucket of fish on a cushion"
    c = np.array([240.0, FL, 690.0]); w.plate(c + UP * 30, UP, X, (150, 44, 170), W.BLUE)
    for x in (-1, 1):
        for z in (-1, 1):
            w.ring(c + UP * 24 + X * 92 * x + Z * 82 * z, UP, 11, 22, 11, 7, GOLD)
    for j in range(3):
        w.ring(c + UP * (68 + 32 * j), UP, 46 + 7 * j, 30, 11, 14, JADE)
    for k in range(5):
        g = 1.26 * k; q = c + UP * 160 + on_(g, 0, 26); d = W.unit(UP + on_(g, 0, 0.4)); w.rod([q - d * 20, q + d * 44], 26, 13, 30, W.BLUE, normal=on_(g, 0, 1)); w.plate(q + d * 66, on_(g, 0, 1), d, (32, 8, 20), W.BLUE)
    w.part = "trumpet"
    for k in range(4):
        c = np.array([-140.0 + 34 * k, FL + 30, 790.0 - 10 * k]); d = W.unit(X * -0.5 + UP * 0.35 + Z * 0.2)
        if k % 2:
            continue
        w.rod([c, c + d * 130], 13, 13, 44, GOLD, normal=Z)
        for j in range(3):
            w.ring(c + d * (142 + 16 * j), d, 16 + 12 * j, 15, 9, 8 + 2 * j, GOLD)


def build(w):
    general(w)
    parade(w)
    ground(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "general", "edge of the patch", "eye", "bill", "medal", "soldier", "tall hat", "penguin who used to know him", "rock", "ledge", "flag", "ground", "red carpet", "big drum", "bucket of fish on a cushion", "trumpet")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Roundtable", "membrane": "Penguins", "cytoplasm": ("Volley", "clumps"), "sky": "Hassomebodyseenit"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "FrostFlower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.35},
]
FAUNA = [
    {"species": "Swift", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Penguin", "element": "Charge", "count": 3},
    {"species": "Hornet", "element": "Space", "count": 4},
]
HIVES = []
