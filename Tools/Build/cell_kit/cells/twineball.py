"""The main street of a small town in the middle of Kansas, on an evening in August."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "twineball"
SEED = 5342
NAME = "He Had Only Been Tidying the Barn"
DESCRIPTION = "In 1953 there were a lot of bits of string on the floor of his barn. They came off the hay. The cows ate them, and it was bad for the cows. So he picked them up, and he tied one to another, and he rolled them up. When it was as big as a loaf he could have stopped. After four years it was as tall as he was, and it had to go outside. In the end he gave it to the town, because it was no use to him, and he could not get it back into the barn. They built a roof over it. Every August everybody comes with some string, and they walk round it, and tie theirs on, and there are eight million feet of it now, and it weighs about as much as three elephants. It sags a bit. There is a line painted on the pavement so that you can find it, but you can see it from there. There is another one in Minnesota that was made by one man, all by himself, who did it for four hours every day. They do not say anything about that one. The core is the ball. He never found out where the end was."
ORIGIN = {
    "maker": "a man with a very tidy barn",
    "today": "keep the ends, you never know",
    "needs": "an enormous ball of string wound in every direction, with loose ends hanging off it, a roof on posts over the back of it, people walking round it with a line of string from hand to hand, a small child with one very short bit, a ladder with a man on it patting the top, the barn with its doors open and more string inside, a cow looking innocent, bales of hay, a tractor, a grain tower, a water tower, wheat, sunflowers, shops with a picture of the ball in every window, a line painted down the pavement, a cat who has been told, a long table with pies, and strings of lights",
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
def ball_of_string(w):
    r = np.random.default_rng(69); m = 26; mid = []
    for i in range(m):
        y = 1 - 2 * (i + 0.5) / m; q = math.sqrt(1 - y * y); t = 2.399963 * i; mid.append(np.array([q * math.cos(t), y, q * math.sin(t)]))
    way = [W.unit(np.cross(d, r.normal(size=3))) for d in mid]; w.part = "string"
    for i, (d, g) in enumerate(zip(mid, way)):
        s = np.cross(d, g); lift = 9 * (i % 3)
        for a in range(-12, 13):
            for b in range(-3, 4):
                p = d + s * 0.044 * a + g * (0.170 * b + 0.085 * (a % 2)); p = W.unit(p); k = int(np.argmax([float(p @ e) for e in mid]))
                if k != i:
                    continue
                gg = W.unit(g - p * float(g @ p)); w.plate(p * (482 + lift), p, gg, (18, 18, 80), (GOLD, GOLD, W.BLUE, GOLD, JADE, GOLD, W.BLUE)[(a + 12) % 7])
    w.part = "string round the outside"
    for q, n in enumerate(((0.25, 0.9, 0.35), (-0.6, 0.6, 0.5), (0.8, 0.45, 0.4))):
        n = W.unit(np.array(n)); u, v = W.tangent_pair(n)
        for i in range(44):
            a = math.tau * i / 44; d = u * math.cos(a) + v * math.sin(a); w.plate(d * (524 + 13 * q), d, W.unit(np.cross(n, d)), (22, 11, 66), (GOLD, W.BLUE, JADE)[q])
    w.part = "loose end"
    for i in range(26):
        y = 0.4 - 1.1 * (i + 0.5) / 26; q = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([q * math.cos(t), y, q * math.sin(t)]); p = d * 522; s = np.cross(UP, d) * (1 if i % 2 else -1); w.rod([p, p + d * 34 - UP * 8 + s * 10, p + d * 46 - UP * 56 + s * 24, p + d * 40 - UP * 100 + s * 12], 8, 8, 34, GOLD if i % 2 else W.BLUE, normal=s)


def roof(w):
    w.part = "roof on posts"
    for a in (3.55, 4.15, 4.71, 5.27, 5.87):
        b = on_(a, FL, 690)
        for y in range(12):
            if np.linalg.norm(b + UP * (45 + 86 * y)) < 1090:
                w.plate(b + UP * (45 + 86 * y), Z, UP, (30, 30, 82), W.BLUE)
    for i in range(17):
        a = 3.30 + 2.82 * i / 16; o = on_(a, 0, 1); t = on_(a + 1.57, 0, 1)
        for j in range(4):
            w.plate(on_(a, 500 + 52 * j, 760 - 116 * j), W.unit(UP + o * 0.45), W.unit(o - UP * 0.45), ((132 - 20 * j), 16, 120), RUBY if (i + j) % 2 else GOLD)


def town(w):
    r = np.random.default_rng(70)
    for i in range(-11, 12):
        for j in range(-11, 12):
            x, z = 80.0 * i, 80.0 * j
            if math.hypot(x, z) > 870:
                continue
            w.part = "street"; w.plate(np.array([x, FL - 12, z]), UP, X, (77, 14, 77), W.BLUE)
    w.part = "line painted on the pavement"
    for q in range(26):
        t = q / 25; a = 1.02 + 3.4 * t; R = 800 - 120 * t; p = on_(a, FL + 1, R); w.plate(p, UP, W.unit(on_(a + 1.57, 0, 1) - on_(a, 0, 0.15)), (20, 7, 62), GOLD)
    w.part = "shop"
    for m, a in enumerate((0.02, 0.26, 2.88, 3.12, 3.36, 6.04)):
        c = on_(a, FL, 910); o = -on_(a, 0, 1); t = np.cross(UP, o); T = (W.BLUE, JADE)[m % 2]
        for e in (-1, 1):
            w.plate(c + t * 88 * e + UP * 80, o, UP, (30, 40, 158), T)
        w.plate(c + UP * 178, o, t, (52, 44, 206), RUBY if m % 2 else GOLD); w.plate(c + UP * 214, o, t, (17, 52, 214), T); w.plate(c + UP * 20, o, t, (38, 34, 142), T); w.part = "picture of the ball in a window"; w.plate(c + UP * 96 - o * 8, o, t, (104, 6, 140), RUBY)
        for i in range(22):
            q = math.sqrt((i + 0.5) / 22); b = 2.399963 * i; g = W.unit(t * math.cos(i // 4) + UP * math.sin(i // 4)); w.plate(c + UP * 96 + (t * math.cos(b) + UP * math.sin(b)) * 38 * q, o, g, (9, 9, 22), GOLD)
        w.part = "awning"
        for q in range(5):
            w.plate(c + UP * 150 + o * 46 + t * 40 * (q - 2), W.unit(UP + o * 0.6), W.unit(o - UP * 0.6), (38, 7, 58), W.BLUE if q % 2 else JADE)
        w.part = "shop"
    w.part = "barn with its doors open"; c = on_(2.46, FL, 860); o = W.unit(np.array([-c[0], 0, -c[2]])); t = np.cross(UP, o)
    for e in (-1, 1):
        for y in range(3):
            w.plate(c + t * 96 * e + UP * (30 + 58 * y), o, UP, (66, 60, 56), RUBY)
        w.plate(c + t * 150 * e + o * 60 + UP * 72, W.unit(o * 0.7 - t * e), UP, (76, 9, 136), RUBY)
        for q in range(3):
            w.plate(c + t * (100 - 36 * q) * e + UP * (196 + 34 * q), W.unit(UP + t * 0.8 * e), W.unit(t * e - UP * 0.8), (96, 12, 46), GOLD)
    w.plate(c + UP * 196, o, t, (40, 40, 120), RUBY); w.part = "more string"
    for q in range(12):
        a = 2.4 * q; w.ring(c + o * (30 + 14 * (q % 3)) + t * 18 * ((q % 4) - 1.5) + UP * (12 + 11 * (q // 3)), UP, 17, 9, 8, 8, GOLD if q % 2 else W.BLUE)
    w.part = "grain tower"
    for m, a in enumerate((3.72, 3.84, 3.96)):
        b = on_(a, FL, 960)
        for y in range(8 + (m == 1)):
            w.ring(b + UP * (32 + 62 * y), UP, 50, 59, 15, 10, W.BLUE)
    w.part = "water tower"; b = on_(0.62, FL, 900)
    for q in range(4):
        o = on_(1.57 * q + 0.8, 0, 1); w.rod([b + o * 60 + UP * 6, b + o * 50 + UP * 120, b + o * 40 + UP * 236], 11, 11, 60, W.BLUE, normal=on_(1.57 * q + 2.37, 0, 1))
    for y in range(3):
        w.ring(b + UP * (262 + 38 * y), UP, (52, 62, 50)[y], 36, 12, 12, JADE)
    for q in range(2):
        w.ring(b + UP * (370 + 20 * q), UP, 34 - 18 * q, 18, 20, 9, RUBY)
    w.part = "wheat"
    for q in range(120):
        a = 4.05 + 2.0 * ((q * 0.618) % 1); R = 780 + 110 * ((q * 0.414) % 1); b = on_(a, FL, R); w.plate(b + UP * 36, on_(a, 0, 1), UP, (6, 6, 70), GOLD); w.plate(b + UP * 84, on_(a, 0, 1), W.unit(UP + on_(a + 1.57, 0, 0.2)), (13, 9, 28), GOLD)
    w.part = "sunflower"
    for q, a in enumerate((0.80, 0.86, 2.18, 2.24, 2.70, 0.44)):
        b = on_(a, FL, 830); h = 140 + 26 * (q % 3); w.rod([b, b + UP * h / 2 + X * 6, b + UP * h], 9, 9, 50, JADE, normal=Z); c = b + UP * (h + 20); n = W.unit(on_(a, 0, -1) + UP * 0.2); w.ring(c, n, 34, 9, 24, 13, GOLD); w.ring(c + n * 4, n, 13, 14, 13, 8, RUBY)


def everybody(w):
    w.part = "somebody walking round it with string"; hand = []
    for q in range(10):
        a = 0.30 + 0.285 * q; R = 655 + 36 * math.sin(2.2 * q); c = on_(a, FL + 4, R); f = on_(a + 1.57, 0, 1); T = (JADE, RUBY, GOLD, W.BLUE)[q % 4]; k = 1.2 + 0.1 * (q % 2); folk(w, c, f, T, k, GOLD, ((0.9, 0.2), (0.9, 0.2)), W.BLUE if T != W.BLUE else JADE); hand.append(c + f * 62 * k + UP * 78 * k)
        if q % 2:
            w.ring(c + UP * 144 * k, UP, 33, 7, 17, 11, GOLD if T != GOLD else JADE)
    w.part = "string from hand to hand"
    for A, B in zip(hand[:-1], hand[1:]):
        w.rod([A, (A + B) / 2 - UP * 26, B], 8, 8, 50, GOLD, normal=UP)
    w.part = "small child with one very short bit"; c = np.array([-40.0, FL + 4, 800.0]); folk(w, c, -Z, RUBY, 0.72, GOLD, ((1.3, 0.8), (0.2, 0.2)), JADE); w.rod([c - Z * 40 + UP * 100 - X * 14, c - Z * 48 + UP * 90 - X * 26, c - Z * 44 + UP * 76 - X * 32], 7, 7, 17, GOLD, normal=Z)
    w.part = "ladder"; p, t = np.array([-330.0, FL + 4, 600.0]), np.array([-300.0, 330.0, 440.0]); s = W.unit(np.array([0.85, 0, 0.5]))
    for e in (-1, 1):
        w.rod([p + s * 30 * e, (p + t) / 2 + s * 30 * e + Z * 10, t + s * 30 * e], 11, 11, 76, JADE, normal=Z)
    for q in range(14):
        w.plate(p + (t - p) * (q + 0.6) / 14.4 + Z * 9 * math.sin(math.pi * q / 14), Z, s, (9, 9, 50), JADE)
    w.part = "man patting the top"; folk(w, np.array([-290.0, 262.0, 500.0]), W.unit(np.array([0.7, 0, -0.6])), JADE, 1.15, GOLD, ((1.0, 0.6), (0.6, -0.4)), W.BLUE); w.ring(np.array([-290.0, 430.0, 500.0]), UP, 34, 8, 18, 11, RUBY)
    w.part = "cow looking innocent"; c = np.array([-560.0, FL + 4, 480.0]); f = W.unit(np.array([0.8, 0, 0.5])); s = np.cross(UP, f)
    for q in range(6):
        w.ring(c + f * (-62 + 25 * q) + UP * 92, f, (32, 40, 42, 41, 38, 30)[q], 24, 13, 10, RUBY if q in (1, 4) else W.BLUE)
    w.plate(c + f * 100 + UP * 118, W.unit(UP + f * 0.4), W.unit(f - UP * 0.5), (36, 34, 62), W.BLUE); w.plate(c + f * 126 + UP * 98, f, s, (22, 13, 34), RUBY); w.rod([c + f * 128 + UP * 92 + s * 10, c + f * 142 + UP * 78 + s * 14, c + f * 138 + UP * 50 + s * 16], 6, 6, 18, GOLD, normal=s)
    for e in (-1, 1):
        w.plate(c + f * 84 + UP * 140 + s * 28 * e, UP, s, (15, 7, 28), RUBY)
        for x in (-46, 50):
            w.plate(c + f * x + s * 20 * e + UP * 30, f, UP, (15, 15, 60), W.BLUE)
    w.part = "bale of hay"
    for x, y, z in ((-430, 0, 760), (-430, 0, 690), (-430, 1, 725), (560, 0, 360), (610, 0, 300)):
        c = np.array([x, FL + 30 + 56 * y, z], float); w.plate(c, UP, X, (62, 52, 24), GOLD)
        for e in (-1, 1):
            w.plate(c + X * 32 * e, UP, X, (62, 52, 24), GOLD); w.plate(c + X * 16 * e, X, UP, (66, 6, 55), W.BLUE)
    w.part = "tractor"; c = np.array([520.0, FL, 560.0]); f = W.unit(np.array([-0.6, 0, 0.8])); s = np.cross(UP, f); w.plate(c + f * 40 + UP * 70, UP, f, (44, 46, 104), JADE); w.plate(c - f * 34 + UP * 96, UP, f, (48, 13, 40), RUBY); w.plate(c + f * 56 + UP * 116, f, UP, (10, 10, 50), RUBY); w.plate(c - f * 56 + UP * 116, f, UP, (48, 8, 46), RUBY)
    for e in (-1, 1):
        w.ring(c - f * 34 + s * 50 * e + UP * 52, s, 42, 26, 19, 15, W.BLUE); w.ring(c - f * 34 + s * 50 * e + UP * 52, s, 16, 18, 13, 8, GOLD); w.ring(c + f * 78 + s * 36 * e + UP * 28, s, 21, 17, 13, 10, W.BLUE)
    w.part = "cat who has been told"; c = np.array([130.0, FL + 4, 800.0]); w.plate(c + UP * 30, W.unit(-Z + UP * 0.4), UP, (36, 34, 58), JADE); w.plate(c + UP * 74 - Z * 6, UP, X, (34, 32, 38), JADE); w.rod([c + X * 20 + UP * 6, c + X * 52 + UP * 7, c + X * 66 + UP * 34], 10, 10, 28, JADE, normal=Z)
    for e in (-1, 1):
        w.plate(c + UP * 98 + X * 12 * e, Z, UP, (12, 7, 18), JADE)
    w.part = "long table with pies"; c = np.array([300.0, FL, 800.0]); w.plate(c + UP * 60, UP, X, (62, 9, 190), W.BLUE)
    for x in (-84, 84):
        w.plate(c + X * x + UP * 28, X, UP, (54, 9, 52), GOLD)
    for q in range(4):
        w.ring(c + X * (-66 + 44 * q) + UP * 72, UP, 17, 12, 7, 9, GOLD); w.plate(c + X * (-66 + 44 * q) + UP * 76, UP, X, (24, 8, 24), RUBY)
    w.part = "string of lights"
    for a, b in ((0.10, 0.75), (2.4, 3.05)):
        A, B = on_(a, 40, 830), on_(b, 110, 830)
        for q in range(15):
            t = (q + 0.5) / 15; p = A + (B - A) * t - UP * 90 * math.sin(math.pi * t); w.plate(p, Z, UP, (13, 13, 19), (GOLD, JADE, RUBY)[q % 3])
        w.rod([A, (A + B) / 2 - UP * 78, B], 5, 5, 60, W.BLUE, normal=UP)


def build(w):
    ball_of_string(w)
    roof(w)
    everybody(w)
    town(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "string", "string round the outside", "loose end", "roof on posts", "street", "line painted on the pavement", "shop", "picture of the ball in a window", "awning", "barn with its doors open", "more string", "grain tower", "water tower", "wheat", "sunflower", "somebody walking round it with string", "string from hand to hand", "small child with one very short bit", "ladder", "man patting the top", "cow looking innocent", "bale of hay", "tractor", "cat who has been told", "long table with pies", "string of lights")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Nest", "membrane": "Rooftops", "cytoplasm": ("Sprig", "braid"), "sky": "Callboxes"}
FLORA = [
    {"species": "Maize", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Barley", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Sunflower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hops", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.51},
]
FAUNA = [
    {"species": "Goose", "element": "Mass", "count": 4},
    {"species": "Rootvole", "element": "Time", "count": 4},
    {"species": "Hydrochoerus", "element": "Charge", "count": 2},
    {"species": "Cicada", "element": "Space", "count": 4},
]
HIVES = []
