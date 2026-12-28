"""A weaving shop on the hill at Lyon, in 1839, with the big loom going."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, line

KEY = "wovenpicture"
SEED = 5317
NAME = "Everybody Who Saw It Said That It Was an Engraving"
DESCRIPTION = "There was a weaver in Lyon who had thought of a way to tell a loom what to do. It was a card with holes in it. Where there was a hole the hook went through and picked up its thread, and where there was not a hole it did not, and that was one line of the cloth. Then the next card came round. Some of the other weavers threw his loom in the river, because of what it would do to them. After he had died somebody made his portrait on it, in black and white silk, and he is sitting in a chair with a lot of little models behind him and a pair of compasses in his hand. You could not see the threads. It took twenty-four thousand cards. A man in London bought one, and he hung it on his wall, and when he had visitors he used to ask them how they thought it had been done. They said that it was an engraving. A duke said it, and he was looking at it from very near. The man in London was building an engine out of wheels, that was going to do sums. He had been thinking about the cards. The core is the picture, and it is still on the loom, and there is one card with a hole in the wrong place. Look at his ear."
ORIGIN = {
    "maker": "a weaver who had thought of a way to tell it",
    "today": "if there is a hole then pick up the thread",
    "needs": "a round picture of an old man\'s face with white hair and a high collar made of hundreds of small squares, long threads going up from it and down from it, a chain of white cards with holes in them going up over the top and down the other side, a tall loom with posts and a beam and rows of hooks, a weaver on a bench with his feet on two boards, a shuttle in the air, rolls of silk, bobbins on a rack, a boy holding a card up to the window, a river with a loom upside down in it, houses going up a hill, a gentleman with a tall hat and an eyeglass, an engine made of columns of number wheels, a moth, silk worms on their leaves, a pair of scissors and a lamp",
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
PORTRAIT = [
    ".......#######.......",
    ".....##ooooooo##.....",
    "....#ooooooooooo#....",
    "...#ooooooooooooo#...",
    "...oo+++++++++++oo...",
    "..oo++++++++++++ooo..",
    "..oo+++##+++##+++oo..",
    ".ooo++++++++++++++oo.",
    ".oo++####+++####++oo.",
    ".oo+++o#o+++o#o+++oo.",
    ".o#++++++++++++++#o..",
    "..#++++++#+++++++x...",
    "...+++++#++#+++++....",
    "...++o+++##+++o++....",
    "....++++++++++++.....",
    "....+++#######++.....",
    ".....+++ooooo++......",
    ".....#++++++++#......",
    "....ooo##++##ooo.....",
    "..##oooo####oooo##...",
    ".####oooo##oooo####..",
]


def folk(w, c, fwd, coat_, k=1.0, *a, **b):
    """Somebody of ordinary height, a hundred and thirty tall, beside the things of these scenes."""
    return man(w, c, fwd, coat_, 0.44 * k, *a, **b)


def picture(w):
    w.part = "silk of the picture"; n = 1100
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n; q = math.sqrt(1 - y * y); a = 2.399963 * i; d = np.array([q * math.cos(a), y, q * math.sin(a)])
        if d[2] > 0.44:
            continue
        w.plate(d * 478, d, W.unit(UP - d * d[1] + 0.001 * X), (17, 10, 62), JADE if int((d[0] + 2) * 12) % 3 else W.BLUE)
    for j in range(-2, 23):
        for i in range(-3, 24):
            ch = PORTRAIT[j][i] if 0 <= j < 21 and 0 <= i < 20 else "."; x, y = -(i - 9.5) * 35.0, (10 - j) * 35.0
            if x * x + y * y > 428 ** 2:
                continue
            c = np.array([x, y, math.sqrt(max(0, 505 ** 2 - x * x - y * y))]); d = W.unit(c * np.array([0.45, 0.45, 1])); T = {".": JADE, "#": RUBY, "o": W.BLUE, "+": GOLD, "x": JADE}[ch]; w.part = {".": "ground of the portrait", "#": "dark thread of the portrait", "o": "white hair and collar", "+": "face of the old man", "x": "wrong place in his ear"}[ch]; w.plate(c, d, UP, (31, 13, 31), T)
    w.part = "rim of the picture"
    for i in range(46):
        a = math.tau * i / 46; w.plate(np.array([462 * math.cos(a), 462 * math.sin(a), 236.0]), W.unit(np.array([math.cos(a), math.sin(a), 0.9])), np.array([-math.sin(a), math.cos(a), 0.0]), (24, 26, 58), GOLD)
    w.part = "long thread"
    for i in range(33):
        x = -400 + 25 * i; h = math.sqrt(max(0, 500 ** 2 - x * x)); z = -30 + 34 * (i % 3)
        for a, b in ((h + 14, 690.0), (-h - 14, FL + 60)):
            if abs(b - a) > 30 and math.hypot(x, b, z) < 1100:
                w.rod([np.array([x, a, z]), np.array([x, b, z])], 6, 6, 62, GOLD if i % 2 else W.BLUE, normal=Z)


def cards(w):
    r = np.random.default_rng(24000); n = 46
    for i in range(n):
        t = math.pi * (-0.16 + 1.32 * i / (n - 1)); R = 800 + 24 * math.sin(3 * t); c = np.array([R * math.cos(t) * 1.02, R * math.sin(t) * 0.98 - 20, 150.0 + 60 * math.cos(2 * t)])
        if c[1] < FL + 50 or np.linalg.norm(c) > 1090:
            continue
        o = W.unit(np.array([math.cos(t), math.sin(t), 0.0])); g = np.array([-math.sin(t), math.cos(t), 0.0]); w.part = "card with holes in it"
        for k in range(8):
            for m in range(2):
                if r.random() < 0.62 or k in (0, 7):
                    w.plate(c + Z * 25 * (k - 3.5) + g * 23 * (m - 0.5), o, Z, (21, 7, 24), W.BLUE)
        for e in (-1, 1):
            w.plate(c + g * 27 * e, o, Z, (5, 8, 206), W.BLUE)


def loom(w):
    w.part = "post of the loom"
    for x in (-590.0, 590.0):
        for z in (-150.0, 90.0):
            w.rod([np.array([x, FL, z]), np.array([x, 0.0, z]), np.array([x, 660.0, z])], 44, 44, 78, RUBY, normal=Z)
        for y in (FL + 120, 200):
            w.plate(np.array([x, y, -30.0]), X, Z, (38, 30, 194), RUBY)
    w.part = "beam of the loom"
    for z in (-150.0, 90.0):
        w.rod([np.array([-630.0, 684, z]), np.array([630.0, 684, z])], 42, 40, 84, RUBY, normal=Z)
    w.part = "row of hooks"
    for i in range(27):
        x = -520 + 40 * i; w.plate(np.array([x, 730.0, -30.0]), Z, UP, (9, 9, 46), GOLD); w.plate(np.array([x + 9, 757.0, -30.0]), Z, X, (9, 9, 26), GOLD)
    w.part = "bobbin on a rack"; a = 2.86; c = on_(a, FL, 830); f = -on_(a, 0, 1); s = np.cross(f, UP)
    for j in range(5):
        w.part = "rack"; w.plate(c + UP * (30 + 62 * j), UP, s, (26, 9, 330), RUBY); w.part = "bobbin on a rack"
        for i in range(7):
            m = c + s * (-138 + 46 * i) + UP * (58 + 62 * j) + f * 8; w.plate(m, f, UP, (26, 26, 28), (JADE, GOLD, W.BLUE, RUBY)[(i + 2 * j) % 4])
            for e in (-1, 1):
                w.plate(m + UP * 19 * e, UP, s, (32, 6, 32), GOLD if (i + 2 * j) % 4 != 1 else RUBY)
    w.part = "roll of silk"
    for i, (x, z) in enumerate(((430.0, 640.0), (496.0, 590.0), (462.0, 618.0))):
        g = W.unit(np.array([0.6, 0, 0.8])); c = np.array([x, FL + 30 + (52 if i == 2 else 0), z])
        for q in range(4):
            w.ring(c + g * (-66 + 44 * q), g, 27, 42, 9, 11, (JADE, GOLD, W.BLUE)[i])
        w.plate(c + g * 90, g, UP, (20, 8, 20), RUBY)


def shop(w):
    w.part = "floor of the shop"
    for i in range(-10, 11):
        for j in range(-5, 6):
            x, z = 84.0 * i, 168.0 * j + 84 * (i % 2)
            if x * x + z * z < 860 ** 2:
                w.plate(np.array([x, FL - 14, z]), UP, Z, (81, 15, 164), W.BLUE if (i + 2 * j) % 6 else RUBY)
    w.part = "weaver on his bench"; c = np.array([-90.0, FL + 2, 680.0]); f = W.unit(np.array([0.15, 0, -1.0])); s = np.cross(f, UP); w.plate(c + UP * 40, UP, s, (32, 11, 190), GOLD)
    for x in (-80, 80):
        w.plate(c + s * x + UP * 17, s, UP, (28, 11, 34), GOLD)
    w.plate(c + UP * 74, f, UP, (52, 34, 60), W.BLUE); w.plate(c + UP * 122, f, UP, (30, 30, 34), GOLD); w.plate(c + UP * 144, UP, f, (36, 10, 36), RUBY); w.part = "board for his foot"
    for e in (-1, 1):
        w.rod([c + UP * 48 + s * 14 * e + f * 14, c + UP * 46 + s * 15 * e + f * 52, c + UP * 14 + s * 16 * e + f * 62], 15, 15, 28, W.BLUE, normal=s); w.plate(c + s * 18 * e + f * 78 + UP * (5 + 7 * (e > 0)), W.unit(UP - f * 0.15 * (e > 0)), f, (24, 7, 92), RUBY); w.part = "arm of the weaver"; w.rod([c + UP * 94 + s * 32 * e, c + UP * 98 + s * 62 * e + f * 22, c + UP * 112 + s * 92 * e + f * 34], 13, 13, 30, W.BLUE, normal=UP); w.part = "board for his foot"
    w.part = "shuttle in the air"; b = np.array([110.0, FL + 156, 640.0]); w.plate(b, UP, X, (26, 20, 62), GOLD); w.plate(b + X * 42, UP, X, (15, 14, 20), RUBY); w.plate(b - X * 42, UP, X, (15, 14, 20), RUBY); w.rod([b - X * 54, b - X * 110 - UP * 10, b - X * 160 - UP * 6], 5, 5, 34, JADE, normal=UP)
    w.part = "boy holding a card up"; c = np.array([270.0, FL + 2, 720.0]); folk(w, c, W.unit(np.array([-0.5, 0, 0.85])), JADE, 0.80, GOLD, ((0.5, 1.5), (0.5, 1.5)), RUBY); w.part = "card in his hands"
    for x in range(5):
        for y in range(2):
            if (x + 2 * y) % 3:
                w.plate(c + np.array([-14.0 + 19 * (x - 2), 166 + 19 * y, 22]), Z, UP, (17, 6, 17), W.BLUE)
    w.part = "gentleman with an eyeglass"; c = np.array([-330.0, FL + 2, 680.0]); f = W.unit(np.array([0.7, 0, -0.55])); folk(w, c, f, W.BLUE, 1.12, GOLD, ((0.9, 0.7), (0.3, -0.9)), RUBY); w.plate(c + UP * 158, UP, f, (52, 7, 52), RUBY); w.plate(c + UP * 184, UP, f, (32, 42, 32), RUBY); w.ring(c + UP * 144 + f * 46, f, 13, 6, 6, 9, JADE)
    w.part = "engine made of number wheels"; a = 0.10; c = on_(a, FL, 830); f = -on_(a, 0, 1); s = np.cross(f, UP)
    for x in range(-2, 3):
        for y in range(6):
            w.part = "engine made of number wheels"; m = c + s * 74 * x + UP * (40 + 46 * y); w.ring(m, UP, 25, 30, 11, 12, GOLD if (x + y) % 3 else JADE)
        w.plate(c + s * 74 * x + UP * 160, f, UP, (13, 13, 290), W.BLUE)
    w.part = "frame of the engine"
    for y in (12, 312):
        w.plate(c + UP * y, UP, s, (84, 13, 392), RUBY)
    w.part = "window with the hill in it"
    for a in (2.45, 5.1, 4.3):
        c = on_(a, 40, 930); o = -on_(a, 0, 1); s = np.cross(o, UP)
        for x in range(-2, 3):
            for y in range(-3, 4):
                hill = y < x * 0.8 - 0.2; w.part = "house going up the hill" if hill else "window with the hill in it"; w.plate(c + s * 52 * x + UP * 52 * y, o, UP, (49, 9, 49), (GOLD if (x * 2 + y) % 4 == 0 else RUBY) if hill else JADE)
        w.part = "frame of a window"
        for e in (-1, 1):
            w.plate(c + s * 140 * e + o * 4, o, UP, (22, 24, 400), W.BLUE); w.plate(c + UP * 190 * e + o * 4, o, s, (22, 24, 262), W.BLUE)
    w.part = "wall of the shop"; n = 46
    for i in range(n):
        a = math.tau * i / n
        if math.sin(a) > 0.76:
            continue
        for j in range(3):
            w.plate(on_(a, FL + 34 + 68 * j, 985), on_(a, 0, 1), on_(a + 1.57, 0, 1), (64, 24, math.tau * 985 / n * 0.94), W.BLUE if (2 * i + j) % 7 else RUBY)


def small_things(w):
    w.part = "river with a loom in it"
    for i in range(14):
        a = 3.45 + 0.060 * i
        for j in range(3):
            w.plate(on_(a, FL + 4 + 4 * math.sin(2 * i + j), 690 + 58 * j), UP, on_(a + 1.57, 0, 1), (54, 9, 42), JADE)
    c = on_(3.8, FL + 40, 740); g = W.unit(np.array([0.5, 0.35, 0.6])); s = W.unit(np.cross(UP, g)); w.part = "loom upside down in the river"
    for e in (-1, 1):
        w.plate(c + s * 58 * e + UP * 24, s, W.unit(UP + g * 0.4), (20, 18, 150), RUBY); w.plate(c + UP * (22 + 38 * e), UP, s, (20, 16, 118), RUBY)
    w.part = "lamp"; c = np.array([20.0, FL + 2, 850.0]); w.ring(c + UP * 14, UP, 20, 24, 14, 9, GOLD); w.rod([c + UP * 26, c + UP * 62], 9, 9, 34, GOLD, normal=Z); w.ring(c + UP * 88, UP, 15, 46, 6, 9, W.BLUE); w.plate(c + UP * 82, Z, UP, (10, 10, 26), RUBY)
    w.part = "silk worm on its leaf"
    for x, z, t in ((-230.0, 820.0, 0.3), (-300.0, 790.0, -0.4), (150.0, 840.0, 0.2)):
        c = np.array([x, FL + 8, z]); g = np.array([math.cos(t), 0, math.sin(t)])
        for q in range(4):
            w.plate(c + g * (-36 + 24 * q), UP, g, ((26, 48, 44, 20)[q], 6, 23), JADE)
        for q in range(6):
            w.plate(c + g * (-24 + 10 * q) + UP * (11 + 6 * (q in (2, 3))), W.unit(UP + g * 0.4 * (q - 2.5) / 3), g, (13, 13, 9), W.BLUE)
    w.part = "moth"; c = np.array([360.0, -190.0, 720.0])
    w.plate(c, Z, UP, (12, 14, 46), W.BLUE)
    for e in (-1, 1):
        w.plate(c + np.array([33.0 * e, 16, -4]), W.unit(Z + X * 0.3 * e), W.unit(X * e + UP * 0.4), (42, 6, 52), GOLD); w.plate(c + np.array([25.0 * e, -20, -4]), W.unit(Z + X * 0.3 * e), W.unit(X * e - UP * 0.5), (30, 6, 34), RUBY); w.rod([c + UP * 24 + X * 4 * e, c + UP * 42 + X * 18 * e], 4, 4, 20, W.BLUE, normal=Z)
    w.part = "pair of scissors"; c = np.array([-120.0, FL + 6, 850.0])
    for e in (-1, 1):
        g = W.unit(np.array([1.0, 0, 0.26 * e])); w.plate(c + g * 38, UP, g, (12, 5, 74), W.BLUE); w.ring(c - g * 34, UP, 13, 7, 7, 9, RUBY)


def build(w):
    picture(w)
    cards(w)
    loom(w)
    small_things(w)
    shop(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "silk of the picture", "ground of the portrait", "dark thread of the portrait", "white hair and collar", "face of the old man", "wrong place in his ear", "rim of the picture", "long thread", "card with holes in it", "post of the loom", "beam of the loom", "row of hooks", "rack", "bobbin on a rack", "roll of silk", "floor of the shop", "weaver on his bench", "board for his foot", "arm of the weaver", "shuttle in the air", "boy holding a card up", "card in his hands", "gentleman with an eyeglass", "engine made of number wheels", "frame of the engine", "window with the hill in it", "house going up the hill", "frame of a window", "wall of the shop", "river with a loom in it", "loom upside down in the river", "lamp", "silk worm on its leaf", "moth", "pair of scissors")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Sewingmachine", "membrane": "Knitting", "cytoplasm": ("Hemming", "layers"), "sky": "Millchimneys"}
FLORA = [
    {"species": "Rose", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Teasel", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Cotton", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Actias", "element": "Mass", "count": 2},
    {"species": "Caligo", "element": "Time", "count": 2},
    {"species": "Silkmoth", "element": "Charge", "count": 4},
    {"species": "Cygnus", "element": "Space", "count": 2},
]
HIVES = []
