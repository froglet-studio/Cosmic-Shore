"""The inside of a wooden leg, which is asleep on a chair in an inn at Port Royal."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, seen, line

KEY = "nothingintheleg"
SEED = 5500
NAME = "There Is Nothing in the Leg"
DESCRIPTION = "He has told everybody. He has told them so many times, without being asked, that there is nothing in the leg. The core is what is in the leg. It is a ruby. It belonged to a queen, and then it belonged to a king, and then for one night it belonged to nobody. He has got a map in there as well, and three gold coins, and a letter from his mother. It rattles when he goes upstairs. He says that it is his knee. It is ten past four, and he is snoring, and something has started to knock on the outside. It is a woodpecker. She does not want the ruby. She has seen a woodworm go in. He lives in there, and he has got a waistcoat, and he has been very careful about where he eats. He has just looked up. There is a beak in the ceiling. There is a parrot at the knot hole, and it has seen the whole lot, and it can talk."
ORIGIN = {
    "maker": "the woodworm",
    "today": "who has been careful about where he eats",
    "needs": "a very big cut ruby with flat sides and lines of light, the inside of a hollow wooden leg with rings of grain that go away from you and iron bands, a beak coming through the top with splinters, round holes with light in lines, an eye of a parrot at a knot hole, three gold coins with a crown on, a treasure map with a cross and a dotted line, a letter with a wax seal, a woodworm in a waistcoat with a small lantern, his tunnels in curls, a comb, a tiny ship in a bottle, and a tooth on a chain",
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
def ruby(w):
    g0 = W.unit(np.array([0.10, 0.34, 1.0])); s0 = W.unit(np.cross(UP, g0)); u0 = np.cross(g0, s0); at_ = lambda a, r, z: (s0 * math.cos(a) + u0 * math.sin(a)) * r + g0 * z; n = 8; w.part = "line of light on the ruby"
    for q in range(n):
        a, b = 2 * math.pi * q / n, 2 * math.pi * (q + 1) / n; m = (a + b) / 2
        for P in ([at_(a, 292, 530), at_(b, 292, 530)], [at_(a, 292, 530), at_(m, 506, 336)], [at_(b, 292, 530), at_(m, 506, 336)], [at_(m, 506, 336), at_(m + math.pi / n, 566, 90)], [at_(m, 506, 336), at_(m - math.pi / n, 566, 90)], [at_(m - math.pi / n, 566, 90), at_(m + math.pi / n, 566, 90)], [at_(m + math.pi / n, 566, 60), at_(m + math.pi / n, 300, -480)]):
            w.rod(P, 15, 15, 70, W.BLUE, normal=W.unit(P[0] + P[1]))
    w.part = "table of the ruby"
    for k in range(4):
        r = 36 + 66 * k
        for q in range(n):
            a = 2 * math.pi * (q + 0.5) / n; w.plate(at_(a, r, 510), g0, W.unit(-s0 * math.sin(a) + u0 * math.cos(a)), (60, 14, max(16, 2 * (r + 10) * math.tan(math.pi / n) - 8)), RUBY if k != 1 else GOLD)
    w.part = "flat side of the ruby"

    def side(A, B, C, D, T, nu, nv):
        nr = W.unit(np.cross((B + C) / 2 - (A + D) / 2, (D + C) / 2 - (A + B) / 2)); nr = nr if np.dot(nr, A + B + C + D) > 0 else -nr; f = lambda p, q: (A * (1 - p) + B * p) * (1 - q) + (D * (1 - p) + C * p) * q
        for i in range(nu):
            for j in range(nv):
                p0, p1 = f(i / nu, (j + 0.5) / nv), f((i + 1) / nu, (j + 0.5) / nv); q0, q1 = f((i + 0.5) / nu, j / nv), f((i + 0.5) / nu, (j + 1) / nv); L = np.linalg.norm(p1 - p0) - 7; H = np.linalg.norm(q1 - q0) - 6
                if L > 9 and H > 9:
                    w.plate((p0 + p1) / 2 - nr * 8, nr, p1 - p0, (H, 12, L), T)
    for q in range(n):
        m = 2 * math.pi * (q + 0.5) / n; h = math.pi / n; T = RUBY if q % 2 else GOLD; side(at_(m - h, 292, 522), at_(m + h, 292, 522), at_(m + 0.02, 500, 332), at_(m - 0.02, 500, 332), RUBY, 2, 3)
        side(at_(m - 0.02, 500, 328), at_(m + 0.02, 500, 328), at_(m + h, 558, 96), at_(m - h, 558, 96), T, 2, 3); k = m + h; side(at_(k - h + 0.02, 500, 328), at_(k + h - 0.02, 500, 328), at_(k + 0.01, 558, 100), at_(k - 0.01, 558, 100), JADE, 2, 3)
        side(at_(m - h, 554, 84), at_(m + h, 554, 84), at_(m + h, 300, -470), at_(m - h, 300, -470), RUBY, 3, 4)


def leg(w):
    n = 22
    for k in range(9):
        z = 555.0 - 130 * k
        for q in range(n):
            a = 2 * math.pi * (q + 0.5) / n; o = np.array([math.cos(a), math.sin(a), 0]); R = (930.0 if abs(z) < 430 else 880.0) + 12 * math.sin(3 * a + 0.4 * k); p = o * R + Z * z
            if (k < 2 and q in (3, 4)) or not 650 < np.linalg.norm(p) < 1092:
                continue
            w.part = "wood of the leg"; w.plate(p, o, Z, (2 * math.pi * R / n - 7, 16, 124), GOLD if (q + (k // 3)) % 3 else JADE)
            if (q * 5 + k) % 4 == 0:
                w.part = "line of the grain"; w.plate(p - o * 17, o, W.unit(Z + np.cross(o, Z) * 0.12), (9, 9, 108), RUBY)
        if k in (2, 6):
            w.part = "iron band"; w.ring(Z * (z + 65), Z, 890, 34, 22, 40, W.BLUE)
    w.part = "tunnel of a woodworm"
    for x, y, z, e in ((-820.0, 120.0, 430.0, 1), (820.0, -250.0, 380.0, -1), (830.0, 260.0, 180.0, -1)):
        w.rod([np.array([x, y, z]) + np.array([e * 26 * math.sin(t * 1.3), 60 * math.sin(t), -46 * t]) for t in np.linspace(0, 6, 12)], 23, 14, 42, RUBY, normal=X)
    w.part = "light through a hole"; r = np.random.default_rng(3)
    for q in range(9):
        a = r.uniform(0.2, 2.9); o = np.array([math.cos(a), math.sin(a), 0]); z = r.uniform(-100, 480); w.ring(o * 862 + Z * z, o, 21, 10, 9, 9, W.BLUE); w.rod([o * 845 + Z * z, o * 680 + Z * (z + 40)], 7, 7, 56, W.BLUE, normal=Z)


def visitors(w):
    w.part = "beak of a woodpecker"; b = np.array([330.0, 850.0, 480.0]); d = W.unit(np.array([-0.35, -1.0, 0.25]))
    for m in range(5):
        w.plate(b + d * (40 + 44 * m), Z, d, (78 - 14 * m, 50 - 9 * m, 41), JADE if m % 2 else W.BLUE)
    w.part = "splinter"; r = np.random.default_rng(5)
    for q in range(26):
        e = W.unit(d + r.normal(size=3) * 0.7); w.plate(b + d * 30 + e * r.uniform(90, 210), W.unit(np.cross(e, Z)), e, (14, 8, r.uniform(34, 80)), GOLD if q % 2 else RUBY)
    w.part = "eye of a parrot at the knot hole"; c = np.array([-690.0, -430.0, 520.0]); g = W.unit(np.array([0.6, 0.35, 1.0])); w.ring(c + g * 16, g, 17, 26, 32, 9, RUBY); w.ring(c + g * 6, g, 52, 26, 22, 15, W.BLUE); w.ring(c, g, 84, 24, 22, 18, JADE); w.ring(c - g * 6, g, 122, 30, 34, 20, GOLD)
    Q = W.resample(np.array([np.array([-430.0, -500.0, 700.0]), np.array([-330.0, -530.0, 730.0]), np.array([-240.0, -480.0, 750.0]), np.array([-220.0, -370.0, 750.0])]), 40.0); t = Q[-1]; h = t + UP * 50; w.part = "eye of the woodworm"
    for e in (-1, 1):
        w.ring(h + np.array([20.0 * e, 10, 48]), Z, 8, 10, 13, 8, JADE)
    w.plate(h + np.array([0, -18.0, 50]), Z, X, (10, 10, 24), RUBY); w.part = "woodworm in a waistcoat"
    for q in range(3):
        w.ring(t + np.array([4.0, -8 - 30 * q, 50]), Z, 5, 9, 9, 7, GOLD)
    for i in range(len(Q) - 1):
        g = W.unit(Q[i + 1] - Q[i]); w.ring((Q[i] + Q[i + 1]) / 2, g, 34 + 6 * (i % 2), 36, 22, 10, RUBY if i >= len(Q) - 4 else W.BLUE)
    orb(w, h, np.array([50, 48, 46]), 26, W.BLUE, 11); w.part = "small lantern"; c = h + np.array([-110.0, -60, 20]); w.rod([h + np.array([-40.0, -70, 20]), c + UP * 50], 13, 13, 30, W.BLUE, normal=Z); w.ring(c, UP, 25, 52, 9, 8, JADE); orb(w, c, 14, 7, GOLD, 9); w.ring(c + UP * 36, UP, 18, 12, 26, 7, RUBY)


def treasure(w):
    for x, y, z, t in ((230.0, -500.0, 750.0, 0.2), (350.0, -530.0, 710.0, -0.3), (290.0, -430.0, 720.0, 0.1)):
        c = np.array([x, y, z]); g = W.unit(np.array([t, 0.6, 1.0])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); w.part = "gold coin with a crown"; w.ring(c, g, 50, 16, 13, 15, GOLD); w.ring(c, g, 22, 12, 38, 9, GOLD)
        for q in range(3):
            w.plate(c + g * 14 + s * (19 * q - 19) + u * (8 * (q == 1)), g, u, (13, 9, 30), RUBY)
    w.part = "treasure map"; c = np.array([640.0, -300.0, 640.0]); g = W.unit(np.array([-0.45, 0.25, 1.0])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s)
    for q in range(7):
        w.plate(c + g * 13 + s * (90 - 26 * q) + u * (60 - 70 * math.sin(q * 0.8)), g, W.unit(-s - u * 0.4 * math.cos(q * 0.8)), (12, 9, 17), GOLD)
    for e in (-1, 1):
        w.plate(c + g * (14 + 10 * (e > 0)) - s * 88 + u * 60, g, W.unit(s + u * e), (17, 9, 72), GOLD)
    w.rod([c + g * 13 + s * x + u * y for x, y in ((100, -80), (40, -100), (-20, -84), (-80, -96))], 9, 9, 34, JADE, normal=g)
    for m in range(4):
        w.plate(c + s * (68 * m - 102), W.unit(g + s * 0.2 * (-1) ** m), u, (66, 9, 250), W.BLUE)
    w.part = "letter with a seal"; c = np.array([-700.0, 230.0, 540.0]); g = W.unit(np.array([0.5, -0.05, 1.0])); s = W.unit(np.cross(UP, g)); w.ring(c + g * 15, g, 15, 13, 26, 8, RUBY)
    for e in (-1, 1):
        w.plate(c + g * 11 + s * 46 * e + UP * 28, g, W.unit(s - UP * 0.55 * e), (7, 7, 80), JADE)
    w.plate(c, g, s, (128, 9, 190), W.BLUE); w.part = "ship in a bottle"; c = np.array([640.0, 420.0, 580.0]); d = W.unit(np.array([-1.0, 0.1, 0.3]))
    for m in range(5):
        w.ring(c + d * (52 * m - 80), d, (70, 76, 74, 40, 24)[m], 20, 9, (15, 16, 15, 10, 8)[m], W.BLUE)
    w.ring(c + d * 168, d, 17, 28, 20, 7, GOLD); w.plate(c - UP * 28, UP, d, (26, 20, 92), RUBY)
    for q in range(2):
        w.plate(c + d * (44 * q - 22) + UP * 14, W.unit(np.cross(d, UP)), UP, (36, 7, 56), GOLD)
    w.part = "comb"; c = np.array([20.0, -540.0, 730.0]); w.plate(c, W.unit(Z + UP * 0.7), X, (22, 13, 150), JADE)
    for q in range(11):
        w.plate(c + np.array([13.0 * q - 65, -28, 20]), W.unit(Z + UP * 0.7), W.unit(-UP + Z * 0.7), (7, 9, 44), JADE)
    w.part = "tooth on a chain"
    for i, p in enumerate(W.resample(np.array([np.array([-330.0 + 210 * t, 690 - 130 * math.sin(math.pi * t), 560.0]) for t in np.linspace(0, 1, 9)]), 27.0)):
        w.ring(p, Z if i % 2 else UP, 12, 7, 7, 8, GOLD)
    for m in range(4):
        w.plate(np.array([-225.0 + 6 * m, 530.0 - 26 * m, 566.0]), Z, UP, (34 - 8 * m, 22, 25), W.BLUE)


def build(w):
    ruby(w)
    visitors(w)
    treasure(w)
    leg(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "line of light on the ruby", "table of the ruby", "flat side of the ruby", "wood of the leg", "line of the grain", "iron band", "tunnel of a woodworm", "light through a hole", "beak of a woodpecker", "splinter", "eye of a parrot at the knot hole", "woodworm in a waistcoat", "eye of the woodworm", "small lantern", "gold coin with a crown", "treasure map", "letter with a seal", "ship in a bottle", "comb", "tooth on a chain")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Druse", "membrane": "Woodgrain", "cytoplasm": ("Onthestoop", "whorl"), "sky": "Presentforyou"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Macaw", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
]
HIVES = []
