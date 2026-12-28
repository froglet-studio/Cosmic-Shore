"""A cathedral not far from Madrid, that one man built by himself."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "bicyclewheels"
SEED = 5282
NAME = "He Had Not Built Anything Before"
DESCRIPTION = "He had been a monk for eight years and then he got ill, and they sent him home so that nobody else would catch it. He said that if he got better he would build something to say thank you. He got better. He had a field. He had never built so much as a shed. So in 1961 he started digging, and what he was building was a cathedral. There were no plans. People asked him where the plans were and he pointed at his head. He used what there was. The brick works gave him the bricks that had come out crooked. The pillars are oil drums, one on the top of another, with concrete in. He bent the iron for the arches by winding it round a tyre. The rails are springs. The windows are bits of broken bottle, crushed and glued on. For the pulleys and for a good deal else he used bicycle wheels. He got up at half past three every morning. He went on doing it for almost sixty years, in a dressing gown and a red woolly hat, until there was a dome on it as high as a building with twelve floors, and he was ninety-six. He never got permission. Nobody ever quite liked to mention it. The core is all of the bicycle wheels. He would have used them for something."
ORIGIN = {
    "maker": "one man in a red hat",
    "today": "if you do not know how then start at the bottom",
    "needs": "a great ball of nothing but bicycle wheels, big ones and small ones, with all of their spokes, two rows of thick pillars made out of oil drums standing on each other, round arches from one to the next, crooked bricks in the walls that do not line up, round windows of broken coloured glass, a dome over the top with only its iron ribs done, a staircase that goes round a pillar with springs for a rail, a wooden scaffold with an old man in a red hat on it holding a trowel, a bucket going up on a rope over a bicycle wheel, a heap of tins, a heap of tyres, a wheelbarrow, a cat asleep on some cement, and a man in a tie with a piece of paper who has not liked to mention it",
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



FL = -560.0


def wheel(w, c, n, r, T, S, k=10, hub=True):
    w.ring(c, n, r, 13, 11, max(10, int(r * 0.24)), T); s = W.unit(np.cross(n, UP + 0.02 * X)); u = np.cross(n, s)
    for i in range(k):
        a = math.tau * (i + 0.5) / k; v = s * math.cos(a) + u * math.sin(a); w.plate(c + v * r * 0.56, n, v, (5, 5, r * 0.72), S)
    if hub:
        w.plate(c, n, s, (r * 0.2, 17, r * 0.2), T)


def wheels(w):
    r = np.random.default_rng(1961); w.part = "bicycle wheel"
    for i, d in enumerate(W.fibonacci(58)):
        d = W.unit(d + 0.05 * r.normal(size=3)); wheel(w, d * (468 + 16 * (i % 3)), W.unit(d + 0.16 * r.normal(size=3)), r.uniform(84, 108), (GOLD, JADE, RUBY)[i % 3], W.BLUE, 12)
    for i, d in enumerate(W.fibonacci(66)):
        q = np.array([d[2], d[0], d[1]]); wheel(w, q * (528 + 14 * (i % 2)), W.unit(q + 0.28 * r.normal(size=3)), r.uniform(38, 56), (JADE, RUBY, GOLD)[i % 3], W.BLUE, 7)


def pillars(w):
    r = np.random.default_rng(12); H = 9; S = [(x, z) for x in (-640.0, 640.0) for z in (-600.0, -360.0, -120.0, 120.0, 360.0)]
    for x, z in S:
        w.part = "pillar made of oil drums"
        for q in range(H):
            c = np.array([x + r.uniform(-5, 5), FL + 40 + 74 * q, z + r.uniform(-5, 5)])
            if np.linalg.norm(c) > 1060:
                continue
            w.ring(c, UP, 44, 64, 14, 10, (W.BLUE, JADE, W.BLUE, RUBY)[(q + int(z / 120)) % 4]); w.ring(c + UP * 35, UP, 49, 8, 10, 10, GOLD)
        w.plate(np.array([x, FL + 74 * H + 12, z]), UP, X, (118, 18, 118), W.BLUE)
    top = FL + 74 * H + 22
    for x in (-640.0, 640.0):
        for z in (-600.0, -360.0, -120.0, 120.0):
            w.part = "round arch"
            for k, (rr, T) in enumerate(((104, RUBY), (124, W.BLUE))):
                m = 13
                for i in range(m):
                    a = math.pi * (i + 0.5) / m; p = np.array([x, top + rr * math.sin(a), z + 120 + rr * math.cos(a)])
                    if np.linalg.norm(p) < 1100:
                        w.plate(p, np.array([0, math.sin(a), math.cos(a)]), X, (math.pi * rr / m * 0.94, 17, 66 if k else 84), T)
    w.part = "crooked brick"
    for e in (-1, 1):
        for j in range(12):
            y = FL + 30 + 50 * j
            for i in range(11):
                z = -560 + 98 * i + 49 * (j % 2); c = np.array([e * 830.0, y, z])
                if np.linalg.norm(c) > 1080 or any(math.hypot(y + 230, z - zz) < 122 for zz in (-240, 240)) or z > 470:
                    continue
                w.plate(c + r.normal(size=3) * np.array([9, 3, 3]), W.unit(X * -e + 0.13 * r.normal(size=3)), W.unit(Z + 0.07 * r.normal(size=3)), (42, 26, 88), GOLD if r.random() < 0.10 else W.BLUE)
        for zz in (-240, 240):
            w.part = "window of broken glass"; c = np.array([e * 826.0, -230.0, zz]); w.ring(c, X, 106, 30, 13, 20, GOLD)
            for i in range(44):
                a = 2.39996 * i; p = 14 * math.sqrt(i); w.plate(c + UP * p * math.sin(a) + Z * p * math.cos(a), W.unit(X + 0.12 * r.normal(size=3)), W.unit(np.array([0, *r.normal(size=2)])), (17, 8, 21), (JADE, RUBY, GOLD, JADE, W.BLUE)[int(p / 14 * 1.0 + a / math.tau * 6) % 5])
            w.part = "crooked brick"


def dome(w):
    w.part = "dome with only its ribs done"; y0 = 560.0
    for i in range(16):
        a = math.tau * i / 16; P = [on_(a, y0 + 330 * math.sin(g), 560 * math.cos(g)) for g in [1.42 * q / 9 for q in range(10)]]; w.rod(P, 17, 15, 60, JADE if i % 2 else GOLD, normal=on_(a + 1.5708, 0, 1))
    for g, T in ((0.0, RUBY), (0.5, W.BLUE), (0.95, RUBY)):
        w.ring(UP * (y0 + 330 * math.sin(g)), UP, 560 * math.cos(g), 15, 14, int(56 * math.cos(g)) + 6, T)
    w.part = "bicycle wheel on the top"; wheel(w, UP * (y0 + 372), UP, 74, GOLD, W.BLUE, 10)


def works(w):
    r = np.random.default_rng(96); w.part = "floor"
    for i in range(-8, 9):
        for j in range(-8, 9):
            x, z = 100.0 * i, 100.0 * j
            if x * x + z * z < 860 ** 2:
                w.plate(np.array([x, FL - 14, z]) + UP * r.uniform(-4, 4), UP, Z, (95, 18, 95), W.BLUE)
    w.part = "wooden scaffold"; c = np.array([-400.0, FL, 600.0])
    for x in (-80, 80):
        for z in (-46, 46):
            w.plate(c + X * x + Z * z + UP * 120, X, UP, (14, 14, 240), GOLD)
        w.rod([c + X * x - Z * 46 + UP * 20, c + X * x + Z * 46 + UP * 205], 9, 9, 50, GOLD, normal=X)
    for z in (-32, 0, 32):
        w.plate(c + UP * 246 + Z * z, UP, X, (29, 11, 206), GOLD)
    w.part = "old man in a red hat"; k = c + UP * 253 - X * 24; man(w, k, W.unit(np.array([0.5, 0, 0.9])), W.BLUE, 0.88, GOLD, ((0.8, 0.5), (0.4, -0.3)), JADE); w.ring(k + UP * 184, UP, 24, 16, 10, 9, RUBY); w.plate(k + UP * 199, UP, X, (36, 16, 36), RUBY); w.part = "trowel"; g = k + W.unit(np.array([0.5, 0, 0.9])) * 78 + UP * 158; w.plate(g, W.unit(UP + Z), X, (26, 6, 40), W.BLUE)
    w.part = "bucket going up on a rope"; b = c + X * 150; w.rod([c + UP * 300 + X * 80, c + UP * 372 + X * 80, c + UP * 380 + X * 150], 11, 11, 36, GOLD, normal=Z); w.rod([c + UP * 240 + X * 80, c + UP * 306 + X * 80], 11, 11, 36, GOLD, normal=Z); wheel(w, b + UP * 366, Z, 38, JADE, W.BLUE, 7); w.rod([b + X * 34 + UP * 362, b + X * 34 + UP * 150], 6, 6, 50, W.BLUE, normal=Z); w.rod([b - X * 34 + UP * 362, b - X * 34 + UP * 250], 6, 6, 50, W.BLUE, normal=Z); w.ring(b + X * 34 + UP * 124, UP, 21, 40, 8, 9, RUBY)
    w.part = "staircase round a pillar"; c = np.array([640.0, FL, 360.0]); m = 26
    for i in range(m):
        a = 0.36 * i + 0.8; p = c + UP * (12 + 22 * i) + on_(a, 0, 102)
        if np.linalg.norm(p) > 1080:
            continue
        w.plate(p, UP, on_(a, 0, 1), (43, 10, 84), GOLD if i % 2 else JADE)
        w.part = "spring for a rail"; w.ring(p + on_(a, 0, 40) + UP * 44, W.unit(on_(a + 1.5708, 0, 1) + UP * 0.5), 12, 9, 7, 8, RUBY); w.plate(p + on_(a, 0, 40) + UP * 17, on_(a, 0, 1), UP, (7, 7, 30), W.BLUE); w.part = "staircase round a pillar"
    w.part = "heap of tins"
    for i in range(24):
        a = 2.4 * i; q = 13 * math.sqrt(i); w.ring(np.array([250.0, FL + 16 + max(0, 58 - q), 700.0]) + on_(a, 0, q), W.unit(r.normal(size=3)), 10, 27, 6, 7, (JADE, W.BLUE, GOLD)[i % 3])
    w.part = "heap of tyres"
    for i in range(6):
        w.ring(np.array([-180.0 + 8 * (i % 2), FL + 12 + 21 * i, 720.0 - 6 * (i % 3)]), UP, 40, 18, 18, 12, RUBY if i % 2 else JADE)
    w.part = "wheelbarrow"; c = np.array([60.0, FL, 700.0]); w.ring(c + X * 62 + UP * 18, Z, 14, 9, 8, 9, JADE); w.plate(c + UP * 36, UP, X, (62, 9, 76), RUBY)
    for e in (-1, 1):
        w.plate(c + UP * 52 + Z * 32 * e, W.unit(Z + UP * 0.3 * e), X, (30, 8, 82), RUBY); w.rod([c + X * 56 + Z * 16 * e + UP * 20, c - X * 96 + Z * 27 * e + UP * 46], 8, 8, 40, GOLD, normal=UP); w.plate(c - X * 34 + Z * 25 * e + UP * 14, X, UP, (8, 8, 30), GOLD)
    for i in range(8):
        w.plate(c + X * (-26 + 17 * (i % 4)) + Z * (14 if i > 3 else -14) + UP * 52, W.unit(UP + 0.3 * r.normal(size=3)), Z, (14, 18, 24), GOLD)
    w.part = "bag of cement"
    for q in range(3):
        w.plate(np.array([-560.0 + 5 * q, FL + 14 + 23 * q, 620.0]), UP, Z, (66, 20, 96), W.BLUE)
    w.part = "cat asleep"; c = np.array([-552.0, FL + 78, 620.0]); w.ring(c, UP, 21, 20, 18, 9, GOLD); w.plate(c + UP * 7 + Z * 25 + X * 8, UP, X, (21, 19, 23), GOLD)
    for e in (-1, 1):
        w.plate(c + UP * 21 + Z * 27 + X * (8 + 8 * e), Z, UP, (8, 6, 11), RUBY)
    w.part = "man who has not liked to mention it"; c = np.array([420.0, FL, 640.0]); f = W.unit(np.array([-0.8, 0, 0.6])); man(w, c, f, JADE, 0.82, GOLD, ((0.6, 0.0), (0.2, -0.6)), W.BLUE); w.plate(c + f * 34 + UP * 98, f, UP, (11, 7, 48), RUBY); w.plate(c + f * 84 + UP * 114 + np.cross(UP, f) * -18, W.unit(UP + f * 0.5), f, (40, 6, 52), W.BLUE)


def build(w):
    wheels(w)
    works(w)
    pillars(w)
    dome(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "bicycle wheel", "pillar made of oil drums", "round arch", "crooked brick", "window of broken glass", "dome with only its ribs done", "bicycle wheel on the top", "floor", "wooden scaffold", "old man in a red hat", "trowel", "bucket going up on a rope", "staircase round a pillar", "spring for a rail", "heap of tins", "heap of tyres", "wheelbarrow", "bag of cement", "cat asleep", "man who has not liked to mention it")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Oneatatime", "membrane": "Mobiles", "cytoplasm": ("Dust", "streams"), "sky": "Cloister"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Sundew", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "GhostBells", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.2},
]
FAUNA = [
    {"species": "Kestrel", "element": "Mass", "count": 4},
    {"species": "Ladybird", "element": "Time", "count": 2},
    {"species": "Goose", "element": "Charge", "count": 4},
    {"species": "Mantid", "element": "Space", "count": 2},
]
HIVES = []
