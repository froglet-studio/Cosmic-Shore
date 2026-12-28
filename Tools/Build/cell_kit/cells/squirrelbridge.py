"""A busy street in Longview, in the state of Washington, in 1963, about twenty feet above it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, seen, line

KEY = "squirrelbridge"
SEED = 5363
NAME = "No People, Bicycles or Dogs, and Mind the Acorns"
DESCRIPTION = "The nuts were on one side of the road and the trees were on the other. The people in the offices put the nuts out, and the squirrels came over for them, and there were a great many cars. A builder called Amos saw this out of his window, and he did not like it. So he had a meeting with some other men in ties, and they drew up plans, and they built the squirrels a bridge. It is sixty feet long and hangs from one tree to another, and it is made of aluminium and an old fire hose, which gives a good grip. They had it opened properly. The squirrels took to it straight away, and people have seen the big ones showing the small ones how to do it. It cost a thousand dollars. It has been taken down and mended and put up again, and there are some more of them now, and one of those is a copy of a much more famous bridge. The core is an acorn. It is what all of this is about."
ORIGIN = {
    "maker": "a builder who looked out of the window",
    "today": "ask who else is trying to cross",
    "needs": "a very big acorn, two tall trees with a small hanging bridge between them that has a covered part in the middle, squirrels going over both ways, a mother squirrel showing two small ones, a squirrel who has stopped to look at the view so that there is a queue, a road with cars and a bus and a white line, a man with a ladder, men in ties with a ribbon and very big scissors, a brass band of three, an office with people at the windows putting nuts on the sill, a policeman holding up the traffic for nobody, a squirrel with its cheeks full, a nest, nuts in a hole in the tree, a dog reading a sign, a bird who does not need it, falling leaves, and a squirrel on the road who still has not heard",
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
ROAD = -790.0
DECK = -330.0


def acorn(w):
    w.part = "acorn"
    for k in range(17):
        t = -1.42 + 2.05 * k / 16; r = 486 * math.cos(t); y = 486 * math.sin(t); n = max(6, int(math.tau * r / 62))
        for q in range(n):
            a = math.tau * (q + 0.5) / n; d = on_(a, math.sin(t), math.cos(t)); w.plate(on_(a, y, r), d, W.unit(UP - d * d[1]), (math.tau * r / n * 0.93, 13, 58), GOLD if q % 7 else W.BLUE)
    w.part = "point of the acorn"; w.rod([-UP * 490, -UP * 530, -UP * 575], 46, 46, 36, GOLD, normal=Z, taper=lambda t: 1 - 0.7 * t); w.part = "cap of the acorn"
    for k in range(9):
        t = 0.52 + 0.118 * k; r = 528 * math.cos(t); n = max(6, int(math.tau * r / 60))
        for q in range(n):
            a = math.tau * (q + 0.5 * (k % 2)) / n; d = on_(a, math.sin(t), math.cos(t)); w.plate(d * (532 - 1.5 * k), W.unit(d - UP * 0.35), W.unit(UP - d * d[1]), (math.tau * r / n * 0.9, 20, 66), RUBY if (q + k) % 3 else W.BLUE)
    w.part = "stalk"; w.rod([UP * 545, UP * 600 + X * 14, UP * 660 + X * 52], 54, 54, 36, JADE, normal=Z); w.part = "face of the acorn"
    for e in (-1, 1):
        d = W.unit(np.array([0.28 * e, 0.14, 1.0])); w.ring(d * 506, d, 38, 26, 9, 12, W.BLUE); d = W.unit(np.array([0.28 * e, 0.10, 1.0])); w.plate(d * 510, d, UP, (30, 9, 36), RUBY)
    for q in range(7):
        b = -0.8 + 0.27 * q; d = W.unit(np.array([0.20 * math.sin(b), -0.10 - 0.12 * math.cos(b), 1.0])); w.plate(d * 506, d, np.array([math.cos(b), 0.8 * math.sin(b), 0.001]), (12, 8, 27), RUBY)


def squirrel(w, c, g, k, T, up=0.4, nut=False):
    s = np.cross(UP, g); w.plate(c + UP * 17 * k, W.unit(UP - g * up), W.unit(g + UP * up), (20 * k, 21 * k, 42 * k), T); h = c + g * 24 * k + UP * (30 + 22 * up) * k; w.plate(h, UP, g, (18 * k, 18 * k, 24 * k), T); w.plate(h + g * 14 * k - UP * 3 * k, UP, g, (9 * k, 9 * k, 9 * k), W.BLUE if not nut else GOLD)
    for e in (-1, 1):
        w.plate(h + UP * 15 * k + s * 7 * e * k - g * 4 * k, g, UP, (7 * k, 5 * k, 13 * k), T); w.plate(c + s * 9 * e * k - g * 10 * k + UP * 4 * k, UP, g, (8 * k, 8 * k, 20 * k), T)
    P = [c - g * 20 * k + UP * 10 * k, c - g * 42 * k + UP * 26 * k, c - g * 45 * k + UP * 52 * k, c - g * 32 * k + UP * 70 * k, c - g * 40 * k + UP * 86 * k]
    for q, (a, b) in enumerate(zip(P, P[1:])):
        w.plate((a + b) / 2, W.unit(np.cross(b - a, s)), b - a, ((17, 24, 26, 19)[q] * k, 13 * k, np.linalg.norm(b - a) * 1.0), W.BLUE if q == 3 else T)


def trees(w):
    r = np.random.default_rng(63)
    for e in (-1, 1):
        b = np.array([700.0 * e, ROAD, 330.0]); w.part = "tree"
        for k in range(20):
            y = ROAD + 20 + 42 * k; rr = 92 - 2.6 * k + 46 * math.exp(-k / 1.6); m = 9
            hole = 11 <= k <= 13
            for q in range(m):
                a = math.tau * (q + 0.5 * (k % 2)) / m; d = on_(a, 0, 1)
                if hole and d @ W.unit(np.array([-e, 0, 0.8])) > 0.80:
                    continue
                p = b + on_(a, 0, rr) + UP * (y - ROAD)
                if np.linalg.norm(p) < 1130:
                    w.plate(p, d, UP, (math.tau * rr / m * 0.94, 17, 40), RUBY if (q + k) % 4 else W.BLUE)
        w.part = "nut in a hole"
        for q in range(9):
            w.plate(b + np.array([-34.0 * e + 9 * (q % 3 - 1), 42 * 12 - 20 + 13 * (q // 3), 26 + 11 * (q % 3)]), on_(q, 1, 1), on_(2 * q, 0.3, 1), (17, 14, 19), GOLD)
        w.part = "branch"
        for (dx, dy, dz, y) in ((-260, 190, 130, 640), (-180, 260, -230, 700), (130, 210, -120, 620), (-60, 240, 200, 740)):
            a = b + UP * y; z = a + np.array([dx * e, dy, dz], float); m = (a + z) / 2 - UP * 26; w.rod([a, m, z], 40, 38, 50, RUBY, normal=Z, taper=lambda t: 1 - 0.55 * t); w.part = "leaves"
            for t, R in ((1.0, 104), (0.62, 74)):
                p = a + (z - a) * t + UP * 34
                if np.linalg.norm(p) + R < 1130 and np.linalg.norm(p) - R > 520:
                    leafy(w, p, R, 46 if R > 90 else 26, JADE, 0.95)
            w.part = "branch"
    w.part = "nest"; c = np.array([505.0, 135.0, 470.0])
    for q in range(26):
        a = 2.4 * q; w.plate(c + on_(a, 9 * math.sin(3 * q), 46 + 9 * (q % 3)), W.unit(on_(a, 0.6, 1)), W.unit(on_(a + 1.57, 0.3 * math.sin(q), 1)), (9, 8, 54), GOLD if q % 3 else RUBY)
    for q in range(3):
        squirrel(w, c + np.array([24.0 * (q - 1), 4, 8 * (q % 2)]), W.unit(np.array([0.3 * (q - 1), 0, 1])), 0.55, RUBY, 0.9)


def bridge(w):
    def way(x):
        return np.array([x, DECK - 70 * (1 - (x / 610) ** 2), 545 + 40 * (1 - (x / 610) ** 2)])
    n = 46; w.part = "fire hose for the feet"
    for q in range(n):
        x = -600 + 1200 * (q + 0.5) / n; p = way(x); g = W.unit(way(x + 1) - way(x - 1)); u = np.cross(Z, g); w.plate(p, u, g, (62, 11, 25), W.BLUE if q % 2 else GOLD)
    w.part = "side of the bridge"
    for e in (-1, 1):
        for q in range(24):
            x = -590 + 1180 * q / 23; p = way(x) + Z * 36 * e; h = 20 + 74 * (x / 610) ** 2; w.plate(p + UP * h / 2, Z, UP, (6, 6, h), JADE)
            if q < 23:
                a, b = way(x) + UP * h, way(x + 51.3) + UP * (20 + 74 * ((x + 51.3) / 610) ** 2); w.plate((a + b) / 2 + Z * 36 * e, Z, b - a, (8, 8, np.linalg.norm(b - a)), GOLD)
    w.part = "roof of the bridge"; c = way(0)
    for e in (-1, 1):
        for k in range(4):
            w.plate(c + np.array([44.0 * (k - 1.5), 104, 23 * e]), W.unit(UP + Z * 0.8 * e), X, (50, 8, 42), RUBY)
        for k in (-1, 1):
            w.plate(c + np.array([80.0 * k, 46, 33 * e]), Z, UP, (9, 9, 88), RUBY)
    w.part = "squirrel on the bridge"
    for q, (x, d) in enumerate(((-530, 1), (-420, 1), (-315, 1), (-210, 1), (-110, 1), (120, -1), (225, -1), (540, -1))):
        p = way(x) + UP * 8 + Z * 6; g = W.unit(np.array([d, 0, 0.05])); squirrel(w, p, g if x != -110 else W.unit(np.array([0.2, 0, 1.0])), 1.55, RUBY, 0.3 if x != -110 else 1.0, nut=d > 0)
    w.part = "mother showing two small ones"; squirrel(w, way(430) + UP * 8, W.unit(np.array([1.0, 0, 0.4])), 1.6, RUBY, 0.8)
    for x in (360, 318):
        squirrel(w, way(x) + UP * 8, X, 0.85, RUBY, 0.5)


def car(w, c, g, T, bus=False):
    s = np.cross(UP, g); L, H = (230, 84) if bus else (150, 34); w.plate(c + UP * (18 + H / 2), UP, g, (72, H, L), T)
    if bus:
        for k in range(5):
            for e in (-1, 1):
                w.plate(c + UP * 76 + s * 39 * e + g * (42 * k - 84), s, UP, (30, 6, 34), W.BLUE)
    else:
        w.plate(c + UP * 64 - g * 8, UP, g, (62, 24, 76), W.BLUE); w.plate(c + UP * 80 - g * 8, UP, g, (64, 8, 70), T)
    for e in (-1, 1):
        for k in (-1, 1):
            w.ring(c + s * 36 * e + g * L * 0.3 * k + UP * 15, s, 12, 11, 8, 9, GOLD)


def street(w):
    for i in range(-10, 11):
        for j in range(-10, 11):
            x, z = 74.0 * i, 74.0 * j
            if math.hypot(x, z) < 780:
                road = abs(x) < 300; w.part = "road" if road else "grass"; w.plate(np.array([x, ROAD - (10 if road else 0), z]), UP, X, (71, 13, 71), W.BLUE if road or (i + j) % 3 else JADE)
    w.part = "white line"
    for j in range(-7, 8):
        w.plate(np.array([0.0, ROAD + 2, 104.0 * j]), UP, Z, (17, 6, 62), GOLD)
    y = ROAD; w.part = "car"
    car(w, np.array([150.0, y, 560.0]), Z, RUBY); car(w, np.array([150.0, y, 340.0]), Z, GOLD); car(w, np.array([-150.0, y, 250.0]), -Z, JADE); car(w, np.array([-150.0, y, -430.0]), -Z, RUBY); w.part = "bus"; car(w, np.array([150.0, y, -30.0]), Z, GOLD, True)
    w.part = "policeman"; c = np.array([60.0, y, 710.0]); folk(w, c, -Z, W.BLUE, 1.1, GOLD, ((0.2, 0.9), (0.9, 0.1)), W.BLUE); w.plate(c + UP * 150, UP, X, (34, 17, 34), JADE); w.part = "squirrel who has not heard"; squirrel(w, np.array([-60.0, y, 700.0]), W.unit(X + Z * 0.2), 1.0, RUBY, 0.2, True)
    w.part = "man in a tie"
    for q in range(4):
        c = np.array([-330.0 - 52 * q, y + 8, 610.0 - 34 * q]); f = W.unit(np.array([0.35, 0, 1.0])); folk(w, c, f, (JADE, W.BLUE, RUBY, W.BLUE)[q], 0.95, GOLD, ((0.6, 0.1), (0.6, 0.2)), W.BLUE); w.plate(c + f * 17 + UP * 82, f, UP, (8, 5, 40), GOLD)
    w.part = "ribbon"; w.rod([np.array([-300.0, y + 72, 680.0]), np.array([-400.0, y + 62, 670.0]), np.array([-505.0, y + 72, 600.0])], 6, 17, 40, RUBY, normal=UP); w.part = "very big scissors"; c = np.array([-385.0, y + 84, 690.0])
    for e in (-1, 1):
        w.plate(c + np.array([30.0, 9 * e, 0]), Z, W.unit(X + UP * 0.35 * e), (10, 6, 66), W.BLUE); w.ring(c + np.array([-24.0, -13 * e, 0]), Z, 14, 9, 7, 9, GOLD)
    w.part = "brass band"
    for q in range(3):
        c = np.array([330.0 + 58 * q, y + 8, 650.0 - 44 * q]); f = W.unit(np.array([-0.5, 0, 0.9])); folk(w, c, f, RUBY, 0.9, GOLD, ((0.9, 0.7), (0.8, 0.4)), W.BLUE)
        if q < 2:
            for k in range(3):
                w.ring(c + f * (32 + 13 * k) + UP * 104, f, 6 + 7 * k, 14, 6, 9, GOLD)
        else:
            w.ring(c + f * 44 + UP * 56, f, 31, 27, 8, 14, JADE)
    w.part = "man with a ladder"; c = np.array([560.0, y + 8, 500.0]); folk(w, c, W.unit(np.array([1.0, 0, -0.5])), JADE, 0.95, GOLD, ((0.6, 1.0), (0.4, 0.8)), W.BLUE); a, z = np.array([600.0, y + 8, 540.0]), np.array([650.0, y + 330, 440.0]); g = W.unit(z - a); s = W.unit(np.cross(g, Z)); w.part = "ladder"
    for e in (-1, 1):
        w.rod([a + s * 20 * e, (a + z) / 2 + s * 20 * e, z + s * 20 * e], 8, 8, 62, GOLD, normal=Z)
    for k in range(9):
        w.plate(a + (z - a) * (k + 0.5) / 9, W.unit(np.cross(g, s)), s, (7, 7, 32), GOLD)
    w.part = "dog reading a sign"; c = np.array([-230.0, y, 760.0]); w.plate(c + UP * 26, W.unit(UP + X * 0.4), W.unit(X * -1 + UP * 0.6), (24, 24, 48), GOLD); w.plate(c + UP * 56 - X * 24, UP, X, (22, 21, 30), GOLD); w.rod([c - X * 80, c - X * 80 + UP * 40, c - X * 80 + UP * 78], 9, 9, 30, RUBY, normal=Z); w.plate(c - X * 80 + UP * 92, W.unit(X + Z * 0.6), UP, (62, 8, 50), W.BLUE)
    for k in range(3):
        w.plate(c - X * 80 + UP * (106 - 14 * k) + W.unit(X + Z * 0.6) * 8, W.unit(X + Z * 0.6), W.unit(np.cross(UP, W.unit(X + Z * 0.6))), (6, 5, 44 - 9 * k), RUBY)


def office(w):
    for e in (-1, 1):
        for q in range(5):
            a = (0.0 if e > 0 else math.pi) - e * (0.12 + 0.19 * q); c = on_(a, ROAD, 830); f = on_(a + math.pi, 0, 1); s = np.cross(UP, f)
            for k in range(9 - q % 3):
                win = k % 2 == 1
                for t in (-1, 0, 1):
                    p = c + s * 50 * t + UP * (32 + 56 * k)
                    if win and t == 0:
                        w.part = "window"; w.plate(p - f * 9, f, UP, (44, 6, 48), GOLD if (q + k) % 3 == 0 else W.BLUE); w.plate(p + f * 14 - UP * 26, UP, s, (22, 7, 48), RUBY)
                        if (q * 2 + k) % 4 == 1:
                            w.part = "somebody putting nuts out"; w.plate(p + f * 5 + UP * 6, UP, s, (17, 19, 17), GOLD); w.plate(p + f * 3 - UP * 13, UP, s, (17, 17, 28), JADE)
                            for m in range(4):
                                w.plate(p + f * 17 + s * (11 * m - 17) - UP * 18, UP, s, (8, 8, 9), GOLD)
                        continue
                    w.part = "office"; w.plate(p, f, s, (54, 15, 48), W.BLUE if t else (JADE if q % 2 else W.BLUE))
    w.part = "bird who does not need it"
    for q in range(5):
        c = on_(1.0 + 0.3 * q, 250 + 60 * math.sin(2 * q), 700); g = W.unit(on_(1.0 + 0.3 * q + 1.57, 0.1, 1)); s = np.cross(UP, g); w.plate(c, UP, g, (15, 14, 38), JADE); w.plate(c + g * 24 + UP * 5, UP, g, (12, 12, 13), JADE); w.plate(c + g * 34 + UP * 5, UP, g, (5, 5, 9), GOLD)
        for e in (-1, 1):
            w.plate(c + s * 24 * e + UP * 9, W.unit(UP - 0.5 * e * s), s, (19, 5, 36), W.BLUE)
    w.part = "falling leaf"; r = np.random.default_rng(3)
    for q in range(70):
        a = r.uniform(0, math.tau); p = on_(a, r.uniform(-640, 560), r.uniform(560, 980))
        if 560 < np.linalg.norm(p) < 1080 and not (abs(p[0]) < 300 and p[2] > 0 and p[1] > -250):
            w.plate(p, W.unit(r.normal(0, 1, 3)), W.unit(r.normal(0, 1, 3)), (15, 4, 24), (GOLD, JADE, RUBY)[q % 3])


def build(w):
    acorn(w)
    bridge(w)
    trees(w)
    street(w)
    office(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "acorn", "point of the acorn", "cap of the acorn", "stalk", "face of the acorn", "tree", "nut in a hole", "branch", "leaves", "nest", "fire hose for the feet", "side of the bridge", "roof of the bridge", "squirrel on the bridge", "mother showing two small ones", "road", "grass", "white line", "car", "bus", "policeman", "squirrel who has not heard", "man in a tie", "ribbon", "very big scissors", "brass band", "man with a ladder", "ladder", "dog reading a sign", "window", "somebody putting nuts out", "office", "bird who does not need it", "falling leaf")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Acorns", "membrane": "Itwasbyatree", "cytoplasm": ("Oakfall", "streams"), "sky": "Allofithis"}
FLORA = [
    {"species": "OakSprig", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Chestnut", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "PineCone", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Cedar", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [
    {"species": "Squirrel", "element": "Mass", "count": 4},
    {"species": "Dryocopus", "element": "Time", "count": 3},
    {"species": "Flittermouse", "element": "Charge", "count": 4},
    {"species": "Hedgehog", "element": "Space", "count": 4},
]
HIVES = []
