"""The inside of a very big organ in a cathedral, five minutes before the wedding."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "miceinthelownotes"
SEED = 4547
NAME = "The Mice Are in the Low Notes"
DESCRIPTION = "There are eleven thousand pipes. The littlest is the size of a pencil, and only dogs and one of the choirboys can hear it. The biggest is as tall as a house, and you do not hear that one at all, you just feel that something is about to happen. There is a family of mice in it. They like it in there. It is round, and it is out of the wind, except on Sundays. On Sundays the wind comes from underneath. So on Saturday night they get everything in, and put the little ones in the high notes where it only tickles. But today is a Thursday, and nobody has told them about the wedding. There is a boy round the back with his arms round the big wooden handle. The core is the wind. It is a great leather bag with folds in it, and it is full right up, and it has been told to wait for the bride. She is on the step. She is looking for her other shoe."
ORIGIN = {
    "maker": "tin, leather, wood and a good deal of air",
    "today": "if it has gone very quiet then hold on to your hat",
    "needs": "rows of tall round pipes with pointed mouths standing in curves all round, big to small and small to big, more pipes hanging down from above, a great pleated leather bag in the middle with straps, levers and thin rods going up in fans, mice in nightcaps looking out of the tops of the pipes, a line of tiny washing between two of them, a mouse sliding down a pipe with a suitcase, a boy at a long wooden handle, three rows of keys with a hymn book, and a wooden angel with a trumpet at each side",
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


def bag(w):
    """It has been told to wait for the bride."""
    w.part = "leather"
    pleats = 13
    for i in range(pleats * 2):
        la = -1.28 + 2.56 * (i + 0.5) / (pleats * 2)
        m = max(10, int(math.tau * math.cos(la) * 500 / 66))
        for k in range(m):
            d = at(la, math.tau * (k + 0.5 * (i // 2 % 2)) / m)
            out = 1 if i % 2 else -1
            w.plate(d * 500, W.unit(d + UP * 0.75 * out), np.cross(UP, d), (58, 14, math.tau * math.cos(la) * 500 / m * 0.92), RUBY if (i // 2) % 3 else GOLD)
    w.part = "board"
    for y in (-1, 1):
        for q in range(3):
            R = 60 + 62 * q
            w.ring(UP * 512 * y - UP * y * 16 * q, UP, R, 25, 56, max(6, int(math.tau * R / 74)), JADE)
    w.part = "strap"
    for a in (0.62, 2.52, 4.0, 5.42):
        w.rod([at(la, a) * 540 for la in np.linspace(-1.2, 1.2, 13)], 46, 14, 88, JADE, normal=lambda q: W.unit(q))
        w.part = "buckle"
        d = at(0.10, a)
        w.ring(d * 558, d, 44, 18, 17, 8, GOLD)
        w.part = "strap"


def pipe(w, base, up, L, r_, t, face):
    """Tin, with a mouth."""
    s = W.unit(np.cross(up, face))
    f = np.cross(s, up)
    m = max(6, int(math.tau * r_ / 24))
    seg = max(2, int(L / 96))
    w.part = "pipe"
    for q in range(seg):
        h = L * (q + 0.5) / seg
        for k in range(m):
            g = math.tau * (k + 0.5) / m
            o = f * math.cos(g) + s * math.sin(g)
            if q == 0 and o @ f > 0.6:
                continue
            w.plate(base + up * h + o * r_, o, up, (math.tau * r_ / m * 0.9, 9, L / seg * 0.95), t)
    w.part = "lip"
    b = base + up * (L / seg)
    for e in (-1, 1):
        w.plate(base + up * (L / seg * 0.52) + f * (r_ + 3) + s * r_ * 0.42 * e, W.unit(f), W.unit(up - s * 0.55 * e), (r_ * 0.36, 10, L / seg * 0.72), GOLD if t != GOLD else JADE)
    w.part = "toe"
    w.rod([base - up * 58, base - up * 4], r_ * 1.5, r_ * 1.5, 26, t, normal=f, taper=lambda u: 0.35 + 0.85 * u)


def mouse(w, c, up, f, k=1.0, cap=None):
    p, f, u, s = loose(c, up, f)
    w.part = "mouse"
    w.plate(p(0, 2 * k), W.unit(u + f * 0.2), f, (34 * k, 30 * k, 38 * k), GOLD)
    w.plate(p(27 * k, -4 * k), W.unit(u + f * 0.2), f, (17 * k, 15 * k, 20 * k), GOLD)
    for e in (-1, 1):
        w.ring(p(-4 * k, 24 * k, 19 * e * k), W.unit(f + s * 0.3 * e), 11 * k, 9, 10 * k, 7, RUBY)
        w.plate(p(20 * k, 10 * k, 10 * e * k), f, u, (6 * k, 6, 7 * k), RUBY)
    if cap:
        w.rod([p(-2 * k, 22 * k), p(-10 * k, 46 * k), p(-34 * k, 52 * k)], 21 * k, 21 * k, 20 * k, cap, normal=s, taper=lambda t: 1.2 - 0.8 * t)


def ranks(w):
    n = 0
    for R, y0, m, big in ((930, -560, 46, 1.0), (720, -620, 32, 0.62)):
        for i in range(m):
            a = math.tau * (i + 0.5) / m
            if math.sin(a) > (0.80 if big == 1 else 0.86):
                continue
            z = 0.5 + 0.5 * math.cos(4 * a)                          # big to small and small to big
            L = big * (330 + 560 * z)
            r_ = big * (20 + 32 * z)
            o = on_(a, 0, 1)
            b = on_(a, y0, R)
            top = on_(a, y0 + L, R)
            if np.linalg.norm(top) > 1090:
                L *= 0.86
            t = (W.BLUE, JADE, W.BLUE, RUBY)[int((4 * a / math.tau + 0.5) * 2) % 4]
            t = JADE if z > 0.86 else GOLD if z < 0.12 else t
            pipe(w, b, UP, L, r_, t, -o)
            if big == 1 and n % 4 == 1:
                mouse(w, on_(a, y0 + L + 16, R) - o * 8, UP, -o, 1.35, (JADE, RUBY)[n % 8 > 4])
            n += 1
    for i in range(22):                                              # more pipes hanging down
        a = math.tau * (i + 0.5) / 22
        if math.sin(a) > 0.93:
            continue
        L = 210 + 120 * math.cos(3 * a)
        pipe(w, on_(a, 860, 560), -UP, L, 23, (GOLD, RUBY, JADE)[i % 3], on_(a, 0, -1))


def works(w):
    w.part = "tracker"                                               # levers and thin rods going up in fans
    for e in (-1, 1):
        q0 = np.array([360.0 * e, -520.0, 620.0])
        for k in range(15):
            g = 0.10 + 0.085 * k
            o = W.unit(np.array([math.sin(g) * e, math.cos(g), -0.35]))
            w.rod([q0 + o * 40, q0 + o * (440 + 16 * k)], 7, 7, 78, JADE if k % 2 else W.BLUE, normal=Z)
    w.part = "keys"
    p, f, u, s = loose(np.array([0.0, -560.0, 690.0]), W.unit(np.array([0, 0.9, 0.42])), Z)
    for j in range(3):
        for k in range(-13, 14):
            w.plate(p(40 - 56 * j, 30 * j, 18 * k), u, f, (15.5, 12, 48), GOLD)
            if k % 7 not in (2, 6):
                w.plate(p(28 - 56 * j, 30 * j + 11, 18 * (k + 0.5)), u, f, (8, 9, 27), RUBY)
    w.part = "stop"
    for e in (-1, 1):
        for j in range(3):
            for k in range(3):
                w.ring(p(-60 + 40 * j, 30 + 14 * k, (290 + 36 * k) * e), W.unit(f + u), 9, 20, 9, 6, RUBY if (j + k) % 2 else JADE)
    w.part = "book"
    for e in (-1, 1):
        w.plate(p(-150, 122, 37 * e), W.unit(f + s * 0.18 * e), u, (68, 9, 92), GOLD)
        for q in range(4):
            w.plate(p(-141, 150 - 18 * q, 38 * e), W.unit(f + s * 0.18 * e), s, (6, 7, 50), RUBY)
    B = np.array([-560.0, -470.0, 560.0])                            # a boy with his arms round the big handle
    p, f, u, s = loose(B, UP, W.unit(np.array([0.7, 0, 0.7])))
    w.part = "handle"
    w.rod([p(60, 60), p(-60, 130), p(-250, 230)], 30, 28, 60, GOLD, normal=s)
    w.rod([p(-120, -150), p(-120, 160)], 44, 38, 60, RUBY, normal=s)
    w.plate(p(20, -86), UP, f, (150, 18, 210), W.BLUE)
    person(w, p(64, -74), UP, -f, JADE, k=1.7, arms=((0.9, 0.2), (0.9, 0.2)))
    A, C = on_(0.35, 210, 830), on_(0.02, 260, 850)                  # a line of tiny washing
    w.part = "line"
    P = [A + (C - A) * t - UP * 60 * math.sin(math.pi * t) for t in np.linspace(0, 1, 13)]
    w.rod(P, 6, 6, 24, W.BLUE, normal=UP)
    for i in range(1, 12):
        f2 = W.unit(P[i + 1] - P[i - 1])
        w.plate(P[i] - UP * 21, np.cross(f2, UP), UP, (18, 7, 30), (RUBY, GOLD, JADE)[i % 3])
    m = on_(2.62, 60, 850)                                           # sliding down with a suitcase
    mouse(w, m, W.unit(on_(2.62, 0.2, -1)), -UP, 1.7, RUBY)
    w.part = "case"
    w.plate(m + on_(2.62, 60, -60), on_(2.62, 0, 1), UP, (50, 22, 36), JADE)
    for e in (-1, 1):                                                # a wooden angel with a trumpet
        c = np.array([610.0 * e, 420.0, 560.0])
        p, f, u, s = loose(c, UP, W.unit(np.array([-0.5 * e, 0, 0.85])))
        w.part = "angel"
        limb(w, [p(-40, -120), p(-10, -40), p(0, 36)], 40, GOLD, 32, taper=lambda t: 1.3 - 0.6 * t)
        ball(w, p(10, 76), 27, u, GOLD, 19, 9)
        w.ring(p(-4, 124), W.unit(u + f * 0.2), 34, 9, 11, 12, JADE)
        for z in (-1, 1):
            for q in range(6):
                g = 0.20 + 0.24 * q
                o = W.unit(s * z * math.cos(g) + u * math.sin(g) * 1.1 - f * 0.4)
                w.plate(p(-30, 22, 16 * z) + o * (70 + 9 * q), W.unit(f + s * z * 0.3), o, (24, 9, 110 + 14 * q), RUBY if q % 2 else GOLD)
        w.part = "trumpet"
        w.rod([p(40, 66), p(130, 92), p(214, 116)], 15, 15, 44, JADE, normal=s)
        w.ring(p(238, 123), W.unit(f + u * 0.28), 32, 34, 11, 10, JADE)


def build(w):
    bag(w)
    works(w)
    ranks(w)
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
    Q.first(w, "leather", "board", "strap", "buckle", "pipe", "lip", "toe", "mouse", "tracker", "keys", "stop", "book", "handle", "line", "case", "angel", "trumpet")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Gears", "membrane": "Constellation", "cytoplasm": ("Feather", "rays"), "sky": "Leadlight"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Ladybird", "element": "Charge", "count": 2},
    {"species": "Hummingbird", "element": "Space", "count": 4},
]
HIVES = []
