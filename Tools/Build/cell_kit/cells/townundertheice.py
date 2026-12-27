"""A town under the ice in Greenland, in the winter of 1960, eight hundred miles from the North Pole."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "townundertheice"
SEED = 5272
NAME = "It Had a Barber and a Cinema and It Was Getting Smaller"
DESCRIPTION = "They said that it was for the weather. They dug long trenches in the ice, and put a lid on each one, and let it snow, and then there were streets. The main street was four football pitches long. There were two hundred men in it, and a barber, and a cinema, and a chapel, and a dog, and they had hot showers, because at the end of the street there was a small atomic power station that had come on a sledge in four hundred boxes. When they wanted a drink they melted a hole and drank snow that had come down when there were Romans. You could walk about in a shirt. Every day they went round with saws and shaved the walls. They had to, because ice is not a hard thing, it is a very slow thing, and it was closing. The men upstairs had a plan for two thousand miles of it, with six hundred rockets going round on a railway, and they had not told Denmark, whose ice it was. After six years they could not shut the doors any more. They took the power station and left the rest. It is all still in there. It is flatter. The core is the power station. The barber used to say that he and the ice were in the same line of work."
ORIGIN = {
    "maker": "four hundred boxes on a sledge and a plan that nobody mentioned",
    "today": "if the walls are nearer than they were yesterday then cut them back and do not think about it too much",
    "needs": "streets under the snow with ribs of steel over them like the inside of a whale, one above another, little red and gold huts in rows, men with saws shaving the walls, a barber with a pole and somebody in the chair, a cinema with everybody facing the same way, a tractor pulling sledges of boxes, a dog, a ladder up to a trapdoor, layers of old snow in the walls, a drill going down and down with a long stick of ice coming out of it, a big blue hollow with drinking water in, aerials sticking out of the top and nothing else up there at all, and in the middle a round power station with pipes",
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



FLOORS = (-560.0, -190.0, 180.0)
RAD = (790.0, 850.0, 830.0)


def station(w):
    w.part = "power station"
    coat(w, lambda x, y, d: RUBY if abs(y) < 0.10 else W.BLUE, 900, 488, size=(56, 16, 70), along=lambda d: np.cross(UP, d) + 1e-3 * X); w.part = "bolt"
    for y in (-0.17, 0.17):
        for i in range(30):
            a = math.tau * i / 30; d = on_(a, y, math.sqrt(1 - y * y)); w.plate(d * 520, d, UP, (24, 34, 24), GOLD)
    w.part = "round window with something bright in it"; F = np.array([0.0, 0.52, 0.854])
    for e in (-1, 0, 1):
        d = W.unit(np.array([0.50 * e, 0.42 + 0.10 * (e == 0), 0.80])); w.ring(d * 518, d, 86 if e == 0 else 60, 34, 32, 16 if e == 0 else 12, GOLD)
        for q in range(7):
            s = W.unit(np.cross(UP, d)); u = np.cross(d, s); g = q * 1.0472; r = 0 if q == 6 else (46 if e == 0 else 31); w.plate(d * 512 + (s * math.cos(g) + u * math.sin(g)) * r, d, u, (40 if e == 0 else 28, 18, 40 if e == 0 else 28), JADE)
    w.part = "pipe"
    for i, (a, T) in enumerate(((0.95, JADE), (0.62, GOLD), (2.19, GOLD), (2.52, JADE), (-0.2, JADE), (3.4, GOLD), (-1.2, JADE), (-2.0, GOLD))):
        o = on_(a, 0, 1); y = (-250, -330)[i % 2]; r = math.sqrt(500 ** 2 - y * y); P = [o * r + UP * y, o * (r + 90) + UP * (y - 10), o * (r + 130) + UP * (y - 90), o * (r + 130) + UP * -545]; w.rod(P, 34, 34, 46, T, normal=on_(a + 1.5708, 0, 1))
        for q in (0.25, 0.6):
            w.ring(P[2] * (1 - q) + P[3] * q, UP, 27, 15, 12, 9, RUBY)
    w.part = "somebody reading a dial"; man(w, np.array([-60.0, -556, 640.0]), -Z, JADE, 0.62, GOLD, ((0.6, 0.2), (0.3, -0.5)), RUBY)


def street(w, k):
    FL, R = FLOORS[k], RAD[k]; r = np.random.default_rng(k + 60); n = 38; half = 118
    lim = lambda y, q: q * q + y * y < 1140 ** 2
    for i in range(n):
        a = math.tau * (i + 0.5) / n; gap = math.sin(a) > (0.80 if k == 0 else 0.62); s = on_(a + 1.5708, 0, 1); L = math.tau * R / n
        if gap:
            continue
        w.part = "street"
        for q in range(-1, 2):
            w.plate(on_(a, FL - 8, R + 76 * q), UP, s, (73, 16, math.tau * (R + 76 * q) / n * 0.96), W.BLUE)
        w.part = "steel rib"; c = on_(a, FL, R)
        for q in range(9):
            g = math.pi * (q + 0.5) / 9; v = on_(a, 0, 1) * math.cos(g) * (half + 14) + UP * (math.sin(g) * 122 + 128)
            if g < 1.9 or k:
                p = c + v
                if lim(p[1], math.hypot(p[0], p[2])):
                    w.plate(p, W.unit(v - UP * 128), W.unit(-on_(a, 0, 1) * math.sin(g) + UP * math.cos(g)), (17, 15, 45), JADE if i % 4 else GOLD)
        w.part = "old snow"
        for j in range(3):
            y = FL + 28 + 60 * j; q = R + half + 16 + 7 * math.sin(i * 1.7 + j * 2)
            if lim(abs(y) + 32, q + 14):
                w.plate(on_(a, y, q), on_(a, 0.12 * math.sin(i + j), 1), s, (56, 24, math.tau * q / n * 0.95), RUBY if (j == 1 and k == 1 and i % 2) else W.BLUE)
    w.part = "hut"
    for i in range(0, n, 3):
        a = math.tau * (i + 1.0) / n
        if math.sin(a) > (0.70 if k == 0 else 0.52):
            continue
        c = on_(a, FL + 4, R + 46); o = -on_(a, 0, 1); s = on_(a + 1.5708, 0, 1); T, U = ((RUBY, GOLD), (GOLD, RUBY), (JADE, GOLD))[(i // 3 + k) % 3]
        for j in range(2):
            w.plate(c + o * 32 + UP * (30 + 54 * j) + s * 0, o, s, (52, 11, 128), T); w.part = "hut window"; w.plate(c + o * 49 + s * (-34 if j else 34) + UP * (62 if j else 36), o, UP, (28, 10, 34 if j else 62), U); w.part = "hut"
        for e in (-1, 1):
            w.plate(c + s * 64 * e + UP * 56, s, UP, (58, 11, 106), T); w.plate(c + o * 18 * e + UP * 122, W.unit(UP + o * 0.6 * e), s, (46, 10, 142), W.BLUE)
    w.part = "man shaving the wall"
    for i in range(5):
        a = (0.60, -0.15, -1.1, -2.0, 3.55)[i] + 0.33 * k
        if math.sin(a) > 0.6:
            continue
        o = on_(a, 0, 1); p = on_(a, FL + 4, R + 30); man(w, on_(a, FL + 4, R - 50), o if i % 2 else on_(a + 1.57, 0, 1), (JADE, RUBY, GOLD)[(i + k) % 3], 0.54, GOLD if (i + k) % 3 != 2 else JADE, ((0.7, 0.4), (0.8, 0.1)), W.BLUE)


def shops(w):
    FL = FLOORS[0]; w.part = "street"
    for i in range(-7, 8):
        for j in range(-7, 10):
            x, z = 100.0 * i + 50 * (j % 2), 100.0 * j; q = math.hypot(x, z)
            if q < 660 or (z > 560 and q < 960):
                w.plate(np.array([x, FL - 9, z]), UP, Z, (95, 16, 95), W.BLUE)
    w.part = "barber"; c = np.array([350.0, FL + 4, 640.0]); f = W.unit(np.array([-0.4, 0, 1.0])); s = np.cross(UP, f); w.plate(c + UP * 34, UP, f, (56, 40, 56), RUBY); w.plate(c - f * 30 + UP * 78, f, UP, (52, 11, 62), RUBY); man(w, c + UP * 30, f, W.BLUE, 0.58, GOLD, ((0.1, -0.7), (0.1, -0.7)), JADE); man(w, c - f * 74 + s * 26, f, W.BLUE, 0.80, GOLD, ((0.8, 0.5), (0.8, 0.4)), RUBY); w.part = "barber's pole"; q = c + s * 92
    for j in range(6):
        w.ring(q + UP * (18 + 30 * j), UP, 13, 28, 10, 8, RUBY if j % 2 else W.BLUE)
    ball(w, q + UP * 204, 18, UP, GOLD, 13, 9)
    w.part = "cinema"; c = np.array([-400.0, FL + 4, 600.0]); f = W.unit(np.array([-0.55, 0, -0.55])); s = np.cross(UP, f); z = c + f * 130
    for i in range(3):
        for j in range(2):
            w.plate(z + s * (-66 + 66 * i) + UP * (92 + 60 * j), f, s, (57, 11, 63), W.BLUE if (i, j) != (1, 1) else GOLD)
    for i in range(3):
        for j in range(3):
            p = c + s * (-56 + 56 * i) - f * (52 * j - 10); w.plate(p + UP * 26, UP, f, (36, 38, 34), RUBY); w.plate(p + UP * 66, f, UP, (32, 24, 44), JADE); ball(w, p + UP * 102, 16, UP, GOLD, 13, 8)
    w.part = "tractor pulling a sledge"; c = np.array([60.0, FL + 6, 800.0]); f = W.unit(np.array([-1.0, 0, 0.12])); s = np.cross(UP, f)
    for e in (-1, 1):
        for q in range(4):
            w.ring(c + f * (-42 + 28 * q) + s * 32 * e + UP * 17, s, 15, 11, 14, 8, W.BLUE)
        w.plate(c + s * 32 * e + UP * 37, UP, f, (17, 8, 112), JADE)
    w.plate(c + UP * 56, UP, f, (54, 28, 100), GOLD); w.plate(c - f * 24 + UP * 92, UP, f, (50, 40, 46), JADE); w.rod([c - f * 58 + UP * 30, c - f * 104 + UP * 20], 9, 9, 26, W.BLUE, normal=UP); g = c - f * 168
    for e in (-1, 1):
        w.rod([g + f * 72 + s * 26 * e + UP * 22, g + f * 52 + s * 26 * e + UP * 4, g - f * 66 + s * 26 * e + UP * 4], 9, 9, 40, RUBY, normal=s)
    for q in range(5):
        w.plate(g + f * (-44 + 32 * (q % 3) + 14 * (q // 3)) + UP * (32 + 34 * (q // 3)), UP, f, (54, 31, 29), GOLD if q % 2 else JADE)
    w.part = "dog"; c = np.array([190.0, FL + 6, 860.0]); f = W.unit(np.array([-0.7, 0, 0.5])); s = np.cross(UP, f); w.plate(c + UP * 34, UP, f, (24, 24, 54), RUBY); w.plate(c + f * 36 + UP * 56, f, UP, (24, 26, 25), RUBY); w.plate(c + f * 55 + UP * 51, UP, f, (13, 13, 18), GOLD)
    for e in (-1, 1):
        w.plate(c + f * 32 + s * 10 * e + UP * 75, f, UP, (9, 8, 15), RUBY)
        for x in (-20, 20):
            w.plate(c + f * x + s * 9 * e + UP * 11, f, UP, (9, 9, 22), RUBY)
    w.rod([c - f * 28 + UP * 44, c - f * 46 + UP * 66], 9, 9, 20, RUBY, normal=s)


def outside(w):
    r = np.random.default_rng(100); w.part = "top of the ice"
    for i in range(44):
        a = math.tau * (i + 0.5) / 44
        for q in range(2):
            R = 690 + 100 * q
            if math.sin(a) < 0.60:
                w.plate(on_(a, 500 + 9 * math.sin(3 * a + q), R), W.unit(UP + on_(a, 0, 0.06 * math.sin(i))), on_(a + 1.5708, 0, 1), (95, 22, math.tau * R / 44 * 0.96), W.BLUE)
    w.part = "aerial"
    for a in (0.35, -0.55, -1.4, -2.3, 2.85):
        c = on_(a, 515, 740); w.rod([c, c + UP * 230], 10, 10, 56, GOLD, normal=on_(a, 0, 1))
        for q in range(3):
            w.plate(c + UP * (110 + 46 * q), on_(a, 0, 1), on_(a + 1.5708, 0, 1), (8, 8, 92 - 22 * q), RUBY)
    w.part = "ladder up to a trapdoor"
    for a in (0.70, 2.44):
        for k in (0, 1):
            b = on_(a, FLOORS[k] + 6, RAD[k] - 95); t = on_(a, FLOORS[k + 1] - 20, RAD[k + 1] - 118); s = on_(a + 1.5708, 0, 1); n = W.unit(np.cross(s, t - b))
            for e in (-1, 1):
                w.rod([b + s * 22 * e, t + s * 22 * e], 10, 10, 56, GOLD, normal=n)
            for q in range(10):
                w.plate(b + (t - b) * (q + 0.5) / 10, n, s, (9, 9, 40), GOLD)
    w.part = "drinking water"
    for d in W.fibonacci(150):
        p = np.array([0.0, -760, -560]) + d * np.array([230.0, 150, 200])
        if d[1] < 0.1 and np.linalg.norm(p) < 1130:
            w.plate(p, d, np.cross(d, X), (50, 14, 60), JADE)
    w.part = "drill, and a long stick of ice"; c = np.array([-150.0, FLOORS[0], 760.0])
    for q in range(3):
        g = q * 2.0944 + 0.5; w.rod([c + on_(g, 0, 56), c + UP * 210], 11, 11, 46, RUBY, normal=on_(g, 0, 1))
    for q in range(8):
        y = 170 - 62 * q
        if np.linalg.norm(c + UP * y) < 1110:
            w.ring(c + UP * y, UP, 11, 58, 9, 7, W.BLUE if q % 2 else JADE)
    w.ring(c + UP * 214, UP, 19, 17, 10, 9, GOLD)


def build(w):
    station(w)
    shops(w)
    outside(w)
    for k in range(3):
        street(w, k)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "power station", "bolt", "round window with something bright in it", "pipe", "somebody reading a dial", "street", "steel rib", "old snow", "hut", "hut window", "man shaving the wall", "barber", "barber\'s pole", "cinema", "tractor pulling a sledge", "dog", "top of the ice", "aerial", "ladder up to a trapdoor", "drinking water", "drill, and a long stick of ice")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Armillary", "membrane": "Streetparty", "cytoplasm": ("Penguin", "layers"), "sky": "Snowmen"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "FrostFlower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.35},
]
FAUNA = [
    {"species": "YetiCrab", "element": "Mass", "count": 4},
    {"species": "Penguin", "element": "Time", "count": 3},
    {"species": "Comet", "element": "Charge", "count": 4},
    {"species": "Isopod", "element": "Space", "count": 2},
]
HIVES = []
