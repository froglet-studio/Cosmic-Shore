"""A smithy in a cloud of dust, a very long way from anywhere, where the planets are made."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "witharingon"
SEED = 5062
NAME = "That One Has Come Out with a Ring On"
DESCRIPTION = "It is all done by hand. People do not think so, because they are so round, but that is only practice. You start with some dust. There is plenty of that. You roll it up, and you get it hot, and you hit it, and you turn it a bit, and you hit it again, and you go on like that for about four hundred million years. Dolores has the forge now, as her mother did. The stars are the easy part. You cut them out of a sheet, and hang them up by one corner until they are dry. A boy called Len does the moons. He sits on a bucket with a teaspoon. He was told one each, and he does as many as he likes. There was one last week that would not go round at all, and she let it go out as it was, and she has been a little bit sorry ever since. The core is Dolores. She has been hitting the big one since Tuesday, and she must have caught the edge of it, because it has come out with a ring on. She has got her head on one side. She did not mean to do it. She is going to say that she did."
ORIGIN = {
    "maker": "her mother, and her mother before that",
    "today": "if it is not round yet then hit it again",
    "needs": "round heaps of dust standing in from every side, long strings of stars cut out of sheet and hung up to dry, an anvil with a hot lump on it and rings of sparks coming off, finished planets in a row with rings round them, a great hammer, a boy on a bucket making moons with a teaspoon and far too many of them on the floor, jars of blue and of green for the seas, and in the middle a smith with goggles and a spotted scarf and soot on her nose and a mouth full of nails",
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


def dolores(w):
    """She is going to say that she meant to."""
    w.part = "face"
    def skin_(x, y, d):
        if d[1] > 0.52 + (0.10 * abs(x) if d @ FACE > 0 else -0.35):
            return JADE if any(d @ np.array(s) > 0.985 for s in W.fibonacci(70)) else RUBY      # her scarf
        if d @ FACE > 0:
            if any(math.hypot(x - 0.36 * e, y - 0.16) < 0.24 for e in (-1, 1)):
                return None
            if math.hypot(x - 0.10, y + 0.12) < 0.10 or math.hypot(x + 0.50, y + 0.40) < 0.11:
                return RUBY                                          # soot
        elif d[1] > -0.5:
            return GOLD
        return W.BLUE
    coat(w, skin_, 1300, 490)
    w.part = "goggles"
    for e in (-1, 1):
        round_eye(w, 0.36 * e, 0.16, [(122, 40, GOLD), (92, 26, RUBY)], 506)
        p, n = spot(FACE, 0.36 * e, 0.16, 500)
        for q in range(5):                                           # the fire, in the glass
            w.rod([p + n * 14 + X * (q - 2) * 27 - UP * 50, p + n * 18 + X * (q - 2) * 23 + UP * (10 + 24 * (q % 2))], 18, 14, 34, JADE if q % 2 else W.BLUE, normal=n)
    P = [spot(FACE, x, 0.17, 526)[0] for x in np.linspace(-0.10, 0.10, 4)]
    w.rod(P, 30, 26, 30, GOLD, normal=FACE)
    for e in (-1, 1):
        P = [spot(FACE, (0.62 + 0.55 * t) * e, 0.18 + 0.04 * t, 512)[0] for t in np.linspace(0, 1, 7)]
        w.rod(P, 46, 16, 46, RUBY, normal=lambda v: W.unit(v))
    w.part = "nose"
    ball(w, spot(FACE, 0, -0.10, 520)[0], 56, UP, W.BLUE, 26, 14)
    w.part = "mouth"                                                 # with nails in it
    P = [spot(FACE, x, -0.42 + 0.20 * x * x, 512)[0] for x in np.linspace(-0.30, 0.30, 8)]
    w.rod(P, 34, 28, 36, RUBY, normal=FACE)
    for q in range(3):
        p, n = spot(FACE, 0.10 + 0.09 * q, -0.42, 530)
        w.rod([p, p + n * 96 - UP * 20], 12, 12, 36, GOLD, normal=UP)
        w.plate(p + n * 104 - UP * 22, n, UP, (26, 9, 26), GOLD)
    w.part = "knot"
    for e in (-1, 1):
        P = [UP * 520 + X * 20 * e, UP * 640 + X * 110 * e, UP * 610 + X * 200 * e, UP * 520 + X * 150 * e]
        w.rod(P, 60, 22, 44, RUBY, normal=FACE)
    ball(w, UP * 540 + Z * 20, 42, UP, JADE, 26, 14)
    w.part = "hammer"
    a, b = np.array([560.0, -330.0, 250.0]), np.array([640.0, 330.0, 180.0])
    w.rod([a, (a + b) / 2, b], 44, 44, 64, GOLD, normal=Z)
    f = W.unit(b - a); s = W.unit(np.cross(f, Z))
    for q in range(5):
        for e in (-1, 1):
            w.plate(b + f * 40 * e + s * (q - 2) * 62, f, s, (128, 62, 55), RUBY if q in (0, 4) else JADE)


def star(w, c, k, v, o, i, t):
    """Cut out of a sheet, and hung up by one corner."""
    lean = 0.35 * math.sin(2.3 * i)
    o = W.unit(o + v * 0.5 * math.sin(1.7 * i)); v = W.unit(np.cross(UP, o))
    for q in range(5):
        g = lean + math.tau * q / 5
        d = UP * math.cos(g) + v * math.sin(g)
        w.plate(c + d * 17 * k, o, d, (24 * k, 12, 27 * k), t)
        w.plate(c + d * 44 * k, o, d, (17 * k, 11, 25 * k), t)
        w.plate(c + d * 67 * k, o, d, (9 * k, 10, 19 * k), t)


def cloud(w):
    w.part = "boss"
    pts = [np.array(d) for d in W.fibonacci(74)]
    for i, d in enumerate(pts):
        if d[2] > 0.74 or d[1] > 0.90:
            continue
        R = 128 + 26 * math.sin(2.3 * i)
        c = d * (1100 - 0.42 * R)
        s = W.unit(np.cross(UP, d) + 1e-3 * X); u = np.cross(d, s)
        for q in range(4):                                           # half of a ball, looking in
            h = 0.18 + 0.36 * q
            r = R * math.cos(h)
            n = max(5, int(math.tau * r / 58))
            for k in range(n):
                g = math.tau * (k + 0.5 * (q % 2)) / n
                m = (s * math.cos(g) + u * math.sin(g)) * math.cos(h) - d * math.sin(h)
                w.plate(c + m * R, m, s * -math.sin(g) + u * math.cos(g), (R * 0.36 * 0.92, 15, math.tau * r / n * 0.86), JADE if i % 9 == 4 and q == 3 else W.BLUE)


def forge(w):
    w.part = "star"                                                  # hung up to dry
    i = 0
    for a0, a1, y in ((2.50, 3.60, 500), (5.86, 6.95, 500), (3.80, 5.64, 470)):
        n = int((a1 - a0) * 800 / 150)
        P = [on_(a, y + 22, 800) for a in np.linspace(a0 - 0.05, a1 + 0.05, 14)]
        w.rod(P, 16, 16, 62, RUBY, normal=UP)
        for k in range(n):
            a = a0 + (a1 - a0) * (k + 0.5) / n
            m = 4 + i % 3
            w.rod([on_(a, y, 800), on_(a, y - 170 * m + 90, 800)], 7, 7, 58, W.BLUE, normal=on_(a, 0, 1))
            for q in range(m):
                star(w, on_(a, y - 100 - 170 * q, 784), 0.86 + 0.2 * math.sin(2.1 * i + q), on_(a + math.pi / 2, 0, 1), on_(a, 0, 1), i + q, GOLD if (i + q) % 4 else JADE)
            i += 1
    w.part = "anvil"
    c = np.array([-420.0, -560.0, 560.0])
    for q, (L, H, D) in enumerate(((190, 40, 120), (110, 50, 80), (130, 34, 90), (270, 56, 120))):
        w.plate(c + UP * (0, 46, 90, 138)[q], UP, X, (D, H * 0.9, L), W.BLUE if q == 1 else JADE)
    w.rod([c + UP * 140 - X * 140, c + UP * 146 - X * 220], 66, 44, 38, JADE, normal=UP, taper=lambda t: 1.0 - 0.6 * t)
    t = c + UP * 226
    ball(w, t, 62, UP, RUBY, 28, 14)
    for q in range(4):                                               # bang
        w.ring(t + UP * 6 * q, W.unit(UP + 0.2 * X), 104 + 44 * q, 42, 11, 15 + 5 * q, GOLD if q % 2 else RUBY)
    w.part = "spark"
    for q in range(40):
        g = 2.399 * q
        d = W.unit(np.array([math.cos(g), 0.7 + 0.5 * math.sin(3 * q), math.sin(g)]))
        p = t + d * (110 + 90 * ((q * 0.618) % 1))
        w.plate(p, W.unit(np.cross(d, X) + 1e-3 * Z), d, (9, 9, 34), GOLD)
    w.part = "planet"                                                # practice
    for q, R in enumerate((96, 86, 76, 64)):
        c = on_(0.74 - 0.30 * q, -560 + (96 - R), 830)
        ball(w, c, R, UP, (RUBY, JADE, RUBY, JADE)[q], 34, 17)
        for z in range(2 if q % 2 == 0 else 1):
            w.ring(c, W.unit(UP + 0.4 * X * math.sin(2 * q + 1)), R + 26 + 32 * z, 40, 26, int(math.tau * (R + 26 + 32 * z) / 46), GOLD if z == 0 else W.BLUE)
    w.part = "boy"                                                   # he was told one each
    c = np.array([330.0, -690.0, 640.0])
    for q in range(2):
        w.ring(c + UP * 34 * q, UP, 46, 28, 12, 11, GOLD if q else JADE)
    person(w, c + UP * 62, UP, W.unit(np.array([-0.6, 0, 0.8])), RUBY, legs=JADE, k=1.7, arms=((1.2, 0.0), (1.0, 0.3)))
    for q in range(34):
        g = 2.399 * q
        r = 74 + 15 * math.sqrt(q)
        k = 13 + 9 * abs(math.sin(1.9 * q)) + (26 if q == 20 else 0)
        w.ring(c + on_(g, -12, r), UP, k * 0.6, k * 0.8, k, 5, W.BLUE)
    w.part = "jar"
    for q in range(8):
        c = on_(3.05 + 0.13 * q, -500, 870)
        for z, (R, t) in enumerate(((36, JADE), (38, JADE), (36, W.BLUE), (26, GOLD))):
            w.ring(c + UP * 34 * z, UP, R, 25, 10, 9, t)


def build(w):
    dolores(w)
    forge(w)
    cloud(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "goggles", "nose", "mouth", "knot", "hammer", "boss", "star", "anvil", "spark", "planet", "boy", "jar")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Anvil", "membrane": "Spacestation", "cytoplasm": ("Spaceflight", "rings"), "sky": "Giantrise"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Swallow", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Lacewing", "element": "Charge", "count": 4},
    {"species": "Firefly", "element": "Space", "count": 4},
]
HIVES = []
