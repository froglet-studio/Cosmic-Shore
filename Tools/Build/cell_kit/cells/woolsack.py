"""A steep street in Tetbury, in Gloucestershire, on the last Monday in May."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "woolsack"
SEED = 5387
NAME = "The Sheep Are Not Carrying Anything"
DESCRIPTION = "There is a hill in the middle of the town with a pub at the top and a pub at the bottom. Three hundred years ago the young men who drove the sheep used to show off to the girls by running up it with a sack of wool. They still do it, and there are rules now. The sack weighs sixty pounds and the hill goes up one foot in every four, and there is a corner in it. You put the sack across the back of your neck and you do not look up. After about ten yards everybody finds out something about their legs. If you fall over you get up with the same sack. Teams are allowed. Teachers have a go. The sheep stand in a pen at the side with a good view, and it used to be theirs. The core is the sack. It is a lot heavier than it looks, and it is warm."
ORIGIN = {
    "maker": "some young men and a hill",
    "today": "do not look up",
    "needs": "a sack of wool as big as a church with the wool coming out at the top, a runner underneath it with red cheeks and his eyes shut, a street of cobbles going up between stone houses, a pub at the top and a pub at the bottom with a sign outside each, other people running with sacks, one who has fallen over with his feet in the air, sheep in a pen with no wool on, one ram who is laughing, a judge with a stopwatch, people hanging out of the windows, a girl who is not impressed, a nurse with a bucket and a sponge, bunting from side to side, a church with a thin spire, a dog running up for nothing, tufts of wool in the air, and swallows",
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



FL = -590.0


def folk(w, c, fwd, coat_, k=1.0, *a, **b):
    """Somebody of ordinary height, a hundred and thirty tall, beside the things of these scenes."""
    return man(w, c, fwd, coat_, 0.44 * k, *a, **b)

def leafy(w, c, r, n, T, k=1.0, every=0, U=GOLD):
    """A round bush of leaves: n leaves, each tipped its own way, and one in every so many in another team."""
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n; m = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([m * math.cos(t), y, m * math.sin(t)]); w.plate(c + d * r, W.unit(d + 0.25 * np.array([math.sin(3 * i), math.cos(5 * i), math.sin(7 * i)])), W.unit(np.cross(d, UP) + 0.01 * X), (24 * k, 8 * k, 34 * k), U if every and i % every == every - 1 else T)
def orb(w, c, R, n, T, thick=12, k=1.0):
    for i in range(n):
        v = 1 - 2 * (i + 0.5) / n; m = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([m * math.cos(a), v, m * math.sin(a)]); size = np.asarray(R, float).max() * 3.1 / math.sqrt(n) * k; w.plate(c + d * R, d, W.unit(np.cross(d, UP) + 0.01 * X), (size, thick, size), T)


def road(x, z):
    """The height of the street, which goes up away from you."""
    return -745.0 - 0.17 * z


SLOPE = W.unit(np.array([0.0, 1.0, 0.17]))


def sack(w):
    """The core is a full sack: cloth in upright strips, pulled in by two ropes, sewn down the front, wool out of the top."""
    for k in range(-8, 7):
        lat = k * 0.155; R = math.cos(lat); n = max(6, int(math.tau * R * 490 / 80)); y = math.sin(lat)
        for q in range(n):
            a = math.tau * (q + 0.5 * (k % 2)) / n; d = np.array([R * math.cos(a), y, R * math.sin(a)]); w.part = "sack"; patch = k in (-2, -1, 0) and 2.0 < a < 2.55; rope = k in (-4, 3); w.plate(d * (484 + 10 * (1 - rope) * abs(math.sin(5 * a))), d, W.unit(np.cross(UP, d)), (72, 16, math.tau * R * 490 / n - 5), JADE if patch else W.BLUE)
    w.part = "rope round the sack"
    for lat in (-0.62, 0.46):
        for q in range(46):
            a = math.tau * q / 46; d = np.array([math.cos(lat) * math.cos(a), math.sin(lat), math.cos(lat) * math.sin(a)]); w.plate(d * 516, d, W.unit(np.cross(UP, d) + UP * 0.5), (26, 28, 58), RUBY)
    w.part = "stitch down the front"
    for q in range(11):
        lat = -0.95 + 0.17 * q; d = np.array([-0.10, math.sin(lat), math.cos(lat)]); d = W.unit(d)
        if abs(lat + 0.62) > 0.1 and abs(lat - 0.46) > 0.1:
            w.plate(d * 526, d, W.unit(X + UP * 0.35 * (-1) ** q), (24, 22, 118), RUBY)
    w.part = "number on the sack"; d = W.unit(np.array([0.44, 0.0, 0.90])); s = W.unit(np.cross(UP, d)); u = np.cross(d, s); c = d * 512
    for i in range(-2, 3):
        w.plate(c + u * 42 * i, d, s, (39, 13, 214), GOLD)
    for x in (-42.0, 42.0):
        if x < 0:
            for q in range(12):
                b = math.tau * q / 12; w.plate(c + s * (x + 24 * math.cos(b)) + u * 54 * math.sin(b) + d * 14, d, W.unit(-s * 24 * math.sin(b) + u * 54 * math.cos(b)), (16, 14, 25), RUBY)
        else:
            for q in range(10):
                b = math.tau * q / 10; w.plate(c + s * (x + 26 * math.cos(b)) + u * (-26 + 28 * math.sin(b)) + d * 14, d, -s * math.sin(b) + u * math.cos(b), (16, 14, 18), RUBY)
            w.plate(c + s * (x + 20) + u * 34 + d * 14, d, W.unit(u - s * 0.25), (18, 14, 62), RUBY)
    w.part = "wool out of the top"; r = np.random.default_rng(14)
    for m in range(19):
        a = 2.399963 * m; q = 0.16 + 0.52 * math.sqrt((m + 0.5) / 19); c = np.array([q * math.cos(a), math.sqrt(1 - q * q), q * math.sin(a)]) * (560 + 26 * (m % 3)); R = 92 + 10 * (m % 4)
        for i in range(24):
            v = 1 - 2 * (i + 0.5) / 24; k = math.sqrt(1 - v * v); b = 2.399963 * i + m; d = np.array([k * math.cos(b), v, k * math.sin(b)]); p = c + d * R
            if np.linalg.norm(p) > 540:
                w.plate(p, d, W.unit(np.cross(d, UP) + 0.5 * r.normal(size=3)), (27, 17, 58), W.BLUE if (i + m) % 4 else JADE)


def runner(w):
    c = np.array([0.0, -528.0, 520.0]); F = W.unit(np.array([0, 0.62, 0.80])); V = np.cross(F, X); at_ = lambda x, y, h: c + X * x + V * y + F * h
    for i in range(150):
        v = 1 - 2 * (i + 0.5) / 150; m = math.sqrt(1 - v * v); a = 2.399963 * i; d = X * m * math.cos(a) + V * v + F * m * math.sin(a); w.part = "hair of the runner" if v > 0.60 or (d @ F) < -0.1 else "face of the runner"; w.plate(c + X * (d @ X) * 186 + V * (d @ V) * 146 + F * (d @ F) * 112, d, W.unit(np.cross(d, V) + 0.01 * X), (44, 14, 44), RUBY if w.part[0] == "h" else GOLD)
    w.part = "red cheek"
    for e in (-1, 1):
        w.ring(at_(112 * e, -34, 104), W.unit(F + X * 0.6 * e), 34, 26, 30, 10, RUBY); w.plate(at_(112 * e, -34, 112), W.unit(F + X * 0.6 * e), V, (34, 24, 34), RUBY)
    w.part = "eye squeezed shut"
    for e in (-1, 1):
        for k in (-1, 1):
            w.plate(at_(72 * e, 38 + 17 * k, 126), F, W.unit(X * e + V * 0.45 * k), (17, 22, 74), W.BLUE)
    w.part = "teeth of the runner"
    for q in range(-2, 3):
        for k in (0, 1):
            w.plate(at_(27 * q, -52 - 28 * k, 130), F, V, (24, 20, 25), W.BLUE)
    for e in (-1, 1):
        w.plate(at_(0, -66 + 38 * e, 128), F, X, (14, 26, 154), RUBY); w.plate(at_(77 * e, -66, 126), F, V, (14, 26, 60), RUBY)
    w.part = "drop of sweat"
    for q in range(8):
        a = 0.1 + 0.42 * q; w.plate(at_(math.cos(a) * 244, math.sin(a) * 180, 40), F, X * math.cos(a) + V * math.sin(a), (21, 15, 46), JADE)
    w.part = "arm of the runner"
    for e in (-1, 1):
        w.rod([np.array([150.0 * e, -640, 330]), np.array([400.0 * e, -640, 300]), np.array([560.0 * e, -440, 290]), np.array([512.0 * e, -210, 260])], 96, 84, 70, RUBY, normal=Z, taper=lambda t: 1 - 0.3 * t); w.part = "hand of the runner"
        for q in range(5):
            b = -0.55 + 0.52 * q; g = W.unit(np.array([-0.30 * e, math.cos(b), math.sin(b)])); o = np.array([535.0 * e, -190, 270]); w.plate(o + g * 92, W.unit(X * e), g, (32, 30, 92), GOLD)
        w.part = "arm of the runner"
    w.part = "shirt of the runner"
    for k in range(4):
        w.ring(np.array([0, -640.0 - 46 * k, 330 - 26 * k]), W.unit(UP + Z * 0.5), 158 - 10 * k, 43, 30, 18, RUBY if k % 2 else W.BLUE)
    w.part = "leg of the runner"; w.rod([np.array([80.0, -780, 260]), np.array([150.0, -700, 450]), np.array([140.0, road(0, 460) + 26, 430])], 84, 78, 60, GOLD, normal=X); w.rod([np.array([-80.0, -780, 220]), np.array([-130.0, -745, 60]), np.array([-140.0, -690, -90])], 84, 78, 60, GOLD, normal=X); w.part = "boot of the runner"; w.plate(np.array([140.0, road(0, 480) + 24, 480]), SLOPE, W.unit(np.array([0, -0.17, 1.0])), (84, 46, 150), RUBY)


def street(w):
    w.part = "cobble"; r = np.random.default_rng(3)
    for i in range(-4, 5):
        for j in range(-11, 12):
            x, z = 96.0 * i, 72.0 * j + 36 * (i % 2); p = np.array([x, road(x, z) - 9 - 0.00009 * x * x, z])
            if np.linalg.norm(p) < 1105:
                w.plate(p, SLOPE, X, (66, 16, 90), W.BLUE if r.uniform() < 0.8 else GOLD)
    for e in (-1, 1):
        for j in range(6):
            z = 470.0 - 186 * j; x = 520.0 * e; y = road(x, z); h = 3 + (j * 3 + (e > 0)) % 2; f = np.array([-1.0 * e, 0, 0.28]); f = W.unit(f); s = np.cross(UP, f); T = (GOLD, W.BLUE, JADE)[(j + (e > 0)) % 3]; w.part = "stone house"; pub = (e > 0 and j == 0) or (e < 0 and j == 5)
            for k in range(h):
                for m in (-1, 0, 1):
                    q = np.array([x, y + 38 + 74 * k, z]) + s * 58 * m
                    if np.linalg.norm(q) > 1100:
                        continue
                    if m and k:
                        w.part = "window with somebody in it"; w.plate(q - f * 6, f, UP, (40, 8, 58), RUBY if T != RUBY else GOLD); w.plate(q - UP * 32 + f * 8, UP, s, (24, 9, 54), W.BLUE if T != W.BLUE else GOLD)
                        if (j + m + k) % 3 == 0:
                            w.plate(q + f * 15 + UP * 2, f, UP, (25, 24, 27), GOLD if T != GOLD else JADE); w.plate(q + f * 20 - UP * 19 + s * 14, f, W.unit(s + UP * 0.8), (9, 9, 36), GOLD if T != GOLD else JADE)
                        w.part = "stone house"
                    elif k == 0 and m == 0:
                        w.part = "front door"; w.plate(q - f * 4, f, UP, (50, 10, 72), RUBY); w.part = "stone house"
                    else:
                        w.plate(q, f, UP, (54, 26, 70), T)
            w.part = "roof of a house"; top = np.array([x, y + 74 * h, z])
            for m in range(3):
                for n in (-1, 1):
                    q = top + s * n * (74 - 30 * m) + UP * (17 + 30 * m)
                    if np.linalg.norm(q) < 1095:
                        w.plate(q, W.unit(UP + s * n), f, (42, 14, 74), RUBY)
            if pub:
                w.part = "sign of the pub"; q = np.array([x, y + 74 * 2, z]) + f * 78; w.plate(q + UP * 44 - f * 30, UP, f, (9, 9, 92), W.BLUE); w.plate(q, W.unit(Z), UP, (66, 9, 74), GOLD); w.plate(q + Z * 9, Z, UP, (31, 9, 42), RUBY)
    w.part = "bunting"
    for j, z in enumerate((430.0, 60.0, -330.0)):
        for q in range(17):
            t = (q + 0.5) / 17; x = -500 + 1000 * t; y = road(0, z) + 330 - 96 * math.sin(math.pi * t); p = np.array([x, y, z + 40])
            if np.linalg.norm(p) > 590 and not (abs(x) < 330 and y > -640 and z > 0):
                w.plate(p, Z, X, (6, 6, 56), W.BLUE); w.plate(p - UP * 21, Z, UP, (31, 6, 34), (RUBY, GOLD, JADE)[q % 3])


def racer(w, x, z, k, T, lean=0.0):
    c = np.array([x, road(x, z), z]); w.part = "somebody else running"; folk(w, c, W.unit(np.array([0.1 * x / 300, 0, 1.0])), T, k, GOLD, ((0.5, 1.2), (0.5, 1.2)), GOLD); w.part = "sack somebody else has got"; o = c + UP * 168 * k; orb(w, o, np.array([80, 44, 46]) * k, 22, W.BLUE, 11, 0.72); w.plate(o + Z * 40 * k, Z, UP, (12, 9, 66 * k), RUBY)
    for e in (-1, 1):
        w.ring(o + X * 70 * k * e, X, 17 * k, 9, 8, 7, RUBY)


def shorn(w, c, g, k, ram=False):
    s = np.cross(UP, g); w.part = "ram who is laughing" if ram else "sheep with no wool on"; T = JADE if ram else GOLD
    w.plate(c + UP * 52 * k, UP, g, (36 * k, 34 * k, 84 * k), T); w.plate(c + g * 52 * k + UP * 78 * k, W.unit(UP + g * 0.4), W.unit(g - UP * 0.4), (26 * k, 27 * k, 48 * k), T)
    for e in (-1, 1):
        w.plate(c + g * 36 * k + UP * 88 * k + s * 24 * e * k, UP, W.unit(s * e - UP * 0.3), (12 * k, 7 * k, 28 * k), T)
        for m in (-1, 1):
            w.plate(c + g * 30 * m * k + s * 12 * e * k + UP * 17 * k, g, UP, (9 * k, 9 * k, 33 * k), T)
        w.plate(c + g * 60 * k + UP * 88 * k + s * 14 * e * k, s, g, (8 * k, 5 * k, 8 * k), RUBY)
        if ram:
            w.ring(c + g * 30 * k + UP * 98 * k + s * 32 * e * k, s, 24 * k, 15 * k, 10 * k, 9, GOLD)
    if ram:
        w.plate(c + g * 74 * k + UP * 56 * k, W.unit(UP + g * 0.4), g, (17 * k, 9 * k, 22 * k), RUBY)


def others(w):
    racer(w, -330, 330, 1.05, RUBY); racer(w, 330, 200, 1.0, JADE); racer(w, -300, -60, 0.95, RUBY); racer(w, 290, -260, 0.95, JADE); w.part = "one who has fallen over"; c = np.array([-300.0, road(0, 560) + 24, 560.0]); w.plate(c, UP, X, (44, 40, 92), JADE); w.plate(c + X * 70 + UP * 6, UP, X, (36, 36, 38), GOLD)
    for e in (-1, 1):
        w.rod([c - X * 40 + Z * 15 * e, c - X * 74 + Z * 26 * e + UP * 88], 19, 19, 44, W.BLUE, normal=Z); w.plate(c - X * 84 + Z * 27 * e + UP * 102, UP, X, (24, 21, 46), RUBY)
    w.part = "sack somebody else has got"; orb(w, c + np.array([150.0, 26, 10]), np.array([80, 44, 46]), 22, W.BLUE, 11, 0.72)
    w.part = "pen for the sheep"; o = np.array([330.0, road(0, 560), 560.0])
    for q in range(5):
        for e in (0, 1):
            w.plate(o + np.array([-110.0 + 55 * q, 34, 84 * e - 30]), Z, UP, (11, 11, 74), W.BLUE)
    for y in (26, 56):
        for e in (0, 1):
            w.plate(o + np.array([0, y, 84.0 * e - 30 + 8]), Z, X, (11, 7, 246), W.BLUE)
    for q in range(3):
        shorn(w, o + np.array([-70.0 + 72 * q, 0, 12]), W.unit(np.array([-0.4 + 0.3 * q, 0, 1.0])), 0.84, q == 1)
    w.part = "judge with a stopwatch"; c = np.array([190.0, road(0, 640), 640.0]); folk(w, c, W.unit(np.array([-0.4, 0, -0.8])), RUBY, 1.0, RUBY, ((0.8, 0.8), (0.3, 0.1)), W.BLUE); w.ring(c + np.array([-20.0, 118, -46]), Z, 17, 9, 11, 9, GOLD); w.part = "girl who is not impressed"; c = np.array([-170.0, road(0, 650), 650.0]); folk(w, c, Z, JADE, 0.95, RUBY, ((0.6, 0.3), (0.6, 0.3)), RUBY); w.part = "nurse with a bucket and a sponge"; c = np.array([40.0, road(0, 700), 700.0]); folk(w, c, W.unit(np.array([-0.5, 0, -0.6])), W.BLUE, 0.95, GOLD, ((0.8, 0.5), (0.3, 0.0)), RUBY); w.ring(c + np.array([52.0, 24, 0]), UP, 21, 40, 8, 9, RUBY); w.plate(c + np.array([-30.0, 88, -42]), UP, X, (22, 17, 30), GOLD)
    w.part = "dog running up for nothing"; c = np.array([-60.0, road(0, 580) + 40, 580.0]); w.plate(c, SLOPE, X, (25, 26, 72), RUBY); w.plate(c + np.array([50.0, 22, 0]), UP, X, (24, 25, 34), RUBY); w.plate(c + np.array([-46.0, 22, 0]), Z, W.unit(UP - X), (8, 8, 36), RUBY)
    for m, g in ((28, 0.8), (22, -0.6), (-26, 0.7), (-32, -0.8)):
        w.plate(c + np.array([m + 14.0 * g, -24, 9 * (1 if g > 0 else -1)]), Z, W.unit(X * g - UP), (8, 8, 36), RUBY)
    w.part = "church with a thin spire"; o = np.array([-250.0, 420.0, -620.0]); o = np.array([-640.0, -100.0, -430.0])
    for k in range(5):
        w.ring(o + UP * (78 * k), UP, 74, 74, 20, 8, W.BLUE if k % 2 else GOLD)
    for k in range(6):
        w.ring(o + UP * (386 + 62 * k), UP, 66 - 11 * k, 59, 14, max(4, 8 - k), JADE)
    w.part = "tuft of wool in the air"; r = np.random.default_rng(44)
    for q in range(34):
        a = r.uniform(0, math.tau); p = on_(a, r.uniform(-330, 700), r.uniform(620, 760))
        if np.linalg.norm(p) < 1090:
            for m in range(3):
                w.plate(p + r.normal(size=3) * 9, W.unit(r.normal(size=3)), W.unit(np.cross(r.normal(size=3), UP) + 0.01 * X), (11, 8, 22), W.BLUE if q % 3 else JADE)
    w.part = "swallow over the street"
    for q in range(9):
        a = 0.30 + 0.31 * q; p = on_(a, 560 + 90 * math.sin(2 * q), 740); g = W.unit(on_(a + 1.57, 0.3 * math.cos(q), 1)); s = W.unit(np.cross(UP, g)); w.plate(p, UP, g, (16, 13, 46), RUBY)
        for e in (-1, 1):
            w.plate(p + s * 32 * e - g * 8, W.unit(UP + s * 0.4 * e), W.unit(s * e - g * 0.7), (15, 6, 62), RUBY); w.plate(p - g * 36 + s * 7 * e, UP, W.unit(-g + s * 0.3 * e), (6, 5, 32), RUBY)


def build(w):
    sack(w)
    runner(w)
    street(w)
    others(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "sack", "rope round the sack", "stitch down the front", "number on the sack", "wool out of the top", "face of the runner", "hair of the runner", "red cheek", "eye squeezed shut", "teeth of the runner", "drop of sweat", "arm of the runner", "hand of the runner", "shirt of the runner", "leg of the runner", "boot of the runner", "cobble", "stone house", "window with somebody in it", "front door", "roof of a house", "sign of the pub", "bunting", "somebody else running", "sack somebody else has got", "one who has fallen over", "pen for the sheep", "sheep with no wool on", "ram who is laughing", "judge with a stopwatch", "girl who is not impressed", "nurse with a bucket and a sponge", "dog running up for nothing", "church with a thin spire", "tuft of wool in the air", "swallow over the street")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Windings", "membrane": "Knitting", "cytoplasm": ("Kerbside", "streams"), "sky": "Dawn"}
FLORA = [
    {"species": "Teasel", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.55},
    {"species": "Cotton", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Thistle", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Ram", "element": "Mass", "count": 4},
    {"species": "Corgi", "element": "Time", "count": 2},
    {"species": "Gallus", "element": "Charge", "count": 3},
    {"species": "Cacatua", "element": "Space", "count": 3},
]
HIVES = []
