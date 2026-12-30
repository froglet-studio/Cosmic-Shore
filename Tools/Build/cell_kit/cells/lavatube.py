"""A tunnel that a river of lava has made for itself, on a hot island, with a hole in its roof."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, seen, line

KEY = "lavatube"
SEED = 5412
NAME = "The Floor Is Newer Than He Is"
DESCRIPTION = "The roof went hard first. That is how you get one. The river goes on underneath with a lid on, and it stays hot, and it can go for forty miles like that and come out at the sea. The core is a ball. A bit of the roof fell in up the hill, and it has been rolling along down here ever since, and it gets a new coat on at every bend. The hole is where the piece came out. There is sky in it, and a tree has put its roots down through to see if there is any water, and has thought again. The man on the ledge has come to take its temperature, and he has done that. He is thirty four. The floor he is standing on is from Monday. It is a good floor, but he has noticed that he is getting shorter. That will be his boots. There is a cricket on the wall who has never seen anything in his life, and is not going to start now."
ORIGIN = {
    "maker": "a man with a thermometer",
    "today": "shorter than he was",
    "needs": "a tunnel in rings with ledges along it where the river used to be, drips that went hard, a river of lava with plates of crust and folds like rope, a great ball rolling in it, a hole in the roof with sky and ferns round the edge, roots that hang down, light coming in, a man on a ledge with a long pole and a box and smoke coming off his boots, a sandwich, a cricket with very long feelers, lava coming over a step, splashes, and warm air",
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
def mid(z):
    """the middle of the tunnel at this depth: it bends to the right a long way in"""
    q = max(0.0, 200 - z) / 900; return np.array([-330 * q * q, 60 * q, z])


def ball_(w):
    w.part = "ball in the river"; N = 560
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); b = math.sin(3.1 * d[0] + 2.0 * math.sin(3 * d[1])) + 0.5 * math.sin(6 * d[1] + 3 * d[0]); hot = abs(b) < 0.30
        w.plate(d * (500 if hot else 496 + 7 * math.sin(7 * i)), W.unit(d + 0.14 * np.array([math.sin(5 * i), math.cos(3 * i), 0])), W.unit(np.cross(d, UP + 0.2 * X)), (49, 13 if hot else 30, 49), GOLD if hot else RUBY)
    w.part = "splash"; r = np.random.default_rng(4)
    for q in range(44):
        a = math.pi * (0.04 + 0.92 * q / 43); p = np.array([math.cos(a) * r.uniform(530, 640), -330 + r.uniform(-60, 130), 60 + math.sin(a) * r.uniform(440, 520)])
        w.plate(p, W.unit(r.normal(size=3)), UP, (26, 22, 40), GOLD)


def tunnel(w):
    w.part = "wall of the tunnel"
    for k in range(10):
        z = 640.0 - 118 * k; c = mid(z)
        for q in range(29):
            b = -0.50 + (math.pi + 1.0) * q / 28; o = np.array([math.cos(b), math.sin(b), 0]); R = 850 + 26 * math.sin(3.7 * q + 1.9 * k) + 16 * math.sin(9.1 * k + q); p = c + o * R * np.array([1.0, 0.93, 1.0])
            if (p[0] / 330) ** 2 + ((z - 190) / 240) ** 2 < 1 and p[1] > 500 or np.linalg.norm(p) > 1120:
                continue
            w.plate(p, W.unit(o + 0.10 * np.array([math.sin(2 * q + k), math.cos(3 * q), math.sin(q + 2 * k)])), Z, (104, 40, 112), (JADE, W.BLUE, JADE, RUBY)[(k + (q % 7 == 3)) % 4])
    w.part = "ledge where the river used to be"
    for e in (-1, 1):
        for m, (x, y) in enumerate(((735.0, -390.0), (775.0, -140.0))):
            for k in range(9):
                z = 660.0 - 112 * k; p = mid(z) + np.array([(x + 14 * math.sin(2.3 * k + m)) * e, y, 0])
                if np.linalg.norm(p) < 1110:
                    w.plate(p, UP, Z, (150 - 40 * m, 34, 106), JADE if m else W.BLUE); w.plate(p + np.array([-(68.0 - 18 * m) * e, -36, 0]), W.unit(X * e), Z, (40, 22, 106), RUBY)
    w.part = "drip that went hard"; r = np.random.default_rng(23)
    for _ in range(46):
        k = r.uniform(0, 8); z = 640 - 118 * k; b = r.uniform(0.35, math.pi - 0.35); o = np.array([math.cos(b), math.sin(b), 0]); p = mid(z) + o * 790 * np.array([1, 0.93, 1]); L = r.uniform(60, 150)
        if abs(p[0]) < 340 and abs(z - 190) < 260 or np.linalg.norm(p) > 1090:
            continue
        w.rod([p, p - UP * L], 30, 28, L / 3, W.BLUE, normal=Z, taper=lambda t: 1 - 0.75 * t)


def river(w):
    w.part = "river of lava"; r = np.random.default_rng(31)
    for k in range(12):
        z = 800.0 - 98 * k; c = mid(z)
        for x in range(-6, 7):
            p = c + np.array([98.0 * x, -640.0 + 26 * math.sin(1.1 * x + 1.7 * k), 0])
            if np.linalg.norm(p) < 1115:
                w.plate(p, W.unit(UP + Z * (0.22 + 0.2 * math.sin(1.7 * k + x))), Z, (94, 26, 94), GOLD)
    w.part = "crust like rope"
    for g in range(6):
        c = np.array([-420.0 + 168 * g, -590.0 + 6 * g % 5, 770.0 - 60 * (g % 3)])
        for m in range(4):
            w.rod([c + np.array([(46 + 0 * m) * t * 1.6, 8, 34 * m - 60 * t * t]) for t in np.linspace(-1, 1, 7)], 22, 24, 30, RUBY, normal=UP)
    w.part = "lava coming over a step"
    for x in range(-3, 4):
        for m in range(4):
            w.plate(np.array([-700.0 - 0 * x + 26 * m, -430.0 + 50 * m, 330.0 + 52 * x]), W.unit(X * 0.7 + UP * 0.5), W.unit(UP - X), (47, 20, 62), GOLD)


def hole(w):
    w.part = "edge of the hole"
    for q in range(26):
        b = 2 * math.pi * q / 26; o = np.array([math.cos(b), 0, math.sin(b)]); p = np.array([345 * math.cos(b), 800.0, 190 + 250 * math.sin(b)]); w.plate(p, o, W.unit(np.array([-345 * math.sin(b), 0, 250 * math.cos(b)])), (74 + 20 * (q % 3), 44, 78), RUBY if q % 2 else JADE)
    w.part = "fern at the edge"
    for q in range(13):
        b = 2 * math.pi * q / 13 + 0.1; o = np.array([math.cos(b), 0, math.sin(b)]); p = np.array([300 * math.cos(b), 780.0, 190 + 212 * math.sin(b)]); pts = [p, p - o * 60 + UP * 10, p - o * 108 - UP * 40, p - o * 126 - UP * 104]; w.rod(pts, 9, 9, 30, JADE, normal=UP)
        for m in range(1, 7):
            c = pts[0] + (pts[3] - pts[0]) * m / 6.5 - o * 28 * math.sin(math.pi * m / 6.5) + UP * 20 * math.sin(math.pi * m / 6.5); s = np.array([-math.sin(b), 0, math.cos(b)])
            for e in (-1, 1):
                w.plate(c + s * 25 * e, W.unit(UP - o * 0.4), W.unit(s * e - UP * 0.4), (15, 6, 44 - 4 * m), JADE)
    w.part = "light coming in"
    for q in range(9):
        a = 2.4 * q; x = 190 * math.sqrt(q / 9) * math.cos(a); z = 190 + 140 * math.sqrt(q / 9) * math.sin(a); w.plate(np.array([x, 672.0 - 12 * (q % 3), z + 20]), Z, UP, (13, 13, 176), W.BLUE)
    w.part = "root that hangs down"; r = np.random.default_rng(8)
    for q in range(13):
        b = math.pi * (0.05 + 0.9 * q / 12) if q % 2 else 2 * math.pi * q / 13; p = np.array([335 * math.cos(b), 770.0, 260 + 300 * abs(math.sin(b))]); L = r.uniform(170, 420); h = [p + np.array([22 * math.sin(3 * t + q) * t * 2, -L * t, 60 * t]) for t in np.linspace(0, 1, 8)]; w.rod(h, 13, 13, 40, GOLD, normal=Z, taper=lambda t: 1 - 0.55 * t)
        for m in (3, 5, 7):
            w.plate(h[m] + X * 18 * (-1) ** m, Z, W.unit(X * (-1) ** m - UP), (6, 6, 44), GOLD)


def visitors(w):
    w.part = "man on the ledge"; c = np.array([600.0, -368.0, 640.0]); folk(w, c, W.unit(np.array([-0.7, 0, 1.0])), GOLD, 1.9, RUBY); w.part = "long pole"; w.rod([c + np.array([-30.0, 130, 50]), c + np.array([-190.0, 20, 90]), c + np.array([-330.0, -130, 100])], 11, 11, 60, W.BLUE, normal=Z); w.part = "smoke off his boots"
    for e in (-1, 1):
        for m in range(4):
            w.ring(c + np.array([64.0 * e + 12 * math.sin(2 * m), 18.0 + 40 * m, 50]), W.unit(UP + X * 0.3 * (-1) ** m), 10 + 5 * m, 8, 9, 8, W.BLUE)
    w.part = "box of instruments"; b = c + np.array([110.0, 44, 60]); w.plate(b, UP, X, (70, 66, 104), GOLD); w.ring(b + np.array([0, 4.0, 40]), Z, 19, 9, 9, 10, RUBY); w.plate(b + np.array([0, 44.0, 0]), UP, X, (46, 14, 60), W.BLUE); w.part = "cricket who has never seen anything"; c = np.array([-690.0, 250.0, 560.0]); f = W.unit(np.array([0.6, 0, 1.0])); s = W.unit(np.cross(UP, f))
    for m in range(6):
        w.ring(c - s * (46 * m - 90), s, (44, 52, 54, 48, 36, 22)[m], 43, 20, 13, GOLD if m % 2 else W.BLUE)
    orb(w, c + s * 158, 46, 26, GOLD, 12)
    for e in (-1, 1):
        w.rod([c + s * 190 + UP * 20 + f * 16 * e, c + s * 280 + UP * (150 + 40 * e), c + s * 420 + UP * (170 + 90 * e) + f * 40, c + s * 520 + UP * (70 + 130 * e) + f * 60], 8, 8, 46, W.BLUE, normal=f); w.rod([c - s * 40 + f * 40, c - s * 100 + UP * (170 - 20 * e) + f * 60 * e, c - s * 210 - UP * 100 + f * 60 * e], 20, 20, 46, RUBY, normal=f, taper=lambda t: 1.3 - 0.7 * t)
        for m in range(2):
            w.rod([c + s * (100 - 60 * m) - UP * 20 + f * 40, c + s * (140 - 60 * m) - UP * 70 + f * 60 * e, c + s * (160 - 80 * m) - UP * 130 + f * 60 * e], 11, 11, 34, RUBY, normal=f)


def build(w):
    ball_(w)
    visitors(w)
    hole(w)
    river(w)
    tunnel(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "ball in the river", "splash", "wall of the tunnel", "ledge where the river used to be", "drip that went hard", "river of lava", "crust like rope", "lava coming over a step", "edge of the hole", "fern at the edge", "light coming in", "root that hangs down", "man on the ledge", "long pole", "smoke off his boots", "box of instruments", "cricket who has never seen anything")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Pterosaurs", "membrane": "Flames", "cytoplasm": ("Cretaceous", "streams"), "sky": "Wasburied"}
FLORA = [
    {"species": "NestFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.41},
    {"species": "Liverwort", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "StarMoss", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.5},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "Silverfish", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Earwig", "element": "Charge", "count": 4},
    {"species": "Scarab", "element": "Space", "count": 2},
]
HIVES = []
