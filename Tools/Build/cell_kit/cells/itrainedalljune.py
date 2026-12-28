"""A house by the lake at Geneva, in the summer of 1816, but there was not one."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "itrainedalljune"
SEED = 5293
NAME = "It Rained All June and So She Wrote a Monster"
DESCRIPTION = "A mountain had blown up in Indonesia the year before, and nobody in Europe had heard about it. They only knew that there was something wrong with the sun. You could look straight at it. It was dull and red, and it had spots, and people counted the spots and thought that it was going out. It snowed in June. The corn did not grow, and the horses starved, and a man in Germany who had not got a horse any more put a saddle on a beam with two wheels under it, and pushed it along with his feet, and that is the first bicycle. And five people had taken a house by a lake for the boating. It thundered every night. They could not go out. They read each other ghost stories, and when they had read them all somebody said, we shall each write one. The others were quite famous, and they gave up. She was eighteen. She could not think of anything, and every morning they asked her, and she said no. Then one night she could not get to sleep, and she saw it, with her eyes shut, kneeling down beside a thing that it had put together, and the thing moved. The core is the sun. It was only the dust. The next summer was perfectly all right."
ORIGIN = {
    "maker": "a mountain that nobody had heard about",
    "today": "if you cannot go out then frighten each other",
    "needs": "a dull sun with dark spots and long bars of dust across it, a big house with its front off, on a hill beside a lake, five people round a table with one candle, a girl in bed with her eyes open, a tall man made out of pieces with stitches where they join, sitting up on a table with one hand in the air, forked lightning, rain in long straight lines, a lake with a boat tied up in it, snow on the vines, two horses with their ribs showing, a man running along on a beam with two wheels, a crowd on a wall who are counting the spots through dark glass, and a very long way off, behind everything, a mountain with its top gone",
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



FL = -540.0


def dull_sun(w):
    r = np.random.default_rng(1816); S = [(W.unit(np.array(d)), q) for d, q in (((0.35, 0.25, 0.9), 0.985), ((0.22, 0.10, 0.97), 0.994), ((-0.45, 0.42, 0.8), 0.988), ((-0.15, -0.35, 0.92), 0.991), ((-0.62, -0.1, 0.78), 0.994), ((0.7, -0.3, 0.6), 0.984), ((0.1, 0.62, 0.78), 0.992), ((0.95, 0.3, 0.1), 0.985), ((-0.95, 0.2, 0.0), 0.985), ((0.2, 0.2, -1.0), 0.98))]
    w.part = "dull sun"; coat(w, lambda x, y, d: W.BLUE if any(float(d @ s) > q for s, q in S) else RUBY if math.sin(4 * y + 2 * math.sin(3 * x)) > -0.5 else GOLD, 1050, 486, size=(48, 14, 66)); w.part = "dark spot"
    for s, q in S:
        v = W.unit(np.cross(s, UP)); u = np.cross(v, s); rr = 510 * math.acos(q)
        for i in range(max(7, int(rr / 5))):
            a = 2.39996 * i; p = rr * 0.92 * math.sqrt((i + 0.5) / max(7, int(rr / 5))); w.plate(s * 507 + v * p * math.cos(a) + u * p * math.sin(a), s, v * math.cos(a) + u * math.sin(a), (22, 13, 25), W.BLUE)
    w.part = "bar of dust"
    for k, (y, L, z) in enumerate(((235, 0.95, 0.0), (60, 1.25, 0.10), (-150, 1.05, -0.12), (380, 0.8, 0.05), (-20, 0.7, -0.35))):
        for v in range(2):
            R = math.sqrt(max(0, 575 ** 2 - y * y)) + 14 * v; m = int(2 * L * R / 62)
            for i in range(m):
                a = math.pi / 2 + z - L + 2 * L * (i + 0.5) / m; e = 1 - abs(2 * (i + 0.5) / m - 1) ** 3; w.plate(on_(a, y + 20 * v + 9 * math.sin(5 * a + k), R), on_(a, 0, 1), on_(a + 1.5708, 0, 1), (9 + 17 * e, 9, 60), JADE if k % 2 else W.BLUE)


def hillside(w):
    r = np.random.default_rng(6)
    for i in range(-10, 11):
        for j in range(-10, 11):
            x, z = 90.0 * i, 90.0 * j + 45 * (i % 2); q = math.hypot(x, z)
            if q > 895:
                continue
            lake = x < 40 and z > -300 or q < 330; w.part = "lake" if lake else "hillside"; y = FL - 40 + (7 * math.sin(0.03 * x + 0.02 * z) if lake else min(120, 0.24 * max(0, x - 40) + 30)); w.plate(np.array([x, y, z]), W.unit(UP + (0.10 * X * math.cos(0.03 * x) if lake else -0.2 * X)), Z, (87, 18, 87), W.BLUE if lake or r.random() < 0.75 else JADE)
            if not lake and (i + j) % 2 == 0 and z < 300:
                w.part = "vine with snow on it"; p = np.array([x, y + 12, z]); w.plate(p + UP * 26, X, UP, (9, 9, 52), RUBY); w.plate(p + UP * 44, UP, Z, (12, 9, 66), JADE); w.plate(p + UP * 55, UP, Z, (20, 9, 60), W.BLUE)


def house(w):
    """the house stands to the right of the way in with its front off; two floors"""
    c = np.array([-440.0, FL - 24, 560.0]); f = W.unit(np.array([0.62, 0, 0.78])); s = np.cross(UP, f); w.part = "house with its front off"
    for lv in range(3):
        for i in range(4):
            for j in range(2):
                w.plate(c + s * 84 * (i - 1.5) - f * (76 * j) + UP * (4 + 172 * lv), UP, f, (82, 13, 74), GOLD if lv < 2 else RUBY)
    for lv in range(2):
        for q in range(3):
            y = 34 + 54 * q + 172 * lv
            for i in range(4):
                w.plate(c + s * 84 * (i - 1.5) - f * 122 + UP * y, f, s, (51, 12, 81), W.BLUE if not (q == 1 and i % 3 == 0) else JADE)
            for e in (-1, 1):
                w.plate(c + s * 174 * e - f * 42 + UP * y, s, f, (51, 12, 150), W.BLUE)
    for e in (-1, 1):
        w.plate(c - f * 42 + s * 86 * e + UP * 398, W.unit(UP + s * 0.55 * e), f, (196, 12, 176), RUBY)
    w.part = "table with one candle"; t = c - f * 30 - s * 20 + UP * 14; w.plate(t + UP * 48, UP, s, (64, 9, 120), RUBY); w.plate(t + UP * 22, UP, s, (26, 42, 26), RUBY); w.plate(t + UP * 66, f, UP, (8, 8, 26), W.BLUE); w.plate(t + UP * 88, f, UP, (9, 8, 17), GOLD); w.part = "somebody telling a ghost story"
    for i, (x, z) in enumerate(((-92, 0), (-52, -52), (4, -56), (56, -50), (96, 0))):
        p = t + s * x + f * z; T = (JADE, RUBY, JADE, GOLD, RUBY)[i]; w.plate(p + UP * 56, f, UP, (34, 24, 58), T); w.plate(p + UP * 100, f, UP, (24, 23, 26), GOLD if T != GOLD else JADE); w.plate(p + UP * 117, UP, f, (28, 10, 28), RUBY if T != RUBY else W.BLUE)
    w.part = "girl in bed with her eyes open"; b = c + s * 88 - f * 46 + UP * 186; w.plate(b + UP * 18, UP, f, (72, 26, 130), JADE); w.plate(b - f * 48 + UP * 38, W.unit(UP + f * 0.5), s, (28, 14, 60), W.BLUE); w.plate(b - f * 40 + UP * 58, W.unit(f + UP), UP, (26, 24, 27), GOLD)
    for e in (-1, 1):
        w.plate(b - f * 26 + UP * 70 + s * 6 * e, W.unit(f + UP), s, (8, 7, 8), W.BLUE)



def monster(w):
    """a tall man made of pieces, sitting up on a table"""
    c = np.array([330.0, FL + 60, 640.0]); f = W.unit(np.array([-0.75, 0, 0.6])); s = np.cross(UP, f); w.part = "table"
    for q in range(3):
        w.plate(c + f * (-86 + 86 * q) + UP * 52, UP, s, (83, 13, 118), GOLD)
    for x in (-108, 108):
        for e in (-1, 1):
            w.plate(c + f * x + s * 44 * e + UP * 10, f, UP, (13, 13, 72), GOLD)
    w.part = "tall man made out of pieces"; b = c - f * 30 + UP * 62; k = W.unit(UP - f * 0.12)
    for q, (T, wd) in enumerate(((JADE, 74), (W.BLUE, 86), (JADE, 104))):
        for e in (-1, 1):
            w.plate(b + k * (24 + 42 * q) + s * wd * 0.25 * e, W.unit(np.cross(s, k)), k, (wd * 0.48, 42, 39), T if e > 0 else (W.BLUE if T == JADE else JADE))
    h = b + k * 168; w.plate(h, W.unit(np.cross(s, k)), k, (54, 48, 40), JADE); w.plate(h + k * 38, W.unit(np.cross(s, k)), k, (62, 52, 30), W.BLUE); w.plate(h + k * 60, k, f, (66, 12, 56), RUBY)
    for e in (-1, 1):
        w.plate(h + k * 14 + f * 29 + s * 13 * e, f, s, (9, 7, 13), GOLD); w.ring(h - k * 14 + s * 36 * e, s, 8, 18, 7, 7, RUBY); L = [b + s * 26 * e + UP * 16 + f * 20, b + s * 30 * e + UP * 20 + f * 104, b + s * 32 * e + UP * 14 + f * 150]; w.rod(L, 34, 32, 44, W.BLUE if e > 0 else JADE, normal=UP); w.plate(L[-1] + UP * 14 + f * 12, f, UP, (32, 22, 46), RUBY)
    A = b + k * 128 + s * 58; w.rod([A, A + s * 34 + f * 34 + UP * 22, A + s * 36 + f * 66 + UP * 96], 28, 26, 36, JADE, normal=f); w.plate(A + s * 36 + f * 72 + UP * 124, f, UP, (34, 15, 38), W.BLUE); A = b + k * 128 - s * 58; w.rod([A, A - s * 20 - f * 14 - UP * 66, A - s * 8 + f * 16 - UP * 112], 28, 26, 36, W.BLUE, normal=f); w.part = "stitch"
    for q in range(3):
        for z in (-1, 0, 1):
            w.plate(b + k * (45 + 42 * q) + s * 26 * z + f * 25, W.unit(np.cross(s, k)), k, (7, 9, 24), RUBY)
    for z in range(4):
        w.plate(h + k * 22 + f * 30 + s * (13 * z - 20), W.unit(np.cross(s, k)), k, (6, 8, 20), RUBY)
    w.part = "somebody kneeling down beside it"; p = c + np.array([-120.0, -22, 96]); g = b - p; g = W.unit(g * np.array([1, 0, 1])); w.plate(p + UP * 64, g, UP, (40, 26, 58), RUBY); w.plate(p + UP * 110, g, UP, (26, 25, 28), GOLD); w.plate(p + UP * 22 - g * 14, UP, g, (38, 22, 66), RUBY); w.rod([p + UP * 82 + g * 14, p + UP * 96 + g * 58], 12, 12, 28, GOLD, normal=UP)


def weather(w):
    r = np.random.default_rng(18); w.part = "forked lightning"
    for x0, z0, e in ((-560.0, 330.0, 1), (560.0, 250.0, -1), (300.0, -620.0, 1)):
        P = [np.array([x0, 640.0, z0])]
        for q in range(12):
            P.append(P[-1] + np.array([e * (46 if q % 2 else -34) + r.uniform(-9, 9), -66, r.uniform(-12, 12)]))
        w.rod(P, 17, 13, 40, GOLD, normal=Z); w.rod([P[5], P[5] + np.array([-60.0 * e, -70, 10]), P[5] + np.array([-74.0 * e, -150, 16])], 12, 10, 36, GOLD, normal=Z)
    w.part = "rain"
    for i in range(230):
        a = r.uniform(0, math.tau); q = r.uniform(620, 860); y = r.uniform(-380, 560)
        if q * q + y * y > 1050 ** 2 or (math.sin(a) > 0.80 and abs(y) < 420):
            continue
        w.plate(on_(a, y, q), on_(a, 0, 1), W.unit(UP + 0.12 * X), (5, 5, 74), W.BLUE if i % 5 else JADE)


def others(w):
    w.part = "boat tied up"; c = np.array([-110.0, FL - 14, 720.0])
    for q in range(5):
        b = (0.5, 0.9, 1, 0.9, 0.4)[q]
        for e in (-1, 1):
            w.plate(c + X * 34 * (q - 2) + Z * 25 * b * e + UP * 12, W.unit(Z * e - UP * 0.4), X, (28, 9, 33), RUBY)
        w.plate(c + X * 34 * (q - 2), UP, X, (44 * b, 8, 33), GOLD)
    w.rod([c + X * 80 + UP * 18, c + X * 130 + UP * 6, c + X * 172 + UP * 26], 6, 6, 30, W.BLUE, normal=Z)
    w.part = "man running along on a beam with two wheels"; a = 0.30; f = on_(a + 1.5708, 0, 1); s = -on_(a, 0, 1); c = on_(a, FL + 100, 760)
    for x in (-62, 62):
        w.ring(c + f * x + UP * 36, s, 33, 11, 9, 13, GOLD); w.plate(c + f * x + UP * 36, s, UP, (8, 8, 58), GOLD)
    w.plate(c + UP * 78, UP, f, (17, 13, 150), RUBY); w.plate(c + UP * 92 - f * 8, UP, f, (22, 11, 44), JADE); w.rod([c + f * 58 + UP * 84, c + f * 48 + UP * 116], 9, 9, 24, RUBY, normal=s); b = c + UP * 128; w.plate(b, W.unit(f + UP * 0.1), UP, (36, 25, 58), JADE); w.plate(b + UP * 46 + f * 6, f, UP, (25, 24, 27), GOLD); w.ring(b + UP * 72 + f * 6, UP, 14, 28, 9, 8, W.BLUE)
    for e, l in ((-1, -50), (1, 50)):
        w.rod([b - UP * 30 + s * 14 * e, b - UP * 66 + s * 18 * e + f * l * 0.7, b - UP * 118 + s * 18 * e + f * l * 1.1], 14, 14, 32, W.BLUE, normal=s)
    w.part = "horse with its ribs showing"
    for a in (-0.42, -0.70):
        o = on_(a, 0, 1); f = on_(a + 1.5708, 0, 1); c = on_(a, FL + 100, 720); k = 0.9; w.plate(c + UP * 118 * k, UP, f, (22, 13, 122 * k), W.BLUE)
        for q in range(6):
            w.ring(c + (f * (-46 + 17 * q) + UP * 92) * k, f, 24 * k, 7, 7, 9, W.BLUE)
        w.rod([c + (f * 58 + UP * 112) * k, c + (f * 92 + UP * 92) * k, c + (f * 116 + UP * 58) * k], 21, 17, 30, RUBY, normal=o)
        for x in (-50, 52):
            for e in (-1, 1):
                w.rod([c + (f * x + o * 15 * e + UP * 70) * k, c + (f * (x + 5) + o * 15 * e) * k], 10, 10, 34, RUBY, normal=f)
    w.part = "crowd counting the spots"; a0 = math.pi - 0.02
    for q in range(3):
        w.plate(on_(a0, FL + 12 + 30 * q, 790), on_(a0, 0, 1), on_(a0 + 1.5708, 0, 1), (28, 60, 420), GOLD if q % 2 else W.BLUE)
    for i in range(7):
        a = a0 - 0.23 + 0.077 * i; man(w, on_(a, FL + 90, 786), -on_(a, 0, 1), (JADE, RUBY, GOLD)[i % 3], 0.6, GOLD if i % 3 != 2 else JADE, ((0.55, 1.0), (0.2, -0.6)), W.BLUE); w.part = "crowd counting the spots"
    w.part = "mountain with its top gone"; c = np.array([60.0, FL - 30, -760.0])
    for q in range(7):
        R = 220 - 24 * q; m = int(R / 9)
        for i in range(m):
            a = math.tau * i / m; p = c + UP * (24 + 46 * q) + on_(a, 0, R)
            if np.linalg.norm(p) < 1090:
                w.plate(p, W.unit(on_(a, 0.55, 1)), on_(a + 1.5708, 0, 1), (54, 17, math.tau * R / m * 0.97), RUBY if q > 4 else W.BLUE)


def build(w):
    dull_sun(w)
    house(w)
    monster(w)
    others(w)
    hillside(w)
    weather(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "dull sun", "dark spot", "bar of dust", "lake", "hillside", "vine with snow on it", "house with its front off", "table with one candle", "somebody telling a ghost story", "girl in bed with her eyes open", "table", "tall man made out of pieces", "stitch", "somebody kneeling down beside it", "forked lightning", "rain", "boat tied up", "man running along on a beam with two wheels", "horse with its ribs showing", "crowd counting the spots", "mountain with its top gone")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Druse", "membrane": "Swans", "cytoplasm": ("Bookshop", "layers"), "sky": "Whichnumber"}
FLORA = [
    {"species": "InkCap", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.49},
    {"species": "Willow", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "GhostOrchid", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Gorgon", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Crane", "element": "Charge", "count": 4},
    {"species": "Swan", "element": "Space", "count": 4},
]
HIVES = []
