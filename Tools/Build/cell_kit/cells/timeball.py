"""The roof of an observatory on a hill at Greenwich, in 1833, at two minutes to one."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "timeball"
SEED = 5345
NAME = "At Twelve They Are Busy Looking at the Sun"
DESCRIPTION = "If you are on a ship then you have to know what time it is, exactly, or you will hit something. But the ships were in the river, and the good clock was up the hill. So they put a great red ball on a pole on the roof. At five minutes to one it goes up half way, and that means look. At two minutes to one it goes up to the top, and that means really look. And at one o'clock it falls down, and at that moment everybody on all of the ships in the river does something to a watch. It was the first thing that anybody ever did to tell a lot of people the time all at once. They do it at one and not at twelve, because at twelve everybody in the observatory is busy looking at the sun. It has gone wrong now and then. It blew off in a gale once, and nearly landed on somebody. It still goes up every day, although the ships have gone, and there are always some people standing on the grass, looking at it, and then at their telephones, and saying that it is right. The core is the ball. It is at the top. Do not blink."
ORIGIN = {
    "maker": "somebody who could see the river from the roof",
    "today": "at two minutes to one, really look",
    "needs": "a great red ball held at the top of its pole, with bands round it, a pole with four letters for the winds and a gold weathercock, a roof with two small towers and railings below it, a man with one hand on a lever and the other round a watch, astronomers with telescopes who are not looking, the hill with people lying on the grass, a line across the ground with somebody who has got one foot on each side of it, a river full of ships with a captain on every one holding a watch, a dog who always barks at it, a boy counting on his fingers, a clock with twenty-four hours on it, trees, deer, a kite, the domes of the town on the other bank, and a pigeon who has not been told",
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

FL = -590.0


def folk(w, c, fwd, coat_, k=1.0, *a, **b):
    """Somebody of ordinary height, a hundred and thirty tall, beside the things of these scenes."""
    return man(w, c, fwd, coat_, 0.44 * k, *a, **b)

def leafy(w, c, r, n, T, k=1.0, every=0, U=GOLD):
    """A round bush of leaves: n leaves, each tipped its own way, and one in every so many in another team."""
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n; m = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([m * math.cos(t), y, m * math.sin(t)]); w.plate(c + d * r, W.unit(d + 0.25 * np.array([math.sin(3 * i), math.cos(5 * i), math.sin(7 * i)])), W.unit(np.cross(d, UP) + 0.01 * X), (24 * k, 8 * k, 34 * k), U if every and i % every == every - 1 else T)
def great_ball(w):
    w.part = "red ball"
    for i in range(1, 15):
        lat = math.pi * (i / 15 - 0.5); m = max(6, int(38 * math.cos(lat)))
        for q in range(m):
            a = math.tau * (q + 0.5 * (i % 2)) / m; d = np.array([math.cos(lat) * math.cos(a), math.sin(lat), math.cos(lat) * math.sin(a)]); w.plate(d * 480, d, W.unit(UP - d * d[1]), (math.tau * 480 * math.cos(lat) / m * 0.95, 15, 97), RUBY)
    w.part = "band round the ball"
    w.ring(np.zeros(3), UP, 512, 40, 24, 64, GOLD)
    for q in range(4):
        a = math.pi * q / 4 + 0.39
        for i in range(44):
            t = math.tau * i / 44; d = np.array([math.cos(t) * math.cos(a), math.sin(t), math.cos(t) * math.sin(a)])
            if abs(d[1]) < 0.94 and abs(d[1]) > 0.06:
                w.plate(d * 500, d, W.unit(UP - d * d[1]), (19, 15, 64), GOLD)
    w.part = "pole"
    for y in range(4):
        w.ring(np.array([0.0, 516 + 58 * y, 0]), UP, 26, 55, 15, 9, W.BLUE)
    w.part = "arm for a wind"; y = 700.0
    for q, (g, ch) in enumerate(((X, "W"), (-X, "E"), (Z, "S"), (-Z, "N"))):
        w.rod([np.array([0, y, 0]) + g * 34, np.array([0, y, 0]) + g * 140, np.array([0, y, 0]) + g * 230], 13, 13, 66, GOLD, normal=UP); write_(w, ch, np.array([0, y + 58, 0]) + g * 236, Z, UP, 13, 13, RUBY)
    w.part = "weathercock"; c = np.array([0.0, 850.0, 0.0]); w.plate(c - UP * 60, Z, UP, (13, 13, 100), W.BLUE)
    for q in range(5):
        w.plate(c + X * (-70 + 34 * q) + UP * (abs(q - 2) * 14), Z, X, ((56, 66, 60, 60, 70)[q], 13, 32), GOLD)
    w.plate(c - X * 96 + UP * 58, Z, X, (30, 13, 34), GOLD); w.plate(c - X * 122 + UP * 56, Z, X, (9, 11, 17), RUBY); w.plate(c - X * 96 + UP * 84, Z, X, (17, 9, 30), RUBY)
    for q in range(4):
        w.plate(c + X * (96 + 11 * q) + UP * (62 - 28 * q), Z, W.unit(X + UP * (0.9 - 0.5 * q)), (15, 9, 60), JADE)


def roof(w):
    w.part = "roof of the observatory"
    for y, R in ((-558, 210), (-530, 170), (-506, 120)):
        w.ring(np.array([0.0, y, 0]), UP, R, 24, 60, int(R / 9), W.BLUE)
    w.part = "small tower"
    for e in (-1, 1):
        b = np.array([330.0 * e, FL, 300.0])
        for y in range(4):
            w.ring(b + UP * (30 + 58 * y), UP, 66, 55, 17, 12, W.BLUE); w.plate(b + UP * (30 + 58 * y) + Z * 66, Z, UP, (30, 13, 36), RUBY) if y % 2 else None
        for q in range(3):
            w.ring(b + UP * (262 + 26 * q), UP, 72 - 24 * q, 24, 26, 12 - 3 * q, JADE)
        w.plate(b + UP * 350, Z, UP, (13, 13, 44), GOLD)
    w.part = "railing"
    for q in range(23):
        a = 0.70 + 1.74 * q / 22; p = on_(a, FL + 30, 470); w.plate(p, on_(a, 0, 1), UP, (10, 10, 60), RUBY); w.plate(p + UP * 34, UP, on_(a + 1.57, 0, 1), (14, 9, 36), GOLD)


def hill(w):
    r = np.random.default_rng(74)
    for i in range(-11, 12):
        for j in range(-11, 12):
            x, z = 78.0 * i + 39 * (j % 2), 78.0 * j; R = math.hypot(x, z)
            if R > 880:
                continue
            if z < -230 + 60 * math.sin(x / 200):
                h = 11 * math.sin(x / 44 + z / 70); w.part = "river"; w.plate(np.array([x, FL - 26 + h, z]), W.unit(UP - X * 0.2 * math.cos(x / 44 + z / 70)), X, (74, 9, 70), W.BLUE)
            else:
                w.part = "grass of the hill"; w.plate(np.array([x, FL - 14 + 6 * r.random(), z]), W.unit(UP + 0.05 * r.normal(size=3)), X, (75, 14, 75), JADE if (i + 2 * j) % 3 else W.BLUE)
    w.part = "line across the ground"
    for q in range(7):
        w.plate(np.array([40.0, FL + 1, 500 + 58 * q]), UP, Z, (15, 9, 56), GOLD)
    w.part = "tree"
    for a, R, k in ((0.06, 800, 1.0), (0.26, 850, 1.2), (2.86, 850, 1.2), (3.08, 800, 1.0), (0.50, 860, 0.9), (2.62, 870, 0.9)):
        b = on_(a, FL, R); w.rod([b, b + UP * 70 * k, b + UP * 150 * k], 28 * k, 28 * k, 50, RUBY, normal=Z); leafy(w, b + UP * 220 * k, 88 * k, 44, JADE, 1.1 * k)
    w.part = "house on the other bank"
    for q in range(24):
        a = 3.42 + 2.44 * q / 23; h = 90 + 60 * ((q * 0.618) % 1); w.plate(on_(a, FL + h / 2, 985), on_(a, 0, 1), UP, (92, 34, h), W.BLUE); w.plate(on_(a, FL + h + 20, 975), W.unit(UP - on_(a, 0, 0.7)), on_(a + 1.57, 0, 1), (44, 11, 92), RUBY)
    w.part = "dome of the town"
    for a, k in ((4.4, 1.2), (5.05, 1.0)):
        b = on_(a, FL + 130, 900)
        for y in range(4):
            w.ring(b + UP * 36 * y * k, UP, (62, 60, 46, 22)[y] * k, 34 * k, 14, (12, 12, 10, 6)[y], JADE if y else W.BLUE)
        w.plate(b + UP * 160 * k, Z, UP, (11, 11, 50 * k), GOLD)


def ships(w):
    for m, (a, R, k) in enumerate(((3.55, 700, 1.0), (3.95, 740, 1.15), (4.40, 680, 1.1), (4.90, 720, 1.2), (5.35, 700, 1.0), (5.80, 700, 1.1))):
        c = on_(a, FL + 6, R); g = on_(a + 1.57, 0, 1); o = on_(a, 0, 1); w.part = "ship"
        for q in range(7):
            w.plate(c + g * 30 * (q - 3) * k + UP * (20 + 3 * (q - 3) ** 2) * k, o, g, (36 * k, (30, 46, 54, 56, 54, 44, 24)[q] * k, 29 * k), RUBY if m % 2 else GOLD)
        for x, h in ((-52, 210), (14, 250), (66, 180)):
            w.rod([c + g * x * k + UP * 48 * k, c + g * x * k + UP * h * 0.6 * k, c + g * x * k + UP * h * k], 9, 9, 60, GOLD if m % 2 else RUBY, normal=o)
            for y in range(3):
                w.plate(c + g * x * k + UP * (86 + (h - 110) / 2.6 * y) * k - o * 13, o, g, ((h - 110) / 2.6 * 0.86 * k, 7, (62 - 12 * y) * k), W.BLUE)
        w.part = "captain with a watch"; folk(w, c + g * 78 * k + UP * 58 * k, -o, JADE, 0.75, GOLD, ((1.1, 0.9), (0.8, 0.4)), W.BLUE)


def everybody(w):
    w.part = "man with his hand on a lever"; c = np.array([-190.0, FL + 4, 560.0]); f = W.unit(np.array([0.8, 0, 0.35])); folk(w, c, f, W.BLUE, 1.35, GOLD, ((1.1, 0.2), (0.6, 0.6)), RUBY); w.rod([c + f * 104 + UP * 4, c + f * 96 + UP * 70, c + f * 84 + UP * 126], 14, 14, 40, RUBY, normal=np.cross(UP, f)); w.plate(c + f * 112 + UP * 10, UP, f, (70, 20, 70), GOLD); w.ring(c + UP * 180, UP, 25, 26, 13, 10, RUBY)
    w.part = "astronomer who is not looking"
    for x, z, ff in ((210.0, 560.0, (0.5, 0.86)), (330.0, 620.0, (-0.3, 0.95))):
        c = np.array([x, FL + 4, z]); f = W.unit(np.array([ff[0], 0, ff[1]])); folk(w, c, f, RUBY, 1.25, GOLD, ((1.0, 0.5), (0.8, 0.4)), W.BLUE); g = W.unit(f + UP * 0.8); b = c + f * 70 + UP * 140
        for q in range(4):
            w.ring(b + g * 40 * q, g, 13 + 4 * q, 38, 9, 8, GOLD if q % 2 else JADE)
        for e in (-1, 1):
            w.rod([b + g * 40, b + g * 40 - UP * 80 + np.cross(UP, f) * 26 * e, b * np.array([1, 0, 1]) + UP * (FL + 5) + np.cross(UP, f) * 50 * e + f * 28], 8, 8, 56, W.BLUE, normal=f)
    w.part = "somebody lying on the grass"
    for x, z, a, T in ((-420.0, 700.0, 0.4, GOLD), (-520.0, 600.0, 0.9, RUBY), (-300.0, 800.0, 0.2, W.BLUE), (450.0, 740.0, 2.6, GOLD), (540.0, 620.0, 2.2, RUBY)):
        c = np.array([x, FL + 14, z]); g = W.unit(np.array([math.cos(a), 0, math.sin(a)])); s = np.cross(UP, g); w.plate(c, UP, g, (50, 26, 66), T); w.ring(c + g * 54 + UP * 4, g, 14, 22, 9, 8, GOLD)
        for e in (-1, 1):
            w.plate(c - g * 66 + s * 13 * e, UP, g, (18, 18, 66), RUBY if T != RUBY else JADE); w.plate(c + g * 44 + s * 38 * e, UP, W.unit(g + s * 0.8 * e), (12, 12, 50), T)
    w.part = "somebody with one foot on each side"; c = np.array([40.0, FL + 4, 790.0]); folk(w, c + UP * 20, -Z, GOLD, 1.2, GOLD, ((0.3, 1.2), (0.3, 1.2)), GOLD)
    for e in (-1, 1):
        w.plate(c + X * 34 * e + UP * 20, Z, W.unit(UP - X * 0.55 * e), (22, 22, 50), W.BLUE); w.plate(c + X * 48 * e + UP * 4, UP, Z, (22, 9, 36), RUBY)
    w.part = "dog who always barks at it"; c = np.array([170.0, FL + 4, 800.0]); f = W.unit(np.array([-0.3, 0, -0.95])); s = np.cross(UP, f); w.plate(c + UP * 34, UP, f, (30, 30, 68), W.BLUE); w.plate(c + UP * 66 + f * 42, W.unit(UP - f * 0.5), W.unit(f + UP * 0.6), (28, 26, 40), RUBY); w.plate(c + UP * 48 - f * 44, UP, W.unit(UP - f), (8, 8, 38), RUBY)
    for e in (-1, 1):
        for x in (-24, 26):
            w.plate(c + f * x + s * 10 * e + UP * 9, f, UP, (9, 9, 22), W.BLUE)
    w.part = "boy counting on his fingers"; c = np.array([-90.0, FL + 4, 830.0]); folk(w, c, -Z, JADE, 0.85, GOLD, ((0.9, 1.0), (0.9, 1.0)), RUBY); w.plate(c + UP * 132, UP, Z, (40, 11, 48), RUBY)
    w.part = "clock with twenty-four hours on it"; c = np.array([510.0, FL + 150, 470.0]); f = W.unit(np.array([-0.55, 0, 0.83])); s = np.cross(UP, f); w.plate(c - UP * 104, f, UP, (90, 40, 92), W.BLUE); w.ring(c, f, 78, 24, 17, 22, GOLD); w.plate(c - f * 4, f, UP, (108, 8, 108), W.BLUE)
    for h in range(24):
        a = math.tau * h / 24; o = UP * math.cos(a) - s * math.sin(a); w.plate(c + f * 5 + o * 56, f, o, (5, 7, 15), RUBY)
    for a, L in ((math.tau * 12.97 / 24, 34), (math.tau * 58 / 60, 50)):
        o = UP * math.cos(a) - s * math.sin(a); w.plate(c + f * 14 + o * L / 2, f, o, (8, 5, L), JADE)
    w.part = "deer"
    for x, z, h in ((-600.0, 380.0, 1), (-660.0, 280.0, 0), (640.0, 300.0, 1)):
        c = np.array([x, FL + 4, z]); f = W.unit(np.array([-np.sign(x) * 0.8, 0, 0.6])); s = np.cross(UP, f); w.plate(c + UP * 74, UP, f, (36, 38, 88), GOLD); w.plate(c + UP * 112 + f * 52, f, UP, (20, 20, 60), GOLD); w.plate(c + UP * 142 + f * 68, UP, f, (20, 20, 42), GOLD)
        for e in (-1, 1):
            for y in (-32, 32):
                w.plate(c + f * y + s * 13 * e + UP * 27, f, UP, (9, 9, 56), GOLD)
            if h:
                w.rod([c + UP * 154 + f * 58 + s * 8 * e, c + UP * 190 + f * 50 + s * 30 * e, c + UP * 222 + f * 64 + s * 26 * e], 7, 7, 30, RUBY, normal=f)
    w.part = "kite"; c = np.array([-640.0, 330.0, 470.0]); f = W.unit(np.array([0.7, -0.3, 0.6])); u = W.unit(UP - f * f[1]); s = np.cross(u, f)
    for e in (-1, 1):
        w.plate(c + s * 24 * e + u * 20, f, W.unit(u + s * 0.7 * e), (44, 6, 62), GOLD if e > 0 else RUBY); w.plate(c + s * 18 * e - u * 34, f, W.unit(u - s * 0.4 * e), (34, 6, 66), RUBY if e > 0 else GOLD)
    for q in range(5):
        w.plate(c - u * (84 + 26 * q) + s * 12 * math.sin(2 * q), f, s, (9, 5, 28), JADE)
    w.part = "pigeon who has not been told"; c = np.array([120.0, 490.0, 210.0]); g = W.unit(np.array([-0.8, 0, 0.6])); w.plate(c + UP * 30, W.unit(UP - g * 0.3), g, (30, 30, 54), W.BLUE); w.plate(c + UP * 58 + g * 24, UP, g, (18, 20, 20), JADE); w.plate(c + UP * 56 + g * 40, UP, g, (7, 6, 12), GOLD)


def build(w):
    great_ball(w)
    roof(w)
    everybody(w)
    ships(w)
    hill(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "red ball", "band round the ball", "pole", "arm for a wind", "weathercock", "roof of the observatory", "small tower", "railing", "river", "grass of the hill", "line across the ground", "tree", "house on the other bank", "dome of the town", "ship", "captain with a watch", "man with his hand on a lever", "astronomer who is not looking", "somebody lying on the grass", "somebody with one foot on each side", "dog who always barks at it", "boy counting on his fingers", "clock with twenty-four hours on it", "deer", "kite", "pigeon who has not been told")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Stargazers", "membrane": "Starbear", "cytoplasm": ("Gull", "streams"), "sky": "Rightthroughthemiddle"}
FLORA = [
    {"species": "Cedar", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.49},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Reed", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Chestnut", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Cygnus", "element": "Mass", "count": 2},
    {"species": "Podiceps", "element": "Time", "count": 3},
    {"species": "Tursiops", "element": "Charge", "count": 2},
    {"species": "Anhinga", "element": "Space", "count": 2},
]
HIVES = []
