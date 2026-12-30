"""The inside of a tea chest in a cold shed, on the ninth of February, with straw in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "tortoisebox"
SEED = 5400
NAME = "Do Not Open until March"
DESCRIPTION = "He went to sleep in November, half way through a lettuce. They weighed him, and they wrote it on the lid, and they put him in a box in a bigger box with straw in between, and they told everybody. DO NOT OPEN. It says so on all four sides. So there is an eye at every one of the air holes. They take it in turns. She says that she saw him breathe, and he says that she did not. Nothing has happened since Christmas. A mouse has moved into the corner, very quietly, with its luggage, and a ladybird is doing the same thing as he is, and so are eleven more. The core is him. Every one of those plates has a ring on it for every year, and there are sixty one, and he belonged to somebody's grandmother. He is dreaming about a strawberry. It is quite a long dream, he has only got as far as the leaf."
ORIGIN = {
    "maker": "a lady in 1961, who drew a tortoise on it so that they would not post him",
    "today": "one breath a minute",
    "needs": "a tortoise asleep with his head in, a shell of great plates with rings on them, his feet folded in front, straw all round him, the slats of a wooden box, air holes with an eye at each of them, one hole with a finger in it, a torch shining in, letters on the wood, half a lettuce, a mouse with a small suitcase, a bed made of a match box, twelve ladybirds asleep in a corner, a butterfly with its wings shut, a thermometer, a label on a string, a strawberry with a cloud round it, bent nails, a spider's web with nobody in it, news paper with a picture on it, and frost on the lid",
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
def shell(w):
    """Six-sided plates, each of them rings inside rings, and a rim."""
    top = W.unit(np.array([0.05, 0.80, 0.60])); s = W.unit(np.cross(UP, top)); u = np.cross(top, s); C = [top]
    for h, n, off in ((0.52, 6, 0.5), (0.96, 11, 0.25)):
        for q in range(n):
            b = math.tau * (q + off) / n; C.append(W.unit(top * math.cos(h) + (s * math.cos(b) + u * math.sin(b)) * math.sin(h)))
    C = np.array(C); w.part = "shell of the tortoise"
    for i, d in enumerate(C):
        g, _ = W.tangent_pair(d); g = W.unit(top - d * (top @ d)) if i else s; e = np.cross(d, g); near = np.sort(np.arccos(np.clip(C @ d, -1, 1)))[1]; R = near / 2 * 0.98
        for m, (f, T, up) in enumerate(((0.98, RUBY, 0), (0.68, GOLD, 10), (0.40, RUBY, 20))):
            n = 6
            for q in range(n):
                b = math.tau * (q + 0.5) / n; o = g * math.cos(b) + e * math.sin(b); t = np.cross(d, o); L = 2 * R * f * 500 * math.tan(math.pi / n) * 0.93; k = 2 if m == 0 else 1
                for z in range(k):
                    a = W.unit(d + o * math.tan(R * f * 0.88) + t * (L / k) * (z - (k - 1) / 2) / 500); w.plate(a * (500 + up), W.unit(a + d * 0.6), W.unit(t - a * (t @ a)), (R * 500 * 0.25, 20, L / k - 4), T)
        w.plate(d * 524, d, g, (R * 500 * 0.24, 20, R * 500 * 0.24), W.BLUE)
    w.part = "rim of the shell"
    for q in range(26):
        b = math.tau * q / 26; h = 1.47; d = W.unit(top * math.cos(h) + (s * math.cos(b) + u * math.sin(b)) * math.sin(h)); t = -s * math.sin(b) + u * math.cos(b); w.plate(d * 512, W.unit(d + top * 0.2), t, (92, 24, 112), GOLD if q % 2 else RUBY)
    w.part = "tortoise"; N = 300
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; m = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([m * math.cos(a), v, m * math.sin(a)])
        under = math.acos(np.clip(d @ top, -1, 1)) > 1.60; w.plate(d * (492 if under else 478), d, W.unit(np.cross(d, UP) + 0.01 * X), (56, 14, 56), JADE if under else W.BLUE)
    w.part = "head of the tortoise"; c = np.array([0, -250.0, 520.0]); orb(w, c, np.array([128, 108, 116]), 92, JADE, 14, 1.05)
    f = W.unit(np.array([0, 0.36, 0.93])); v = np.cross(f, X)
    for e in (-1, 1):
        w.part = "shut eye"
        for q in range(7):
            t = q / 3 - 1; w.plate(c + X * (58 * e + 34 * t) + v * (32 - 20 * (1 - t * t)) + f * (128 - 7 * abs(t)), W.unit(f + X * 0.4 * e), W.unit(X + v * 1.1 * t), (17, 16, 15), RUBY)
        w.part = "nose of the tortoise"; w.plate(c + X * 15 * e - v * 8 + f * 136, f, v, (10, 13, 15), RUBY)
    w.part = "smile of the tortoise"
    for q in range(9):
        t = q / 4 - 1; w.plate(c + X * 78 * t + v * (-56 + 30 * t * t) + f * (126 - 26 * t * t), W.unit(f + X * 0.5 * t), W.unit(X + v * 0.8 * t), (17, 15, 21), RUBY)
    for e in (-1, 1):
        w.part = "foot of the tortoise"; P = [np.array([420.0 * e, -290.0, 380.0]), np.array([330.0 * e, -400.0, 480.0]), np.array([190.0 * e, -435.0, 560.0])]
        for i, p in enumerate(W.resample(np.array(P), 48)):
            for q in range(9):
                b = math.tau * q / 9; o = np.array([0.55 * math.cos(b), math.sin(b), 0.75 * math.cos(b)]); x = p + o * 70
                if np.linalg.norm(x) > 520:
                    w.plate(x, W.unit(o), W.unit(np.array([-0.75 * e, -0.3, 0.55])), (46, 14, 42), JADE if (i + q) % 4 else GOLD)
        w.part = "claw"
        for q in range(4):
            w.plate(np.array([(172.0 - 6 * q) * e, -470.0 + 26 * q, 612.0 - 4 * q]), UP, W.unit(np.array([-0.8 * e, -0.2, 0.6])), (15, 13, 44), W.BLUE)


def box(w):
    """Slats on five sides, with holes, and somebody at every hole."""
    H = [(-1, 280.0, 120.0), (-1, -60.0, 330.0), (1, 330.0, 300.0), (1, 20.0, 60.0)]; w.part = "slat of the box"
    for e in (-1, 1):
        for q in range(12):
            y = -560.0 + 104 * q
            for m in range(8):
                z = -330.0 + 118 * m; p = np.array([830.0 * e, y, z])
                if np.linalg.norm(p) > 1110 or any(a == e and math.hypot(y - b, z - c) < 104 for a, b, c in H):
                    continue
                w.plate(p, X, Z, (96, 22, 110), GOLD if q % 3 == 1 else W.BLUE)
    for q in range(17):
        for m in range(8):
            z = -330.0 + 118 * m; x = -808 + 101 * q
            for y in (-640.0, 740.0):
                p = np.array([x, y, z])
                if np.linalg.norm(p) < 1105 and abs(x) < 815 and not (y > 0 and -160 < x < 220 and z > 250):
                    w.plate(p, UP, Z, (95, 22, 110), W.BLUE if (q % 3 != 1) else (GOLD if y < 0 else JADE))
    for e, y, z in H:
        w.part = "air hole"; c = np.array([830.0 * e, y, z]); n = -X * e; w.ring(c, n, 88, 36, 26, 18, RUBY)
        if (e, y) == (1, 20.0):
            w.part = "finger in the hole"; w.rod([c + X * 60 * e, c - X * 70 * e, c - X * 150 * e - UP * 14], 46, 46, 54, W.BLUE, normal=UP); w.plate(c - X * 150 * e + UP * 14, UP, X, (26, 8, 34), RUBY); continue
        w.part = "eye at the hole"; k = c + X * 34 * e; look = W.unit(np.array([0, -100.0, 420.0]) - k); orb(w, k, 60, 44, W.BLUE, 12, 0.98); w.ring(k + look * 58, look, 30, 14, 20, 12, JADE if y > 0 else GOLD); w.plate(k + look * 68, look, UP, (30, 10, 30), RUBY)
    w.part = "torch"; c = np.array([40.0, 850.0, 520.0]); f = W.unit(np.array([0, -1.0, 0.05]))
    for q in range(5):
        w.ring(c + f * (22 * q - 40), f, 44 + 9 * q, 20, 15, 14, GOLD if q > 2 else RUBY)
    w.part = "light of the torch"
    for q in range(16):
        b = math.tau * q / 16; o = np.array([math.cos(b), 0, math.sin(b)])
        for m in range(3):
            p = c + f * (92 + 62 * m) + o * (70 + 40 * m)
            if np.linalg.norm(p) > 560:
                w.plate(p, o, W.unit(f + o * 0.6), (7, 6, 46), GOLD)
    w.part = "letter on the wood"
    for text, y in (("DO NOT", 590.0), ("OPEN", 500.0)):
        write_(w, text, np.array([-470.0, y - 60, -150.0]), Z, UP, 15, 10, RUBY)
    w.part = "bent nail"
    for q in range(12):
        x = -770.0 + 140 * q; p = np.array([x, 700.0, 380.0 - 40 * (q % 3)])
        if np.linalg.norm(p) < 1080:
            w.plate(p, Z, W.unit(UP + X * 0.4 * math.sin(3 * q)), (9, 9, 46), RUBY); w.plate(p - UP * 26, UP, X, (24, 7, 24), RUBY)


def asleep(w):
    r = np.random.default_rng(8); w.part = "straw"
    for q in range(620):
        a = r.uniform(0, math.tau); h = r.uniform(560, 860); x, z = math.cos(a) * h, math.sin(a) * h * 0.9 + 90; y = -600 + 230 * max(0, (h - 560) / 300) ** 1.4 * abs(math.cos(a)) + r.uniform(-20, 70); p = np.array([x, y, z])
        if abs(x) > 770 or np.linalg.norm(p) > 1090 or (z > 480 and y > -560):
            continue
        g = W.unit(np.array([r.normal(), 0.45 * r.normal(), r.normal()])); w.plate(p, W.unit(np.cross(g, W.unit(r.normal(size=3)))), g, (8, 7, r.uniform(70, 130)), GOLD if q % 5 else W.BLUE)
    w.part = "lettuce"; c = np.array([430.0, -520.0, 600.0])
    for m in range(4):
        for q in range(9 - m):
            b = math.tau * q / (9 - m) + 0.4 * m; o = np.array([math.cos(b), 0.25 + 0.4 * m, math.sin(b)]); w.plate(c + o * (84 - 15 * m) + UP * 12 * m, W.unit(o * 0.6 + UP * 0.3), W.unit(np.cross(UP, o)), (50, 8, 52 - 6 * m), JADE)
    w.part = "mouse with a suitcase"; c = np.array([-560.0, -470.0, 520.0]); orb(w, c, np.array([64, 54, 58]), 36, W.BLUE, 12); h = c + np.array([44.0, 62, 40]); orb(w, h, 38, 24, W.BLUE, 10)
    for e in (-1, 1):
        w.ring(h + np.array([36.0 * e, 36, -6]), Z, 20, 13, 14, 11, RUBY); w.plate(h + np.array([14.0 * e, 8, 38]), Z, UP, (8, 8, 11), RUBY)
    w.plate(h + np.array([4.0, -8, 44]), Z, X, (10, 10, 10), RUBY); w.rod([c + np.array([-60.0, -30, 0]), c + np.array([-130.0, -10, 10]), c + np.array([-160.0, 60, 0])], 9, 9, 34, RUBY, normal=Z); k = c + np.array([128.0, -22, 40]); w.plate(k, Z, X, (54, 30, 78), RUBY); w.plate(k + Z * 18, Z, UP, (9, 6, 56), GOLD); w.plate(k + UP * 38, Z, X, (9, 9, 32), GOLD); w.part = "bed in a match box"; c = np.array([-690.0, -330.0, 300.0]); g = W.unit(Z + X * 0.4); w.plate(c, UP, g, (110, 14, 190), W.BLUE)
    for e in (-1, 1):
        w.plate(c + np.cross(UP, g) * 60 * e + UP * 24, np.cross(UP, g), g, (54, 9, 190), RUBY)
    w.plate(c + UP * 24 - g * 20, UP, g, (92, 18, 120), JADE); w.plate(c + UP * 26 + g * 66, UP, np.cross(UP, g), (42, 22, 84), W.BLUE); w.part = "ladybird asleep"
    for q in range(12):
        c = np.array([730.0 - 40 * (q // 4) - 10 * (q % 2), 560.0 - 62 * (q % 4), 130.0 + 66 * (q // 4) + 30 * (q % 2)]); n = W.unit(np.array([-1.0, 0.0, 0.5]))
        s = W.unit(np.cross(UP, n))
        for e in (-1, 1):
            w.plate(c + s * 13 * e, W.unit(n + s * 0.4 * e), UP, (24, 14, 44), RUBY); w.plate(c + s * 14 * e + n * 11, W.unit(n + s * 0.4 * e), UP, (9, 5, 10), W.BLUE)
        w.plate(c + UP * 30, n, s, (15, 13, 28), W.BLUE)
    w.part = "butterfly with its wings shut"; c = np.array([-640.0, 560.0, 330.0]); g = W.unit(np.array([0.4, -0.9, 0.2])); w.rod([c + UP * 60, c - UP * 40], 13, 13, 32, W.BLUE, normal=Z)
    for m in range(5):
        for q in range(4 - abs(m - 2) // 1 if m != 2 else 5):
            w.plate(c + X * (28 + 32 * q) + UP * (34 * (m - 2) - 6 * q), Z, W.unit(X + UP * 0.12 * (m - 2)), (30, 7, 29), JADE if (m + q) % 3 else GOLD)
    w.part = "thermometer"; c = np.array([640.0, 230.0, 470.0]); f = W.unit(np.array([-0.5, 0, 1.0])); w.plate(c, f, UP, (52, 12, 250), W.BLUE); w.plate(c + f * 14 - UP * 40, f, UP, (13, 9, 120), RUBY); w.ring(c + f * 14 - UP * 108, f, 11, 12, 15, 9, RUBY)
    for q in range(8):
        w.plate(c + f * 13 + UP * (26 * q - 80) + W.unit(np.cross(UP, f)) * 16, f, np.cross(UP, f), (5, 6, 13), GOLD)
    w.part = "label on a string"; w.rod([np.array([-150.0, 715.0, 480.0]), np.array([-230.0, 650.0, 560.0]), np.array([-260.0, 590.0, 600.0])], 8, 8, 40, W.BLUE, normal=Z); c = np.array([-270.0, 520.0, 610.0]); w.plate(c, W.unit(Z + X * 0.1), W.unit(UP + X * 0.12), (92, 9, 120), W.BLUE)
    for q in range(3):
        w.plate(c + Z * 9 + UP * (24 - 24 * q), Z, X, (8, 7, 62 - 12 * q), RUBY)


def dream(w):
    w.part = "cloud of the dream"; c = np.array([420.0, 520.0, 380.0]); f = W.unit(np.array([-0.15, -0.1, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for q in range(11):
        b = math.tau * q / 11; p = c + s * math.cos(b) * 178 + u * math.sin(b) * 132
        for m in range(7):
            h = b + (m - 3) * 0.42; w.plate(p + (s * math.cos(h) + u * math.sin(h)) * 44, f, -s * math.sin(h) + u * math.cos(h), (15, 26, 19), W.BLUE)
    for q in range(3):
        w.ring(np.array([170.0 + 62 * q, 330.0 + 50 * q, 540.0 - 40 * q]), Z, 13 + 7 * q, 9, 16, 10, W.BLUE)
    w.part = "strawberry"
    for m in range(6):
        r = (24, 52, 66, 68, 56, 32)[m]; w.ring(c + u * (-92 + 32 * m), u, r, 31, 16, 14, RUBY)
        for q in range(5):
            b = math.tau * (q + 0.5 * (m % 2)) / 5; o = s * math.cos(b) + f * math.sin(b); w.plate(c + u * (-92 + 32 * m) + o * (r + 11), o, u, (7, 7, 13), GOLD)
    w.part = "leaf of the strawberry"
    for q in range(7):
        b = math.tau * q / 7; o = s * math.cos(b) + f * math.sin(b); w.plate(c + u * 96 + o * 32, W.unit(u + o * 0.3), W.unit(o - u * 0.3), (24, 9, 58), JADE)
    w.plate(c + u * 124, f, u, (11, 11, 40), JADE); w.part = "web with nobody in it"; c = np.array([740.0, 640.0, 420.0]) * 0.97; a = np.array([-1.0, 0.0, 0.0]); b = np.array([0.0, -1.0, 0.0])
    for q in range(6):
        t = math.pi / 2 * q / 5; o = a * math.cos(t) + b * math.sin(t); w.rod([c, c + o * 230], 5, 5, 56, W.BLUE, normal=Z)
        if q < 5:
            for m in range(5):
                t2 = math.pi / 2 * (q + 0.5) / 5; h = 44 + 40 * m; w.plate(c + (a * math.cos(t2) + b * math.sin(t2)) * h * 0.97, Z, -a * math.sin(t2) + b * math.cos(t2), (5, 5, h * 0.29), W.BLUE)
    w.part = "news paper"; c = np.array([-330.0, -600.0, 700.0]); g = W.unit(np.array([1.0, 0, 0.25])); z = np.cross(g, UP); w.plate(c, W.unit(UP + Z * 0.3), g, (190, 8, 260), W.BLUE)
    for q in range(6):
        w.plate(c + UP * 12 + g * (62 if q < 3 else -40) + z * (22 * q - 60), W.unit(UP + Z * 0.3), g, (9, 6, 90), JADE)


def build(w):
    shell(w)
    box(w)
    dream(w)
    asleep(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "shell of the tortoise", "rim of the shell", "tortoise", "head of the tortoise", "shut eye", "nose of the tortoise", "smile of the tortoise", "foot of the tortoise", "claw", "slat of the box", "air hole", "finger in the hole", "eye at the hole", "torch", "light of the torch", "letter on the wood", "bent nail", "straw", "lettuce", "mouse with a suitcase", "bed in a match box", "ladybird asleep", "butterfly with its wings shut", "thermometer", "label on a string", "cloud of the dream", "strawberry", "leaf of the strawberry", "web with nobody in it", "news paper")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Lamp", "membrane": "Attic", "cytoplasm": ("Sprig", "layers"), "sky": "Ithoughtitwasfifty"}
FLORA = [
    {"species": "Strawberry", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Thistledown", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Cabbage", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.55},
]
FAUNA = [
    {"species": "Ladybird", "element": "Mass", "count": 2},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Hedgehog", "element": "Space", "count": 4},
]
HIVES = []
