"""The edge of the sea in Ireland, about 1185, with a tree leaning over it that nobody has ever managed to find again."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, seen, turned, line

KEY = "geeseontrees"
SEED = 5335
NAME = "So You Could Have One on a Friday"
DESCRIPTION = "Every winter there were thousands of these geese, and in the spring they went away, and nobody had ever seen a nest, or an egg, or a small one. So where did they come from? There were some shells that turned up on old wood that had been in the sea. They were white, and about the right shape, and they hung down on a black neck, and something like feathers came out at the end. Well, there you are. It was a tree. It grew by the sea, and it had shells for fruit, and when they were ripe they opened, and the goose let go, and if it fell in the water it swam off, and if it fell on the land it had been unlucky. A very careful man wrote that he had seen more than a thousand of them with his own eyes. It was in all of the books for five hundred years. And as it had not come out of an egg, it was not a bird, it was a sort of fish, or else it was fruit, and so you could have one on a Friday. The bishops looked into it for a long time, with bread sauce. The core is one that is ripe."
ORIGIN = {
    "maker": "somebody who had never been to Greenland in June",
    "today": "if nobody has seen the nest then it must be a tree",
    "needs": "a great white shell of five plates that is opening, with a goose looking out of it, a crooked tree over the sea with shells hanging from every twig, some of them shut and some with a head out and some with feet, goslings dropping into the water and swimming off in a line, one that has missed, a careful man counting on his fingers with a very long book, a bishop at a table with a napkin on and a goose in a dish, a calendar that says Friday, a fish who has been asked and says that they are not related, monks with nets, driftwood with small shells on it, a round tower, rocks, waves, a boat made of skins, and far off, on the ice, a goose sitting on some eggs and saying nothing",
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
def great_shell(w):
    """The core: five white plates of a goose barnacle, open at the front, and the goose that looks out."""
    n = 900; r = np.random.default_rng(52)
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n; q = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([q * math.cos(t), y, q * math.sin(t)]); gap = 0.10 + 0.30 * max(0.0, 1 - ((y + 0.10) / 0.72) ** 2)
        if d[2] > 0 and abs(d[0]) < gap:
            continue
        seam = abs(abs(d[0]) * 0.9 + d[1] * 0.55 - 0.32) < 0.035 or abs(abs(d[0]) * 0.8 - d[1] * 0.7 - 0.62) < 0.035 or (d[2] < 0 and abs(d[0]) < 0.05); w.part = "seam of the shell" if seam else "plate of the shell"
        lines = W.unit(np.cross(d, np.array([np.sign(d[0]) * 0.5, 0.9, 0.0]))); w.plate(d * (482 + (10 if not seam else -6)), d, lines, (24, 13, 58), RUBY if seam else W.BLUE)
    w.part = "lip of the shell"
    for e in (-1, 1):
        for q in range(17):
            y = -0.80 + 1.42 * q / 16; g = 0.10 + 0.30 * max(0.0, 1 - ((y + 0.10) / 0.72) ** 2); d = W.unit(np.array([g * e, y, math.sqrt(max(0.05, 1 - g * g - y * y))])); w.plate(d * 512, d, W.unit(UP - d * d[1]), (30, 44, 45), GOLD)
    w.part = "neck of the goose"; P = [np.array([-40.0, -330, 440]), np.array([-70.0, -230, 520]), np.array([-66.0, -120, 566]), np.array([-30.0, -20, 590]), np.array([0.0, 60, 600])]
    for A, B in zip(P[:-1], P[1:]):
        g = W.unit(B - A)
        for k in range(2):
            w.ring(A + (B - A) * (0.25 + 0.5 * k), g, 58, np.linalg.norm(B - A) * 0.47, 24, 11, RUBY)
    w.part = "head of the goose"; c = np.array([10.0, 120.0, 625.0]); g = W.unit(np.array([0.93, -0.08, 0.36])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s)
    for i in range(110):
        y = 1 - 2 * (i + 0.5) / 110; q = math.sqrt(1 - y * y); t = 2.399963 * i; h, v, b = q * math.cos(t), y, q * math.sin(t); d = W.unit(s * h / 72 + u * v / 74 + g * b / 98); cheek = v < 0.30 and -0.35 < b < 0.62; w.plate(c + s * h * 72 + u * v * 74 + g * b * 98, d, W.unit(np.cross(d, u) + 0.01 * g), (27, 12, 28), W.BLUE if cheek else RUBY)
    w.part = "eye of the goose"
    for e in (-1, 1):
        d = W.unit(s * e * 0.86 + u * 0.40 + g * 0.42); w.ring(c + d * 88, d, 19, 13, 9, 10, GOLD); w.plate(c + d * 90, d, u, (15, 12, 15), JADE)
    w.part = "beak of the goose"
    for q in range(4):
        w.plate(c + g * (106 + 27 * q) - u * (6 + 6 * q), W.unit(u + g * 0.22), g, (58 - 11 * q, 34 - 6 * q, 27), GOLD); w.plate(c + g * (102 + 23 * q) - u * (37 + 7 * q), W.unit(u + g * 0.3), g, (48 - 10 * q, 13, 22), GOLD)
    w.part = "damp feathers"
    for q in range(22):
        a = -0.9 + 1.8 * ((q * 0.618) % 1); y = -330 + 250 * q / 21; p = np.array([150 * math.sin(a), y, 462 + 30 * math.cos(a)]); w.plate(p, W.unit(Z + X * 0.4 * math.sin(a)), W.unit(-UP + X * 0.5 * math.sin(a)), (26, 8, 60), JADE if q % 3 == 0 else RUBY)


def shell(w, top, k, state):
    """One hanging from a twig; top is where it hangs from."""
    w.part = "shell on a twig"; w.rod([top, top - UP * 40 * k + X * 5, top - UP * 70 * k], 13 * k, 13 * k, 36 * k, RUBY, normal=Z); c = top - UP * 122 * k
    for q in range(6):
        o = on_(math.tau * (q + 0.5) / 6, 0, 1); open_ = 0.0 if state == 0 else 0.34; w.plate(c + o * (30 + 13 * open_) * k + UP * 14 * k, W.unit(o + UP * 0.2), W.unit(UP - o * 0.45), (32 * k, 9, 62 * k), W.BLUE); w.plate(c + o * (24 + 40 * open_) * k - UP * 40 * k, W.unit(o - UP * (0.5 - open_)), W.unit(UP + o * (0.5 - 1.6 * open_)), (27 * k, 9, 50 * k), W.BLUE if q % 2 else GOLD)
    if state == 1:
        w.part = "head coming out"; w.rod([c - UP * 40 * k, c - UP * 78 * k + X * 6, c - UP * 104 * k], 20 * k, 20 * k, 34 * k, RUBY, normal=Z); w.plate(c - UP * 118 * k + Z * 6, UP, Z, (28 * k, 26 * k, 36 * k), RUBY); w.plate(c - UP * 122 * k + Z * 36 * k, UP, Z, (16 * k, 11 * k, 25 * k), GOLD)
    if state == 2:
        w.part = "feet coming out"
        for e in (-1, 1):
            w.plate(c - UP * 78 * k + X * 13 * e * k, Z, UP, (8 * k, 8 * k, 46 * k), GOLD); w.plate(c - UP * 104 * k + X * 13 * e * k + Z * 9 * k, UP, Z, (24 * k, 6 * k, 32 * k), GOLD)


def gosling(w, c, f, k, falling=False):
    s = np.cross(UP, f); w.part = "gosling falling" if falling else "gosling swimming"
    for q in range(4):
        w.ring(c + f * (-24 + 17 * q) * k + UP * 16 * k, f, (13, 20, 21, 15)[q] * k, 16 * k, 9 * k, 8, W.BLUE if q % 2 else RUBY)
    w.rod([c + f * 28 * k + UP * 24 * k, c + f * 38 * k + UP * 46 * k, c + f * 40 * k + UP * 62 * k], 12 * k, 12 * k, 22 * k, RUBY, normal=s); w.plate(c + f * 46 * k + UP * 70 * k, UP, f, (17 * k, 17 * k, 24 * k), W.BLUE); w.plate(c + f * 66 * k + UP * 68 * k, UP, f, (11 * k, 8 * k, 17 * k), GOLD)
    if falling:
        for e in (-1, 1):
            w.plate(c + s * 42 * e * k + UP * 34 * k, W.unit(UP - s * 0.7 * e), W.unit(s * e + UP * 0.7), (26 * k, 6, 50 * k), RUBY)


def tree(w):
    B = np.array([-640.0, FL, 420.0]); w.part = "crooked tree"; T = [B, B + np.array([30.0, 170, 10]), B + np.array([-16.0, 350, -20]), B + np.array([50.0, 540, -40]), B + np.array([130.0, 720, -70])]
    for i, (P, Q) in enumerate(zip(T[:-1], T[1:])):
        g = W.unit(Q - P); m = 3
        for k in range(m):
            w.ring(P + (Q - P) * (k + 0.5) / m, g, 58 - 9 * i, np.linalg.norm(Q - P) / m * 0.95, 24, 10, RUBY)
    q = 0
    for (a, e, h) in ((T[2], 1.0, 0.18), (T[3], 1.0, 0.50), (T[4], 1.0, 0.16), (T[4], 0.55, 0.80), (T[3], -0.55, 0.3)):
        P = [a, a + np.array([150.0 * e, 130 * h, 60]), a + np.array([320.0 * e, 200 * h, 40]), a + np.array([500.0 * e, 190 * h, -40])]
        P = [p * min(1.0, 1060 / np.linalg.norm(p)) for p in P]; w.part = "bough over the sea"; w.rod(P, 36, 32, 70, RUBY, normal=Z, taper=lambda t: 1 - 0.6 * t)
        for p in P[1:]:
            if np.linalg.norm(p) < 590 or (np.linalg.norm(p[:2]) < 480 and p[2] > 0):
                continue
            shell(w, p - UP * 14, 0.92, q % 3); q += 1; w.part = "leaf of the tree"
            for i in range(7):
                o = W.unit(on_(2.4 * i, 0.5 + 0.1 * i, 1)); w.plate(p + o * 50, W.unit(UP + on_(2.4 * i, 0, 0.5)), o, (30, 7, 56), JADE)
    for a, R, h in ((0.36, 840, 330), (0.02, 860, 400), (5.75, 860, 340), (3.5, 880, 380), (4.4, 870, 360)):
        b = on_(a, FL, R); w.part = "crooked tree"; s = on_(a + 1.57, 0, 1); w.rod([b, b + UP * h * 0.4 + s * 26, b + UP * h * 0.75 - s * 14, b + UP * h], 40, 38, 60, RUBY, normal=on_(a, 0, 1), taper=lambda t: 1 - 0.4 * t)
        for e in (-1, 1):
            p = b + UP * h + s * 120 * e + UP * 26; w.part = "bough over the sea"; w.rod([b + UP * h, p], 22, 20, 58, RUBY, normal=on_(a, 0, 1)); shell(w, p - UP * 9, 0.95, q % 3); q += 1; w.part = "leaf of the tree"
            for i in range(6):
                o = W.unit(on_(2.4 * i, 0.5 + 0.1 * i, 1)); w.plate(p + o * 48, W.unit(UP + on_(2.4 * i, 0, 0.5)), o, (30, 7, 52), JADE)


def sea(w):
    r = np.random.default_rng(53)
    for i in range(-11, 12):
        for j in range(-11, 12):
            x, z = 80.0 * i + 40 * (j % 2), 80.0 * j
            if x * x + z * z > 870 ** 2:
                continue
            if z > 560 + 60 * math.sin(x / 170) and x > -260 or z > 700:
                w.part = "shore"; w.plate(np.array([x, FL - 12 + 5 * r.random(), z]), W.unit(UP + 0.07 * r.normal(size=3)), Z, (77, 15, 77), W.BLUE if (2 * i + j) % 7 else GOLD)
            else:
                h = 13 * math.sin(x / 48 + z / 80); w.part = "wave"; w.plate(np.array([x, FL - 26 + h, z]), W.unit(UP - X * 0.25 * math.cos(x / 48 + z / 80)), Z, (71, 9, 77), JADE if h > 0 and (i + j) % 2 else W.BLUE)
    w.part = "rock"
    for q in range(16):
        a = 2.399963 * q; R = 800 + 60 * (q % 2)
        if math.sin(a) > 0.7:
            continue
        for k in range(4):
            d = W.unit(r.normal(size=3) + UP); w.plate(on_(a, FL + 14 + 32 * k, R) + r.normal(size=3) * 7, d, W.tangent_pair(d)[0], (70 - 13 * k, 24, 62 - 12 * k), W.BLUE)
    w.part = "round tower"; b = on_(2.62, FL, 890)
    for y in range(8):
        w.ring(b + UP * (28 + 52 * y), UP, 52 - 2 * y, 49, 15, 11, W.BLUE)
    for q in range(3):
        w.ring(b + UP * (440 + 28 * q), UP, 42 - 14 * q, 26, 12, 9 - 2 * q, RUBY)
    w.part = "ice a long way off"
    for q in range(7):
        w.plate(on_(4.95 + 0.09 * q, FL + 20 + 18 * (q % 2), 960), on_(4.95 + 0.09 * q, 0.2, 1), UP, (90, 50, 90 + 40 * (q % 3)), W.BLUE)
    gosling(w, on_(5.22, FL + 128, 900), -X, 1.6)


def everybody(w):
    for q in range(6):
        gosling(w, np.array([-150.0 + 84 * q, FL - 8, 520.0 - 26 * q]) if q < 3 else np.array([-150.0 + 118 * q, FL - 8, 560.0 - 60 * q]), W.unit(np.array([1.0, 0, -0.35])), 0.95)
    for x, y, z in ((-380, -330, 600), (-430, -120, 560), (560, -250, 520)):
        gosling(w, np.array([float(x), float(y), float(z)]), W.unit(np.array([0.8, -0.3, 0.5])), 1.0, True)
    w.part = "one that has missed"; c = np.array([-40.0, FL + 6, 700.0]); w.plate(c + UP * 18, UP, X, (34, 32, 54), W.BLUE); w.plate(c + X * 36 + UP * 12, UP, X, (17, 17, 24), RUBY)
    for e in (-1, 1):
        w.plate(c - X * 22 + Z * 10 * e + UP * 50, X, UP, (7, 7, 36), GOLD); w.plate(c - X * 22 + Z * 10 * e + UP * 71, UP, X, (24, 6, 26), GOLD)
    w.part = "careful man counting"; c = np.array([110.0, FL + 2, 700.0]); f = W.unit(np.array([-0.7, 0, -0.5])); s = np.cross(UP, f); folk(w, c, f, W.BLUE, 1.15, GOLD, ((0.6, 1.0), (0.7, 0.6)), RUBY); w.ring(c + UP * 34, UP, 32, 62, 9, 11, W.BLUE); w.plate(c + UP * 160, UP, f, (50, 11, 50), RUBY); w.part = "very long book"
    for q in range(9):
        w.plate(c + f * (56 + 26 * q) + UP * max(6, 80 - 26 * q) + s * 6, W.unit(UP + f * (0.9 if q < 3 else 0.1)), f, (52, 5, 27), W.BLUE if q % 2 else GOLD)
    w.part = "bishop at a table"; t = np.array([330.0, FL, 760.0]); w.plate(t + UP * 66, UP, X, (92, 11, 170), W.BLUE)
    for q in range(-3, 4):
        w.plate(t + X * 25 * q + Z * 47 + UP * 40, Z, UP, (24, 5, 48), W.BLUE if q % 2 else RUBY)
    b = t - Z * 78; folk(w, b, Z, RUBY, 1.25, GOLD, ((0.6, 0.4), (0.6, 0.4)), W.BLUE); w.plate(b + UP * 112 + Z * 32, Z, UP, (44, 5, 48), W.BLUE)
    for e in (-1, 1):
        w.plate(b + UP * 208 + X * 11 * e, Z, W.unit(UP - X * 0.35 * e), (32, 26, 74), GOLD)
    w.part = "goose in a dish"; w.plate(t + UP * 76, UP, X, (58, 8, 92), JADE); w.ring(t + UP * 92, X, 19, 48, 12, 9, GOLD)
    for e in (-1, 1):
        w.plate(t + UP * 108 + X * 28 + Z * 12 * e, Z, W.unit(X + UP * 0.8), (13, 13, 36), GOLD)
    w.part = "calendar"; c = np.array([545.0, FL + 110, 610.0]); f = W.unit(np.array([-0.45, 0, 0.9])); w.plate(c, f, UP, (180, 9, 120), W.BLUE); w.plate(c + UP * 68, f, W.unit(np.cross(f, UP)), (22, 13, 186), RUBY); w.plate(c - UP * 84, f, UP, (13, 13, 46), GOLD); write_(w, "FRIDAY", c + f * 9, f, UP, 4.6, 6, GOLD)
    w.part = "fish who says that they are not related"; c = np.array([-230.0, FL + 60, 640.0]); f = W.unit(np.array([0.85, 0.3, 0.3])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for q, h in enumerate((22, 44, 56, 46, 24)):
        w.plate(c + f * (44 - 22 * q), s, u, (21, 13 + 7 * (q in (1, 2, 3)), h), JADE if q % 2 else GOLD)
    for e in (-1, 1):
        w.plate(c - f * 70 + u * 16 * e, s, W.unit(u * e - f * 0.6), (21, 6, 32), JADE); w.plate(c + f * 34 + s * 12 * e + u * 8, s, u, (9, 7, 9), RUBY)
    w.part = "monk with a net"
    for x, z in ((-150.0, 830.0), (-250.0, 800.0)):
        c = np.array([x, FL + 2, z]); f = W.unit(np.array([-0.4, 0, -0.9])); folk(w, c, f, GOLD, 1.0, GOLD, ((0.8, 0.7), (0.7, 0.5)), GOLD); w.ring(c + UP * 34, UP, 30, 60, 8, 10, GOLD); w.rod([c + f * 40 + UP * 90, c + f * 120 + UP * 150], 7, 7, 48, RUBY, normal=X); w.ring(c + f * 146 + UP * 166, UP, 30, 6, 7, 12, RUBY)
        for q in range(4):
            w.plate(c + f * 146 + UP * 138 + on_(1.57 * q, 0, 18), on_(1.57 * q, 0.4, 1), UP, (26, 3, 46), W.BLUE)
    w.part = "driftwood with small shells on it"; a, b = np.array([20.0, FL + 16, 850.0]), np.array([210.0, FL + 24, 830.0]); w.rod([a, (a + b) / 2 + UP * 8, b], 30, 28, 48, RUBY, normal=UP)
    for q in range(8):
        p = a + (b - a) * (q + 0.5) / 8; w.plate(p + UP * 32 + Z * 6 * (-1) ** q, Z, W.unit(UP + X * 0.4 * (-1) ** q), (15, 13, 32), W.BLUE)
    w.part = "boat made of skins"; c = np.array([420.0, FL - 4, 330.0]); g = W.unit(np.array([0.6, 0, -0.8])); s = np.cross(UP, g)
    for q in range(7):
        t = (q - 3) / 3.5; h = 46 * (1 - t * t) ** 0.6 + 6
        for e in (-1, 1):
            w.plate(c + g * 32 * (q - 3) + s * h * 0.8 * e + UP * 24, W.unit(s * e - UP * 0.5), g, (50, 8, 31), GOLD if q % 2 else W.BLUE)
    folk(w, c + UP * 8, g, JADE, 0.95, GOLD, ((0.7, 0.2), (0.7, 0.2)), JADE)


def build(w):
    great_shell(w)
    tree(w)
    everybody(w)
    sea(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "plate of the shell", "seam of the shell", "lip of the shell", "neck of the goose", "head of the goose", "eye of the goose", "beak of the goose", "damp feathers", "shell on a twig", "head coming out", "feet coming out", "gosling swimming", "gosling falling", "crooked tree", "bough over the sea", "leaf of the tree", "shore", "wave", "rock", "round tower", "ice a long way off", "one that has missed", "careful man counting", "very long book", "bishop at a table", "goose in a dish", "calendar", "fish who says that they are not related", "monk with a net", "driftwood with small shells on it", "boat made of skins")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Birdhouses", "membrane": "Pines", "cytoplasm": ("Hatchery", "rings"), "sky": "Straightthrough"}
FLORA = [
    {"species": "GooseBarnacle", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.49},
    {"species": "Bladderwrack", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Birch", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaPalm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.42},
]
FAUNA = [
    {"species": "Lepas", "element": "Mass", "count": 2},
    {"species": "Anhinga", "element": "Time", "count": 2},
    {"species": "Podiceps", "element": "Charge", "count": 3},
    {"species": "Goose", "element": "Space", "count": 4},
]
HIVES = []
