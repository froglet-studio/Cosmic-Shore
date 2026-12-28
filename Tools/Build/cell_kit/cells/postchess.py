"""Two houses at the two ends of a chess board, four hundred miles apart by the road."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "postchess"
SEED = 5376
NAME = "He Has Been Thinking Since March"
DESCRIPTION = "They have never met. One of them put a card in a magazine, and the other one wrote back with a move on it, and that was in 1987. It is one card at a time. A good week is two moves. They do not write much else on the cards, but one winter it said knight takes bishop, sorry to hear about your knee. The postman reads them, as anybody would. He worked out some time ago who is winning, and he has not said. He walks a bit slower with the bad ones. Each of them has the board set out on a table that nobody is allowed to dust. Last year one of them sent a photograph of the table. The other one saw that a pawn was on the wrong square, and that it had been on the wrong square since 1999. The core is that pawn."
ORIGIN = {
    "maker": "two people with a stamp each",
    "today": "take your time",
    "needs": "a pawn as tall as a tower, a board under it with all that is left of the game, a black king who has sat down and a white queen who is bored, two knights who are horses and are eating the edge, a bishop with a mitre, a rook with somebody living in it, two houses with one lit window each and somebody in it with their chin on their hand, a long bridge of postcards going over the top from one house to the other, a postman with a bag in the middle of the board, a post box at each end, a cat who has moved a piece, a kettle, a clock with two faces that both stopped, a calendar with its pages coming off, taken pieces playing cards at the side, a spider who has joined two pieces up, a snail with the next move, and a very small board in each window that nobody may dust",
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
BOARD = -720.0
SQ = 158.0


def square(i, j, y=0.0):
    """The middle of a square of the board: i goes left, j comes towards you."""
    return np.array([SQ * (i - 3.5), BOARD + y, SQ * (j - 3.5) + 40.0])


def turned(w, c, shape, T, U, step=26.0, n0=7.0):
    """A thing made on a lathe: shape is a list of (height, radius)."""
    H = [p[0] for p in shape]; k = int((H[-1] - H[0]) / step)
    for i in range(k):
        h = H[0] + (H[-1] - H[0]) * (i + 0.5) / k; R = float(np.interp(h, H, [p[1] for p in shape])); w.ring(c + UP * h, UP, R, (H[-1] - H[0]) / k - 3, 11, max(6, int(R * math.tau / (4.0 * n0))), U if i % 6 == 5 else T)


def pawn(w):
    N = 600; w.part = "head of the pawn"
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)])
        if v > -0.86:
            grain = math.sin(9 * d[1] + 2.2 * math.sin(2.5 * a % math.tau) + 3 * d[0]); w.plate(d * 484, d, W.unit(np.cross(d, UP) + 0.001 * X), (50, 12, 60), GOLD if grain > 0.93 else W.BLUE)
    w.part = "collar of the pawn"
    for y, R, m, T in ((-452, 330, 34, RUBY), (-492, 372, 38, GOLD), (-530, 318, 32, RUBY)):
        w.ring(np.array([0.0, y, 0.0]), UP, R, 34, 44, m, T)
    w.part = "body of the pawn"
    for k in range(4):
        y = -568 - 36 * k; w.ring(np.array([0.0, y, 0.0]), UP, 250 + 34 * k + 6 * k * k, 33, 24, 28 + 5 * k, GOLD if k == 3 else W.BLUE)
    w.part = "face that the pawn would have"
    for e in (-1, 1):
        d = W.unit(np.array([0.27 * e, 0.12, 1.0])); w.plate(d * 506, d, UP, (34, 18, 62), RUBY)
        for q in range(4):
            b = -0.6 + 0.4 * q; p = np.array([132.0 * e + 74 * math.sin(b), 176 + 20 * math.cos(b) + 9 * math.sin(b) * e, 0]); p[2] = math.sqrt(506 ** 2 - p[0] ** 2 - p[1] ** 2); w.plate(p, W.unit(p), W.unit(np.array([1, -0.35 * math.sin(b) + 0.22 * e, 0.001])), (14, 16, 34), RUBY)
    for q in range(5):
        x = 32.0 * (q - 2); p = np.array([x, -86 - 4 * abs(q - 2) ** 1.5, 0]); p[2] = math.sqrt(506 ** 2 - p[0] ** 2 - p[1] ** 2); w.plate(p, W.unit(p), X, (14, 16, 29), RUBY)


def board(w):
    for i in range(8):
        for j in range(8):
            c = square(i, j); dark = (i + j) % 2; w.part = "dark square" if dark else "pale square"
            for a in (-1, 1):
                for b in (-1, 1):
                    p = c + np.array([39.0 * a, -9, 39.0 * b])
                    if np.linalg.norm(p) < 1135:
                        w.plate(p, UP, X, (74, 14, 74), JADE if dark else W.BLUE)
    w.part = "edge of the board"
    for q in range(20):
        t = -665 + 70.0 * q
        for p, u in ((np.array([t, BOARD - 4, 700.0]), X), (np.array([t, BOARD - 4, -620.0]), X), (np.array([662.0, BOARD - 4, t + 40]), Z), (np.array([-662.0, BOARD - 4, t + 40]), Z)):
            if np.linalg.norm(p) < 1120:
                w.plate(p, UP, u, (44, 34, 66), GOLD if q % 2 else RUBY)


def pieces(w):
    w.part = "black king who has sat down"; c = square(1, 6); turned(w, c, [(0, 62), (22, 62), (34, 44), (110, 34), (124, 48), (168, 58), (190, 40)], RUBY, GOLD); w.plate(c + UP * 218, Z, UP, (15, 14, 52), GOLD); w.plate(c + UP * 226 + X * 18, Z, X, (14, 14, 20), GOLD); w.plate(c + UP * 226 - X * 18, Z, X, (14, 14, 20), GOLD)
    for e in (-1, 1):
        w.plate(c + UP * 150 + X * 20 * e + Z * 62, Z, X, (6, 8, 21), W.BLUE); w.rod([c + UP * 24 + X * 26 * e + Z * 60, c + UP * 20 + X * 32 * e + Z * 98], 20, 18, 32, RUBY, normal=UP); w.rod([c + UP * 118 + X * 44 * e, c + UP * 88 + X * 66 * e + Z * 34, c + UP * 128 + X * 34 * e + Z * 62], 13, 13, 28, RUBY, normal=UP)
    w.part = "white queen who is bored"; c = square(6, 6); turned(w, c, [(0, 60), (22, 60), (36, 42), (128, 27), (142, 46), (158, 34), (204, 50), (216, 52)], W.BLUE, GOLD)
    for q in range(8):
        w.plate(c + on_(math.tau * q / 8, 236, 48), on_(math.tau * q / 8, 0, 1), UP, (17, 10, 36), GOLD)
    for e in (-1, 1):
        w.plate(c + UP * 186 + X * 18 * e + Z * 52, Z, X, (9, 7, 19), RUBY)
    w.plate(c + UP * 166 + Z * 48, Z, X, (9, 8, 13), RUBY); w.rod([c + UP * 122 - X * 34, c + UP * 108 - X * 70 + Z * 28, c + UP * 160 - X * 42 + Z * 50], 12, 12, 26, W.BLUE, normal=Z); w.part = "knight eating the edge"
    for i, j, f, T in ((0, 5, np.array([0.8, 0, 0.6]), W.BLUE), (7, 4, np.array([-0.9, 0, 0.3]), RUBY)):
        c = square(i, j); f = W.unit(-f); s = np.cross(UP, f); turned(w, c, [(0, 58), (20, 58), (36, 40), (66, 38)], T, GOLD)
        for k in range(5):
            w.plate(c + UP * (82 + 25 * k) + f * (4 + 5.0 * k * k * 0.5), W.unit(f + UP * 0.1), UP, (44 - 2 * k, 62 - 4 * k, 25), T); w.plate(c + UP * (88 + 25 * k) - f * (36 - 3.0 * k * k * 0.5), W.unit(-f), UP, (12, 18, 24), GOLD)
        h = c + UP * 194 + f * 66; g = W.unit(f - UP * 0.65); w.plate(h, np.cross(s, g), g, (40, 38, 94), T); w.plate(h + g * 48, g, s, (30, 10, 34), GOLD)
        for e in (-1, 1):
            w.plate(h - g * 38 + UP * 32 + s * 13 * e, s, UP, (13, 8, 28), T); w.plate(h - g * 14 + s * 21 * e + UP * 8, s, g, (12, 6, 14), GOLD)
    w.part = "bishop"; c = square(2, 7); turned(w, c, [(0, 56), (20, 56), (34, 36), (104, 26), (116, 42), (130, 30), (164, 42), (206, 12)], W.BLUE, JADE); w.plate(c + UP * 218, UP, X, (17, 17, 17), GOLD); w.plate(c + UP * 178 + Z * 38, Z, W.unit(UP + X), (8, 9, 46), RUBY); w.part = "rook with somebody living in it"; c = square(5, 7); turned(w, c, [(0, 64), (22, 64), (36, 48), (138, 44), (150, 60), (176, 60)], RUBY, GOLD)
    for q in range(6):
        w.plate(c + on_(math.tau * q / 6 + 0.5, 192, 54), on_(math.tau * q / 6 + 0.5, 0, 1), UP, (30, 13, 27), RUBY)
    w.plate(c + UP * 40 + Z * 52, Z, UP, (24, 9, 48), GOLD); w.plate(c + UP * 100 + Z * 50, Z, UP, (18, 9, 22), GOLD); folk(w, c + UP * 150, Z, JADE, 0.62, GOLD, ((0.3, 1.0), (0.3, 0.0)), W.BLUE); w.part = "thread between two pieces"; a, b = square(5, 7) + UP * 180 - X * 60, square(2, 7) + UP * 190 + X * 34
    for k in range(4):
        P = [a + (b - a) * t - UP * (13 + 17 * k) * 4 * t * (1 - t) - UP * 15 * k for t in np.linspace(0, 1, 9)]; w.rod(P, 3, 3, 40, W.BLUE, normal=UP)
    w.part = "spider"; c = (a + b) / 2 - UP * 62 + Z * 12; w.plate(c, Z, UP, (24, 20, 28), RUBY)
    for q in range(8):
        b2 = 0.35 + 0.33 * (q % 4) - 0.5; w.plate(c + np.array([25 * math.cos(b2) * (1 if q < 4 else -1), 25 * math.sin(b2), 0]), Z, np.array([math.cos(b2) * (1 if q < 4 else -1), math.sin(b2), 0]), (4, 4, 30), RUBY)
    w.part = "postman in the middle of the board"; c = square(3, 6) + X * 60; f = W.unit(np.array([-0.9, 0, 0.5])); folk(w, c, f, JADE, 1.25, GOLD, ((0.5, 0.7), (0.3, -0.2)), RUBY); s = np.cross(UP, f); w.plate(c + s * 40 + UP * 58, s, UP, (62, 22, 56), GOLD); w.plate(c + f * 48 + UP * 120, W.unit(-f + UP * 0.6), s, (30, 5, 44), W.BLUE); w.part = "snail with the next move"; c = square(4, 7) + np.array([-50.0, 0, 40])
    for k in range(3):
        w.ring(c + UP * 34, Z, 8 + 9 * k, 15, 7, 6 + 3 * k, GOLD if k % 2 else JADE)
    w.plate(c + UP * 8 + X * 4, UP, X, (15, 11, 74), W.BLUE); w.plate(c + UP * 72, W.unit(UP + Z), X, (34, 5, 48), W.BLUE)


def houses(w):
    """One at each end, and somebody in each with a chin on a hand."""
    for e in (-1, 1):
        c = np.array([860.0 * e, -330.0, 260.0]); f = W.unit(np.array([-0.75 * e, 0, 0.66])); s = np.cross(UP, f); T = RUBY if e > 0 else JADE; w.part = "house at the end"
        for i in range(-2, 3):
            for k in range(6):
                if abs(i) < 2 and k in (2, 3):
                    continue
                w.plate(c + s * 58 * i + UP * (56 * k - 150), f, UP, (54, 20, 52), T if (i + k) % 5 == 0 else W.BLUE)
        for i in range(-2, 3):
            for k in range(3):
                w.part = "roof of a house"; w.plate(c + s * 62 * i + UP * (190 + 38 * k) - f * 44 * k + f * 26, W.unit(UP + f * 0.9), s, (56, 13, 58), T)
        w.part = "chimney"; w.plate(c + s * 90 + UP * 306 - f * 70, f, UP, (40, 40, 100), GOLD); w.part = "lit window"
        for q in range(4):
            w.plate(c + s * (58 * q - 87) - f * 74 - UP * 10, f, UP, (54, 9, 108), GOLD)
        w.plate(c + f * 16 - UP * 70, UP, s, (56, 14, 190), GOLD); w.part = "somebody with a chin on a hand"; p = c - f * 20 - UP * 108; folk(w, p, f, JADE if e > 0 else RUBY, 1.0, GOLD, ((0.7, 1.3), (0.6, 0.2)), W.BLUE); w.part = "small board that nobody may dust"; b = c + f * 34 - UP * 58 + s * 40
        for i in range(4):
            for j in range(4):
                w.plate(b + s * 15 * (i - 1.5) + f * 13 * (j - 1.5), UP, s, (12, 6, 14), W.BLUE if (i + j) % 2 else RUBY)
        for q in range(4):
            w.plate(b + s * 15 * (q - 1.5) + f * 13 * ((q * 3) % 4 - 1.5) + UP * 15, UP, s, (7, 22, 7), GOLD if q % 2 else W.BLUE)
        w.part = "post box"; p = np.array([640.0 * e, BOARD - 20, 610.0])
        for k in range(4):
            w.ring(p + UP * (18 + 34 * k), UP, 34, 31, 13, 11, RUBY)
        w.ring(p + UP * 148, UP, 26, 13, 24, 9, RUBY); w.plate(p + UP * 104 + Z * 40, Z, X, (9, 8, 40), GOLD)
    w.part = "postcard going over"
    for q in range(25):
        t = (q + 0.5) / 25; a = math.pi * t; p = np.array([880 * math.cos(a), 60 + 760 * math.sin(a), 300 + 90 * math.sin(a)]); g = W.unit(np.array([-math.sin(a), 0.86 * math.cos(a), 0])); n = W.unit(Z + 0.35 * np.array([math.sin(5 * q), math.cos(3 * q), 0])); g = W.unit(g - n * (g @ n))
        if np.linalg.norm(p) > 1115:
            continue
        u = np.cross(n, g); w.part = "postcard going over"; w.plate(p, n, g, (62, 7, 84), W.BLUE); w.part = "stamp on a postcard"; w.plate(p + n * 7 + g * 27 + u * 16, n, g, (17, 6, 18), (RUBY, GOLD, JADE)[q % 3]); w.part = "move on a postcard"; w.plate(p + n * 7 - g * 14 + u * 13, n, g, (7, 6, 40), JADE); w.plate(p + n * 7 - g * 20 - u * 8, n, g, (7, 6, 28 + 5 * (q % 3)), JADE)


def others(w):
    w.part = "clock with two faces"; c = np.array([0.0, 700.0, 300.0])
    for e in (-1, 1):
        w.ring(c + X * 86 * e, Z, 66, 24, 15, 19, GOLD); w.plate(c + X * 86 * e - Z * 6, Z, UP, (84, 9, 84), W.BLUE); w.plate(c + X * 86 * e + UP * 17 + Z * 9, Z, UP, (8, 7, 38), RUBY); w.plate(c + X * (86 * e + 15) + Z * 9, Z, X, (8, 7, 30), RUBY); w.plate(c + X * 86 * e + UP * 86, UP, X, (22, 20, 34), RUBY)
    w.plate(c - UP * 84, UP, X, (40, 17, 330), RUBY); w.part = "page off the calendar"; r = np.random.default_rng(1987)
    for q in range(26):
        t = q / 25; p = np.array([560 - 130 * t + 60 * math.sin(7 * t), 560 - 900 * t, 560 + 80 * math.cos(6 * t)])
        if 620 < np.linalg.norm(p) < 1110:
            w.plate(p, W.unit(r.normal(0, 0.6, 3) + Z), W.unit(UP + r.normal(0, 0.4, 3)), (30, 5, 36), W.BLUE if q % 4 else RUBY)
    w.part = "cat who has moved a piece"; c = square(0, 7) + np.array([-30.0, 0, -40]); w.plate(c + UP * 42, W.unit(UP + X * 0.3), X, (44, 62, 60), GOLD); w.plate(c + UP * 96 + X * 20, UP, X, (38, 36, 38), GOLD); w.rod([c + UP * 50 + X * 26 + Z * 16, c + UP * 46 + X * 66 + Z * 20, c + UP * 26 + X * 88 + Z * 20], 13, 13, 24, GOLD, normal=Z)
    for e in (-1, 1):
        w.plate(c + UP * 122 + X * 20 + Z * 12 * e, X, UP, (13, 9, 18), GOLD)
    w.rod([c - X * 24 + UP * 16, c - X * 62 + UP * 20, c - X * 70 + UP * 64], 11, 11, 26, GOLD, normal=Z); w.part = "taken piece playing cards"; t0 = np.array([330.0, BOARD - 40, 790.0]); w.plate(t0 + UP * 46, UP, X, (74, 9, 96), GOLD); w.plate(t0 + UP * 20, X, UP, (15, 15, 42), RUBY)
    for q in range(4):
        a = math.pi / 2 * q + 0.7; p = t0 + on_(a, 0, 80); turned(w, p, [(0, 30), (12, 30), (22, 17), (56, 13), (62, 24), (70, 14)], (W.BLUE, RUBY)[q % 2], GOLD, 12.0, 4.0)
        for i in range(12):
            v = 1 - 2 * (i + 0.5) / 12; z = math.sqrt(1 - v * v); b = 2.4 * i; d = np.array([z * math.cos(b), v, z * math.sin(b)]); w.plate(p + UP * 88 + d * 18, d, W.unit(np.cross(d, UP) + 0.01 * X), (13, 6, 13), (W.BLUE, RUBY)[q % 2])
        w.plate(p + UP * 66 - on_(a, 0, 28), on_(a, 0, 1), UP, (17, 4, 24), JADE)
    w.part = "kettle"; c = np.array([-330.0, BOARD - 40, 800.0])
    for k in range(4):
        w.ring(c + UP * (14 + 22 * k), UP, (46, 48, 42, 30)[k], 20, 9, 12, JADE)
    w.plate(c + UP * 90, UP, X, (40, 9, 40), GOLD); w.rod([c + X * 46 + UP * 34, c + X * 82 + UP * 62, c + X * 92 + UP * 82], 14, 14, 24, JADE, normal=Z); w.rod([c - X * 36 + UP * 78, c - X * 30 + UP * 122, c + X * 26 + UP * 122, c + X * 32 + UP * 78], 9, 9, 28, GOLD, normal=Z)
    for k in range(5):
        w.part = "steam"; w.ring(c + X * (100 + 7 * k) + UP * (112 + 32 * k), UP, 11 + 5 * k, 11, 6, 7, W.BLUE)


def build(w):
    pawn(w)
    board(w)
    pieces(w)
    houses(w)
    others(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "head of the pawn", "collar of the pawn", "body of the pawn", "face that the pawn would have", "dark square", "pale square", "edge of the board", "black king who has sat down", "white queen who is bored", "knight eating the edge", "bishop", "rook with somebody living in it", "thread between two pieces", "spider", "postman in the middle of the board", "snail with the next move", "house at the end", "roof of a house", "chimney", "lit window", "somebody with a chin on a hand", "small board that nobody may dust", "post box", "postcard going over", "stamp on a postcard", "move on a postcard", "clock with two faces", "page off the calendar", "cat who has moved a piece", "taken piece playing cards", "kettle", "steam")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Chessmen", "membrane": "Chesswar", "cytoplasm": ("Pawn", "layers"), "sky": "Domes"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Holly", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Fritillary", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Acherontia", "element": "Mass", "count": 2},
    {"species": "Owl", "element": "Time", "count": 4},
    {"species": "Zebra", "element": "Charge", "count": 4},
    {"species": "Drongo", "element": "Space", "count": 3},
]
HIVES = []
