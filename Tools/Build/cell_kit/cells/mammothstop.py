"""A cave of blue ice under a glacier, in the spring, with the front end of somebody coming out of the wall."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "mammothstop"
SEED = 5417
NAME = "He Has Missed the Last Bus by Nine Thousand Years"
DESCRIPTION = "He only sat down for a minute. It was snowing, and he had been walking since the Tuesday, and there was a bit of a hollow there out of the wind. The core is his head. It has come out as far as the ears. He has got a flower in his mouth that he had picked, and it is still yellow, and there is a small bird's feather on him from a kind of bird that there is not any more. The ice has let go of one tusk today and it will let go of the other one by Friday. A lady called Birgit has come in with a lamp to measure how fast the cave is melting. She has put her tape down. She has taken her hat off, and she does not know why she did that. The river has had to go round him. It drips on his nose. He has got one eye open a little bit, and you would say that he was looking to see if it had stopped."
ORIGIN = {
    "maker": "Birgit",
    "today": "with her hat in her hand",
    "needs": "a cave with walls of ice that are all round hollows, layers with old ash in them, a melting river with stones, ice hanging down, a mammoth out as far as his ears with two great curled tusks, long hair and small ears, a yellow flower, a feather, one eye open a little bit, a lady with a lamp and a tape and her hat in her hand, a pair of skis, a rope, leaves from a very old summer in the ice, a beetle, puddles, drops, and light from the way out",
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
def mammoth(w):
    w.part = "tusk"
    for e in (-1, 1):
        P = [np.array([(180 + 330 * math.sin(math.pi * 0.80 * t)) * e, -190 - 300 * math.sin(math.pi * 0.62 * t) + 470 * max(0, t - 0.5) ** 1.3, 480 + 270 * math.sin(math.pi * 0.6 * t)]) for t in np.linspace(0, 1, 17)]; w.rod(P, 66, 64, 56, W.BLUE, normal=UP, taper=lambda t: 1 - 0.66 * t)
        w.ring(P[1], W.unit(P[2] - P[0]), 58, 40, 22, 13, RUBY)
    w.part = "yellow flower"; c = np.array([-170.0, -270.0, 700.0]); w.rod([np.array([-60.0, -300.0, 560.0]), np.array([-120.0, -320.0, 650.0]), c], 11, 11, 36, JADE, normal=Z)
    for q in range(7):
        a = 2 * math.pi * q / 7; g = X * math.cos(a) + UP * math.sin(a); w.plate(c + g * 34 + Z * 6, W.unit(Z + g * 0.3), g, (24, 9, 44), GOLD)
    w.plate(c + Z * 12, Z, UP, (26, 16, 26), RUBY); w.part = "eye that is open a little bit"
    for e in (-1, 1):
        c = np.array([215.0 * e, 130.0, 505.0]); f = W.unit(np.array([0.42 * e, 0.05, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.ring(c, f, 84, 28, 26, 22, W.BLUE); w.ring(c + f * 4, f, 56, 24, 24, 17, JADE)
        if e == 1:
            w.plate(c - u * 14 + f * 8, f, s, (28, 18, 66), GOLD); w.plate(c - u * 14 + f * 20, f, u, (26, 12, 22), RUBY); w.plate(c - u * 6 + f * 28 + s * 8, f, u, (9, 7, 9), W.BLUE)
        w.plate(c + u * (18 if e == 1 else 0) + f * 10, W.unit(f + u * 0.4), s, (34 if e == 1 else 52, 22, 78), GOLD)
    w.part = "trunk"
    for m in range(13):
        t = m / 12; p = np.array([-10 + 230 * math.sin(2.6 * t) * t, -110 - 420 * t + 190 * t ** 3, 550 + 130 * math.sin(math.pi * 0.7 * t)]); g = W.unit(np.array([230 * (math.sin(2.6 * t) + 2.6 * t * math.cos(2.6 * t)), -420 + 570 * t * t, 286 * math.cos(math.pi * 0.7 * t)])); w.ring(p, g, 88 - 50 * t, 44, 26, max(8, int(20 - 11 * t)), GOLD if m % 2 else RUBY)
    w.part = "head of the mammoth"; N = 640; r = np.random.default_rng(14)
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); g = -UP + X * 0.45 * d[0]; g = g - d * (g @ d); g = W.unit(g) if np.linalg.norm(g) > 0.08 else X
        w.plate(d * (488 + 10 * (i % 2)), W.unit(d + UP * 0.10), g, (32, 17, 76), RUBY if r.random() < 0.72 else GOLD)
    w.part = "top knot"
    for q in range(34):
        a = 2.4 * q; R = 26 * math.sqrt(q); p = np.array([R * math.cos(a), 545.0 - 0.0016 * R * R * 2, R * math.sin(a) * 0.9]); w.plate(p, W.unit(np.cross(UP + 0.1 * Z, np.array([math.cos(a), 0.2, math.sin(a)]))), W.unit(UP + 0.5 * np.array([math.cos(a), 0, math.sin(a)])), (26, 18, 96), RUBY)
    w.part = "ear"
    for e in (-1, 1):
        for x in range(3):
            for y in range(4 - (x == 2)):
                w.plate(np.array([(520.0 + 52 * x) * e, 130.0 - 62 * y - 16 * x, 120.0 - 26 * x]), W.unit(Z + X * 0.4 * e), UP, (49, 22, 59), RUBY)
    w.part = "feather"; c = np.array([-190.0, 420.0, 330.0]); g = W.unit(np.array([-0.5, 1.0, 0.4])); w.rod([c, c + g * 200], 7, 7, 40, W.BLUE, normal=Z); s = W.unit(np.cross(Z, g))
    for m in range(8):
        for h in (-1, 1):
            w.plate(c + g * (50 + 19 * m) + s * 22 * h, Z, W.unit(s * h + g * 0.6), (16, 6, 46 - 3 * abs(m - 3)), JADE)


def ice(w):
    """Every hollow is a cup of six plates round a seventh."""
    w.part = "hollow in the ice"; r = np.random.default_rng(5)
    for k in range(9):
        z = 640.0 - 122 * k; n = 21
        for q in range(n):
            b = -0.52 + (math.pi + 1.04) * (q + 0.5 * (k % 2)) / n; o = np.array([math.cos(b), math.sin(b), 0]); s = np.array([-math.sin(b), math.cos(b), 0]); R = np.array([890.0, 800.0, 1.0]); p = o * R + Z * z; T = JADE if (k + (q // 4)) % 3 else W.BLUE
            if np.linalg.norm(p) > 1105:
                continue
            w.plate(p + o * 24, o, Z, (74, 22, 60), T)
            for h in (-1, 1):
                w.plate(p + s * 62 * h, W.unit(o + s * 0.75 * h), Z, (54, 20, 112), T); w.plate(p + Z * 48 * h, W.unit(o + Z * 0.8 * h), s, (40, 18, 66), T)
    w.part = "old ash in the ice"
    for e in (-1, 1):
        for y0, z1 in ((260.0, 0.10), (-60.0, -0.12)):
            for k in range(11):
                z = 640 - 100 * k; y = y0 + z1 * (z - 200) + 22 * math.sin(k); x = 850 * math.sqrt(max(0.1, 1 - (y / 800) ** 2)); p = np.array([x * e, y, z])
                if np.linalg.norm(p) < 1100:
                    w.plate(p, W.unit(X * e), Z, (26, 22, 98), RUBY)
    w.part = "ice hanging down"
    for q in range(30):
        x = r.uniform(-620, 620); z = r.uniform(-200, 640); y = 770 * math.sqrt(1 - (x / 890) ** 2); L = r.uniform(90, 230); p = np.array([x, y, z])
        if np.linalg.norm(p) < 1080:
            w.rod([p, p - UP * L], 34, 32, L / 4, W.BLUE, normal=Z, taper=lambda t: 1 - 0.8 * t)
    w.part = "leaf from an old summer"
    for q in range(12):
        e = 1 if q % 2 else -1; y = r.uniform(-250, 430); z = r.uniform(100, 600); x = 800 * math.sqrt(1 - (y / 800) ** 2); c = np.array([x * e, y, z]); g = W.unit(np.array([0, r.normal(), r.normal()]))
        for m in range(3):
            w.plate(c + g * 25 * (m - 1) - X * 12 * e, X, g, ((24, 42, 22)[m], 8, 24), GOLD)


def ground(w):
    w.part = "melting river"
    for k in range(12):
        z = 800.0 - 100 * k; x0 = 130 * math.sin(0.55 * k)
        for x in range(-4, 5):
            p = np.array([x0 + 96.0 * x, -660.0 + 16 * math.sin(1.3 * x + k), z])
            if np.linalg.norm(p) < 1115:
                w.plate(p, W.unit(UP + Z * (0.22 + 0.16 * math.sin(1.9 * k + x))), Z, (92, 18, 96), W.BLUE if (x + k) % 4 else JADE)
    w.part = "stone by the river"; r = np.random.default_rng(6)
    for q in range(40):
        e = 1 if q % 2 else -1; z = r.uniform(80, 760); p = np.array([(500 + r.uniform(0, 230)) * e, -640 + r.uniform(0, 40), z])
        if np.linalg.norm(p) < 1080:
            w.plate(p, W.unit(UP + 0.4 * r.normal(size=3)), W.unit(X + r.normal(size=3)), (r.uniform(60, 110), 56, r.uniform(70, 120)), RUBY if q % 3 else GOLD)
    w.part = "Birgit"; c = np.array([540.0, -590.0, 700.0]); folk(w, c, W.unit(np.array([-0.8, 0.2, 0.6])), GOLD, 2.0, RUBY); w.part = "lamp"; b = c + np.array([-150.0, 130, 30]); w.ring(b, UP, 26, 52, 11, 11, GOLD); w.ring(b + UP * 40, UP, 34, 12, 26, 11, RUBY); w.ring(b - UP * 36, UP, 34, 14, 26, 11, RUBY); w.rod([b + UP * 48 - X * 24, b + UP * 90, b + UP * 48 + X * 24], 7, 7, 26, W.BLUE, normal=Z); w.part = "tape on the ground"; w.rod([np.array([400 - 60 * q, -600.0 + 9 * math.sin(2 * q), 770.0 - 14 * q]) for q in range(8)], 26, 9, 56, GOLD, normal=UP); w.part = "pair of skis"
    for h in (0, 1):
        a = np.array([-600.0 - 62 * h, -560.0, 560.0]); w.rod([a, a + np.array([-26.0, 330, -40]), a + np.array([-40.0, 560, -30]), a + np.array([-34.0, 620, 20])], 36, 14, 90, RUBY if h else JADE, normal=Z)
    w.part = "rope"; c = np.array([-470.0, -590.0, 740.0])
    for m in range(4):
        w.ring(c + UP * 19 * m, UP, 74 - 4 * m, 17, 18, 22, GOLD if m % 2 else W.BLUE)
    w.part = "beetle"; c = np.array([-250.0, -590.0, 800.0]); orb(w, c, np.array([36, 24, 48]), 26, RUBY, 10)
    for e in (-1, 1):
        for m in range(3):
            w.rod([c + np.array([28.0 * e, -4, 30 * (m - 1)]), c + np.array([58.0 * e, 8, 38 * (m - 1)]), c + np.array([74.0 * e, -20, 44 * (m - 1)])], 7, 7, 22, GOLD, normal=UP)
    w.part = "drop"
    for q in range(16):
        w.plate(np.array([r.uniform(-560, 560), r.uniform(-420, 560), r.uniform(600, 780)]), Z, UP, (12, 12, 30), W.BLUE)


def build(w):
    mammoth(w)
    ground(w)
    ice(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "tusk", "yellow flower", "eye that is open a little bit", "trunk", "head of the mammoth", "top knot", "ear", "feather", "hollow in the ice", "old ash in the ice", "ice hanging down", "leaf from an old summer", "melting river", "stone by the river", "Birgit", "lamp", "tape on the ground", "pair of skis", "rope", "beetle", "drop")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Whalewatch", "membrane": "Downbelow", "cytoplasm": ("Airlift", "streams"), "sky": "Rime"}
FLORA = [
    {"species": "Snowdrop", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "ReindeerLichen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "CottonGrass", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.65},
    {"species": "StarMoss", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [
    {"species": "Moose", "element": "Mass", "count": 4},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Caddis", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
