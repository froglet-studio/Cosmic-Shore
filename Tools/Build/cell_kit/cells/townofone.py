"""The main street of a village in Nebraska, on the evening of the annual general meeting."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "townofone"
SEED = 5529
NAME = "Everybody Turned Out for the Meeting"
DESCRIPTION = "This is a real place. Population, one. The core is the water tower, which has more in it than she will ever need. There used to be a hundred and fifty people here, and a railway, and a school, and they went off to the city a few at a time, until there were only two, and then there was her. She is the mayor. She got in by one vote. She is also the clerk, the treasurer and the librarian, and she runs the bar. Every year she has to raise the taxes, from herself, so that the four street lamps stay on. She has to put up a notice to say that the village has a licence to sell beer, and then she has to read it, to see if she objects. She applied to herself, and she had a think about it, and she signed. The library has got five thousand books. They were her husband's. People drive for eighty miles to have a hamburger there. On a Sunday night she has the whole town in, and there is always somebody to play cards with."
ORIGIN = {
    "maker": "the moth",
    "today": "who is not on the register",
    "needs": "a round water tank on six legs with braces, a ladder and letters that say POP 1, a small cap on the top, two rows of wooden shop fronts that run away from you with square tops, porches and lit windows, the same lady with grey curls at all of the doors with a gavel, a book, a tray, a broom and a flag, two street lamps, a line down the middle of the road, a mail box, a dog who is not on the register and a great many stars",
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
def tank(w):
    w.part = "letters on the tank"; write_(w, "POP", np.array([0, 118.0, 530.0]), Z, UP, 21, 22, W.BLUE); write_(w, "1", np.array([0, -76.0, 540.0]), Z, UP, 25, 22, W.BLUE)
    w.part = "rail of the tank"
    for y in (-255.0, -215.0):
        w.ring(UP * y, UP, 590, 14, 14, 44, GOLD)
    for q in range(28):
        a = 2 * math.pi * q / 28; w.plate(np.array([math.cos(a) * 590, -300.0, math.sin(a) * 590]), W.unit(np.array([math.cos(a), 0, math.sin(a)])), UP, (13, 13, 70), GOLD)
    w.part = "walk round the tank"
    for q in range(36):
        a = 2 * math.pi * q / 36
        for r in (520.0, 572.0):
            w.plate(np.array([math.cos(a) * r, -346.0, math.sin(a) * r]), UP, np.array([-math.sin(a), 0, math.cos(a)]), (46, 15, 2 * math.pi * r / 36 - 5), W.BLUE if q % 2 else GOLD)
    w.part = "leg of the tower"
    for q in range(6):
        a = math.pi * (q + 0.5) / 3; d = np.array([math.cos(a), 0, math.sin(a)]); w.rod([d * 480 - UP * 370, d * 560 - UP * 560, d * 640 - UP * 740], 46, 46, 62, RUBY, normal=d)
        b = math.pi * (q + 1.5) / 3; e = np.array([math.cos(b), 0, math.sin(b)]); w.rod([d * 500 - UP * 400, (d + e) * 280 - UP * 560, e * 630 - UP * 720], 12, 12, 66, W.BLUE, normal=UP); w.rod([e * 500 - UP * 420, (d + e) * 300 - UP * 580, d * 630 - UP * 710], 12, 12, 66, W.BLUE, normal=UP)
    w.part = "pipe under the tank"; w.ring(-UP * 560, UP, 60, 80, 20, 14, JADE); w.ring(-UP * 645, UP, 60, 80, 20, 14, JADE); w.part = "ladder"; 
    for k in (-1, 1):
        w.rod([np.array([330.0 + 24 * k, y, math.sqrt(max(0, 545.0 ** 2 - 330 ** 2 - y * y))]) for y in np.linspace(-330, 360, 12)], 11, 11, 58, GOLD, normal=Z)
    for y in np.linspace(-320, 350, 16):
        w.plate(np.array([330.0, y, math.sqrt(545.0 ** 2 - 330 ** 2 - y * y)]), Z, X, (9, 9, 36), GOLD)
    w.part = "cap of the tank"
    for m in range(5):
        w.ring(UP * (470 + 30 * m), UP, 210 - 42 * m, 29, 26, max(7, 24 - 4 * m), RUBY)
    w.rod([UP * 610, UP * 700], 14, 14, 44, W.BLUE, normal=Z); orb(w, UP * 720, 16, 8, GOLD, 8); w.part = "tank"
    for m in range(17):
        b = -1.44 + 0.18 * m; R = 490 * math.cos(b); n = max(6, int(2 * math.pi * R / 96))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)]); w.plate(d * 484, d, np.array([-math.sin(a), 0, math.cos(a)]), (84, 12, 2 * math.pi * R / n - 6), RUBY if m in (5, 11) else JADE)


def lady(w, c, f, k, job):
    s = W.unit(np.cross(UP, f)); w.part = "lady with grey curls"; h = c + UP * 76 * k
    for q in range(7):
        a = 0.2 + 2.75 * q / 6; orb(w, h + (s * math.cos(a) + UP * math.sin(a)) * 27 * k - f * 4 * k, 12 * k, 6, W.BLUE, 7)
    orb(w, h, 22 * k, 11, GOLD, 8)
    for m in range(4):
        w.ring(c + UP * (38 - 27 * m) * k, UP, (19 + 7 * m) * k, 25 * k, 12 * k, 10, (RUBY, W.BLUE, RUBY, RUBY)[m])
    w.part = "thing she holds"; p = c + f * 44 * k + UP * 22 * k; w.rod([c + s * 24 * k + UP * 36 * k, p + s * 10 * k], 12 * k, 11 * k, 24 * k, GOLD, normal=UP)
    if job == 0:
        w.rod([p - s * 20 * k, p + s * 26 * k + UP * 20 * k], 8 * k, 8 * k, 26 * k, GOLD, normal=f); w.ring(p + s * 32 * k + UP * 24 * k, UP, 11 * k, 32 * k, 12 * k, 8, JADE)
    elif job == 1:
        for e in (-1, 1):
            w.plate(p + s * 20 * k * e, W.unit(UP + f + s * 0.3 * e), UP, (46 * k, 8 * k, 36 * k), W.BLUE)
    elif job == 2:
        w.plate(p, UP, s, (44 * k, 7 * k, 76 * k), JADE)
        for e in (-1, 0, 1):
            w.ring(p + s * 24 * e * k + UP * 17 * k, UP, 8 * k, 24 * k, 7 * k, 7, W.BLUE)
    elif job == 3:
        w.rod([p - UP * 80 * k, p + UP * 70 * k], 8 * k, 8 * k, 40 * k, JADE, normal=f); w.plate(p - UP * 92 * k, f, UP, (52 * k, 14 * k, 36 * k), GOLD)
    else:
        w.rod([p - UP * 30 * k, p + UP * 96 * k], 7 * k, 7 * k, 40 * k, W.BLUE, normal=f)
        for m in range(3):
            w.plate(p + UP * (84 - 17 * m) * k + s * 36 * k, f, s, (15 * k, 7 * k, 58 * k), RUBY if m % 2 == 0 else W.BLUE)


def street(w):
    n = 0
    for e in (-1, 1):
        for q in range(6):
            z = 470.0 - 236 * q; x = 740.0 * e; c = np.array([x, -190.0, z]); nn = -X * e
            if np.linalg.norm(c + X * 60 * e) > 1050:
                continue
            T, T2 = ((JADE, GOLD), (RUBY, W.BLUE), (W.BLUE, JADE), (GOLD, RUBY))[(q + 2 * (e > 0)) % 4]
            if q < 4:
                lady(w, c + nn * (150 if q < 2 else 110) + np.array([0, -190.0, -20]), W.unit(nn * 0.6 + Z), 1.55, n % 5); n += 1
            w.part = "lit window"
            for k in (-1, 1):
                w.plate(c + np.array([0, 70.0, 56 * k]) + nn * 15, nn, UP, (54, 12, 76), GOLD if T != GOLD else W.BLUE)
            w.plate(c + np.array([0, -90.0, 64]) + nn * 15, nn, UP, (62, 12, 88), GOLD if T != GOLD else W.BLUE); w.part = "door"; w.plate(c + np.array([0, -120.0, -46]) + nn * 15, nn, UP, (62, 14, 146), T2); w.part = "board of the shop front"
            for m in range(8):
                w.plate(c + UP * (-210 + 60 * m), nn, Z, (56, 14, 214), T)
            w.part = "square top"
            for m in range(3):
                y = 270.0 + 56 * m; wd = (214, 160, 90)[m] if q % 2 else (214, 214, 214)[m]
                if np.linalg.norm(c + UP * y) < 1075 and (m < 2 or q % 2):
                    w.plate(c + UP * y, nn, Z, (52, 20, wd), T2)
            w.part = "porch"
            for k in (-1, 0, 1):
                w.plate(c + nn * 74 + np.array([0, 0, 72.0 * k]), W.unit(UP + nn * 0.35), Z, (112, 11, 68), T2)
                if k:
                    w.rod([c + nn * 122 + np.array([0, -20.0, 98 * k]), c + nn * 122 + np.array([0, -230.0, 98 * k])], 13, 13, 66, W.BLUE, normal=Z)
    w.part = "street lamp"
    for x, z in ((-430.0, 720.0), (430.0, 720.0)):
        c = np.array([x, -470.0, z]); w.rod([c, c + UP * 300, c + UP * 560], 20, 20, 68, JADE, normal=Z); w.rod([c + UP * 560, c + np.array([-0.10 * x, 610, 10]), c + np.array([-0.28 * x, 600, 20])], 14, 14, 36, JADE, normal=Z); b = c + np.array([-0.30 * x, 566, 20]); w.ring(b + UP * 14, UP, 26, 16, 42, 11, RUBY); orb(w, b - UP * 12, 24, 11, GOLD, 9)
    w.part = "line of the road"
    for q in range(9):
        p = np.array([0, -680.0 if q > 3 else -560.0, 800.0 - 60 * q])
        if q < 5:
            w.plate(np.array([0, -540.0, 790.0 - 80 * q]), UP, Z, (22, 12, 52), W.BLUE)
    w.part = "dog who is not on the register"; c = np.array([170.0, -480.0, 740.0]); w.rod([c + np.array([-50.0, 0, 0]), c + np.array([44.0, 6, 0])], 40, 34, 31, GOLD, normal=Z); orb(w, c + np.array([66.0, 34, 8]), 21, 11, GOLD, 8); w.plate(c + np.array([92.0, 28, 12]), UP, X, (17, 13, 26), RUBY)
    for e in (-1, 1):
        w.plate(c + np.array([60.0, 48, 8 + 16 * e]), Z, UP, (12, 8, 26), RUBY)
        for x in (-40.0, 32.0):
            w.rod([c + np.array([x, -16, 11.0 * e]), c + np.array([x, -62, 11.0 * e])], 11, 11, 23, GOLD, normal=Z)
    w.rod([c + np.array([-56.0, 10, 0]), c + np.array([-88.0, 46, 0])], 11, 10, 24, GOLD, normal=Z); w.part = "mail box"; c = np.array([-230.0, -430.0, 760.0]); w.rod([c - UP * 90, c - UP * 24], 14, 14, 33, GOLD, normal=Z); w.plate(c, UP, X, (44, 40, 82), JADE); w.plate(c + np.array([0, 34.0, 26]), Z, UP, (13, 7, 40), RUBY)
    r = np.random.default_rng(31); w.part = "star"
    for q in range(60):
        a = r.uniform(0.12, math.pi - 0.12); R = r.uniform(700, 1050); z = r.uniform(-500, 420); s = math.sqrt(max(0, R * R - z * z)); p = np.array([math.cos(a) * s, math.sin(a) * s, z])
        if p[1] > 250 and np.linalg.norm(p) < 1080 and abs(p[0]) > 60:
            for k in range(2):
                b = math.pi * k / 2 + 0.3; w.plate(p + Z * 11 * k, Z, np.array([math.cos(b), math.sin(b), 0]), (8, 8, 38 if q % 3 else 58), W.BLUE)


def build(w):
    tank(w)
    street(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "letters on the tank", "rail of the tank", "walk round the tank", "leg of the tower", "pipe under the tank", "ladder", "cap of the tank", "tank", "lady with grey curls", "thing she holds", "lit window", "door", "board of the shop front", "square top", "porch", "street lamp", "line of the road", "dog who is not on the register", "mail box", "star")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Lamp", "membrane": "Lampions", "cytoplasm": ("Moth", "streams"), "sky": "Starfield"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Owl", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Goose", "element": "Space", "count": 4},
]
HIVES = []
