"""A launderette that is open all night, at three in the morning, with a full moon."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, turned, line

KEY = "threeclockwash"
SEED = 5117
NAME = "He Only Comes In Once a Month"
DESCRIPTION = "It is warm, and it is bright, and nobody will talk to you. That is what is good about it. There are thirty-six machines, and they all go round, and there is one sock that goes round in every one of them. There is a lady with a magazine. She has been on the same page since he came in. He is a big lad. He has got a very nice coat on, all over, and it was a shirt when he left the house. It was a good shirt. He does it every month, and he never remembers, and then he is in a field with one shoe and a sheep looking at him. So now he comes here instead. He sits on the bench, and he watches his trousers go round, and it is very soothing, and he has only howled the once, at the price of the powder. Something has gone wrong with number nine. There is foam. It is up to the third shelf, and it has got a duck in it. The core is the werewolf. He has got a peg on his nose for the smell, and he has folded everything. The lady has turned the page. She says, excuse me, love, you have dropped a glove. It was not a glove."
ORIGIN = {
    "maker": "one coin at a time, all night",
    "today": "if the light is on then sit down, and nobody will ask",
    "needs": "a round bright room with washing machines stacked two high all the way round, each a square with a round glass door and clothes turning inside, a row of dials above every door, one door open with foam pouring out and rising in heaps with a rubber duck on it, a line across the ceiling with shirts and socks and long underpants pegged on it, baskets, boxes of powder, a bench with a lady in curlers reading a magazine, a big round moon in the window, a single sock flying, and in the middle a huge hairy worried face with pointed ears, small round eyes, two teeth pointing up and a clothes peg on its nose",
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


def wolf(w):
    """It was a good shirt."""
    w.part = "werewolf"
    def skin_(x, y, d):
        if d @ FACE > 0:
            if any(math.hypot(x - 0.32 * e, y - 0.16) < 0.12 for e in (-1, 1)):
                return None
            if math.hypot(x * 0.9, y + 0.02) < 0.52:
                return W.BLUE
        return RUBY
    coat(w, skin_, 1200, 490)
    w.part = "fur"
    N = 150
    for i in range(N):
        y = 0.95 - 1.75 * (i + 0.5) / N; g = 2.39996 * i; r = math.sqrt(1 - y * y); d = np.array([r * math.cos(g), y, r * math.sin(g)])
        x_, y_ = d @ X, d @ UP
        if d @ FACE > 0 and math.hypot(x_ * 0.9, y_ + 0.02) < 0.62:
            continue
        t = W.unit(-UP + d * (UP @ d) + d * 0.9)
        w.rod([d * 508, d * 508 + t * 60, d * 506 + t * 104], 34, 16, 50, RUBY if i % 4 else W.BLUE, normal=np.cross(t, UP + X * 0.1), taper=lambda q: 1.2 - 0.8 * q)
    w.part = "ear"
    for e in (-1, 1):
        b = W.unit(X * 0.66 * e + UP * 0.74 + FACE * 0.12) * 505; u = W.unit(X * 0.42 * e + UP); s = W.unit(np.cross(u, FACE))
        for q in range(5):
            wd = 210 * (1 - q / 5.5); n = max(1, int(wd / 50))
            for k in range(n):
                x = (k - (n - 1) / 2) * wd / n; w.plate(b + u * (30 + 50 * q) + s * x, FACE, u, (wd / n * 0.92, 28, 47), W.BLUE if abs(x) < wd * 0.2 and q < 4 else RUBY)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.32 * e, 0.16, [(70, 24, GOLD), (42, 26, W.BLUE)], 512)
        p, m = spot(FACE, 0.31 * e, 0.15, 530); w.plate(p, m, UP, (22, 24, 30), JADE)
        w.rod([spot(FACE, 0.14 * e, 0.42, 526)[0], spot(FACE, 0.32 * e, 0.40, 530)[0], spot(FACE, 0.50 * e, 0.30, 524)[0]], 44, 34, 40, RUBY, normal=FACE)
    w.part = "snout"
    for q in range(3):
        c = spot(FACE, 0, -0.20, 500 + 40 * q)[0]; R = 134 - 14 * q; n = 20
        for k in range(n):
            g = math.tau * k / n; d = X * math.cos(g) + UP * math.sin(g) * 0.8; w.plate(c + d * R, W.unit(d + FACE * 0.3), FACE, (math.tau * R / n * 0.9, 22, 40), W.BLUE)
    ball(w, spot(FACE, 0, -0.08, 606)[0], 46, UP, JADE, 22, 15)
    w.part = "tooth"
    for e in (-1, 1):
        b = spot(FACE, 0.15 * e, -0.46, 556)[0]; w.rod([b, b + UP * 44, b + UP * 84], 30, 22, 28, GOLD, normal=FACE, taper=lambda t: 1.2 - 0.8 * t)
    w.rod([spot(FACE, 0.52 * (t - 0.5), -0.47 - 0.04 * math.cos(math.tau * t), 540)[0] for t in np.linspace(0, 1, 9)], 24, 24, 30, JADE, normal=FACE)
    w.part = "peg on the nose"
    b = spot(FACE, 0, -0.02, 650)[0]
    for e in (-1, 1):
        w.rod([b + X * 26 * e - UP * 20, b + X * 24 * e + UP * 70, b + X * 38 * e + UP * 130], 24, 40, 48, GOLD, normal=FACE)
    w.ring(b + UP * 62, X, 20, 60, 11, 9, W.BLUE)


def machines(w):
    A0, A1 = math.pi / 2 + 0.60, math.pi / 2 + math.tau - 0.60
    N = 16
    for row, y in enumerate((-300, 60, 420)):
        R = 880 if row < 2 else 850
        for k in range(N):
            a = A0 + (A1 - A0) * (k + 0.5) / N
            o, s = -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
            c = on_(a, y, R); W_ = (A1 - A0) * R / N * 0.94
            t = (JADE, W.BLUE, GOLD, W.BLUE)[(k + row) % 4]
            w.part = "washing machine"
            for e in (-1, 1):
                w.plate(c + s * e * W_ * 0.44, o, UP, (W_ * 0.10, 40, 330), W.BLUE); w.plate(c + UP * (150 * e - 6), o, s, (56 if e > 0 else 30, 40, W_ * 0.78), W.BLUE)
            w.part = "dial"
            w.ring(c + UP * 148 + o * 30 - s * W_ * 0.26, o, 14, 16, 10, 8, GOLD); w.plate(c + UP * 148 + o * 30 + s * W_ * 0.12, o, s, (18, 12, W_ * 0.30), t if t != W.BLUE else RUBY)
            w.part = "round door"
            w.ring(c - UP * 14 + o * 26, o, 112, 24, 28, 24, t if t != W.BLUE else RUBY)
            w.part = "wash going round"
            for j in range(7):
                g = math.tau * j / 7 + 0.7 * k; rr = 62 + 14 * (j % 2); d = s * math.cos(g) + UP * math.sin(g)
                w.plate(c - UP * 14 + d * rr - o * 10, o, np.cross(o, W.unit(d + np.cross(o, d) * 0.3)), (36, 16, 56), (RUBY, GOLD, W.BLUE, JADE, W.BLUE, GOLD, RUBY)[(j + k) % 7])


def rest(w):
    w.part = "foam"                                                  # something has gone wrong with number nine
    for i in range(34):
        h = math.sin(12.9898 * i) * 43758.5453; h -= math.floor(h); v = math.sin(78.233 * i) * 43758.5453; v -= math.floor(v)
        a = 2.75 + 0.62 * (h - 0.5) * (1.3 - v); c = on_(a, -760 + 520 * v, 690 + 70 * h)
        if np.linalg.norm(c) < 1010 and np.linalg.norm(c) > 640:
            ball(w, c, 44 + 36 * h, UP, W.BLUE, 27, 11)
    w.part = "duck"
    c = on_(2.75, -170, 700); f = -on_(2.6, 0, 1); s = np.cross(UP, f)
    w.rod([c - f * 60, c, c + f * 50], 74, 54, 38, GOLD, normal=UP); ball(w, c + f * 48 + UP * 62, 36, UP, GOLD, 20, 13); w.plate(c + f * 96 + UP * 56, UP, f, (30, 14, 30), RUBY); w.rod([c - f * 70 + UP * 12, c - f * 104 + UP * 44], 34, 20, 34, GOLD, normal=UP)
    w.part = "washing line"
    P = [np.array([-880 + 1760 * t, 640 - 90 * math.sin(math.pi * t), 420 + 60 * math.sin(math.pi * t)]) for t in np.linspace(0.04, 0.96, 30)]
    w.rod([p for p in P if np.linalg.norm(p) < 1060], 10, 10, 60, W.BLUE, normal=Z)
    for i in range(9):
        t = 0.12 + 0.76 * i / 8; p = np.array([-880 + 1760 * t, 640 - 90 * math.sin(math.pi * t) - 10, 420 + 60 * math.sin(math.pi * t)])
        k = i % 3; tt = (JADE, RUBY, GOLD)[(i * 2) % 3]
        if np.linalg.norm(p) > 1010:
            continue
        for e in (-1, 1):
            w.part = "peg"; w.plate(p + X * 36 * e + UP * 4 + Z * 20, Z, UP, (15, 13, 52), GOLD)
        if k == 0:
            w.part = "shirt"
            w.plate(p - UP * 78, Z, UP, (92, 13, 130), tt)
            for e in (-1, 1):
                w.rod([p + X * 50 * e - UP * 26, p + X * 104 * e - UP * 80], 40, 12, 72, tt, normal=Z)
        elif k == 1:
            w.part = "sock"
            for e in (-1, 1):
                w.plate(p + X * 36 * e - UP * 50, Z, UP, (32, 12, 84), tt); w.plate(p + X * (36 * e + 16) - UP * 104, Z, X, (30, 12, 66), tt)
        else:
            w.part = "long underpants"
            w.plate(p - UP * 34, Z, X, (54, 13, 96), tt)
            for e in (-1, 1):
                w.plate(p + X * 28 * e - UP * 124, Z, W.unit(UP - X * 0.08 * e), (40, 13, 118), tt)
    w.part = "bench"
    for q in range(2):
        w.rod([on_(a, -640, 700 + 62 * q) for a in np.linspace(3.9, 6.1, 26)], 52, 22, 78, GOLD, normal=UP)
    w.part = "lady with a magazine"
    for i, a in enumerate((5.35,)):
        c = on_(a, -626, 735); f = -on_(a, 0, 1); person(w, c, UP, f, JADE, legs=RUBY, k=1.5, arms=((1.1, 0.4), (1.1, 0.4)))
        for q in range(9):
            g = math.pi * q / 8; s = np.cross(UP, f); w.ring(c + UP * (196 + 38 * math.sin(g)) + s * 42 * math.cos(g), f, 11, 24, 10, 6, RUBY)
        for e in (-1, 1):
            w.plate(c + f * 84 + UP * 146 + np.cross(UP, f) * 34 * e, W.unit(f * -1 + np.cross(UP, f) * 0.4 * e), UP, (62, 7, 86), W.BLUE if e > 0 else GOLD)
    w.part = "basket"
    for i, (x, z) in enumerate(((-440.0, 610.0), (420.0, 640.0), (0.0, 700.0))):
        c = np.array([x, -760.0, z])
        for q in range(4):
            w.ring(c + UP * 30 * q, UP, 78 + 9 * q, 22, 15, 14, (GOLD, JADE, RUBY)[i] if q % 2 else W.BLUE)
        for j in range(6):
            g = math.tau * j / 6; w.plate(c + on_(g, 118 + 8 * (j % 2), 44), W.unit(UP + on_(g, 0, 0.5)), on_(g + 1, 0, 1), (42, 17, 66), (W.BLUE, RUBY, JADE)[(i + j) % 3])
    w.part = "moon"
    c = np.array([-560.0, 760.0, 300.0]); o = W.unit(-c); s = W.unit(np.cross(UP, o)); u = np.cross(o, s)
    for q in range(4):
        R = 20 + 40 * q; w.ring(c, o, R, 14, 36, max(6, int(R / 6)), GOLD if q != 1 else W.BLUE)
    w.part = "one sock"
    c = np.array([330.0, -420.0, 720.0]); w.plate(c, Z, W.unit(UP + X * 0.4), (44, 14, 104), GOLD); w.plate(c - UP * 66 + X * 4, Z, W.unit(X - UP * 0.3), (42, 14, 90), RUBY)


def build(w):
    wolf(w)
    rest(w)
    machines(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "werewolf", "fur", "ear", "eye", "snout", "tooth", "peg on the nose", "washing machine", "dial", "round door", "wash going round", "foam", "duck", "washing line", "shirt", "sock", "long underpants", "bench", "lady with a magazine", "basket", "moon")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Boiledegg", "membrane": "Moonfisher", "cytoplasm": ("Bailing", "rings"), "sky": "Nearmoon"}
FLORA = [
    {"species": "FallFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.75},
    {"species": "LanternCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Lacewing", "element": "Charge", "count": 4},
    {"species": "Flittermouse", "element": "Space", "count": 4},
]
HIVES = []
