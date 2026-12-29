"""The little lift for the dinners, stuck between the kitchen and the ballroom since 1926."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "stillwobbling"
SEED = 5496
NAME = "It Is Still Wobbling"
DESCRIPTION = "It was the last pudding of the night. The cook put it in, and rang the bell, and pulled, and it went up a bit, and it stopped. The core is the pudding. It is a jelly, with a silver cover, and the cover has slipped, and you can see that it is in three colours and that it has got a cherry in it. Upstairs they were calling for it. Then the band went home. Then somebody bought the house, and somebody else, and they put up a wall. It has not stopped wobbling. It has been ready for a hundred years. There is a small mouse family who have the ropes. They swing, and they ring the bell on Sundays, and they bow when they go past. Nobody has ever touched it. The children did ask, and the grandmother said no. That is for the party, she said. It has not finished yet. Tonight somebody has knocked a hole in the wall, and there is a nose."
ORIGIN = {
    "maker": "the smallest mouse",
    "today": "who has bowed to it every day of her life",
    "needs": "a very big jelly in three colours with ridges and a cherry and a silver cover tipped up above it with a knob, a silver dish with handles, a shaft of bricks that goes away from you on both sides, two ropes with a pulley wheel at the top, rails with teeth, a hole with a nose and an eye, a small bell on a spring, mice on the ropes and one that bows, a champagne bottle and glasses, paper streamers, a party hat, a mask on a stick, a menu with 1926 on it, bricks flying, and the smallest mouse in a skirt",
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



FL = -690.0
GLYPH = {"A": "01110100011000111111100011000110001", "B": "11110100011000111110100011000111110", "C": "01110100011000010000100001000101110", "D": "11110100011000110001100011000111110", "F": "11111100001000011110100001000010000", "G": "01110100011000010111100011000101110", "H": "10001100011000111111100011000110001", "I": "01110001000010000100001000010001110", "K": "10001100101010011000101001001010001", "L": "10000100001000010000100001000011111", "M": "10001110111010110101100011000110001", "N": "10001110011010110011100011000110001", "P": "11110100011000111110100001000010000", "R": "11110100011000111110101001001010001", "S": "01111100001000001110000010000111110", "T": "11111001000010000100001000010000100", "V": "10001100011000110001100010101000100", "X": "10001100010101000100010101000110001", "Y": "10001100010101000100001000010000100", "Z": "11111000010001000100010001000011111", "0": "01110100011000110001100011000101110", "1": "00100011000010000100001000010001110", "2": "01110100010000100110010001000011111", "3": "11110000010000101110000010000111110", "4": "00010001100101010010111110001000010", "5": "11111100001111000001000011000101110", "6": "01110100001000011110100011000101110", "7": "11111000010001000100010000100001000", "8": "01110100011000101110100011000101110", "9": "01110100011000101111000010000101110", "E": "11111100001000011110100001000011111", "Q": "01110100011000110001101011001001101", "U": "10001100011000110001100011000101110", "J": "00111000100001000010000101001001100", "W": "10001100011000110101101011010101010", "O": "01110100011000110001100011000101110", "!": "00100001000010000100001000000000100"}


def write_(w, text, c, n, up, size, thick, t):
    """a line of letters made of upright and level strokes; c is its middle, size is one dot"""
    n = W.unit(n); s = W.unit(np.cross(n, up)); up = np.cross(s, n); wide = 6 * len(text) - 1
    for q, ch in enumerate(text):
        g = GLYPH.get(ch, "0" * 35)
        for row in range(7):
            col = 0
            while col < 5:
                if g[row * 5 + col] == "0":
                    col += 1; continue
                e = col
                while e < 5 and g[row * 5 + e] == "1":
                    e += 1
                w.plate(c + s * size * (q * 6 + (col + e - 1) / 2 - (wide - 1) / 2) + up * size * (3 - row), n, s, (size * 0.86, thick, size * (e - col) * 0.95), t); col = e
def jelly(w):
    w.part = "cherry"; c = np.array([20.0, 470.0, 210.0]); orb(w, c, 74, 34, RUBY, 13); w.rod([c + UP * 66, c + np.array([40.0, 130, 10]), c + np.array([100.0, 160, 20])], 11, 11, 36, JADE, normal=Z); w.part = "jelly in three colours"; n = 16
    for m in range(9):
        t = m / 8; y = -400.0 + 98 * m; R = 560.0 - 190 * t ** 1.5; sh = 26 * math.sin(m * 0.9); T = (GOLD, GOLD, GOLD, RUBY, RUBY, RUBY, JADE, JADE, JADE)[m]
        for q in range(n):
            a = 2 * math.pi * q / n
            for k, (da, dr, tw) in enumerate(((-0.10, 0.0, 0.55), (0.10, 0.0, -0.55))):
                b = a + da; o = np.array([math.sin(b), 0, math.cos(b)]); w.plate(o * (R + dr) + UP * y + X * sh, W.unit(o + np.cross(UP, o) * tw + UP * 0.25), UP, (2 * math.pi * R / n * 0.53, 19, 94), T)
    w.part = "top of the jelly"
    for m in range(3):
        w.ring(np.array([24.0, 436.0, 0]), UP, 330.0 - 104 * m, 17, 98, 22 - 7 * m, JADE)
    w.part = "shine on the jelly"
    for q in range(5):
        a = -0.62; o = np.array([math.sin(a), 0, math.cos(a)]); w.plate(o * (592 - 22 * q) + UP * (-190 + 104 * q), W.unit(o + UP * 0.2), UP, (30, 11, 70), W.BLUE)
    w.part = "silver dish"
    for m in range(3):
        w.ring(UP * (-466.0 - 16 * m), UP, 540.0 + 84 * m, 17, 80, 34 + 5 * m, W.BLUE if m != 1 else GOLD)
    w.part = "handle of the dish"
    for e in (-1, 1):
        w.rod([np.array([(720 + 90 * math.sin(a)) * e, -480 + 20 * math.sin(a), 130 * math.cos(a)]) for a in np.linspace(0, math.pi, 9)], 27, 27, 46, GOLD, normal=UP)


def cover(w):
    g = W.unit(np.array([0.42, 1.0, -0.12])); x = W.unit(np.cross(g, Z)); y = np.cross(g, x); c = np.array([130.0, 560.0, -40.0]); w.part = "silver cover tipped up"
    for m in range(5):
        b = 0.06 + 0.30 * m; R = 470.0 * math.cos(b); h = 330.0 * math.sin(b); n = max(9, int(2 * math.pi * R / 105))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; o = x * math.cos(a) + y * math.sin(a); p = c + o * R + g * h
            if 640 < np.linalg.norm(p) < 1094:
                w.plate(p, W.unit(o * math.cos(b) * 0.8 + g * math.sin(b) * 1.2), np.cross(g, o), (112, 14, 2 * math.pi * R / n - 5), W.BLUE if m % 2 else GOLD)
    w.part = "knob of the cover"; orb(w, c + g * 392, 46, 18, RUBY, 12)


def shaft(w):
    for k in range(9):
        z = 550.0 - 128 * k
        for e in (-1, 1):
            for q in range(9):
                p = np.array([890.0 * e, -560.0 + 108 * q, z + 60 * (q % 2)])
                if 650 < np.linalg.norm(p) < 1088 and not (e < 0 and 4 <= q <= 6 and k < 3):
                    w.part = "brick of the shaft"; w.plate(p, X, Z, (101, 22, 121), RUBY if (2 * q + k) % 5 else JADE)
    w.part = "rail with teeth"
    for e in (-1, 1):
        w.rod([np.array([800.0 * e, -700.0, 120.0]), np.array([800.0 * e, 700.0, 120.0])], 30, 26, 100, JADE, normal=X)
        for q in range(16):
            w.plate(np.array([770.0 * e, -640.0 + 86 * q, 120.0]), Z, X, (30, 24, 30), GOLD)
    w.part = "rope of the lift"
    for e in (-1, 1):
        w.rod([np.array([610.0 * e, -760.0, 420.0]), np.array([610.0 * e, 700.0, 420.0])], 25, 25, 50, GOLD, normal=Z); w.part = "pulley"; c = np.array([540.0 * e, 760.0, 420.0]); w.ring(c, Z, 78, 34, 24, 16, JADE); w.ring(c, Z, 26, 40, 17, 9, W.BLUE)
        for m in range(3):
            a = math.pi * m / 3; w.plate(c, Z, np.array([math.cos(a), math.sin(a), 0]), (13, 14, 120), RUBY)
        w.part = "rope of the lift"


def mouse(w, c, bow, k, T, skirt=False):
    g = W.unit(np.array([-0.5 * np.sign(c[0]) if abs(c[0]) > 1 else 0.3, 0.0, 1.0])); s = W.unit(np.cross(UP, g)); up = W.unit(UP + g * 0.7) if bow else UP; h = c + up * 92 * k
    for e in (-1, 1):
        w.ring(h + s * 14 * k * e + g * 28 * k + UP * 5, W.unit(g + s * 0.4 * e), 5, 7, 8, 6, W.BLUE); w.ring(h + s * 35 * k * e + UP * 36 * k, g, 20 * k, 9, 16 * k, 10, RUBY)
    w.plate(h + g * 44 * k - UP * 8, g, UP, (11, 13, 11), RUBY); orb(w, h, np.array([34, 32, 34]) * k, 20, T, 10)
    if skirt:
        for m in range(4):
            w.ring(c + up * (50 - 24 * m) * k, up, (24 + 17 * m) * k, 22 * k, 10, 9 + 3 * m, W.BLUE if m % 2 else RUBY)
    else:
        orb(w, c + up * 24 * k, np.array([40, 52, 38]) * k, 26, T, 11)
    for e in (-1, 1):
        a = c + up * 48 * k + s * 30 * e * k; w.rod([a, a + s * 46 * k * e + (UP * -20 if bow else UP * 50) * k], 11, 11, 26 * k, T, normal=g); w.rod([c - up * 20 * k + s * 18 * e * k, c - UP * 64 * k + s * 22 * e * k], 12, 12, 24 * k, T, normal=g)
    w.rod([c - g * 26 * k - UP * 14 * k, c - g * 60 * k + s * 40 * k - UP * 20 * k, c - g * 60 * k + s * 90 * k + UP * 20 * k], 8, 8, 28, RUBY, normal=UP)


def party(w):
    w.part = "mouse on the rope"; mouse(w, np.array([520.0, 330.0, 560.0]), False, 1.0, GOLD); mouse(w, np.array([-530.0, 170.0, 560.0]), False, 1.0, GOLD); mouse(w, np.array([530.0, -30.0, 590.0]), False, 0.9, GOLD); w.part = "mouse that bows"; mouse(w, np.array([-330.0, -480.0, 740.0]), True, 1.15, GOLD); w.part = "smallest mouse in a skirt"; mouse(w, np.array([-90.0, -500.0, 790.0]), True, 0.85, GOLD, True)
    w.part = "bell on a spring"; c = np.array([-280.0, 700.0, 600.0]); w.rod([c + np.array([30 * math.cos(a) - 60, 60 + 30 * math.sin(a) + 7 * a, 0]) for a in np.linspace(0, 9, 14)], 11, 11, 26, W.BLUE, normal=Z)
    for m in range(4):
        w.ring(c - UP * 22 * m, W.unit(UP + X * 0.2), 22 + 14 * m, 24, 12, 8 + 2 * m, GOLD)
    orb(w, c - UP * 92, 14, 7, RUBY, 8); w.part = "nose at the hole"; c = np.array([-740.0, 60.0, 520.0]); g = W.unit(np.array([0.65, 0, 1.0])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); orb(w, c + g * 60 - u * 30, np.array([46, 54, 56]), 26, GOLD, 12); w.ring(c + s * 70 + u * 60 + g * 20, g, 13, 14, 22, 9, JADE); w.ring(c + s * 70 + u * 60 + g * 12, g, 40, 13, 18, 14, W.BLUE); w.plate(c + s * 60 + u * 122 + g * 16, g, s, (22, 17, 84), RUBY); w.part = "face at the hole"
    for q in range(5):
        for m in range(4):
            p = c + s * (44 * q - 66) + u * (48 * m - 72) - g * 14
            w.plate(p, g, u, (41, 12, 45), GOLD)
    w.part = "brick flying"; r = np.random.default_rng(26)
    for q in range(12):
        p = np.array([-640.0 + 24 * q, 130 + 260 * math.sin(q * 1.9), 560.0 + 10 * q]); w.plate(p, W.unit(r.normal(size=3)), W.unit(r.normal(size=3)), (40, 26, 64), RUBY if q % 3 else JADE)
    w.part = "champagne bottle"; c = np.array([690.0, -500.0, 590.0]); d = W.unit(np.array([-0.3, 1.0, 0.1]))
    for m in range(5):
        w.ring(c + d * 42 * m, d, 42 - (8 * (m - 2) if m > 2 else 0), 39, 13, 11 - (m > 2) * 2, JADE)
    w.rod([c + d * 200, c + d * 270], 30, 30, 34, JADE, normal=Z); orb(w, c + d * 292, 21, 9, GOLD, 9); w.plate(c + d * 60 + Z * 52, Z, d, (52, 8, 60), W.BLUE); w.part = "glass"
    for x, y, z in ((560.0, -590.0, 690.0), (460.0, -610.0, 730.0)):
        c = np.array([x, y, z]); w.ring(c, UP, 27, 9, 20, 9, W.BLUE); w.rod([c + UP * 6, c + UP * 76], 9, 9, 34, W.BLUE, normal=Z)
        for m in range(3):
            w.ring(c + UP * (86 + 20 * m), UP, (18, 30, 36)[m], 18, 7, (6, 8, 9)[m], W.BLUE)
    w.part = "menu"; c = np.array([-640.0, -330.0, 640.0]); g = W.unit(np.array([0.35, 0.2, 1.0])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); write_(w, "1926", c + g * 13 + u * 74, g, u, 7.6, 12, GOLD)
    for m in range(5):
        w.plate(c + g * 12 - u * (6 + 20 * m), g, s, (6, 7, 110 - 26 * (m % 2)), JADE)
    for e in (-1, 1):
        w.plate(c + s * 45 * e, g, u, (87, 9, 236), W.BLUE)
    w.part = "paper streamer"
    for x0, y0, T, e in ((-560.0, 560.0, RUBY, 1), (330.0, 660.0, JADE, -1), (690.0, 480.0, GOLD, -1)):
        w.rod([np.array([x0 + 60 * e * k * 0.4 + 34 * math.cos(k * 1.3), y0 - 26 * k, 560.0 + 34 * math.sin(k * 1.3)]) for k in range(12)], 22, 6, 30, T, normal=UP)
    w.part = "party hat"; c = np.array([330.0, -560.0, 760.0]); d = W.unit(np.array([0.5, 1.0, 0.2]))
    for m in range(5):
        w.ring(c + d * 28 * m, d, 50 - 10 * m, 26, 9, 12 - 2 * m, RUBY if m % 2 else GOLD)
    orb(w, c + d * 148, 19, 9, W.BLUE, 9); w.part = "mask on a stick"; c = np.array([740.0, 200.0, 560.0]); g = W.unit(np.array([-0.5, 0, 1.0])); s = W.unit(np.cross(UP, g))
    for e in (-1, 1):
        w.ring(c + s * 44 * e, g, 34, 13, 24, 11, RUBY); w.plate(c + s * 92 * e + UP * 34, g, W.unit(UP + s * e), (20, 9, 62), GOLD)
    w.rod([c + s * 78 - UP * 20, c + s * 96 - UP * 190], 11, 11, 44, W.BLUE, normal=g)


def build(w):
    jelly(w)
    party(w)
    cover(w)
    shaft(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "cherry", "jelly in three colours", "top of the jelly", "shine on the jelly", "silver dish", "handle of the dish", "silver cover tipped up", "knob of the cover", "brick of the shaft", "rail with teeth", "rope of the lift", "pulley", "mouse on the rope", "mouse that bows", "smallest mouse in a skirt", "bell on a spring", "nose at the hole", "face at the hole", "brick flying", "champagne bottle", "glass", "menu", "paper streamer", "party hat", "mask on a stick")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Weddingcake", "membrane": "Itisquitesafe", "cytoplasm": ("Confetti", "streams"), "sky": "Cupcakes"}
FLORA = [
    {"species": "Rose", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "Cherry", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.49},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Peacock", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Lycosa", "element": "Charge", "count": 3},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
