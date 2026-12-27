"""An attic with a whole country in it, on a table, with a railway."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, turned, line

KEY = "tenfifteenislate"
SEED = 5061
NAME = "The Ten Fifteen Is Late Because of the Cat"
DESCRIPTION = "It took him thirty-one years. There are nine stations, and a gasworks, and a wood made out of a green sponge. There is a wedding outside the church that has been going on since 1987. Every one of the people is as big as a grain of rice and he did the faces himself, with one hair. The trains run to the timetable. He has got a hat for it, and a whistle. If anything goes wrong then he is very sorry, and he writes a letter to the paper, and then he answers it. The cat came up at ten. It is warm up there, on account of the transformer. She got in over the gasworks and she turned round twice, and she lay down on the main line, just this side of the tunnel, with her chin on Little Wickham. Nobody was hurt. The ten fifteen has stopped, and the ten twenty has stopped behind it. There is a very small man on the line with a flag. The core is the cat. He could move her. He has thought about it. But then he would have to get up, as his knee is asleep, and she is purring, and it makes all of the little windows buzz."
ORIGIN = {
    "maker": "one man with a hat, and one hair",
    "today": "if the cat is on the line then that is the end of it",
    "needs": "hills made of paper with railway lines winding round them on four levels, tunnels and viaducts with thin arches, five trains with their carriages lit up and stopped in a queue, small houses with lit windows and a church with a wedding outside, sponge trees, signals with their arms down, a gasworks lying on its side, roof beams and a skylight, an old man in a railway hat with a whistle looking in over the edge, and in the middle the face of an enormous happy cat with her eyes shut and her paws tucked in",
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


def cat(w):
    """She got in over the gasworks."""
    w.part = "cat"
    def skin_(x, y, d):
        if d @ FACE > 0:
            if (x / 0.36) ** 2 + ((y + 0.26) / 0.22) ** 2 < 1:
                return W.BLUE
            if abs(x) < 0.06 and y > 0.2 or 0.13 < abs(x) < 0.19 and y > 0.34:
                return RUBY                                          # an M, as they have
        a = math.atan2(d[1], d[0])
        return RUBY if math.sin(9 * d[2] + 2.2 * math.sin(2 * a)) > 0.52 and d[2] < 0.62 else GOLD
    coat(w, skin_, 1300, 490)
    w.part = "ear"
    for e in (-1, 1):
        b = X * 290 * e + UP * 450 + Z * 60
        for q in range(5):
            h = q / 5
            w.plate(b + (UP * 1.0 + X * 0.35 * e) * 210 * h, W.unit(FACE + X * 0.3 * e), X, (43, 34, 270 * (1 - h)), GOLD)
            if q < 4:
                w.plate(b + (UP * 1.0 + X * 0.35 * e) * (210 * h + 6) + FACE * 34, W.unit(FACE + X * 0.3 * e), X, (36, 15, 150 * (1 - h)), RUBY)
    w.part = "eye"
    for e in (-1, 1):                                                # shut, the happy way
        P = [spot(FACE, 0.36 * e + 0.17 * math.cos(g), 0.06 + 0.10 * math.sin(g), 516)[0] for g in np.linspace(0, math.pi, 8)]
        w.rod(P, 32, 28, 34, JADE, normal=FACE)
    w.part = "nose"
    p, n = spot(FACE, 0, -0.14, 520)
    for q in range(3):
        w.plate(p - UP * 17 * q, n, X, (16, 30, 78 - 26 * q), RUBY)
    for e in (-1, 1):
        P = [spot(FACE, 0.13 * e - 0.13 * math.cos(g), -0.30 - 0.09 * math.sin(g), 514)[0] for g in np.linspace(0, math.pi, 7)]
        w.rod(P, 22, 22, 28, RUBY, normal=FACE)
        for q in range(3):
            s0 = spot(FACE, 0.30 * e, -0.20 - 0.07 * q, 516)[0]
            w.rod([s0, s0 + X * 170 * e + UP * (30 - 34 * q) + Z * 10, s0 + X * 330 * e + UP * (20 - 62 * q) - Z * 30], 10, 10, 60, W.BLUE, normal=FACE)
    w.part = "paw"
    for e in (-1, 1):
        c = X * 170 * e - UP * 500 + Z * 330
        ball(w, c, 92, UP, GOLD, 36, 18, tall=0.75)
        for q in (-1, 0, 1):
            ball(w, c + Z * 84 + X * 46 * q - UP * 10, 32, UP, W.BLUE, 21, 11)
    w.part = "tail"
    P = [on_(-0.4 + 2.3 * t, -470 - 30 * math.sin(3 * t), 640 - 60 * t) for t in np.linspace(0, 1, 14)]
    w.rod(P, 84, 70, 66, GOLD, normal=UP, taper=lambda t: 1.1 - 0.4 * t)


def line(j, t):
    a = math.pi / 2 + 0.72 + (math.tau - 1.44) * t
    y = (-430, -170, 100, 360)[j] + (40, 46, 40, 30)[j] * math.sin(3 * a + 1.4 * j)
    r = (800, 830, 850, 800)[j] + 46 * math.cos((3 + j) * a + j)
    return on_(a, y, r)


def at_line(j, t):
    p = line(j, t)
    f = W.unit(line(j, t + 0.003) - p)
    s = W.unit(np.cross(UP, f))
    return p, f, W.unit(np.cross(f, s)), s


def railway(w):
    for j in range(4):
        n = 92
        for k in range(n):
            p, f, u, s = at_line(j, (k + 0.5) / n)
            w.part = "track"
            w.plate(p, u, s, (21, 11, 84), W.BLUE)
            for e in (-1, 1):
                w.plate(p + s * 26 * e + u * 11, s, f, (9, 9, 45), (RUBY, JADE, GOLD, RUBY)[j])
            if k % 6 == 2:                                           # a viaduct, all the way
                w.part = "arch"
                for g in np.linspace(0.3, math.pi - 0.3, 6):
                    q, f2, u2, s2 = at_line(j, (k + 0.5 + 2.6 * math.cos(g)) / n)
                    c = q - u2 * (112 - 82 * math.sin(g))
                    w.plate(c, W.unit(u2 * math.sin(g) + f2 * math.cos(g)), s2, (44, 18, 70), W.BLUE)
                q, f2, u2, s2 = at_line(j, (k + 3.5) / n)
                w.plate(q - u2 * 78, s2, u2, (30, 60, 104), GOLD if j % 2 else JADE)
    w.part = "train"
    for j, t0, m, c1 in ((1, 0.03, 6, RUBY), (1, 0.18, 5, JADE), (0, 0.80, 6, GOLD), (2, 0.86, 6, RUBY), (3, 0.05, 5, GOLD), (2, 0.40, 5, JADE)):
        for q in range(m):
            p, f, u, s = at_line(j, t0 + 0.0205 * q)
            c = p + u * 47
            if q == 0:                                               # the engine
                w.rod([c - f * 44, c + f * 34], 46, 46, 25, c1, normal=u)
                w.ring(c + f * 24 + u * 40, u, 13, 14, 22, 6, GOLD if c1 != GOLD else RUBY)
                w.plate(c - f * 34 + u * 34, u, s, (32, 13, 66), RUBY if c1 != RUBY else JADE)
            else:
                w.plate(c, u, f, (56, 44, 86), c1)
                w.plate(c + u * 31, u, f, (62, 11, 92), W.BLUE)
                for z in (-1, 0, 1):
                    for e in (-1, 1):
                        w.plate(c + f * 27 * z + s * 33 * e + u * 5, s, u, (15, 7, 20), GOLD if c1 != GOLD else JADE)


def country(w):
    w.part = "hill"
    for i, (a, y0) in enumerate(((3.0, -430), (3.75, -170), (4.5, -430), (5.2, 100), (5.95, -170), (6.55, -430), (4.1, 100), (5.6, -430), (2.62, -170))):
        o = on_(a, 0, 1); v = np.cross(UP, o)
        c = on_(a, y0 + 20, 985)
        for q in range(6):
            R = 122 * math.cos(q / 6 * 1.45)
            n = max(5, int(math.tau * R / 46))
            for k in range(n):
                g = math.tau * k / n + 0.2 * q
                d = v * math.cos(g) + o * math.sin(g) * 0.62
                p = c + d * R + UP * (30 * q)
                if np.linalg.norm(p) > 1120:
                    continue
                w.plate(p, W.unit(d + UP * (0.2 + 0.22 * q)), W.unit(np.cross(UP, d)), (34, 13, math.tau * R / n * 0.9), JADE if (q + i) % 3 else W.BLUE)
    w.part = "house"
    for i in range(26):
        j = i % 4
        t = 0.04 + 0.92 * ((i * 0.618034) % 1.0)
        p, f, u, s = at_line(j, t)
        o = W.unit(np.array([p[0], 0, p[2]]))
        c = p + o * 88 - UP * 8
        if np.linalg.norm(c) > 1080:
            continue
        k = 1.0 + 0.3 * math.sin(2 * i)
        w.plate(c + UP * 28 * k, UP, f, (52 * k, 52 * k, 62 * k), (W.BLUE, RUBY, GOLD)[i % 3])
        for e in (-1, 1):
            w.plate(c + UP * 68 * k + o * 18 * e * k, W.unit(UP + o * 0.9 * e), f, (46 * k, 10, 74 * k), RUBY if i % 3 != 1 else JADE)
            w.plate(c + UP * 30 * k - o * 29 * k + f * 15 * e * k, o, UP, (14 * k, 7, 17 * k), GOLD if i % 3 != 2 else JADE)
        if i == 4:
            w.rod([c + f * 60 + UP * 10, c + f * 60 + UP * 120], 34, 34, 36, W.BLUE, normal=o)
            w.rod([c + f * 60 + UP * 126, c + f * 60 + UP * 210], 32, 32, 28, JADE, normal=o, taper=lambda t: 1.0 - 0.8 * t)
    w.part = "tree"
    for i in range(40):
        j = (i * 3) % 4
        p, f, u, s = at_line(j, 0.03 + 0.94 * ((i * 0.7548776) % 1.0))
        o = W.unit(np.array([p[0], 0, p[2]]))
        c = p + o * (62 + 12 * math.sin(i)) * (1 if i % 3 else -0.95)
        if np.linalg.norm(c) < 640:
            continue
        w.plate(c + UP * 12, o, UP, (9, 9, 26), GOLD)
        for q, R in enumerate((17, 22, 13)):
            w.ring(c + UP * (32 + 15 * q), UP, R * 0.8, R, 13, 5, JADE)
    w.part = "signal"
    for i in range(9):
        p, f, u, s = at_line(i % 4, 0.08 + 0.1 * i)
        c = p - W.unit(np.array([p[0], 0, p[2]])) * 60
        w.rod([c, c + UP * 118], 10, 10, 38, W.BLUE, normal=f)
        w.plate(c + UP * 106 + s * 26, f, s, (18, 8, 50), RUBY)
        w.plate(c + UP * 128, f, UP, (15, 13, 15), GOLD)
    w.part = "granddad"                                              # looking in over the edge
    c = np.array([-640.0, -330.0, 560.0])
    person(w, c, UP, W.unit(np.array([0.7, -0.1, -0.5])), JADE, legs=RUBY, k=3.3, arms=((1.2, -0.1), (0.9, 0.7)))
    for q, R in enumerate((44, 42)):
        w.ring(c + UP * (322 + 24 * q), UP, R, 30, 21, 10, RUBY)
    w.plate(c + UP * 312 + W.unit(np.array([0.7, 0, -0.5])) * 62, UP, W.unit(np.array([0.5, 0, 0.7])), (44, 12, 72), GOLD)
    w.part = "beam"
    for q in range(-4, 5):
        z = 200 * q
        for e in (-1, 1):
            P = [np.array([e * x, 830 - 0.62 * x, z]) for x in (0.0 + 20, 260, 520, 740)]
            P = [p for p in P if np.linalg.norm(p) < 1090]
            if len(P) > 1:
                w.rod(P, 38, 34, 106, GOLD if q % 2 else RUBY, normal=UP)


def build(w):
    cat(w)
    railway(w)
    country(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "cat", "ear", "eye", "nose", "paw", "tail", "track", "arch", "train", "hill", "house", "tree", "signal", "granddad", "beam", "floor")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Gears", "membrane": "Girders", "cytoplasm": ("Horology", "whorl"), "sky": "Clockface"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Ladybird", "element": "Space", "count": 2},
]
HIVES = []
