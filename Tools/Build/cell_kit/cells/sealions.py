"""A pier in San Francisco, in January 1990, at a quarter past four in the morning."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "sealions"
SEED = 5343
NAME = "They Had Put Down Seventy Places to Lie"
DESCRIPTION = "They had just done it all up. There were new floating platforms for the boats, nice and flat, and there was a fence, and everybody had paid. Then one night there were about ten sea lions on it. Well, it was only ten. They thought that they would go away. By the end of January there were a hundred and fifty, and they weigh as much as a car, and they had brought some friends, and they shouted all night, and they smelt of herring. The people with the boats said that something had to be done. So they asked an expert, and the expert came and had a look, and thought about it. The expert said that it would be best to move the boats. Seventeen hundred came, in the end. Nobody has ever worked out why. There was plenty of fish, and nothing in there that wanted to eat them, and somebody had gone to the trouble of building them all beds. Some people came to complain and stayed to watch. The core is the biggest one. He has got the whole of platform K, and he has got his eyes shut, and he is still shouting."
ORIGIN = {
    "maker": "somebody who had gone to a lot of trouble over the platforms",
    "today": "it is much easier to move the boats",
    "needs": "the head of a sea lion as big as a house with his eyes shut and his mouth wide open, with whiskers and a big bump on his forehead, rows of floating platforms with sea lions lying on them in heaps, one platform with eleven on it and one with a small one all alone, some with their heads up out of the water, boats leaving with their owners standing in them, an expert with a clipboard, a man in a dressing gown with his hands over his ears, people along a rail, gulls, posts, lamps, shops on the pier, a roundabout, and a prison on a rock with its light going round",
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
def big_one(w):
    """The core: his whole head, eyes shut and mouth open."""
    r = np.random.default_rng(71); n = 620; w.part = "wet fur"
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n; q = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([q * math.cos(t), y, q * math.sin(t)]); g = W.unit(UP - d * d[1] + 0.01 * X); w.plate(d * 482, d, g, (42, 15, 52), GOLD)
    def on_face(x, y, r):
        d = W.unit(np.array([-x, y, math.sqrt(max(1.0, 500.0 ** 2 - x * x - y * y))])); return d * r, d, W.unit(UP - d * d[1] + 1e-6 * X)
    w.part = "bump on his forehead"; c = np.array([0.0, 405.0, 190.0])
    for i in range(110):
        y = 1 - 2 * (i + 0.5) / 110; q = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([q * math.cos(t), y, q * math.sin(t)]); p = c + d * np.array([170, 130, 180])
        if np.linalg.norm(p) > 500:
            w.plate(p, W.unit(d / np.array([170, 130, 180])), W.unit(np.cross(d, UP) + 0.01 * X), (48, 15, 48), GOLD)
    w.part = "nose"
    for e in (-1, 1):
        c = np.array([92.0 * e, 40, 520])
        for i in range(70):
            y = 1 - 2 * (i + 0.5) / 70; q = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([q * math.cos(t), y, q * math.sin(t)]); p = c + d * np.array([112, 84, 100])
            if np.linalg.norm(p) > 505 and p[0] * e > 4:
                w.plate(p, W.unit(d / np.array([112, 84, 100])), W.unit(np.cross(d, UP) + 0.01 * X), (36, 13, 36), W.BLUE)
        w.plate(np.array([34.0 * e, 128, 606]), W.unit(np.array([0.2 * e, 0.4, 0.9])), W.unit(X * e + UP * 0.5), (46, 26, 66), RUBY)
    w.part = "whisker"
    for e in (-1, 1):
        for q in range(5):
            b = np.array([186.0 * e, 76 - 22 * q, 570.0]); k = W.unit(np.array([e, 0.30 - 0.20 * q, 0.12])); w.rod([b, b + k * 110 + UP * 6, b + k * 230 - UP * 16], 8, 8, 60, JADE, normal=Z)
    w.part = "open mouth"
    for i in range(30):
        a = math.tau * i / 30; p, d, u = on_face(150 * math.cos(a), -196 + 132 * math.sin(a), 520); w.plate(p, d, W.unit(-X * -math.sin(a) * 150 + u * math.cos(a) * 132), (40, 50, 31), RUBY)
    for i in range(48):
        t = math.sqrt((i + 0.5) / 48); a = 2.399963 * i; p, d, u = on_face(122 * t * math.cos(a), -196 + 106 * t * math.sin(a), 506); w.plate(p, d, u, (31, 12, 31), RUBY)
    w.part = "tongue"
    for i in range(26):
        t = math.sqrt((i + 0.5) / 26); a = 2.399963 * i; p, d, u = on_face(76 * t * math.cos(a), -244 + 48 * t * math.sin(a), 528 + 14 * (1 - t * t)); w.plate(p, d, u, (27, 14, 27), JADE)
    w.part = "tooth"
    for x, y, L in ((-92, -112, 56), (92, -112, 56), (-40, -92, 26), (0, -88, 26), (40, -92, 26), (-84, -284, 40), (84, -284, 40)):
        p, d, u = on_face(x, y, 572); w.plate(p, d, u, (28, 22, L), W.BLUE)
    w.part = "shut eye"
    for e in (-1, 1):
        for q in range(9):
            a = math.pi * (0.06 + 0.88 * q / 8); p, d, u = on_face(210 * e + 76 * math.cos(a), 176 + 46 * math.sin(a), 520); w.plate(p, d, W.unit(X * 76 * math.sin(a) + u * 46 * math.cos(a)), (19, 32, 29), RUBY)
    w.part = "small ear"
    for e in (-1, 1):
        for q in range(3):
            w.plate(np.array([(458 + 28 * q) * e, 190 - 26 * q, 150.0]), W.unit(Z + X * 0.4 * e), W.unit(X * e - UP * 0.8), (44 - 11 * q, 24, 38), GOLD)
    w.part = "front flipper"
    for e in (-1, 1):
        P = [np.array([400.0 * e, -300, 330]), np.array([500.0 * e, -420, 380]), np.array([560.0 * e, -520, 440]), np.array([640.0 * e, -552, 500])]
        for i, (A, B) in enumerate(zip(P[:-1], P[1:])):
            k = W.unit(B - A); s = W.unit(np.cross(k, UP))
            for j in range(3):
                w.plate((A + B) / 2 + s * 46 * (j - 1), W.unit(np.cross(k, s)), k, (44, 34 - 8 * i, np.linalg.norm(B - A) * 0.95), RUBY)


def lion(w, c, f, k, T, pose=0):
    """A sea lion lying down; pose 1 has its head up, pose 2 is shouting."""
    f = W.unit(f); s = np.cross(UP, f); w.part = "sea lion"
    for q in range(6):
        w.ring(c + f * (-70 + 26 * q) * k + UP * 24 * k, f, (9, 15, 22, 26, 25, 19)[q] * k, 25 * k, 11 * k, 9, T)
    if pose:
        w.rod([c + f * 70 * k + UP * 30 * k, c + f * 92 * k + UP * 58 * k, c + f * 96 * k + UP * 90 * k], 27 * k, 27 * k, 32 * k, T, normal=s); h = c + f * 104 * k + UP * 108 * k; g = W.unit(f + UP * (0.9 if pose == 2 else 0.2)); w.plate(h, W.unit(np.cross(g, s)), g, (28 * k, 26 * k, 46 * k), T)
        if pose == 2:
            w.plate(h - UP * 17 * k + f * 20 * k, W.unit(np.cross(f, s)), f, (18 * k, 8 * k, 34 * k), JADE)
        for e in (-1, 1):
            w.plate(c + f * 54 * k + s * 34 * e * k + UP * 14 * k, W.unit(UP + s * 0.5 * e), W.unit(s * e + f * 0.4), (22 * k, 8 * k, 44 * k), T)
    else:
        w.plate(c + f * 86 * k + UP * 18 * k, UP, f, (30 * k, 26 * k, 42 * k), T); w.plate(c + f * 112 * k + UP * 14 * k, UP, f, (17 * k, 15 * k, 18 * k), JADE)
        w.plate(c + f * 34 * k + s * 36 * k + UP * 9 * k, UP, W.unit(s - f * 0.7), (20 * k, 8 * k, 46 * k), T)
    for e in (-1, 1):
        w.plate(c - f * 96 * k + s * 12 * e * k + UP * 14 * k, UP, W.unit(-f + s * 0.5 * e), (15 * k, 7 * k, 34 * k), T)


def platforms(w):
    r = np.random.default_rng(72); k = 0
    for a, R, m in ((0.30, 700, 6), (0.62, 730, 11), (0.92, 770, 1), (2.20, 770, 5), (2.52, 730, 8), (2.84, 700, 7), (3.25, 780, 6), (6.10, 780, 6), (5.6, 800, 5), (3.7, 800, 5), (4.7, 790, 5)):
        c = on_(a, FL + 26, R); f = on_(a, 0, 1); s = on_(a + 1.57, 0, 1); w.part = "floating platform"
        for i in range(5):
            w.plate(c + f * 48 * (i - 2), UP, s, (44, 20, 196), W.BLUE)
        w.part = "post"
        for e in (-1, 1):
            w.plate(c + s * 108 * e + UP * 40 + f * 100, Z, UP, (22, 22, 160), RUBY)
        tall = 0
        for q in range(m):
            row, lay = q % 4, q // 4; T = (GOLD, RUBY, GOLD, W.BLUE)[(q + k) % 4]; g = s * (1 if (q + k) % 3 else -1); lion(w, c + UP * (12 + 50 * lay) + f * (-72 + 48 * row + 18 * lay) + s * r.uniform(-16, 16), W.unit(g + f * r.uniform(-0.12, 0.12)), 0.55 if m == 1 else 0.86, T, (0, 1, 0, 2, 0)[(q + 2 * k) % 5])
        k += 1


def bay(w):
    for i in range(-11, 12):
        for j in range(-11, 12):
            x, z = 80.0 * i + 40 * (j % 2), 80.0 * j
            if math.hypot(x, z) < 880:
                h = 12 * math.sin(x / 52 + z / 74); w.part = "water of the bay"; w.plate(np.array([x, FL - 24 + h, z]), W.unit(UP - X * 0.2 * math.cos(x / 52 + z / 74)), X, (76, 9, 73), JADE if h > 4 else W.BLUE)
    w.part = "pier"
    for i in range(34):
        a = 2.95 + 3.52 * i / 33 - math.pi / 2 + 1.57; o = on_(a, 0, 1); t = on_(a + 1.57, 0, 1); w.plate(on_(a, FL + 100, 960), UP, t, (110, 16, 97), W.BLUE); w.plate(on_(a, FL + 40, 960), o, UP, (20, 20, 104), RUBY); w.plate(on_(a, FL + 156, 910), o, t, (9, 9, 97), RUBY); w.plate(on_(a, FL + 130, 910), o, UP, (8, 8, 42), RUBY)
    w.part = "shop on the pier"
    for m, a in enumerate((3.10, 3.34, 3.95, 4.20, 5.20, 5.45, 5.95, 6.25)):
        c = on_(a, FL + 110, 985); o = -on_(a, 0, 1); t = np.cross(UP, o); T = (GOLD, JADE, RUBY)[m % 3]
        for y in range(2):
            w.plate(c + UP * (36 + 66 * y), o, UP, (170, 40, 62), W.BLUE if y else T); w.plate(c + UP * (40 + 66 * y) + o * 25, o, UP, (36, 7, 40), GOLD if T != GOLD else RUBY)
        for e in (-1, 1):
            w.plate(c + UP * 158 + t * 44 * e, W.unit(UP + t * 0.6 * e), W.unit(t * e - UP * 0.6), (54, 11, 100), T)
    w.part = "lamp"
    for a in (0.14, 0.46, 2.68, 3.02):
        b = on_(a, FL + 10, 830); w.rod([b, b + UP * 120, b + UP * 240], 12, 12, 60, RUBY, normal=Z); w.ring(b + UP * 262, UP, 22, 34, 10, 9, GOLD)
    w.part = "roundabout"; b = on_(4.70, FL + 108, 960)
    for q in range(3):
        w.ring(b + UP * (150 + 24 * q), UP, 84 - 26 * q, 22, 24, 16 - 4 * q, RUBY if q % 2 else GOLD)
    for q in range(8):
        w.plate(b + on_(0.785 * q, 68, 72), Z, UP, (8, 8, 130), GOLD); w.plate(b + on_(0.785 * q, 44, 72), on_(0.785 * q, 0, 1), on_(0.785 * q + 1.57, 0.1, 1), (13, 24, 36), W.BLUE if q % 2 else JADE)
    w.part = "prison on a rock"; b = on_(2.36, FL, 960); t = on_(3.93, 0, 1); o = on_(2.36, 0, 1)
    for q in range(6):
        w.plate(b + t * 46 * (q - 2.5) + UP * (24 + 10 * math.sin(2 * q)), o, t, (70, 60, 44), JADE); w.plate(b + t * 30 * (q - 2.5) + UP * 96, o, UP, (28, 46, 56), W.BLUE)
    w.plate(b + t * 110 + UP * 130, o, UP, (20, 20, 120), W.BLUE); w.plate(b + t * 110 + UP * 204, o, UP, (26, 26, 24), GOLD)


def everybody(w):
    w.part = "boat leaving"
    for x, z, a, T in ((-60.0, 780.0, 0.3, JADE), (150.0, 640.0, 0.1, RUBY), (-560.0, 250.0, 2.6, JADE), (560.0, 230.0, 0.6, RUBY)):
        c = np.array([x, FL - 4, z]); g = W.unit(np.array([math.cos(a), 0, math.sin(a)])); s = np.cross(UP, g)
        for q in range(8):
            t = (q - 3) / 5.0; h = 46 * max(0.12, 1 - max(0, t) ** 2 * 1.1) if t > 0 else 46
            for e in (-1, 1):
                w.plate(c + g * 27 * (q - 3.5) + s * h * e + UP * 28, W.unit(s * e - UP * 0.35), g, (44, 9, 26), T if q % 2 else W.BLUE)
        w.plate(c + g * 30 + UP * 70, UP, s, (44, 34, 60), W.BLUE); w.plate(c + g * 54 + UP * 78, W.unit(g + UP * 0.6), UP, (56, 5, 34), GOLD); folk(w, c - g * 48 + UP * 20, -g, GOLD, 0.95, GOLD, ((0.9, 1.2), (0.3, 0.3)), W.BLUE)
    w.part = "expert with a clipboard"; c = np.array([330.0, FL + 38, 470.0]); w.plate(c - UP * 10, UP, X, (130, 16, 130), W.BLUE); f = W.unit(np.array([-0.4, 0, 0.9])); folk(w, c, f, JADE, 1.2, GOLD, ((0.8, 0.4), (0.8, 0.4)), W.BLUE); w.plate(c + f * 64 + UP * 100, W.unit(f - UP * 0.8), UP, (42, 6, 58), GOLD); w.ring(c + UP * 168, UP, 30, 8, 16, 11, RUBY)
    w.part = "man in a dressing gown"; c = np.array([-330.0, FL + 38, 480.0]); w.plate(c - UP * 10, UP, X, (130, 16, 130), W.BLUE); f = W.unit(np.array([0.5, 0, 0.85])); s = np.cross(UP, f); folk(w, c, f, RUBY, 1.2, GOLD, ((0.1, 0.1), (0.1, 0.1)), GOLD); w.ring(c + UP * 34, UP, 38, 64, 9, 11, RUBY)
    for e in (-1, 1):
        w.plate(c + s * 48 * e + UP * 136, W.unit(s * e + f * 0.3), W.unit(UP + s * 0.2 * e), (17, 17, 58), RUBY)
    w.part = "somebody at the rail"
    for q in range(12):
        a = (3.05, 3.2, 3.45, 3.6, 5.55, 5.7, 5.85, 6.05, 6.2, 0.02, 3.13, 5.35)[q]; folk(w, on_(a, FL + 110, 925), -on_(a, 0, 1), (JADE, RUBY, GOLD)[q % 3], 0.95, GOLD, ((0.6, 0.3), (0.6, 0.9 if q % 4 == 0 else 0.3)), W.BLUE)
    w.part = "gull"
    for a, y, R in ((0.45, 330, 760), (0.95, 520, 700), (2.6, 300, 800), (2.9, 450, 740), (2.1, 560, 640)):
        c = on_(a, y, R); g = on_(a, 0.3, 1); s = on_(a + 1.57, 0, 1); w.plate(c, UP, g, (20, 17, 54), W.BLUE); w.plate(c + g * 34, UP, g, (9, 7, 16), GOLD)
        for e in (-1, 1):
            w.plate(c + s * 32 * e + UP * 9, W.unit(UP - s * 0.4 * e), s, (24, 6, 46), W.BLUE); w.plate(c + s * 74 * e + UP * 12, W.unit(UP + s * 0.3 * e), s, (17, 6, 40), RUBY)
    w.part = "head up out of the water"
    for x, z in ((40.0, 860.0), (-200.0, 610.0), (250.0, 860.0)):
        c = np.array([x, FL - 10, z])
        for q in range(3):
            w.ring(c + UP * (12 + 26 * q), UP, (27, 23, 19)[q], 25, 11, 9, RUBY)
        w.plate(c + UP * 94 + Z * 12, UP, Z, (30, 28, 44), RUBY); w.plate(c + UP * 90 + Z * 38, UP, Z, (17, 15, 14), JADE)


def build(w):
    big_one(w)
    everybody(w)
    platforms(w)
    bay(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "wet fur", "bump on his forehead", "open mouth", "tongue", "tooth", "nose", "shut eye", "whisker", "small ear", "front flipper", "sea lion", "floating platform", "post", "water of the bay", "pier", "shop on the pier", "lamp", "roundabout", "prison on a rock", "boat leaving", "expert with a clipboard", "man in a dressing gown", "somebody at the rail", "gull", "head up out of the water")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Fairwheel", "membrane": "Shoal", "cytoplasm": ("Seafront", "streams"), "sky": "Backbackhesaid"}
FLORA = [
    {"species": "GiantKelp", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.4},
    {"species": "SeaPalm", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.42},
    {"species": "Bladderwrack", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Sargassum", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Enhydra", "element": "Mass", "count": 3},
    {"species": "Tursiops", "element": "Time", "count": 2},
    {"species": "Pelican", "element": "Charge", "count": 3},
    {"species": "Cetorhinus", "element": "Space", "count": 3},
]
HIVES = []
