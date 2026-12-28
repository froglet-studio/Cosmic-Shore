"""A forest in the middle of Siberia, in June 1908, and it has just happened."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "alllyingdown"
SEED = 5288
NAME = "All of the Trees Were Lying Down and Pointing"
DESCRIPTION = "A man was sitting outside a shop, forty miles away, having his breakfast. The sky came open. It got so hot down one side of him that he thought that his shirt was on fire, and he went to pull it off, and then there was a bang and he was over there. All of the windows broke. That night in London it did not get dark, and people played cricket, and wrote to the newspaper about it. Nobody knew why. It was nineteen years before anybody went to look, because it is a very long way and there had been a war or two. There were eighty million trees. They were all lying down. They lay with their feet to the middle and their heads away from it, for thirty miles, as if somebody had combed them. So he walked the way that the trees told him, to the middle, to find the hole. There was not a hole. In the very middle the trees were still standing up. They had no branches on. Whatever it was had come down right over the top of them, and it had not landed. It had gone off in the air. The core is that. It was a stone, probably, about as big as a block of flats. It was there for a second and then it was not there at all."
ORIGIN = {
    "maker": "a stone that never landed",
    "today": "if you cannot find the middle then look which way everything is pointing",
    "needs": "a ball of fire with broken stone still in it and long straight rays coming out all round, a wide forest underneath with every tree lying flat, hundreds of them, all with their roots towards the middle and their tops away, a small stand of bare poles right under the ball that have not fallen down, a man in the air over a porch with his chair and his breakfast, a shop with the glass out of its windows, a tent made of poles and skins, upside down, going up, five reindeer running outwards, a man years afterwards with a notebook and a sledge, who is looking at the trees, and a cloud of mosquitoes round his head",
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


def lie(x, z):
    """how high the ground is: a wide bowl, so that the far trees can be seen over the near ones"""
    return FL + 215 * (math.hypot(x, z) / 900) ** 2.4


def fire(w):
    r = np.random.default_rng(1908); w.part = "ball of fire"; coat(w, lambda x, y, d: GOLD if math.sin(5 * x + 4 * math.sin(3 * y)) + math.sin(6 * y - 3 * d[2]) > -0.2 else RUBY, 760, 470, size=(56, 12, 74)); w.part = "broken stone"
    for d in W.fibonacci(170):
        d = W.unit(d + 0.08 * r.normal(size=3)); w.plate(d * r.uniform(508, 560), W.unit(d + 0.5 * r.normal(size=3)), W.unit(r.normal(size=3)), (r.uniform(26, 52), r.uniform(16, 26), r.uniform(34, 62)), W.BLUE)
    w.part = "straight ray"
    for i, d in enumerate(W.fibonacci(64)):
        d = W.unit(d + 0.05 * r.normal(size=3))
        if d[2] > 0.72:
            continue
        L = (200, 120, 280)[i % 3] if d[1] > -0.45 else 60; s = W.unit(np.cross(d, UP + 0.1 * X)); m = max(1, L // 60)
        for q in range(m):
            w.plate(d * (572 + L * (q + 0.5) / m), s, d, (15 - 2 * q, 15 - 2 * q, L / m * 0.96), GOLD if i % 3 else JADE)


def flat(w):
    r = np.random.default_rng(80); w.part = "ground"
    for i in range(-10, 11):
        for j in range(-10, 11):
            x, z = 92.0 * i, 92.0 * j + 46 * (i % 2); q = math.hypot(x, z)
            if q < 935:
                g = 215 * 2.4 / 900 * (q / 900) ** 1.4; n = W.unit(np.array([-x / (q + 1) * g, 1, -z / (q + 1) * g])); w.plate(np.array([x, lie(x, z) - 24, z]), n, Z, (90, 18, 90), W.BLUE)
    k = 0
    for ring in range(6):
        R = 330 + 108 * ring; n = int(math.tau * R / 74)
        for i in range(n):
            a = math.tau * (i + 0.5 * (ring % 2) + r.uniform(-0.2, 0.2)) / n + 0.03 * ring; q = R + r.uniform(-22, 22); o = W.unit(on_(a + r.uniform(-0.05, 0.05), 0, 1)); L = r.uniform(120, 165); A = on_(a, 0, q); B = A + o * L
            if math.hypot(B[0], B[2]) > 925:
                continue
            A[1] = lie(A[0], A[2]) + 9; B[1] = lie(B[0], B[2]) + 9; d = W.unit(B - A); s = W.unit(np.cross(UP, d)); u = np.cross(d, s); T = GOLD if k % 3 else RUBY; k += 1
            w.part = "tree lying down"; w.rod([A, A + (B - A) * 0.52], 15, 15, 44, T, normal=u); w.part = "top of a tree"
            for v in range(4):
                c = A + (B - A) * (0.56 + 0.13 * v); f = 1 - 0.23 * v; w.plate(c + u * 5, u, W.unit(d), (62 * f, 11, 20), JADE); w.plate(c + u * 19 * f, s, d, (24 * f, 9, 20), JADE)
            w.part = "roots in the air"
            for e in (-1, 0, 1):
                w.plate(A - d * 9 + s * 15 * e + u * 10, s, W.unit(u - d * 0.4 + s * 0.5 * e), (8, 9, 30), T)
    w.part = "bare pole still standing"
    for i in range(46):
        a = 2.4 * i; q = 205 + 9.5 * math.sqrt(i) * 2.2; x, z = q * math.cos(a), q * math.sin(a); base = lie(x, z); top = min(-60.0, -math.sqrt(max(0.0, 640 ** 2 - q * q)) if q < 640 else 0)
        H = min(150.0, max(70.0, top - base)); w.plate(np.array([x, base + H / 2 - 12, z]), W.unit(on_(a, 0, 1)), W.unit(UP + 0.05 * r.normal(size=3)), (13, 13, H), W.BLUE if i % 3 else GOLD)


def reindeer(w, a, q, T):
    c = on_(a, 0, q); c[1] = lie(c[0], c[2]) + 20; f = on_(a, 0.14, 1); f = W.unit(f); s = W.unit(np.cross(UP, f)); w.part = "reindeer running"
    for v in range(2):
        w.plate(c + f * (-22 + 40 * v) + UP * 62, f, UP, (32, 38, 36), T)
    w.rod([c + f * 36 + UP * 72, c + f * 62 + UP * 104], 16, 15, 30, W.BLUE, normal=s); w.plate(c + f * 78 + UP * 108, UP, f, (17, 18, 34), T)
    for e in (-1, 1):
        w.rod([c + f * 62 + s * 6 * e + UP * 120, c + f * 46 + s * 22 * e + UP * 150, c + f * 66 + s * 32 * e + UP * 182], 7, 7, 24, GOLD, normal=f); w.rod([c + f * 48 + s * 24 * e + UP * 154, c + f * 30 + s * 30 * e + UP * 178], 6, 6, 20, GOLD, normal=f)
        for x, l in ((-34, -34), (30, 36)):
            w.rod([c + f * x + s * 10 * e + UP * 44, c + f * (x + l + 7 * e) + s * 10 * e + UP * 8], 9, 9, 30, T, normal=s)


def people(w):
    r = np.random.default_rng(40); c = np.array([-440.0, 0, 640.0]); c[1] = lie(c[0], c[2]) + 4; f = W.unit(np.array([0.8, 0, 0.35])); s = np.cross(UP, f); w.part = "shop with a porch"
    for q in range(3):
        for v in range(3):
            if q == 1 and v != 1:
                continue
            w.plate(c - f * 70 + s * 74 * (v - 1) + UP * (34 + 58 * q), f, s, (55, 13, 71), RUBY)
        for e in (-1, 1):
            w.plate(c - f * 112 + s * 112 * e + UP * (34 + 58 * q), s, f, (55, 13, 72), RUBY)
    w.plate(c - f * 118 + UP * 192, W.unit(UP - f * 0.3), s, (92, 12, 250), GOLD); w.plate(c - f * 34 + UP * 184, W.unit(UP + f * 0.3), s, (92, 12, 250), GOLD); w.plate(c - f * 8 + UP * 6, UP, s, (110, 13, 240), GOLD)
    for e in (-1, 1):
        w.plate(c + f * 38 + s * 108 * e + UP * 86, s, UP, (11, 11, 160), GOLD)
    w.part = "glass out of a window"
    for i in range(22):
        p = c + f * r.uniform(-54, 24) + s * (74 if i % 2 else -74) + s * r.uniform(-30, 30) + UP * r.uniform(66, 124); w.plate(p, W.unit(r.normal(size=3)), W.unit(r.normal(size=3)), (13, 6, 20), JADE)
    w.part = "man in the air"; m = c + f * 104 + UP * 178; b = W.unit(-f * 0.45 + UP * 0.9); w.plate(m, W.unit(np.cross(s, b)), b, (44, 28, 60), JADE); w.plate(m + b * 48, W.unit(np.cross(s, b)), b, (27, 27, 29), GOLD)
    for e in (-1, 1):
        w.rod([m - b * 28 + s * 11 * e, m - b * 34 + s * 20 * e + f * 38, m - b * 6 + s * 30 * e + f * 70], 17, 17, 30, W.BLUE, normal=s); w.rod([m + b * 20 + s * 24 * e, m + b * 38 + s * 62 * e, m + b * 74 + s * 82 * e], 13, 13, 28, GOLD, normal=f)
    w.part = "chair"; k = c + f * 60 + UP * 260 - s * 60; n = W.unit(UP + f * 0.8 + s * 0.4); t = W.unit(np.cross(n, s)); v = np.cross(n, t); w.plate(k, n, t, (42, 8, 42), RUBY); w.plate(k + n * 28 - t * 22, t, n, (42, 8, 46), RUBY)
    for e in (-1, 1):
        for g in (-1, 1):
            w.plate(k - n * 20 + t * 17 * e + v * 17 * g, t, n, (7, 7, 32), RUBY)
    w.part = "breakfast"; k = c + f * 150 + UP * 104 + s * 58; w.plate(k, W.unit(UP + f * 0.7), s, (40, 7, 40), W.BLUE); w.plate(k + UP * 38 + f * 10, W.unit(f + UP), s, (20, 9, 26), GOLD); w.ring(k + UP * 58 - f * 32, W.unit(UP + f), 12, 18, 6, 8, JADE); w.plate(k + UP * 20 + f * 46, W.unit(f - UP), s, (15, 12, 21), RUBY)
    w.part = "tent going up"; k = np.array([470.0, 190.0, 500.0]); ax = W.unit(np.array([0.35, -0.9, 0.2])); g = W.unit(np.cross(ax, Z)); h = np.cross(ax, g)
    for i in range(9):
        a = math.tau * i / 9; v = g * math.cos(a) + h * math.sin(a)
        for q in range(2):
            w.plate(k - ax * (45 - 72 * q) + v * (74 - 44 * q), W.unit(v + ax * 0.6), W.unit(ax - v * 0.6), (52 - 30 * q, 9, 80), (RUBY, W.BLUE, GOLD)[i % 3])
        if i % 3 == 0:
            w.plate(k + ax * 84 + v * 14, W.unit(v), W.unit(ax + v * 0.4), (7, 7, 52), GOLD)
    for i, (a, q) in enumerate(((0.95, 770), (0.70, 790), (2.55, 800), (-0.35, 800), (3.7, 800))):
        reindeer(w, a, q, (W.BLUE, JADE)[i % 2])
    w.part = "man with a notebook"; c = np.array([110.0, 0, 780.0]); c[1] = lie(c[0], c[2]) + 4; f = W.unit(np.array([-0.35, 0, -1.0])); s = np.cross(UP, f); man(w, c, f, W.BLUE, 0.82, GOLD, ((0.6, 0.15), (0.6, 0.1)), RUBY); w.ring(c + UP * 178, UP, 25, 26, 11, 9, RUBY); w.plate(c + f * 70 + UP * 122, W.unit(UP - f * 0.5), f, (34, 6, 42), W.BLUE); w.part = "sledge"; k = c + np.array([96.0, 10, 0.0]); w.plate(k + UP * 24, UP, Z, (58, 9, 140), GOLD); w.plate(k + UP * 48, UP, Z, (46, 38, 70), W.BLUE); w.plate(k + UP * 46 - Z * 52, UP, Z, (40, 30, 30), JADE)
    for e in (-1, 1):
        w.rod([k + X * 24 * e + Z * 84, k + X * 24 * e - Z * 70, k + X * 24 * e - Z * 102 + UP * 26], 8, 9, 44, RUBY, normal=X)
    w.part = "mosquito"
    for i in range(26):
        d = W.fibonacci(26)[i]; p = c + UP * 168 + d * np.array([64, 50, 64]); w.plate(p, W.unit(r.normal(size=3)), W.unit(r.normal(size=3)), (6, 5, 14), RUBY)


def build(w):
    fire(w)
    people(w)
    flat(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "ball of fire", "broken stone", "straight ray", "ground", "tree lying down", "top of a tree", "roots in the air", "bare pole still standing", "reindeer running", "shop with a porch", "glass out of a window", "man in the air", "chair", "breakfast", "tent going up", "man with a notebook", "sledge", "mosquito")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Shattered", "membrane": "Justthelastbit", "cytoplasm": ("Ash", "rays"), "sky": "Hecameoverfaint"}
FLORA = [
    {"species": "Conifer", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.3},
    {"species": "Birch", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "CottonGrass", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.65},
    {"species": "Llareta", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.9},
]
FAUNA = [
    {"species": "Stag", "element": "Mass", "count": 4},
    {"species": "Owl", "element": "Time", "count": 4},
    {"species": "Comet", "element": "Charge", "count": 4},
    {"species": "Midge", "element": "Space", "count": 2},
]
HIVES = []
