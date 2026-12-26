"""A house in the Santa Clara valley, in California, at about three in the morning, in 1902."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "donotstophammering"
SEED = 5220
NAME = "She Said Not to Stop"
DESCRIPTION = "She had eight rooms to begin with. She had a great deal of money, more than she could ever spend, and she did not have anybody to talk to, so she hired sixteen carpenters and she told them to begin. She did not have a plan. She drew it on a tablecloth or on the back of an envelope, and in the morning she gave it to the man in charge. They worked in the day and they worked in the night, and at Christmas, and they did not stop for years and years. If a room was in the way they built round it. If it was wrong they did not take it down, they put another one on top. There are a hundred and sixty rooms now, and forty-seven fireplaces, and one shower. There is a staircase that goes up seven steps and then down eleven. There is one that goes up to the ceiling, and stops. There is a door on the second floor that opens on to nothing, and a window in the floor. She was paying them twice what anybody else did, and she was always very nice. People said that she was frightened of ghosts. But she had a bad knee, and the steps are all two inches high, and I think that she just liked the noise. The core is the first eight rooms. They are still in there somewhere, and nobody has seen the kitchen since April."
ORIGIN = {
    "maker": "somebody who would rather not finish",
    "today": "if it is quiet then start on another room",
    "needs": "a house that has gone all the way round itself, with a ball of eight old rooms in the middle, shingles and small windows and gables sticking out of it every way up, and flights and flights of very low stairs going round it and over it, up to the ceiling, where they stop, and round again, doors in all the walls, some of them shut and some of them open on nothing at all, a chimney that does not quite reach the roof, a window like a spider's web, carpenters on all of the stairs with hammers up, a wheelbarrow, piles of planks, a cat who knows the way, and a very small lady in black on the lowest step, with a lamp and a rolled up tablecloth",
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



FL = -690.0


def first_rooms(w):
    def skin_(x, y, d):
        if y > 0.98 or y < -1.05:
            return RUBY
        if abs(((y + 1.05) / 0.405) % 1 - 0.5) > 0.46:
            return JADE
        return GOLD if y > -0.65 and int((y + 1.05) / 0.405) % 2 else W.BLUE
    w.part = "shingles"
    coat(w, skin_, 2450, 490)
    w.part = "small window with a light on"
    for j, y in enumerate((-0.84, -0.44, -0.04, 0.37, 0.77)):
        m = (7, 10, 11, 10, 7)[j]
        for k in range(m):
            p, n = spot(FACE, math.tau * (k + 0.5 * (j % 2)) / m, y, 520); u = W.unit(UP - n * n[1]); s = np.cross(u, n); t = RUBY if j % 2 else GOLD
            if (k * 3 + j) % 5 == 2:
                w.plate(p + n * 26, n, u, (78, 66, 104), W.BLUE); q = p + n * 62
                for e in (-1, 1):
                    w.plate(p + n * 28 + u * 74 + s * 27 * e, W.unit(u + s * e * 0.9), n, (76, 12, 78), RUBY)
            else:
                q = p
            for e in (-1, 1):
                w.plate(q + s * 38 * e, n, u, (13, 20, 104), t); w.plate(q + u * 55 * e, n, s, (13, 20, 88), t)
            w.plate(q, n, u, (62, 8, 92), JADE); w.plate(q + n * 9, n, u, (9, 9, 92), t)
    w.part = "gable"
    for g in (0.55, 1.35, 2.2, 2.9):
        o = X * math.cos(g) + UP * math.sin(g); s = np.cross(Z, o)
        for e in (-1, 1):
            for z in (-90.0, 0.0, 90.0):
                w.plate(o * 560 + s * 46 * e + Z * z, W.unit(o + s * e * 1.1), Z, (126, 14, 86), RUBY)
        w.plate(o * 545 + Z * 128, Z, o, (92, 14, 70), W.BLUE); w.plate(o * 548 + Z * 140, Z, o, (34, 10, 44), GOLD)


def flight(w, pts, wide, t, rail):
    """low steps along a line of points: every tread is flat"""
    for i in range(len(pts) - 1):
        d = pts[i + 1] - pts[i]; f = d * np.array([1, 0, 1]); f = W.unit(f); s = np.cross(UP, f); c = (pts[i] + pts[i + 1]) / 2
        if not 545 < float(np.linalg.norm(c)) < 1080 or float(np.linalg.norm(d)) > 110:
            continue
        w.part = "low step"; w.plate(c, UP, s, (float(np.linalg.norm(d * np.array([1, 0, 1]))) * 0.97, 15, wide), t)
        if i % 2 == 0 and rail:
            w.part = "banister"
            for e in (-1, 1):
                w.plate(c + s * (wide / 2 - 8) * e + UP * 44, s, UP, (9, 9, 68), rail)
        if i % 2 == 0 and rail and i + 2 < len(pts) and float(np.linalg.norm(pts[i + 2] - pts[i])) < 200:
            d2 = W.unit(pts[i + 2] - pts[i]); L = float(np.linalg.norm(pts[i + 2] - pts[i]))
            for e in (-1, 1):
                w.plate(c + s * (wide / 2 - 8) * e + UP * 84 + d / 2, W.unit(np.cross(s, d2)), d2, (15, 10, L * 0.95), rail)


def stairs(w):
    run = []
    for q, (a, b) in enumerate((((800, -640, 330), (560, 420, 90)), ((-820, -330, 260), (-440, 690, 200)), ((850, 30, 200), (430, 800, 130)), ((-560, -660, -420), (520, 260, -800)), ((-860, 180, 40), (-560, 800, -60)))):
        a, b = np.array(a, float), np.array(b, float); m = int(np.linalg.norm(b - a) / 40); pts = [a + (b - a) * i / m for i in range(m + 1)]; flight(w, pts, 150, (GOLD, JADE, RUBY)[q % 3], (JADE, GOLD, GOLD)[q % 3]); run.append(pts)
    for q in range(3):
        a0 = 2.35 + 1.9 * q; pts = []
        for i in range(48):
            t = i / 47; a = a0 + 2.35 * t; R = 800 - 150 * t; y = -640 + 60 * q * 0 + (1290 * t if q % 2 == 0 else 1180 * (t if t < 0.42 else 0.42 + (0.42 - t) * 0.35 if t < 0.58 else t - 0.22)); pts.append(on_(a, y + 30 * (q % 3), R - 60 * (q % 2)))
        pts = [p for p in pts if not (math.sin(math.atan2(p[2], p[0])) > 0.86 and p[2] > 400 and p[1] < 480)]
        flight(w, pts, 120, (JADE, GOLD, RUBY)[q % 3], (GOLD, JADE, W.BLUE)[q % 3]); run.append(pts)
    for q, pts in enumerate(run):
        for i in (8, 24, 37):
            if i + 1 >= len(pts):
                continue
            c = pts[i] + UP * 12; f = W.unit((pts[i + 1] - pts[i]) * np.array([1, 0, 1]) * (1 if (q + i) % 2 else -1))
            if 620 < float(np.linalg.norm(c + UP * 120)) < 1000:
                w.part = "carpenter"; p, f, u, s = man(w, c, f, (W.BLUE, RUBY, JADE)[(q + i) % 3], 0.50, GOLD, ((0.6, 1.4), (0.8, -0.4)), JADE); w.part = "hammer"; h = p(66, 236, 34); w.plate(h + u * 24, f, u, (12, 12, 58), GOLD); w.plate(h + u * 68, u, f, (26, 20, 58), RUBY)


def walls(w):
    n = 44; w.part = "wall with too many doors"
    for k in range(n):
        a = math.tau * (k + 0.5) / n; o = on_(a, 0, 1)
        if math.sin(a) > 0.76:
            continue
        for j in range(12):
            th = -0.62 + 0.124 * j; R = 1088 * math.cos(th); y = 1088 * math.sin(th); w.part = "wall with too many doors"
            w.plate(on_(a, y, R), W.unit(o * math.cos(th) + UP * math.sin(th)), W.unit(UP * math.cos(th) - o * math.sin(th)), (math.tau * R / n * 0.96, 12, 128), W.BLUE)
            if (k * 5 + j * 3) % 13 == 0 and 0 < j < 10:
                nn = W.unit(o * math.cos(th) + UP * math.sin(th)); u = W.unit(UP - nn * nn[1]); s = np.cross(u, nn); c = nn * 1052; w.part = "door that opens on nothing"
                for e in (-1, 1):
                    w.plate(c + s * 48 * e, nn, u, (14, 28, 158), GOLD)
                w.plate(c + u * 84, nn, s, (16, 28, 112), GOLD)
                if (k + j) % 2:
                    w.plate(c, nn, u, (76, 14, 150), RUBY); w.plate(c - nn * 14 + s * 26, nn, u, (12, 12, 12), GOLD)
                else:
                    w.plate(c - nn * 48 + s * 58, s, u, (80, 12, 150), RUBY)
    w.part = "ceiling that they stop at"
    for i in range(-5, 6):
        for j in range(-5, 3):
            c = np.array([88.0 * i, 860.0, 88.0 * j])
            if 520 > math.hypot(c[0], c[2]) and (i + 2 * j) % 7:
                w.plate(c, UP, X, (82, 14, 82), JADE if (i + j) % 2 else W.BLUE)
    w.part = "floor board"
    for i in range(-8, 9):
        x = 94.0 * i; half = math.sqrt(max(0, 820 ** 2 - x * x)); m = max(1, int(2 * half / 200))
        for j in range(m):
            w.plate(np.array([x, FL - 14, -half + 2 * half * (j + 0.5) / m]), UP, Z, (88, 20, 2 * half / m * 0.96), W.BLUE)
    w.part = "window like a spider's web"
    c = np.array([0.0, 640.0, -560.0]); nn = W.unit(-c); s = X; u = np.cross(nn, s)
    for k in range(13):
        g = math.tau * k / 13; o = s * math.cos(g) + u * math.sin(g); w.plate(c + o * 96, nn, o, (8, 14, 170), GOLD)
        for R in (60, 116, 172):
            g2 = g + math.pi / 13; v = s * math.cos(g2) + u * math.sin(g2); w.plate(c + v * R * 0.95, nn, np.cross(nn, v), (9, 12, math.tau * R / 13 * 0.80), JADE)


def small_things(w):
    w.part = "lady with a tablecloth"
    c = np.array([-360.0, FL, 690.0]); f = W.unit(np.array([0.4, 0, 0.8])); s = np.cross(UP, f)
    for j in range(5):
        m = 10 - j
        for i in range(m):
            g = math.tau * i / m; o = on_(g, 0, 1); w.plate(c + UP * (24 + 44 * j) + o * (74 - 12 * j), W.unit(o + UP * 0.25), W.unit(UP - o * 0.25), (math.tau * (74 - 12 * j) / m * 0.9, 12, 41), RUBY)
    ball(w, c + UP * 258, 33, UP, GOLD, 19, 11); w.ring(c + UP * 288, UP, 32, 28, 12, 9, RUBY)
    w.rod([c + UP * 206 + s * 30, c + UP * 178 + s * 70 + f * 24], 18, 18, 26, RUBY, normal=f); w.rod([c + UP * 206 - s * 30, c + UP * 216 - s * 76 + f * 20], 18, 18, 26, RUBY, normal=f)
    w.rod([c + UP * 150 + s * 78 + f * 40, c + UP * 236 + s * 92 + f * 40], 24, 24, 44, W.BLUE, normal=f); q = c + UP * 236 - s * 92 + f * 22; w.plate(q, UP, X, (30, 44, 30), GOLD); w.plate(q + UP * 32, UP, X, (40, 12, 40), JADE)
    w.part = "pile of planks"
    for j in range(5):
        for i in range(3):
            w.plate(np.array([480.0 + 40 * i, FL + 8 + 20 * j, 600.0]) + (X * 0 if j % 2 else X * 8), UP, W.unit(Z + X * 0.05 * (j % 3)), (34, 14, 250 - 14 * j), GOLD)
    w.part = "wheelbarrow"
    c = np.array([650.0, FL, 380.0])
    for e in (-1, 1):
        w.plate(c + np.array([0, 74, 48.0 * e]), W.unit(Z * e - UP * 0.5), X, (66, 10, 150), JADE); w.plate(c + np.array([-120.0, 74, 42.0 * e]), UP, X, (12, 12, 110), GOLD); w.plate(c + np.array([-60.0, 24, 42.0 * e]), X, UP, (12, 12, 60), GOLD)
    w.plate(c + UP * 46, UP, X, (66, 10, 140), JADE); w.ring(c + np.array([112.0, 30, 0]), Z, 30, 18, 12, 9, RUBY)
    w.part = "cat who knows the way"
    c = np.array([-150.0, FL, 770.0])
    for i in range(5):
        w.plate(c + UP * (28 + 22 * i) + X * (6 - 3 * i), Z, UP, (58 - 6 * i, 46 - 4 * i, 21), JADE)
    ball(w, c + UP * 152, 29, UP, JADE, 17, 10)
    for e in (-1, 1):
        w.plate(c + UP * 186 + X * 16 * e, Z, W.unit(UP + X * 0.3 * e), (16, 9, 26), JADE); w.plate(c + UP * 156 + X * 11 * e + Z * 30, Z, UP, (9, 8, 13), GOLD)
    w.rod([c + UP * 18 - X * 34, c + UP * 24 - X * 84, c + UP * 74 - X * 104], 12, 12, 30, JADE, normal=Z)


def build(w):
    first_rooms(w)
    stairs(w)
    walls(w)
    small_things(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "shingles", "small window with a light on", "gable", "low step", "banister", "carpenter", "hammer", "wall with too many doors", "door that opens on nothing", "ceiling that they stop at", "floor board", "window like a spider\'s web", "lady with a tablecloth", "pile of planks", "wheelbarrow", "cat who knows the way")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "PuzzleBall", "membrane": "Stitches", "cytoplasm": ("Splinter", "clumps"), "sky": "Smoke"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.05},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Longhorn", "element": "Space", "count": 4},
]
HIVES = []
