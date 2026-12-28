"""A music room in London, in the summer of 1761, with the windows open and nobody breathing."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "wetfingers"
SEED = 5331
NAME = "He Had Only Gone to Hear Somebody Play the Glasses"
DESCRIPTION = "In those days a man could fill a whole theatre by rubbing the tops of wine glasses with a wet finger. A visitor from America sat and listened, and thought that it was the loveliest sound he had ever heard, and that it was a very silly way of making it. There was water everywhere, and it took all afternoon to tune. So he went to a glass blower. He had thirty-seven bowls made, one inside another, on an iron rod, with no water in any of them, and he painted the edges in colours so that you could see which was which, and put a treadle under it, like the one on a spinning wheel. Then you only had to wet your fingers and sit down. He said that of all his inventions it was the one he liked best, and he had a good many, and one of them was the lightning rod. A queen had lessons. Mozart wrote for it. Then somebody said that it sent people mad, and that it could wake the dead, and made dogs go under the bed, and after that nobody would have one in the house. The core is the bowls, going round."
ORIGIN = {
    "maker": "a man who could not leave a thing alone",
    "today": "if your fingers are dry then it will not sing",
    "needs": "a great stack of glass bowls lying on its side on a rod, one inside another, with the edges painted by turns, two enormous hands with their fingers just touching the edges, a wheel with a belt and a treadle and a shoe on it, a man in spectacles with his hair down his back, a table of wine glasses with water spilt all round it, a bowl of water with a sponge, ladies in wide skirts who have fainted on to chairs, a small boy in a wig writing it down, a doctor with his fingers in his ears, a dog under a chair, a ghost who has come up through the floor to listen, a kite with a key on it in the corner, a stove, long windows with curtains, candles, and notes going round the room",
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
def bowls(w):
    w.part = "glass bowl"; T = (RUBY, W.BLUE, GOLD, W.BLUE, JADE, W.BLUE)
    for q in range(19):
        x = -432 + 48 * q; R = math.sqrt(500 ** 2 - x * x); n = int(R * math.tau / 74)
        for i in range(n):
            a = math.tau * (i + 0.5 * (q % 2)) / n; o = np.array([0.0, math.cos(a), math.sin(a)]); g = np.array([0.0, -math.sin(a), math.cos(a)]); d = W.unit(np.array([x, 0, 0]) + o * R); w.plate(d * 482, d, g, (30, 11, R * math.tau / n * 0.94), W.BLUE)
        w.part = "painted edge"; w.ring(np.array([x + 20.0, 0, 0]), X, R + 24 if q > 0 else R + 14, 10, 30, n, T[q % 6] if q % 2 == 0 else W.BLUE); w.part = "glass bowl"
    w.part = "iron rod"
    for e in (-1, 1):
        w.rod([X * 486 * e, X * 790 * e], 40, 40, 60, RUBY, normal=Z); w.ring(X * 560 * e, X, 62, 34, 26, 12, GOLD)
    w.part = "stand of the bowls"
    for e in (-1, 1):
        for y in range(8):
            w.plate(np.array([680.0 * e, -56 - 68 * y, 0]), X, UP, (110 - 5 * y, 44, 64), RUBY)
        w.plate(np.array([680.0 * e, FL + 14, 0]), UP, Z, (120, 30, 330), RUBY)


def hand(w, e):
    """One of the two enormous hands; e is the side it comes from, 1 for the left of the screen."""
    w.part = "enormous hand"; c = np.array([318.0 * e, -345.0, 545.0]); g = W.unit(np.array([-0.55 * e, 0.80, -0.10])); n = W.unit(np.array([0.30 * e, 0.30, 0.90])); n = W.unit(n - g * (n @ g)); s = np.cross(g, n)
    for i in range(3):
        for j in range(4):
            w.plate(c + g * (-34 + 34 * i) + s * (-51 + 34 * j) * (0.86 + 0.07 * i), n, g, (31, 36, 32), GOLD)
    for q in range(4):
        d = W.unit(g + s * (-0.36 + 0.24 * q)); b = c + g * 56 + s * (-54 + 36 * q); L = (3, 4, 4, 3)[q]
        for i in range(L):
            d = W.unit(d - n * 0.16); w.plate(b + d * 19, W.unit(np.cross(s, d)), d, (27, 27, 36), GOLD); b = b + d * 40
        w.part = "wet finger end"; w.plate(b + d * 10, W.unit(np.cross(s, d)), d, (25, 25, 20), JADE); w.part = "enormous hand"
    v = s if (s @ X) * e < 0 else -s; t = W.unit(g * 0.7 + v); b = c - g * 24 + v * 74
    for i in range(3):
        w.plate(b + t * 36 * i, n, t, (29, 29, 34), GOLD)
    w.part = "cuff with lace"
    for i in range(4):
        for j in range(9):
            a = math.tau * j / 9; o = s * math.cos(a) + n * math.sin(a); p = c - g * (70 + 32 * i) + o * (66 + 13 * i)
            if p[1] > FL + 10:
                w.plate(p, o, g, (46 + 8 * i, 11, 30), W.BLUE if i == 0 else RUBY)


def music_room(w):
    r = np.random.default_rng(48); w.part = "floor of the music room"
    for i in range(-11, 12):
        for j in range(-11, 12):
            x, z = 78.0 * i, 78.0 * j
            if x * x + z * z < 880 ** 2:
                w.plate(np.array([x, FL - 12, z]), UP, X if (i + j) % 2 else Z, (74, 12, 74), W.BLUE if (i + j) % 2 else (JADE if (i * 3 + j) % 4 == 0 else W.BLUE))
    n = 30
    for i in range(n):
        a = math.tau * (i + 0.5) / n
        if math.sin(a) > 0.76:
            continue
        s = on_(a + 1.57, 0, 1); f = -on_(a, 0, 1); win = i % 3 == 1; w.part = "wall of the music room"
        for y in range(9):
            if win and 1 <= y <= 7:
                continue
            w.plate(on_(a, FL + 36 + 72 * y, 960), f, s, (68, 22, 190), W.BLUE)
        if win:
            w.part = "long window"
            for y in range(6):
                for e in (-1, 1):
                    w.plate(on_(a, FL + 140 + 78 * y, 968) + s * 36 * e, f, UP, (62, 6, 70), JADE)
            w.part = "curtain"
            for e in (-1, 1):
                for y in range(7):
                    w.plate(on_(a, FL + 126 + 72 * y, 936) + s * (88 + 12 * math.sin(1.1 * y)) * e, W.unit(f + s * 0.4 * e), UP, (40, 11, 69), GOLD)
    w.part = "note going round the room"
    for q in range(22):
        a = 2.399963 * q; y = -300 + 50 * q; R = 700 + 40 * (q % 3)
        if math.sin(a) > 0.6 and abs(y) < 460:
            continue
        c = on_(a, y, R); f = on_(a, 0, -1); s = np.cross(f, UP); T = (RUBY, GOLD, JADE)[q % 3]; w.plate(c, f, W.unit(s + UP * 0.35), (27, 13, 37), T); w.plate(c + s * 16 + UP * 45, f, UP, (6, 9, 78), T); w.plate(c + s * 30 + UP * 72, f, W.unit(s - UP * 0.8), (13, 8, 34), T)


def lady(w, c, f, T, faint):
    s = np.cross(UP, f); w.part = "lady who has fainted" if faint else "lady in a wide skirt"
    if faint:
        for x in (-26, 26):
            for z in (-24, 24):
                w.plate(c + s * x + f * z + UP * 24, f, UP, (8, 8, 48), GOLD)
        w.plate(c + UP * 52, UP, f, (66, 9, 62), GOLD); w.plate(c - f * 34 + UP * 96, f, UP, (64, 8, 80), GOLD)
        for q in range(3):
            w.ring(c + f * (22 + 16 * q) + UP * (66 - 19 * q), W.unit(UP + f * 0.8), 34 + 11 * q, 24, 9, 11 + q, T)
        w.plate(c - f * 10 + UP * 92, W.unit(f + UP * 0.6), UP, (32, 22, 48), T); w.plate(c - f * 34 + UP * 132, UP, f, (28, 28, 30), GOLD); w.plate(c - f * 48 + UP * 146, W.unit(UP - f), f, (40, 34, 36), W.BLUE)
        for e in (-1, 1):
            w.plate(c + s * 42 * e + UP * 66, s, W.unit(-UP + s * 0.3 * e), (13, 12, 62), GOLD)
    else:
        folk(w, c, f, T, 1.0, GOLD, ((0.4, 0.8), (0.4, 0.8)), T)
        for q in range(4):
            w.ring(c + UP * (64 - 17 * q), UP, 26 + 13 * q, 20, 8, 9 + 2 * q, T)
        w.plate(c + UP * 158, UP, f, (36, 44, 36), W.BLUE)


def everybody(w):
    hand(w, 1); hand(w, -1); w.part = "wheel and treadle"; c = np.array([820.0, FL + 170, 60.0]); w.ring(c, X, 150, 34, 24, 26, GOLD)
    for q in range(6):
        a = math.tau * q / 6; o = np.array([0.0, math.cos(a), math.sin(a)]); w.plate(c + o * 76, X, o, (15, 13, 116), RUBY)
    w.ring(c, X, 22, 44, 16, 8, RUBY); w.part = "belt"
    for e in (-1, 1):
        w.rod([c + Z * 140 * e, np.array([782.0, 10, 34.0 * e])], 24, 7, 60, JADE, normal=Z)
    w.part = "shoe on the treadle"; t = np.array([10.0, FL + 34, 590.0]); w.plate(t, W.unit(UP + Z * 0.25), Z, (150, 15, 200), RUBY); w.plate(t + UP * 30 + Z * 4, W.unit(UP + Z * 0.25), Z, (50, 34, 128), JADE); w.plate(t + UP * 56 + Z * 14, W.unit(UP + Z * 0.25), X, (38, 13, 38), GOLD); w.plate(t + UP * 76 - Z * 34, Z, UP, (44, 44, 70), W.BLUE)
    w.part = "man in spectacles"; c = np.array([-230.0, FL + 2, 800.0]); f = W.unit(np.array([0.7, 0, 0.5])); s = np.cross(UP, f); folk(w, c, f, RUBY, 1.2, GOLD, ((0.5, 0.7), (0.5, 0.7)), W.BLUE)
    for e in (-1, 1):
        w.ring(c + UP * 154 + f * 26 + s * 12 * e, f, 10, 7, 5, 8, JADE); w.plate(c + UP * 140 + s * 24 * e - f * 4, s, UP, (20, 8, 56), W.BLUE)
    w.plate(c + UP * 138 - f * 22, f, UP, (44, 9, 66), W.BLUE)
    w.part = "table of wine glasses"; c = np.array([-420.0, FL, 640.0]); w.plate(c + UP * 70, UP, X, (120, 13, 230), RUBY)
    for x in (-96, 96):
        for z in (-46, 46):
            w.plate(c + X * x + Z * z + UP * 32, Z, UP, (13, 13, 63), RUBY)
    w.part = "wine glass"
    for q in range(10):
        b = c + X * (-92 + 46 * (q % 5)) + Z * (-28 + 56 * (q // 5)) + UP * 77; w.plate(b + UP * 3, UP, X, (24, 5, 24), W.BLUE); w.plate(b + UP * 18, Z, UP, (5, 5, 26), W.BLUE); w.ring(b + UP * 46, UP, 13, 30, 6, 7, W.BLUE); w.plate(b + UP * (36 + 2 * (q % 4)), UP, X, (16, 6 + 3 * (q % 4), 16), JADE)
    w.part = "water that has been spilt"
    for q in range(7):
        w.plate(np.array([-420.0 + 70 * math.cos(2.4 * q), FL + 3, 720.0 + 40 * math.sin(2.4 * q)]), UP, X, (34, 5, 52 - 4 * q), JADE)
    w.part = "bowl of water with a sponge"; c = np.array([190.0, FL, 700.0]); w.plate(c + UP * 34, Z, UP, (22, 22, 66), RUBY); w.ring(c + UP * 82, UP, 46, 28, 9, 14, GOLD); w.plate(c + UP * 86, UP, X, (60, 6, 60), JADE); w.plate(c + UP * 98 + X * 12, UP, X, (30, 20, 38), GOLD)
    for x, z, T, faint in ((440, 600, JADE, True), (560, 470, RUBY, True), (330, 780, RUBY, True), (-600, 440, JADE, True), (-90, 850, JADE, False), (520, 690, W.BLUE, False)):
        lady(w, np.array([float(x), FL + 2, float(z)]), W.unit(np.array([-x * 0.4, 0, 260.0 if faint else -300.0])), T, faint)
    w.part = "small boy in a wig"; c = np.array([70.0, FL + 2, 800.0]); f = W.unit(np.array([0.5, 0, 0.7])); s = np.cross(UP, f); folk(w, c, f, RUBY, 0.74, GOLD, ((0.8, 0.2), (0.8, 0.0)), W.BLUE); w.plate(c + UP * 110, UP, f, (34, 13, 36), W.BLUE)
    for e in (-1, 1):
        w.plate(c + UP * 96 + s * 18 * e, s, f, (13, 13, 22), W.BLUE)
    w.plate(c + f * 48 + UP * 74, W.unit(UP - f * 0.4), s, (34, 5, 52), W.BLUE); w.plate(c + f * 44 + UP * 92, s, W.unit(UP - f * 0.5), (5, 5, 42), JADE)
    w.part = "doctor with his fingers in his ears"; c = np.array([420.0, FL + 2, 830.0]); f = W.unit(np.array([-0.3, 0, 1.0])); folk(w, c, f, W.BLUE, 1.05, GOLD, ((0.1, 1.4), (0.1, 1.4)), W.BLUE); w.plate(c + UP * 160, UP, f, (54, 8, 54), RUBY); w.plate(c + UP * 178, UP, f, (34, 28, 34), RUBY)
    w.part = "dog under a chair"; c = np.array([560.0, FL + 12, 520.0]); w.plate(c + UP * 4, UP, Z, (26, 20, 40), W.BLUE); w.plate(c + Z * 34 + UP * 6, UP, Z, (24, 18, 24), W.BLUE)
    w.part = "ghost who has come to listen"; c = np.array([-560.0, FL + 40, 620.0])
    for y in range(6):
        w.ring(c + UP * (-24 + 34 * y) + X * 8 * math.sin(1.4 * y), UP, (62, 54, 46, 40, 36, 22)[y], 32, 9, (13, 12, 10, 9, 8, 6)[y], W.BLUE)
    for e in (-1, 1):
        w.plate(c + UP * 122 + np.array([24.0, 0, 30.0]) + W.unit(np.array([1.0, 0, -0.8])) * 13 * e, W.unit(np.array([0.8, 0, 1.0])), UP, (12, 9, 20), RUBY)
    w.part = "kite with a key on it"; c = on_(2.42, 90, 830); f = -on_(2.42, 0, 1); s = np.cross(f, UP)
    for e in (-1, 1):
        w.plate(c + s * 34 * e + UP * 28, f, W.unit(UP - s * 0.9 * e), (66, 7, 84), RUBY if e > 0 else GOLD); w.plate(c + s * 32 * e - UP * 46, f, W.unit(UP + s * 0.5 * e), (56, 7, 108), GOLD if e > 0 else RUBY)
    w.rod([c - UP * 112, c - UP * 190 + s * 26, c - UP * 280 - s * 10], 6, 6, 44, W.BLUE, normal=f); k = c - UP * 314 - s * 12; w.ring(k, f, 19, 9, 9, 10, GOLD); w.plate(k - UP * 48, f, UP, (10, 9, 60), GOLD); w.plate(k - UP * 68 + s * 13, f, s, (9, 9, 18), GOLD)
    w.part = "stove"; c = on_(0.36, FL, 810); f = -on_(0.36, 0, 1); s = np.cross(f, UP); w.plate(c + UP * 16, UP, s, (110, 15, 150), RUBY); w.plate(c + UP * 150, UP, s, (110, 15, 150), RUBY); w.plate(c - f * 44 + UP * 84, f, s, (118, 13, 140), RUBY); w.rod([c + UP * 160, c + UP * 420], 34, 34, 60, RUBY, normal=f)
    for e in (-1, 1):
        w.plate(c + s * 68 * e + UP * 84, s, f, (118, 12, 92), RUBY)
    for q in range(4):
        w.plate(c + s * (-36 + 24 * q) + UP * (46 + 8 * (q % 2)), f, W.unit(UP + s * 0.2 * (q - 1.5)), (17, 15, 46), GOLD)
    w.part = "candle"
    for q in range(12):
        a = math.tau * (q + 0.5) / 12
        if math.sin(a) > 0.8:
            continue
        c = on_(a, 120, 900); w.plate(c, UP, on_(a, 0, 1), (30, 7, 44), GOLD); w.plate(c + UP * 28, Z, UP, (12, 12, 46), W.BLUE); w.plate(c + UP * 64, on_(a, 0, 1), UP, (12, 10, 22), GOLD)


def build(w):
    bowls(w)
    everybody(w)
    music_room(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "glass bowl", "painted edge", "iron rod", "stand of the bowls", "enormous hand", "wet finger end", "cuff with lace", "floor of the music room", "wall of the music room", "long window", "curtain", "note going round the room", "lady who has fainted", "lady in a wide skirt", "wheel and treadle", "belt", "shoe on the treadle", "man in spectacles", "table of wine glasses", "wine glass", "water that has been spilt", "bowl of water with a sponge", "small boy in a wig", "doctor with his fingers in his ears", "dog under a chair", "ghost who has come to listen", "kite with a key on it", "stove", "candle")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Pomegranate", "membrane": "Stillgoinground", "cytoplasm": ("Sonata", "rings"), "sky": "Knowsthistune"}
FLORA = [
    {"species": "HoodLily", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.57},
    {"species": "Lotus", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Calla", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.43},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Betta", "element": "Mass", "count": 3},
    {"species": "Cotylorhiza", "element": "Time", "count": 3},
    {"species": "Carassius", "element": "Charge", "count": 3},
    {"species": "Clio", "element": "Space", "count": 3},
]
HIVES = []
