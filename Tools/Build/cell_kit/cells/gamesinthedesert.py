"""The town dump on the edge of a desert in New Mexico, in 1983, a good while after midnight."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "gamesinthedesert"
SEED = 5324
NAME = "They Buried Them at Night and Put Concrete on Top"
DESCRIPTION = "A company in California made a video game about a visitor from space who has got lost. One man had to write it, by himself, and he was given five weeks, because it had to be in the shops for Christmas. In the game you walk along and you fall down a hole. When you have got out of the hole you fall down it again. They made millions of them, and hardly anybody wanted one, and a good many people brought theirs back. So the lorries came to the desert in the night, one behind another, and tipped the games into a pit, and somebody poured concrete on the top. For thirty years people told each other about it, and nobody knew if it was true. The company did not like to talk about it. Then some people with a camera got a digger, and dug up the town dump on a windy day, with a crowd watching from behind a fence, and there they were. The man who wrote the game had come to see. He was very pleased. The core is a television, with the visitor down the hole. One of those games is in a museum now, and it still does not work very well."
ORIGIN = {
    "maker": "a Christmas that came too soon",
    "today": "if you can get out of the hole then try not to fall straight back in",
    "needs": "a great round television with two aerials and knobs and a picture made of squares, of a small visitor at the bottom of a hole, a pit in the sand full of game cartridges, a lorry tipping more of them in, two more lorries waiting with their lamps on, a concrete mixer pouring, a digger with a bucket full, a guard with a torch, a man in the pit holding one up, a crowd behind a wire fence, somebody filming, two boys with a sack and a bicycle, cactuses with their arms up, hills with flat tops, vultures on a post, a moon and stars",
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
PICTURE = ("......................",
           "......................",
           "......................",
           "GGGGGG..........GGGGGG",
           "GGGGGG..........GGGGGG",
           "GGGGGG..........GGGGGG",
           "GGGGGG....V..V..GGGGGG",
           "GGGGGG.....VV...GGGGGG",
           "GGGGGG....VVVV..GGGGGG",
           "GGGGGG...VV.V.V.GGGGGG",
           "GGGGGG...VVVVVV.GGGGGG",
           "GGGGGG...V.VV.V.GGGGGG",
           "GGGGGG....V..V..GGGGGG",
           "GGGGGGGGGGGGGGGGGGGGGG",
           "GGGGGGGGGGGGGGGGGGGGGG")


def television(w):
    size = 29.0; w.part = "picture made of squares"
    for row, line in enumerate(PICTURE):
        for col, ch in enumerate(line):
            x, y = -(col - 10.5) * size, (7 - row) * size + 20; d = W.unit(np.array([x, y, math.sqrt(520 ** 2 - x * x - y * y)]))
            w.plate(d * (478 if ch == "." else 500 if ch == "G" else 512), d, W.unit(UP - d * d[1]), (27, 12, 27), W.BLUE if ch == "." else JADE if ch == "G" else GOLD)
    w.part = "frame of the television"; P = []; a, b = 356.0, 262.0
    for q in range(64):
        t = math.tau * q / 64; x = a * np.sign(math.cos(t)) * abs(math.cos(t)) ** 0.42; y = 20 + b * np.sign(math.sin(t)) * abs(math.sin(t)) ** 0.42; P.append(np.array([x, y, math.sqrt(526 ** 2 - x * x - y * y)]))
    for q in range(64):
        m = (P[q] + P[(q + 1) % 64]) / 2; g = P[(q + 1) % 64] - P[q]; w.plate(m, W.unit(m), W.unit(g), (34, 36, np.linalg.norm(g) * 0.9), RUBY)
    w.part = "case of the television"; n = 760
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n; q = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([q * math.cos(t), y, q * math.sin(t)]); p = d * 486
        if p[2] > 0 and abs(p[0]) < 392 and abs(p[1] - 20) < 300:
            continue
        w.plate(p, d, W.unit(np.cross(UP, d) + 0.001 * X), (36, 12, 50), W.BLUE if i % 7 else RUBY)
    w.part = "knob of the television"
    for x in (-120, 0, 120):
        d = W.unit(np.array([x * 1.0, -345.0, 370.0])); w.ring(d * 512, d, 24, 24, 13, 11, GOLD); w.plate(d * 526, d, W.unit(UP - d * d[1]), (9, 16, 34), GOLD)
    w.part = "aerial"
    for e in (-1, 1):
        w.rod([np.array([60.0 * e, 500, 0]), np.array([420.0 * e, 940, 0])], 15, 15, 64, GOLD, normal=Z); w.plate(np.array([432.0 * e, 955, 0]), Z, UP, (34, 34, 34), RUBY)
    w.ring(UP * 506, UP, 70, 26, 26, 15, RUBY)


def cartridge(w, c, n, u, k, T):
    w.plate(c, n, u, (46 * k, 15 * k, 58 * k), T); w.plate(c + n * 10.5 * k + u * 6 * k, n, u, (34 * k, 5 * k, 32 * k), JADE if T != JADE else GOLD)


def wheel(w, c, axis, r, T):
    w.ring(c, axis, r * 0.76, 22, r * 0.42, 10, T); w.plate(c, axis, UP, (r * 0.6, 14, r * 0.6), GOLD)


def lorry(w, c, f, T, tip=0.0, mixer=False):
    s = np.cross(UP, f); w.part = "lorry" if not mixer else "concrete mixer"
    w.plate(c + UP * 46, UP, f, (72, 16, 300), RUBY if T != RUBY else W.BLUE)
    w.plate(c + f * 122 + UP * 96, UP, f, (98, 82, 66), T); w.plate(c + f * 158 + UP * 112, f, UP, (76, 5, 40), JADE if T != JADE else GOLD); w.plate(c + f * 122 + UP * 142, UP, f, (92, 9, 60), T)
    for e in (-1, 1):
        w.plate(c + f * 160 + s * 34 * e + UP * 64, f, UP, (17, 9, 17), GOLD)
        for x in (112, -52, -118):
            wheel(w, c + f * x + s * 50 * e + UP * 24, s, 25, RUBY if T != RUBY else W.BLUE)
    if mixer:
        g = W.unit(-f + UP * 0.32); b = c + f * 70 + UP * 104
        for q in range(7):
            w.ring(b + g * 32 * q, g, (34, 50, 60, 62, 56, 44, 30)[q], 30, 11, 14, T if q % 2 else JADE)
        return
    g = W.unit(f * math.cos(tip) + UP * math.sin(tip)); n = np.cross(s, g) * -1; b = c - f * 140 + UP * 62
    w.plate(b + g * 112, n, g, (104, 9, 224), T)
    for e in (-1, 1):
        for q in range(4):
            w.plate(b + g * (28 + 56 * q) + n * 38 + s * 54 * e, s, g, (66, 8, 52), T if q % 2 else W.BLUE)
    w.plate(b + g * 230 + n * 38, g, n, (104, 9, 66), T); w.part = "load of games"; r = np.random.default_rng(int(abs(c[0])) + 3)
    for q in range(10):
        cartridge(w, b + g * (30 + 44 * (q // 2)) + n * (24 + 14 * (q % 3)) + s * (-24 + 48 * (q % 2)), W.unit(n + 0.3 * r.normal(size=3)), W.unit(g + 0.4 * r.normal(size=3)), 0.62, GOLD)


def desert(w):
    r = np.random.default_rng(36); inpit = lambda x, z: (x / 290) ** 2 + ((z - 615) / 170) ** 2 < 1
    for i in range(-11, 12):
        for j in range(-11, 12):
            x, z = 80.0 * i, 80.0 * j
            if x * x + z * z > 900 ** 2 or inpit(x, z):
                continue
            w.part = "sand"; w.plate(np.array([x, FL - 14 + 7 * math.sin(x / 90 + z / 140), z]), W.unit(UP + 0.05 * r.normal(size=3)), X, (74, 14, 77), W.BLUE if (3 * i + j) % 7 else GOLD)
    w.part = "side of the pit"
    for q in range(30):
        t = math.tau * q / 30; d = np.array([290 * math.cos(t), 0, 170 * math.sin(t)]); g = W.unit(np.array([-290 * math.sin(t), 0, 170 * math.cos(t)])); o = np.cross(g, UP)
        for y in range(2):
            w.plate(np.array([0, FL - 42 - 56 * y, 615.0]) + d * (0.98 - 0.09 * y), W.unit(o + UP * 0.2), UP, (50, 14, 54), RUBY)
    w.part = "game in the pit"
    for i in range(150):
        t = math.sqrt((i + 0.5) / 150); a = 2.399963 * i; h = 88 * (1 - t * t) + 12 * r.random(); cartridge(w, np.array([230 * t * math.cos(a), FL - 124 + h, 615 + 128 * t * math.sin(a)]), W.unit(UP + 0.55 * r.normal(size=3)), W.unit(r.normal(size=3) * np.array([1, 0.1, 1])), 0.8, GOLD if i % 6 else RUBY)
    w.part = "hill with a flat top"
    for a0, wide, high in ((0.42, 0.22, 5), (2.80, 0.26, 6), (3.6, 0.2, 4), (5.9, 0.22, 5), (4.7, 0.3, 6)):
        for y in range(high):
            m = 9 - y // 2; half = wide * (1 - 0.07 * y)
            for q in range(m):
                a = a0 - half + 2 * half * (q + 0.5) / m; w.plate(on_(a, FL + 26 + 52 * y, 1010 - 7 * y), on_(a, 0.2, 1), on_(a + 1.57, 0, 1), (48, 26, 2 * half * 1010 / m * 0.93), RUBY if y == high - 2 else W.BLUE)
    w.part = "cactus"
    for a, R, k in ((0.62, 800, 1.0), (2.45, 820, 1.2), (2.62, 700, 0.8), (3.25, 860, 1.2), (0.0, 850, 1.1), (5.6, 800, 1.0), (4.0, 820, 1.1)):
        b = on_(a, FL, R); s = on_(a + 1.57, 0, 1)
        for q in range(5):
            w.ring(b + UP * (24 + 46 * q) * k, UP, 17 * k, 43 * k, 13 * k, 7, JADE)
        for e, h in ((-1, 82), (1, 116)):
            w.plate(b + s * 40 * e * k + UP * h * k, UP, s, (22 * k, 22 * k, 42 * k), JADE); w.plate(b + s * 62 * e * k + UP * (h + 48) * k, s, UP, (22 * k, 22 * k, 72 * k), JADE)


def everybody(w):
    lorry(w, np.array([-505.0, FL, 620.0]), W.unit(np.array([-1.0, 0, -0.35])), JADE, 0.62)
    lorry(w, on_(0.30, FL, 790), W.unit(on_(1.75, 0, 1)), RUBY); lorry(w, on_(6.12, FL, 780), W.unit(on_(1.45, 0, 1)), JADE)
    lorry(w, np.array([520.0, FL, 640.0]), W.unit(np.array([1.0, 0, -0.35])), RUBY, 0, True)
    w.part = "concrete"
    for q in range(6):
        w.plate(np.array([350.0 - 24 * q, FL + 66 - 7 * q * q, 700.0]), W.unit(UP + X * -0.3 * q), X, (34, 11, 27), W.BLUE)
    w.part = "digger"; c = np.array([-330.0, FL, 470.0]); f = W.unit(np.array([0.72, 0, 0.7])); s = np.cross(UP, f)
    for e in (-1, 1):
        w.rod([c + s * 46 * e + f * x + UP * y for x, y in ((-70, 14), (70, 14), (84, 34), (70, 52), (-70, 52), (-84, 34), (-70, 14))], 30, 12, 34, RUBY, normal=s)
    w.plate(c + UP * 72, UP, f, (104, 22, 130), GOLD); w.plate(c + UP * 122 - f * 14, UP, f, (70, 74, 62), GOLD); w.plate(c + UP * 126 + f * 20, f, UP, (52, 5, 46), JADE)
    A = c + UP * 92 + f * 66; B = c + UP * 250 + f * 150; C = c + UP * 126 + f * 264; w.rod([A, B, C], 26, 24, 56, GOLD, normal=s); w.plate(C - UP * 26 + f * 14, UP, f, (76, 34, 64), RUBY)
    for q in range(3):
        cartridge(w, C + UP * 8 + s * (-22 + 22 * q) + f * 14, W.unit(UP * 0.6 + s * (q - 1)), f, 0.55, JADE)
    w.part = "man holding one up"; c = np.array([30.0, FL - 22, 625.0]); folk(w, c, Z, W.BLUE, 1.2, GOLD, ((0.35, 1.5), (0.4, -0.7)), RUBY); cartridge(w, c + UP * 206 - X * 34 + Z * 22, Z, UP, 1.0, JADE)
    w.part = "guard with a torch"; c = np.array([-330.0, FL + 2, 810.0]); f = W.unit(np.array([0.9, 0, -0.35])); folk(w, c, f, RUBY, 1.0, GOLD, ((0.8, 0.2), (0.3, -0.8)), W.BLUE); w.plate(c + UP * 150, UP, f, (50, 9, 60), RUBY); w.plate(c + f * 74 + UP * 100, UP, f, (12, 12, 30), GOLD)
    w.part = "somebody filming"; c = np.array([350.0, FL + 2, 830.0]); f = W.unit(np.array([-0.9, 0, -0.4])); folk(w, c, f, JADE, 1.0, GOLD, ((0.7, 0.7), (0.7, 0.7)), W.BLUE); w.plate(c + f * 50 + UP * 134, UP, f, (26, 32, 58), RUBY); w.ring(c + f * 86 + UP * 134, f, 12, 13, 6, 8, GOLD)
    for e in (-1, 1):
        w.ring(c + f * (50 + 16 * e) + UP * 166, np.cross(UP, f), 12, 10, 7, 8, RUBY)
    w.part = "wire fence"
    for q in range(13):
        a = 2.50 + 0.075 * q; w.plate(on_(a, FL + 62, 790), on_(a, 0, 1), UP, (9, 9, 122), GOLD)
        for y in (34, 74, 114):
            w.plate(on_(a + 0.0375, FL + y, 790), on_(a, 0, 1), on_(a + 1.57, 0, 1), (5, 5, 48), W.BLUE)
    w.part = "crowd behind the fence"
    for q in range(8):
        a = 2.54 + 0.11 * q; folk(w, on_(a, FL + 2, 850), on_(a + math.pi, 0, 1), (JADE, RUBY, W.BLUE)[q % 3], 1.0 - 0.12 * (q % 3 == 1), GOLD, ((0.5, 0.5 + 0.3 * (q % 3)), (0.5, 0.2)), W.BLUE if q % 3 != 2 else RUBY)
    w.part = "boy with a sack"
    for q, (x, z) in enumerate(((-90.0, 930.0), (60.0, 940.0))):
        c = np.array([x, FL + 2, z]); f = W.unit(np.array([1.0, 0, 0.1])); folk(w, c, f, (JADE, RUBY)[q], 0.72, GOLD, ((0.5, -0.2), (0.7, 0.2)), W.BLUE)
        if q == 0:
            for i in range(22):
                y = 1 - 2 * (i + 0.5) / 22; m = math.sqrt(1 - y * y); a = 2.399963 * i; d = np.array([m * math.cos(a), y, m * math.sin(a)]); w.plate(c - f * 46 + UP * 60 + d * 30, d, W.unit(np.cross(d, UP) + 0.01 * X), (22, 8, 22), W.BLUE)
    w.part = "bicycle"; c = np.array([170.0, FL + 30, 930.0])
    for x in (-34, 34):
        w.ring(c + X * x, Z, 25, 7, 7, 14, JADE)
    w.rod([c - X * 34, c - X * 12 + UP * 36, c + X * 26 + UP * 36, c + X * 34], 7, 7, 34, RUBY, normal=Z); w.plate(c - X * 14 + UP * 46, UP, X, (13, 6, 25), GOLD); w.plate(c + X * 26 + UP * 50, X, UP, (7, 7, 22), GOLD)
    w.part = "vulture"
    for a in (2.98, 0.52):
        b = on_(a, FL, 720); f = -on_(a, 0, 1); s = np.cross(UP, f); w.plate(b + UP * 70, f, UP, (15, 15, 138), W.BLUE); w.plate(b + UP * 166, W.unit(f + UP * 0.4), UP, (38, 30, 50), RUBY)
        for e in (-1, 1):
            w.plate(b + UP * 164 + s * 27 * e, W.unit(s * e + f * 0.3), UP, (34, 7, 62), RUBY)
        w.plate(b + UP * 198 + f * 24, UP, f, (15, 15, 20), GOLD); w.plate(b + UP * 192 + f * 42, UP, f, (7, 8, 15), JADE)
    w.part = "moon"; c = on_(0.75, 560, 790); o = W.unit(-c); s = W.unit(np.cross(UP, o)); u = np.cross(o, s)
    for i in range(40):
        t = math.sqrt((i + 0.5) / 40); b = 2.399963 * i; w.plate(c + (s * math.cos(b) + u * math.sin(b)) * 80 * t, o, u, (23, 10, 23), GOLD)
    w.part = "star"; r = np.random.default_rng(8)
    for q in range(34):
        a = r.uniform(0, math.tau); y = r.uniform(420, 880); p = on_(a, y, math.sqrt(1080 ** 2 - y * y)); w.plate(p, W.unit(-p), UP, (17, 6, 17), W.BLUE)


def build(w):
    television(w)
    everybody(w)
    desert(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "picture made of squares", "frame of the television", "case of the television", "knob of the television", "aerial", "lorry", "concrete mixer", "load of games", "sand", "side of the pit", "game in the pit", "hill with a flat top", "cactus", "concrete", "digger", "man holding one up", "guard with a torch", "somebody filming", "wire fence", "crowd behind the fence", "boy with a sack", "bicycle", "vulture", "moon", "star")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Vultures", "membrane": "Caravan", "cytoplasm": ("Onduty", "clumps"), "sky": "Onlyresting"}
FLORA = [
    {"species": "JoshuaTree", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "BarrelCactus", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.58},
    {"species": "Ocotillo", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Pitaya", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Phrynosoma", "element": "Mass", "count": 3},
    {"species": "Heloderma", "element": "Time", "count": 3},
    {"species": "Geococcyx", "element": "Charge", "count": 2},
    {"species": "Uca", "element": "Space", "count": 2},
]
HIVES = []
