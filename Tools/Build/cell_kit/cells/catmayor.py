"""The front of a general store in a small town in Alaska, in about the fifteenth year of his time in office."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, limb, loose, line

KEY = "catmayor"
SEED = 5311
NAME = "He Was the Mayor for Twenty Years and He Was a Cat"
DESCRIPTION = "There were about nine hundred people in the town, and it did not have a mayor, because it was not the sort of town that has to. In 1997 a box of kittens was left outside the store, and one of them was orange and had no tail. After that it depends who you ask. Some of them will tell you that there was an election, that nobody liked the men who were standing, and that people wrote him in. He took it on. He had an office in the store, which was a shelf. Every afternoon he walked over to the bar next door, and they gave him water in a wine glass, with a bit of catnip in it, and he would not have it in anything else. Thirty or forty people a day came in off the train to see the mayor, and they were mostly told that he was in a meeting. He once fell in the oil at the cafe, but it was cold. A dog went for him one time and cards came from all over the world. He did not put up the taxes. He did not do anything at all, and they said that he was the best that they had ever had. The core is the mayor. He can see you, and he may get to you later."
ORIGIN = {
    "maker": "a town that did not need one",
    "today": "if anybody complains then look out of the window",
    "needs": "the great round face of an orange cat with two pointed ears and long whiskers and a mayor\'s chain round his neck, a store made of logs with a porch and a sign with a cat on it, a counter with a wine glass of water and a leaf in it, a line of visitors with bags and cameras, a voting box with a slot and papers with a paw mark on them, a train at a small station, a very high white mountain with others beside it, a little red aeroplane on skis, rows of dark pointed trees, a moose, a dog behind a fence, a bed with a rug on a shelf, a pan with paw marks going away from it, a sack of post, fish drying on a rack, and a stove with smoke",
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


def mayor(w):
    K = lambda x, y: W.unit(np.array([x, y, math.sqrt(max(0.02, 1 - x * x - y * y))])); n = 1150; w.part = "orange fur"
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n; q = math.sqrt(1 - y * y); a = 2.399963 * i; d = np.array([q * math.cos(a), y, q * math.sin(a)]); out = W.unit(d - Z * d[2] + 0.001 * UP - 0.25 * UP); out = W.unit(out - d * (out @ d)); x, y = d[0], d[1]; white = d[2] > 0 and ((x / 0.36) ** 2 + ((y + 0.40) / 0.26) ** 2 < 1 or y < -0.72); stripe = d[2] > -0.3 and (y > 0.42 and abs(math.sin(9.5 * x)) > 0.82 or abs(x) > 0.62 and abs(math.sin(11 * y + 2.0 * abs(x))) > 0.80); w.plate(d * (480 + 7 * (i % 3)), W.unit(d - 0.28 * out), out, (28, 10, 54), W.BLUE if white else RUBY if stripe else GOLD)
    for e in (-1, 1):
        w.part = "green eye"; d = K(0.34 * e, 0.16); u = W.unit(UP - d * d[1])
        for x in range(-3, 4):
            h = 92 * math.sqrt(1 - (x / 3.7) ** 2); s = W.unit(np.cross(u, d)); w.plate(d * 512 + s * 23 * x, d, u, (22, 13, h), JADE)
        w.part = "slit of the eye"; w.plate(d * 530, d, u, (17, 14, 84), GOLD); w.part = "lid of the eye"; s = W.unit(np.cross(u, d))
        for x in range(-4, 5):
            w.plate(d * 522 + s * 21 * x + u * (53 * math.sqrt(1 - (x / 4.8) ** 2) + 3), d, W.unit(s - u * x * 0.10), (15, 17, 25), W.BLUE)
        w.part = "pointed ear"; b = np.array([300.0 * e, 392.0, 60.0]); t = np.array([395.0 * e, 690.0, 40.0]); ax = t - b; sx = W.unit(np.cross(ax, Z))
        for q in range(6):
            f = (q + 0.5) / 6; h = 212 * (1 - f) + 16
            for k in range(3):
                w.plate(b + ax * f + sx * h * (k - 1) / 3, Z, W.unit(ax), (h / 3 * 0.92, 24, 48), GOLD if k != 1 or q > 3 else RUBY)
        w.part = "whisker"
        for q in range(4):
            y = -0.30 - 0.07 * q; p = K(0.30 * e, y) * 520; w.rod([p, p + np.array([150.0 * e, 26 - 26 * q, 40]), p + np.array([330.0 * e, 34 - 58 * q, -10])], 7, 7, 54, W.BLUE, normal=Z)
    w.part = "nose"; d = K(0, -0.17)
    for q in range(3):
        w.plate(d * 526 - UP * 17 * q, d, X, (17, 24, 64 - 21 * q), RUBY)
    w.part = "mouth"; p = K(0, -0.27) * 522; w.plate(p - UP * 8, Z, UP, (9, 12, 38), RUBY)
    for e in (-1, 1):
        w.rod([p + np.array([5.0 * e, -30, 4]), p + np.array([40.0 * e, -56, 0]), p + np.array([84.0 * e, -48, -10]), p + np.array([112.0 * e, -26, -24])], 11, 12, 30, RUBY, normal=Z)
    w.part = "mayor\'s chain"; ax = W.unit(np.array([0, 1.0, 0.30]))
    for i in range(30):
        a = math.tau * i / 30; d = W.unit(X * math.cos(a) + np.cross(ax, X) * math.sin(a)); p = ax * -372 + d * 376
        if np.linalg.norm(p) > 508 and p[1] > FL + 30:
            w.ring(p, W.unit(d + ax * 0.2 * (-1) ** i), 24, 11, 11, 9, GOLD if i % 2 else JADE)
    p = np.array([0.0, -455, 330.0]); o = W.unit(np.array([0, -0.45, 1.0])); w.part = "badge on the chain"; w.ring(p, o, 44, 18, 20, 14, GOLD); w.ring(p + o * 5, o, 21, 14, 22, 8, JADE)


def store(w):
    a = 0.12; c = on_(a, FL, 800); f = -on_(a, 0, 1); s = np.cross(f, UP); w.part = "log of the store"
    for q in range(8):
        for x in range(-3, 4):
            if q < 5 and x == 0 or 2 <= q <= 4 and abs(x) == 2:
                continue
            w.plate(c + UP * (18 + 34 * q) + s * 54 * x, f, s, (31, 34, 52), RUBY if (q + x) % 5 else W.BLUE)
    w.part = "roof of the store"
    for x in range(-3, 4):
        for k in range(2):
            w.plate(c + UP * (300 - 34 * k) + s * 64 * x + f * (4 + 58 * k), W.unit(UP + f * 0.55), s, (64, 12, 62), JADE)
    w.part = "porch post"
    for x in (-190, -64, 64, 190):
        w.plate(c + s * x + f * 92 + UP * 124, f, UP, (13, 13, 240), GOLD)
    w.part = "porch"
    for x in range(-3, 4):
        w.plate(c + s * 60 * x + f * 66 + UP * 5, UP, f, (56, 11, 76), W.BLUE)
    w.part = "sign with a cat on it"; m = c + UP * 372 + f * 70; w.plate(m, f, s, (92, 12, 150), W.BLUE); w.plate(m + f * 11 - UP * 8, f, s, (44, 9, 54), GOLD)
    for e in (-1, 1):
        w.plate(m + f * 11 + s * 19 * e + UP * 24, f, W.unit(UP + s * 0.35 * e), (15, 9, 24), GOLD); w.plate(m + f * 18 + s * 12 * e - UP * 2, f, UP, (8, 5, 11), JADE); w.plate(m + s * 82 * e, f, UP, (11, 15, 100), RUBY)
    w.part = "window of the store"
    for x in (-2, 2):
        w.plate(c + UP * 122 + s * 54 * x, f, UP, (48, 8, 92), GOLD)
    w.part = "bed on a shelf"; b = c + f * 74 + s * 128 + UP * 74; w.plate(b, UP, s, (56, 9, 92), GOLD); w.plate(b + UP * 14, UP, s, (46, 14, 78), RUBY); w.plate(b + UP * 30 - f * 14 , UP, s, (22, 13, 72), W.BLUE)


def counter(w):
    w.part = "counter"; c = np.array([300.0, FL, 740.0]); f = W.unit(np.array([-0.35, 0, 0.94])); s = np.cross(f, UP)
    for x in (-1, 0, 1):
        w.plate(c + s * 66 * x + UP * 44, f, UP, (62, 42, 86), RUBY); w.plate(c + s * 66 * x + UP * 94, UP, s, (62, 10, 64), GOLD)
    w.part = "wine glass of water"; b = c + UP * 102 + s * 26; w.ring(b, UP, 15, 5, 14, 9, W.BLUE); w.plate(b + UP * 25, f, UP, (6, 6, 42), W.BLUE)
    for q in range(3):
        w.ring(b + UP * (54 + 21 * q), UP, (17, 25, 27)[q], 19, 6, 10, JADE if q < 2 else W.BLUE)
    w.part = "leaf in the glass"; w.plate(b + UP * 92, W.unit(UP + f * 0.4), s, (13, 5, 26), GOLD)
    w.part = "voting box"; b = c + UP * 126 - s * 58; w.plate(b, f, s, (52, 50, 62), JADE); w.plate(b + UP * 31, UP, s, (56, 8, 68), W.BLUE); w.plate(b + UP * 40, UP, s, (9, 6, 36), RUBY); w.part = "paper with a paw mark"
    for q, (x, y, z, t) in enumerate(((-58, 176, 0, 0.3), (-190, 60, 60, -0.5), (-150, 8, 110, 0.2), (120, 8, 90, -0.3))):
        p = c + s * x + UP * y + f * z; o = W.unit(f + UP * (0.1 if y > 50 else 6)); u = W.unit(np.cross(o, s) if y > 50 else f + s * t); u = u if y < 50 or u[1] > 0 else -u; v = W.unit(np.cross(u, o)); w.part = "paper with a paw mark"; w.plate(p, o, u, (52, 5, 68), W.BLUE); w.plate(p + o * 6 - u * 9, o, v, (17, 5, 24), GOLD)
        for k in range(4):
            w.plate(p + o * 6 + v * (-15 + 10 * k) + u * (12 + 6 * (k in (1, 2))), o, u, (7, 5, 11), GOLD)


def visitors(w):
    w.part = "visitor come to see the mayor"
    for i in range(8):
        c = np.array([-560.0 + 88 * i, FL + 2, 560.0 + 34 * math.sin(1.1 * i) + 26 * i]); f = W.unit(np.array([0.9, 0, 0.35])); T = (JADE, W.BLUE, RUBY)[i % 3]; w.part = "visitor come to see the mayor"; folk(w, c, f, T, 0.82, GOLD, ((0.6, -0.2), (0.6, -0.2)), W.BLUE if T != W.BLUE else JADE)
        if i % 2:
            w.part = "bag on a back"; w.plate(c - f * 24 + UP * 72, f, UP, (32, 20, 42), GOLD)
        else:
            w.part = "visitor\'s camera"; w.plate(c + f * 38 + UP * 84, f, np.cross(UP, f), (17, 16, 26), W.BLUE); w.plate(c + f * 50 + UP * 84, f, UP, (12, 9, 12), JADE)
    w.part = "train at the station"
    for i in range(5):
        a = 3.34 + 0.225 * i; c = on_(a, FL + 50, 790); g = on_(a + 1.5708, 0, 1); o = -on_(a, 0, 1); w.part = "train at the station"; w.plate(c, UP, g, (76, 72, 160), JADE if i else GOLD); w.plate(c + UP * 42, UP, g, (64, 11, 160), GOLD); w.part = "window of the train"
        for x in (-54, -18, 18, 54):
            w.plate(c + g * x + o * 41 + UP * 12, o, UP, (24, 7, 32), W.BLUE)
        w.part = "wheel of the train"
        for x in (-52, 52):
            w.ring(c + g * x + o * 42 - UP * 42, o, 12, 11, 9, 9, RUBY)
    w.part = "sack of post"; c = np.array([520.0, FL + 2, 560.0]); w.plate(c + UP * 26, Z, UP, (46, 36, 50), GOLD); w.plate(c + UP * 58, Z, UP, (22, 20, 15), RUBY); w.plate(c + np.array([46.0, 4, 26]), UP, X, (24, 5, 34), W.BLUE)
    w.part = "pan with nothing hot in it"; c = np.array([-60.0, FL + 4, 830.0]); w.ring(c + UP * 12, UP, 44, 22, 9, 15, RUBY); w.plate(c + UP * 4, UP, X, (64, 5, 64), GOLD); w.plate(c + X * 82 + UP * 18, UP, X, (13, 8, 70), RUBY); w.part = "paw mark"
    for i in range(9):
        p = np.array([-130.0 - 34 * i, FL + 2, 826.0 - 14 * i + (12 if i % 2 else -12)]); w.plate(p, UP, X, (15, 5, 13), GOLD)
        for k in (-1, 0, 1):
            w.plate(p + np.array([-13.0, 0, 9 * k]), UP, X, (6, 5, 7), GOLD)


def alaska(w):
    r = np.random.default_rng(1997); w.part = "ground"
    for i in range(-10, 11):
        for j in range(-10, 11):
            x, z = 88.0 * i, 88.0 * j + 44 * (i % 2)
            if x * x + z * z < 880 ** 2:
                w.plate(np.array([x, FL - 14, z]), W.unit(UP + 0.05 * r.normal(size=3)), Z, (85, 16, 85), W.BLUE if (3 * i + 2 * j) % 8 else JADE)
    w.part = "very high white mountain"; n = 64
    for i in range(n):
        a = math.tau * i / n
        if math.sin(a) > 0.70:
            continue
        g = abs((a - 2.80 + math.pi) % math.tau - math.pi); h = 90 + 60 * abs(math.sin(4.3 * a)) + 760 * max(0, 1 - g / 0.62) ** 1.1 + 330 * max(0, 1 - abs((a - 0.62 + math.pi) % math.tau - math.pi) / 0.4) + 380 * max(0, 1 - abs(a - 5.3) / 0.5)
        for j in range(int(h / 70) + 1):
            y = FL + 40 + 70 * j; R = 1015 if abs(y) < 480 else math.sqrt(max(0, 1130 ** 2 - (abs(y) + 40) ** 2))
            if R < 700:
                break
            w.plate(on_(a, y, R - 24), on_(a, 0.2, 1), on_(a + 1.57, 0, 1), (64, 24, math.tau * R / n * 0.92), W.BLUE if (j > 3 or (i + j) % 3) else RUBY)
    w.part = "dark pointed tree"
    for i in range(30):
        a = 0.46 + 0.032 * i if i < 5 else 2.62 + 0.05 * (i - 5) if i < 9 else 4.35 + 0.075 * (i - 9); R = 900 - 46 * (i % 3)
        if math.sin(a) > 0.80:
            continue
        c = on_(a, FL, R); h = 150 + 50 * math.sin(3 * i); w.plate(c + UP * 18, Z, UP, (12, 12, 36), RUBY)
        for q in range(4):
            w.ring(c + UP * (44 + h * q / 4), W.unit(UP), 32 - 7 * q, 34, 9, 9 - q, JADE)
    w.part = "moose"; c = np.array([-600.0, FL + 2, 380.0]); g = W.unit(np.array([0.6, 0, 0.8])); s = np.cross(UP, g); w.plate(c + UP * 118, UP, g, (52, 62, 130), RUBY); w.plate(c + UP * 158 + g * 46, UP, g, (42, 34, 48), RUBY); w.plate(c + UP * 156 + g * 98, W.unit(UP + g * 0.3), g, (28, 30, 72), RUBY); w.plate(c + UP * 126 + g * 92, g, UP, (9, 9, 30), GOLD)
    for x in (-50, 50):
        for e in (-1, 1):
            w.plate(c + g * x + s * 17 * e + UP * 42, s, UP, (13, 13, 84), W.BLUE)
    for e in (-1, 1):
        w.plate(c + UP * 196 + g * 76 + s * 52 * e, W.unit(UP - s * 0.5 * e), s, (44, 8, 72), GOLD)
        for q in range(4):
            w.plate(c + UP * 222 + g * (60 + 12 * q) + s * 88 * e, g, W.unit(UP + s * 0.4 * e), (7, 7, 34), GOLD)
    w.part = "dog behind a fence"; c = np.array([560.0, FL + 2, 400.0]); w.plate(c + UP * 38, UP, X, (26, 28, 66), W.BLUE); w.plate(c - X * 44 + UP * 62, UP, X, (26, 26, 34), W.BLUE); w.plate(c - X * 66 + UP * 56, UP, X, (13, 13, 14), JADE)
    for x in (-24, 24):
        for e in (-8, 8):
            w.plate(c + X * x + Z * e + UP * 12, Z, UP, (8, 8, 24), W.BLUE)
    w.part = "fence"
    for q in range(8):
        w.plate(c + np.array([-94.0 + 27 * q, 40, 44]), Z, UP, (13, 7, 82), GOLD)
    for y in (24, 60):
        w.plate(c + np.array([0.0, y, 34]), Z, X, (9, 7, 214), RUBY)
    w.part = "little aeroplane on skis"; c = np.array([330.0, 640.0, 420.0]); g = W.unit(np.array([-0.95, 0.05, 0.3])); s = W.unit(np.cross(UP, g)); w.plate(c, UP, g, (32, 36, 130), RUBY); w.plate(c + UP * 28 + g * 16, UP, s, (46, 8, 250), RUBY); w.plate(c - g * 70 + UP * 24, s, UP, (28, 7, 44), RUBY); w.plate(c - g * 70 + UP * 6, UP, s, (24, 6, 84), RUBY); w.plate(c + g * 72, g, W.unit(UP + s * 0.6), (10, 6, 88), GOLD); w.plate(c + g * 18 + UP * 10 + s * 19, s, g, (18, 6, 40), JADE); w.plate(c + g * 18 + UP * 10 - s * 19, s, g, (18, 6, 40), JADE)
    for e in (-1, 1):
        w.plate(c + s * 26 * e - UP * 46 + g * 10, UP, g, (11, 6, 92), W.BLUE); w.plate(c + s * 24 * e - UP * 31 + g * 14, s, UP, (6, 6, 22), W.BLUE)
    w.part = "fish drying on a rack"; c = np.array([-420.0, FL, 710.0])
    for x in (-90, 90):
        w.plate(c + X * x + UP * 80, X, UP, (10, 10, 156), GOLD)
    w.plate(c + UP * 164, UP, X, (10, 10, 200), GOLD)
    for q in range(6):
        w.plate(c + X * (-66 + 26 * q) + UP * 116, Z, UP, (18, 7, 72), JADE); w.plate(c + X * (-66 + 26 * q) + UP * 70, Z, UP, (24, 6, 14), JADE)
    w.part = "stove"; c = np.array([130.0, FL + 2, 830.0]); w.plate(c + UP * 38, Z, UP, (54, 46, 60), JADE); w.plate(c + UP * 34 + Z * 27, Z, X, (26, 7, 32), GOLD); w.plate(c + UP * 120 - Z * 12, Z, UP, (16, 16, 100), JADE)
    for q in range(4):
        w.ring(c + UP * (186 + 34 * q) + X * 11 * math.sin(2 * q) - Z * 14, UP, 10 + 5 * q, 9, 8, 7 + q, W.BLUE)


def build(w):
    mayor(w)
    store(w)
    counter(w)
    visitors(w)
    alaska(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "orange fur", "green eye", "slit of the eye", "lid of the eye", "pointed ear", "whisker", "nose", "mouth", "mayor\'s chain", "badge on the chain", "log of the store", "roof of the store", "porch post", "porch", "sign with a cat on it", "window of the store", "bed on a shelf", "counter", "wine glass of water", "leaf in the glass", "voting box", "paper with a paw mark", "visitor come to see the mayor", "bag on a back", "visitor\'s camera", "train at the station", "window of the train", "wheel of the train", "sack of post", "pan with nothing hot in it", "paw mark", "ground", "very high white mountain", "dark pointed tree", "moose", "dog behind a fence", "fence", "little aeroplane on skis", "fish drying on a rack", "stove")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Moon", "membrane": "Makeawish", "cytoplasm": ("Snowflake", "layers"), "sky": "Askingforafriend"}
FLORA = [
    {"species": "Fritillary", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Spruce", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.43},
    {"species": "Lupin", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "CottonGrass", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.65},
]
FAUNA = [
    {"species": "Megaloceros", "element": "Mass", "count": 3},
    {"species": "Delphinapterus", "element": "Time", "count": 2},
    {"species": "Kitten", "element": "Charge", "count": 4},
    {"species": "Saiga", "element": "Space", "count": 2},
]
HIVES = []
