"""The top corner of Thuringia, at half past two in the morning in September 1979, from quite a long way up."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "whichsideisthis"
SEED = 5236
NAME = "They Bought All the Curtain Material in Three Towns"
DESCRIPTION = "There was a fence. It was a very long one, and it had not been put up to keep anybody out. Two families lived near it, and one of the fathers mended electric things, and the other one built walls, and they had both read the same page of a magazine about balloons. Nobody will sell you that much cloth without asking you what it is for. They said that it was for a camping club. After that they bought it a little at a time in all sorts of places, taffeta and sheets and whatever there was, so it is all different colours. They sewed it in the attic on a machine that was forty years old. The first balloon leaked. The second one came down two hundred yards too soon, and they had to walk home. This is the third one. It is as high as a church. Under it there is an iron plate about as big as a table, with four posts and a bit of washing line round it, and eight people sitting on it back to back, and four gas bottles in the middle. It took twenty eight minutes. They were a mile and a half up and it was very cold, and the lights came looking for them, and then the gas ran out. They came down in some blackberries. They did not know which side they were on. They walked until they saw a tractor, and it was a kind that you could only get on the other side. The core is the balloon."
ORIGIN = {
    "maker": "two mothers with a sewing machine",
    "today": "if nobody will sell you it then buy it in bits",
    "needs": "a patchwork balloon as high as a church made out of every colour of curtain, with the seams showing, a flame under it, eight people sitting back to back on an iron plate with a washing line round it, gas bottles, a suitcase, and far down below and all round them the country in the dark, small fields and woods and villages with a few lights on, and a fence that goes the whole way across from one side to the other with a bare strip next to it, towers, lights that point up and go looking, a tractor on the other side, stars, and a moon",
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




def balloon(w):
    w.part = "patch of curtain"; r = np.random.default_rng(79); n = 24
    for j in range(17):
        th = -1.12 + 0.158 * j
        for k in range(n):
            if j > 14 and k % 2:
                continue
            a = math.tau * (k + 0.5) / n; R = 520 - 14 * (k % 2); d = np.array([math.cos(a) * math.cos(th), math.sin(th), math.sin(a) * math.cos(th)]); q = int((k * 7 + (j // 3) * 5) % 11)
            t = (GOLD, RUBY, JADE, GOLD, RUBY, W.BLUE, JADE, GOLD, RUBY, JADE, RUBY)[q]
            w.plate(d * R, d, W.unit(np.cross(d, np.cross(UP, d)) + 1e-6), (max(26, math.tau * R * math.cos(th) / n * 0.93), 14, 80), t)
    w.part = "seam"
    for k in range(n):
        a = math.tau * k / n
        for j in range(13):
            th = -1.0 + 0.158 * j; d = np.array([math.cos(a) * math.cos(th), math.sin(th), math.sin(a) * math.cos(th)]); w.plate(d * 536, d, W.unit(np.cross(d, np.cross(UP, d))), (8, 8, 52), W.BLUE)
    w.part = "skirt of the balloon"
    for k in range(16):
        a = math.tau * k / 16; w.plate(on_(a, -536, 196), W.unit(on_(a, 0.25, 1)), W.unit(UP + on_(a, 0, 0.35)), (70, 12, 104), RUBY if k % 2 else GOLD)
    w.part = "flame"
    for k in range(10):
        a = math.tau * k / 10; e = 0.5 + 0.5 * (k % 2); w.plate(on_(a, -560 + 22 * e, 34 + 14 * (k % 2)), W.unit(on_(a, -0.1, 1)), W.unit(UP - on_(a, 0, 0.35)), (24, 14, 84 + 34 * e), GOLD)


def plate(w):
    w.part = "iron plate"; Y = -735.0; S = 150.0
    for i in range(-2, 3):
        w.plate(np.array([60.0 * i, Y, 0]), UP, Z, (56, 14, 300), JADE)
    w.part = "washing line"
    for a in (-1, 1):
        for b in (-1, 1):
            w.plate(np.array([S * a, Y + 58, S * b]), X, UP, (13, 13, 112), GOLD); w.rod([np.array([S * a, Y + 114, S * b]), np.array([175.0 * a / 1.2, -596, 175.0 * b / 1.2])], 7, 7, 48, W.BLUE, normal=X)
    for y in (Y + 44, Y + 88):
        for a in (-1, 1):
            w.rod([np.array([S * a, y, -S]), np.array([S * a, y, S])], 6, 6, 70, W.BLUE, normal=UP); w.rod([np.array([-S, y, S * a]), np.array([S, y, S * a])], 6, 6, 70, W.BLUE, normal=UP)
    w.part = "gas bottle"
    for i in range(4):
        c = np.array([26.0 * (1 if i % 2 else -1), Y + 42, 26.0 * (1 if i > 1 else -1)]); w.plate(c, X, UP, (34, 34, 66), RUBY); w.plate(c + UP * 40, X, UP, (13, 13, 14), GOLD)
    w.part = "somebody sitting with their back to the bottles"
    for i in range(8):
        g = math.tau * (i + 0.5) / 8; f = on_(g, 0, 1); s = np.cross(UP, f); k = (1.0, 0.72, 1.0, 0.6)[i % 4]; t = (RUBY, GOLD, JADE)[i % 3]; c = np.array([0, Y + 8, 0]) + f * 84; w.plate(c + UP * 32 * k, f, UP, (42 * k, 24, 52 * k), t); w.plate(c + UP * 74 * k, f, UP, (24 * k, 24, 24 * k), GOLD if t != GOLD else RUBY)
        for e in (-1, 1):
            w.plate(c + s * 11 * e + f * 32 + UP * 22 * k, UP, W.unit(f + UP * 0.35), (12, 13, 40), t)
    w.part = "suitcase"; w.plate(np.array([112.0, Y + 26, 118.0]), UP, X, (30, 34, 52), RUBY)


def globe(a, th, R=1120):
    return np.array([math.cos(a) * math.cos(th), math.sin(th), math.sin(a) * math.cos(th)]) * R


def country(w):
    r = np.random.default_rng(28); w.part = "field"
    for j in range(11):
        th = -1.45 + 0.098 * j; m = max(4, int(math.tau * 1130 * math.cos(th) / 112)); cr = [int(r.integers(0, 9)) for _ in range(m)]
        for k in range(m):
            a = math.tau * (k + 0.5) / m; p = globe(a, th, 1132)
            if abs(p[2] + 0.18 * p[0] - 120) < 60:
                continue
            d = W.unit(p); q = cr[(k // 2) % m]; w.plate(p, d, W.unit(np.cross(d, UP) + 1e-6), (103, 13, math.tau * 1130 * math.cos(th) / m * 0.94), JADE if q in (0, 3) else W.BLUE)
    w.part = "fence"
    P = []
    for i in range(-19, 20):
        x = 52.0 * i; z = 120 - 0.18 * x; y2 = 1105 ** 2 - x * x - z * z
        if y2 > 0 and math.sqrt(y2) > 540:
            P.append(np.array([x, -math.sqrt(y2), z]))
    for i, (a, b) in enumerate(zip(P, P[1:])):
        d = W.unit(b - a); L = float(np.linalg.norm(b - a)); n = -W.unit((a + b) / 2); s = np.cross(d, n); c = (a + b) / 2
        for h in (18, 40, 62):
            w.plate(c + n * h, s, d, (9, 9, L * 0.94), RUBY)
        w.plate(a + n * 40, s, n, (11, 11, 92), RUBY)
        w.plate(c - s * 46 * (1 if s[2] > 0 else -1) * -1 - n * 12, n, d, (74, 10, L * 0.95), GOLD if i % 2 else W.BLUE)
    w.part = "tower"
    for i in (3, 10, len(P) // 2 + 2, len(P) - 11, len(P) - 4):
        n = -W.unit(P[i]); c = P[i] - Z * 66
        for a in (-1, 1):
            for b in (-1, 1):
                w.plate(c + X * 20 * a + Z * 20 * b + n * 62, X, n, (9, 9, 120), JADE)
        w.plate(c + n * 146, n, X, (62, 44, 62), JADE); w.plate(c + n * 176, n, X, (78, 11, 78), RUBY)
    w.part = "light that goes looking"
    for i, to in ((3, (820.0, 420.0, -160.0)), (10, (560.0, -120.0, 620.0)), (len(P) - 11, (-610.0, -60.0, 560.0)), (len(P) - 4, (-860.0, 380.0, -120.0))):
        a = P[i] - Z * 66 - W.unit(P[i]) * 170; b = np.array(to); d = W.unit(b - a); L = float(np.linalg.norm(b - a)); e1 = W.unit(np.cross(d, Z)); e2 = np.cross(d, e1); m = int(L / 96)
        for k in range(m):
            f = (k + 0.5) / m; R = 10 + 40 * f
            for q in range(3):
                g = math.tau * q / 3; o = e1 * math.cos(g) + e2 * math.sin(g); p = a + d * L * f + o * R
                if 575 < float(np.linalg.norm(p)) < 1120:
                    w.plate(p, o, d, (7 + 9 * f, 6, 84), GOLD)
    w.part = "wood"
    for q in range(74):
        a = 2.39996 * q; g = (q % 7) * 0.9 + 0.13 * (q % 5); th = -1.18 + 0.09 * (q % 6) + 0.02 * (q % 4); p = globe(g + 0.05 * (q // 7), th, 1112)
        if abs(p[2] + 0.18 * p[0] - 120) < 120:
            continue
        n = -W.unit(p)
        for j in range(2):
            w.plate(p + n * (20 + 26 * j), n, W.unit(np.cross(n, X)), (44 - 18 * j, 22, 44 - 18 * j), JADE)
    w.part = "village with a few lights on"
    for q, (g, th) in enumerate(((0.75, -0.72), (2.2, -0.80), (-0.7, -0.74), (-2.3, -0.70), (1.5, -0.98))):
        for i in range(8):
            p = globe(g + 0.075 * (i % 4) - 0.1, th + 0.06 * (i // 4) + 0.012 * (i % 3), 1112); n = -W.unit(p); f = W.unit(np.cross(n, X)); w.plate(p + n * 18, n, f, (34, 32, 46), RUBY); w.plate(p + n * 42, n, f, (22, 12, 50), JADE)
            if (i + q) % 3 == 0:
                w.plate(p + n * 20 + np.cross(n, f) * 21, np.cross(n, f), n, (12, 7, 14), GOLD)
    w.part = "tractor on the other side"
    p = globe(1.05, -0.80, 1108); n = -W.unit(p); f = W.unit(np.cross(n, Z)); s = np.cross(n, f); w.plate(p + n * 40 + f * 16, n, f, (34, 34, 72), GOLD); w.plate(p + n * 72 - f * 22, n, f, (38, 40, 32), GOLD)
    for e in (-1, 1):
        w.ring(p + n * 34 - f * 24 + s * 32 * e, s, 25, 13, 15, 10, RUBY); w.ring(p + n * 24 + f * 40 + s * 28 * e, s, 14, 11, 10, 7, RUBY)


def night(w):
    w.part = "star"
    for k in range(46):
        g = 2.39996 * k; th = 0.10 + 1.1 * ((k * 11) % 46) / 46
        if math.sin(g) * math.cos(th) > 0.72:
            continue
        c = globe(g, th, 1120); d = W.unit(c); u = W.unit(np.cross(d, X)); v = np.cross(d, u)
        for e in (u, v):
            w.plate(c + d * (0 if e is u else 13), d, e, (9, 9, 46 + 20 * (k % 3)), GOLD if k % 4 else JADE)
    w.part = "moon"
    c = np.array([-620.0, 640.0, -520.0]); n = -W.unit(c); u = W.unit(UP - n * n[1]); s = np.cross(u, n)
    for i in range(13):
        g = -1.35 + 0.225 * i; h = math.cos(g / 1.35 * math.pi / 2); o = s * math.cos(g) + u * math.sin(g); w.plate(c + o * 110, n, W.unit(np.cross(n, o)), (14 + 50 * h, 22, 27), GOLD)


def build(w):
    balloon(w)
    plate(w)
    country(w)
    night(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "patch of curtain", "seam", "skirt of the balloon", "flame", "iron plate", "washing line", "gas bottle", "somebody sitting with their back to the bottles", "suitcase", "field", "fence", "tower", "light that goes looking", "wood", "village with a few lights on", "tractor on the other side", "star", "moon")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Kusudama", "membrane": "Constellation", "cytoplasm": ("Snowflake", "even"), "sky": "Starfield"}
FLORA = [
    {"species": "VeilLantern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.2},
    {"species": "GhostBells", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Hornet", "element": "Time", "count": 4},
    {"species": "Owl", "element": "Charge", "count": 4},
    {"species": "Nightjar", "element": "Space", "count": 4},
]
HIVES = []
