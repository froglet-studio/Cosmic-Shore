"""Lane Four at the Starlight Bowl, from the end where the pins stand, on a Friday, at about nine."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "getbehindkevin"
SEED = 5545
NAME = "Everybody Get Behind Kevin"
DESCRIPTION = "It is coming. The core is the ball. It weighs as much as a small dog, and it has got three holes in it, and they are not eyes, but nobody here believes that. It has come down the lane eleven times this evening, and every time a big metal arm has come from the ceiling and stood everybody up again, and nobody has ever said sorry. So they have had a vote. There are ten of them. They have voted to stand behind Kevin. Kevin was not there for the vote. He has only just looked round, and he has seen all nine of them holding hands, and he has understood. The one on the end is telling everybody to lean. If they all lean to the left it might go by. It has worked once. It went down the gutter, and they talked about it for a week. At the other end of the lane there is a very small man with one leg in the air, and he is leaning too, and he is leaning the other way."
ORIGIN = {
    "maker": "Kevin",
    "today": "who was not there for the vote",
    "needs": "a bowling ball with three finger holes and a swirl that comes down a long lane of polished boards, ten pins with red stripes and worried eyes who stand in rows and hold on to each other, one tall one in front who looks back, gutters, arrows on the lane, a big rack that hangs from the ceiling, rows of round lamps, stars on the side walls, a row of balls on a rail, a sign that says LANE 4 and a small man far away with one leg in the air",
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
GROUND = -570.0


def bowl(w):
    w.part = "finger hole"
    for x, y, r in ((-70.0, 190.0, 52.0), (84.0, 200.0, 52.0), (14.0, 30.0, 62.0)):
        p = np.array([x, y, math.sqrt(500 ** 2 - x * x - y * y)]); n = W.unit(p); w.plate(p, n, UP, (r * 1.25, 12, r * 1.25), RUBY); w.ring(p + n * 14, n, r, 26, 22, 14, W.BLUE)
    w.part = "swirl on the ball"
    for k in range(3):
        P = []
        for q in range(19):
            t = q / 18.0; a = 2.2 * k + 0.4 + 3.4 * t; b = -1.1 + 2.0 * t; P.append(np.array([math.cos(a) * math.cos(b), math.sin(b) * 0.9, math.sin(a) * math.cos(b)]))
        for q in range(18):
            m = W.unit(P[q] + P[q + 1]); w.plate(m * 496, m, P[q + 1] - P[q], (58 * math.sin(math.pi * (q + 1) / 19) + 12, 12, np.linalg.norm(P[q + 1] - P[q]) * 470), GOLD if k != 1 else W.BLUE)
    w.part = "bowling ball"
    for m in range(14):
        b = -1.35 + 0.207 * m; R = 486 * math.cos(b); n = max(6, int(2 * math.pi * R / 104))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)]); w.plate(d * 478, d, np.array([-math.sin(a), 0, math.cos(a)]), (92, 11, 2 * math.pi * R / n - 6), JADE)


def pin(w, x, z, k, lean, look, wide=1.0):
    """A pin on the floor at X, Z who leans to one side and has its eyes along LOOK."""
    u = W.unit(UP + X * lean); c = np.array([x, GROUND, z]); f = W.unit(np.array(look)); s = W.unit(np.cross(u, f)); h = c + u * 322 * k; w.part = "worried eye"
    for e in (-1, 1):
        p = h + f * 50 * k + s * 21 * e * k + u * 4 * k; w.ring(p, f, 15 * k, 12 * k, 13 * k, 9, GOLD); w.plate(p + f * 8 * k + u * 3, f, u, (12 * k, 10, 13 * k), RUBY); w.plate(p + f * 4 * k + u * 31 * k, f, W.unit(s * e - u * 0.55), (9 * k, 10, 30 * k), RUBY)
    w.ring(h + f * 50 * k - u * 28 * k, f, 11 * k, 8 * k, 10 * k, 8, RUBY); w.part = "pin"
    for m, (y, r) in enumerate(((22, 46), (62, 62), (102, 72), (142, 74), (182, 64), (220, 46))):
        w.ring(c + u * y * k, u, r * k, 38 * k, 15 * k, max(9, int(r / 5.2)), W.BLUE)
    w.part = "red stripe"
    for y, r in ((250, 40), (274, 40)):
        w.ring(c + u * y * k, u, r * k, 19 * k, 18 * k, 10, RUBY)
    w.part = "pin"; orb(w, h, np.array([52, 58, 52]) * k, 22, W.BLUE, 11)
    return c + u * 176 * k, c + u * 160 * k


def pins(w):
    rows = [(0.0, 500.0, 1.28), (-165.0, 600.0, 0.95), (165.0, 600.0, 0.95), (-290.0, 690.0, 0.9), (0.0, 720.0, 0.80), (290.0, 690.0, 0.9), (-460.0, 760.0, 0.84), (-160.0, 800.0, 0.74), (160.0, 800.0, 0.74), (460.0, 760.0, 0.84)]; S = []
    looks = [(0.10, 0.0, 1.0), (0.5, 0.0, 0.8), (-0.6, 0.1, 0.8), (0.7, 0.1, 0.7), (0.25, 0.1, 1.0), (-0.7, 0.1, 0.7), (0.8, 0.1, 0.6), (-0.3, 0.2, 1.0), (0.5, 0.2, 0.9), (-0.8, 0.1, 0.6)]
    for (x, z, k), l in zip(rows, looks):
        S.append((pin(w, x, z, k, 0.10 if k < 1.2 else 0.02, l)[0], k))
    w.part = "arm of a pin"
    for a, b in ((1, 2), (3, 4), (4, 5), (6, 7), (7, 8), (8, 9)):
        p, q = S[a][0], S[b][0]; d = W.unit(q - p); m = (p + q) / 2 - UP * 26; w.rod([p + d * 70 * S[a][1], m, q - d * 70 * S[b][1]], 17, 17, 36, GOLD, normal=Z)


def lane(w):
    w.part = "arrow on the lane"
    for q in range(5):
        x = -150.0 + 75 * q
        for e in (-1, 1):
            p = np.array([x + 11 * e, GROUND + 6, 130.0 - 26 * abs(q - 2)])
            if np.linalg.norm(p) > 560:
                w.plate(p, UP, W.unit(np.array([0.5 * e, 0, 1.0])), (15, 12, 54), RUBY)
    w.part = "board of the lane"
    for i in range(-4, 5):
        for j in range(15):
            p = np.array([i * 66.0, GROUND - 14, 870.0 - 118 * j + 40 * (i % 3)])
            if 560 < np.linalg.norm(p) < 1075:
                w.plate(p, UP, Z, (61, 14, 112), GOLD if (i + j) % 3 else W.BLUE)
    w.part = "gutter"
    for e in (-1, 1):
        for j in range(14):
            for x, y, n in ((340.0, -22.0, (0.5, 1, 0)), (400.0, -40.0, (0, 1, 0)), (460.0, -22.0, (-0.5, 1, 0))):
                p = np.array([x * e, GROUND + y + 10, 780.0 - 112 * j]);
                if 560 < np.linalg.norm(p) < 1070:
                    w.plate(p, W.unit(np.array([n[0] * -e * -1 * -1, n[1], 0.0])), Z, (56, 13, 106), JADE)
    w.part = "ball on the rail"
    for q in range(6):
        z = 560.0 - 150 * q; orb(w, np.array([600.0, GROUND + 130, z]), 58, 22, (RUBY, GOLD, JADE)[q % 3], 12)
    w.part = "rail for the balls"
    for x in (548.0, 652.0):
        w.rod([np.array([x, GROUND + 66, 620.0 - 150 * q]) for q in range(7)], 20, 20, 142, W.BLUE, normal=UP)
    w.part = "letter"; c = np.array([0, 640.0, 330.0]); write_(w, "LANE 4", c + Z * 18, Z, UP, 13, 14, GOLD); w.part = "sign"
    for i in range(7):
        w.plate(c + X * (-222 + 74 * i), Z, UP, (128, 14, 70), W.BLUE)
    for x in (-200.0, 200.0):
        w.rod([c + np.array([x, 70, -10]), c + np.array([x, 230, -10])], 15, 15, 50, RUBY, normal=Z)
    w.part = "rack that hangs from the ceiling"
    for z in (560.0, 690.0):
        w.rod([np.array([-430.0 + 95.6 * q, 560.0, z]) for q in range(10)], 34, 30, 90, RUBY, normal=UP)
    for q in range(7):
        x = -390.0 + 130 * q; w.ring(np.array([x, 520.0, 625.0]), UP, 40, 30, 14, 11, GOLD)
    for x in (-430.0, 430.0):
        w.rod([np.array([x, 585.0, 625.0]), np.array([x, 660.0, 600.0])], 40, 40, 70, W.BLUE, normal=Z)
    w.part = "star on the wall"
    for e in (-1, 1):
        for q in range(5):
            c = np.array([800.0 * e, 120.0 + 130 * (q % 2), 420.0 - 210 * q])
            if np.linalg.norm(c) > 1000:
                continue
            for j in range(5):
                a = math.pi / 2 + 2 * math.pi * j / 5; o = np.array([0, math.sin(a), math.cos(a)]); w.rod([c + o * 26, c + o * 66, c + o * 104], 44, 14, 38, (GOLD, RUBY)[q % 2], normal=X, taper=lambda t: 1.1 - 0.85 * t)
    w.part = "side wall"
    for e in (-1, 1):
        for q in range(9):
            for m in range(8):
                p = np.array([845.0 * e, GROUND + 60 + 122 * m, 560.0 - 132 * q])
                if np.linalg.norm(p) < 1070:
                    w.plate(p, X, UP, (124, 22, 114), RUBY if m in (0, 1) else GOLD if m in (2, 7) else JADE if (q + m) % 2 else RUBY)
    w.part = "round lamp"
    for e in (-1, 1):
        for q in range(7):
            p = np.array([560.0 * e, 560.0, 480.0 - 150 * q])
            if np.linalg.norm(p) < 1000:
                w.ring(p, UP, 44, 30, 26, 11, W.BLUE); w.plate(p - UP * 8, UP, X, (50, 12, 50), GOLD)
    w.part = "man with one leg in the air"; m = np.array([-560.0, -170.0, -420.0]); orb(w, m, 34, 14, GOLD, 9); w.rod([m - UP * 50, m + np.array([-22.0, -150, 0])], 62, 50, 44, RUBY, normal=Z); w.rod([m + np.array([-20.0, -170, 0]), m + np.array([10.0, -330, 0])], 26, 26, 50, W.BLUE, normal=Z); w.rod([m + np.array([-30.0, -165, 0]), m + np.array([-110.0, -150, 0]), m + np.array([-190.0, -90, 0])], 26, 26, 50, W.BLUE, normal=Z); w.rod([m + np.array([20.0, -70, 0]), m + np.array([120.0, -10, 0])], 20, 20, 42, RUBY, normal=Z)


def build(w):
    bowl(w)
    pins(w)
    lane(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "finger hole", "swirl on the ball", "bowling ball", "worried eye", "pin", "red stripe", "arm of a pin", "arrow on the lane", "board of the lane", "gutter", "ball on the rail", "rail for the balls", "letter", "sign", "rack that hangs from the ceiling", "star on the wall", "side wall", "round lamp", "man with one leg in the air")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Splash", "membrane": "Oneofyoumustgetout", "cytoplasm": ("Spoon", "streams"), "sky": "Beingreasonable"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
]
HIVES = []
