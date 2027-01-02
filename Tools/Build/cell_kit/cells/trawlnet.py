"""The far end of a trawl net, forty fathoms down, somewhere off Grimsby."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "trawlnet"
SEED = 5445
NAME = "They Have Caught a Bicycle"
DESCRIPTION = "There was not much about. There were nine haddock, and a boot, and somebody's front door. Then they went over a hump and they got a bicycle, and it had somebody on it. The core is an octopus. He found it last spring. It took him a month to see what it was for. He has got two arms for the bars, and two for the pedals, and one for the bell, and that leaves three to wave with. He has been to the wreck and back. He has been round the rock with a crab on the back. He was going really quite fast when the net came down over him, and he has not noticed. He is still going. He thinks that it is hills. The haddock have all moved up to give him room. Up there on the boat there is a man looking at a rope, and he has just said to the other man, does it feel to you like it is pedalling?"
ORIGIN = {
    "maker": "the nine haddock",
    "today": "who have moved up",
    "needs": "a net of knotted squares that comes in all round and gets narrow at the end, an octopus with a big round head and two eyes with flat black bars, arms with suckers, two of them on the handlebars, a wheel with spokes, a bell, a lamp that still works, a crab with his eyes up, nine haddock with a black thumb mark, a boot, a front door with a number and a letterbox, bubbles, floats and heavy rollers round the mouth of the net, and a rope that goes up",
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
def octopus(w):
    f = lambda a, b: np.array([math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)]); r = np.random.default_rng(40)
    for e in (-1, 1):
        d = f(0.44 * e, 0.02); c = d * 516; w.part = "bar in his eye"; w.plate(c + d * 44, d, W.unit(np.cross(UP, d)), (30, 16, 96), RUBY); w.part = "his eye"; w.ring(c + d * 28, d, 84, 20, 44, 20, GOLD); w.ring(c + d * 14, d, 116, 34, 26, 26, W.BLUE); w.part = "lid of his eye"
        for q in range(8):
            t = 0.35 + 2.4 * q / 7; s = W.unit(np.cross(UP, d)); u = np.cross(d, s); w.plate(c + d * 26 + s * 142 * math.cos(t) + u * 142 * math.sin(t), W.unit(d + u * 0.5), W.unit(-s * math.sin(t) + u * math.cos(t)), (32, 40, 60), JADE)
    w.part = "bump on his skin"
    for q in range(46):
        d = f(r.uniform(-1.2, 1.2), r.uniform(0.35, 1.35)); w.plate(d * 512, d, W.unit(np.cross(d, X)), (26, 22, 26), GOLD if q % 3 else RUBY)
    w.part = "head of the octopus"; N = 520
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); w.plate(d * (488 + 5 * math.sin(9 * v)), d, W.unit(np.cross(d, UP) + 0.01 * X), (55, 17, 60), RUBY if math.sin(5 * a + 4 * v) + math.sin(7 * v + 1) > 1.05 else JADE)


def arm(w, P, R=52, wave=0):
    P = W.resample(np.array(P, float), 46.0); n = len(P); w.part = "arm of the octopus"
    for i in range(n):
        g = W.unit(P[min(i + 1, n - 1)] - P[max(i - 1, 0)]); t = i / (n - 1); R1 = R * (1 - 0.74 * t); w.ring(P[i], g, R1, 43, 13 + 0.06 * R, max(6, int(R1 / 5.5)), JADE if i % 5 else RUBY)
        if i > 1 and i % 2 == 0:
            s = W.unit(np.cross(g, Z)); w.part = "sucker"
            w.ring(P[i] + W.unit(Z + s * 0.4 * (1 if wave else -1)) * (R1 + 14), W.unit(Z + s * 0.4 * (1 if wave else -1)), max(9, R1 * 0.34), 11, 9, 7, W.BLUE); w.part = "arm of the octopus"


def bicycle(w):
    """It comes at you, a little from the side: the front wheel is the near one."""
    g = W.unit(np.array([-0.66, 0, 1.0])); n = np.cross(UP, g); F = np.array([-190.0, -400.0, 690.0]); w.part = "front wheel"; w.ring(F, n, 226, 30, 34, 38, GOLD)
    for q in range(14):
        a = 2 * math.pi * q / 14; d = g * math.cos(a) + UP * math.sin(a); w.plate(F + d * 118, n, d, (7, 8, 170), W.BLUE)
    w.ring(F, n, 24, 44, 20, 8, RUBY); w.part = "front fork"
    for e in (-1, 1):
        w.rod([F + n * 40 * e, F + n * 40 * e + UP * 252 - g * 40], 17, 17, 60, RUBY, normal=n)
    H = F + UP * 285 - g * 50; w.part = "handlebars"; w.rod([H + n * 270 - g * 70, H + n * 200 + UP * 44, H + UP * 30, H - n * 200 + UP * 44, H - n * 270 - g * 70], 26, 26, 52, GOLD, normal=UP); w.part = "lamp that still works"; L = H + g * 60 - UP * 40; w.ring(L, g, 46, 50, 16, 13, W.BLUE); w.ring(L + g * 30, g, 26, 12, 34, 10, JADE)
    for q in range(6):
        a = 2 * math.pi * q / 6; d = n * math.cos(a) + UP * math.sin(a); w.plate(L + g * 74 + d * 66, W.unit(np.cross(g, d)), W.unit(g + d * 0.9), (9, 8, 58), GOLD)
    w.part = "bell"; w.ring(H + n * 150 + UP * 84, UP, 30, 24, 14, 10, W.BLUE); w.ring(H + n * 150 + UP * 106, UP, 16, 16, 24, 7, W.BLUE); return H, n, g


def net(w):
    w.part = "string of the net"; rows = 11; n = 30
    P = lambda k, q: np.array([math.cos(2 * math.pi * (q + 0.5 * (k % 2)) / n), math.sin(2 * math.pi * (q + 0.5 * (k % 2)) / n), 0]) * (890 - 40 * (k - 4) * (k > 4)) + Z * (640.0 - 104 * k)
    for k in range(rows):
        for q in range(n):
            a = P(k, q)
            if np.linalg.norm(a) > 1110:
                continue
            for s in ((0, 1) if k % 2 else (-1, 0)):
                b = P(k + 1, q + s)
                if np.linalg.norm(b) < 1110:
                    w.plate((a + b) / 2, W.unit((a + b) * np.array([1, 1, 0.0])), b - a, (15, 13, np.linalg.norm(b - a) - 30), JADE if k % 4 < 2 else GOLD)
            w.part = "knot"; w.plate(a, W.unit(a * np.array([1, 1, 0.0])), Z, (28, 24, 28), RUBY); w.part = "string of the net"
    w.part = "float on the net"
    for q in range(13):
        b = 0.35 + 2.44 * q / 12; o = np.array([math.cos(b), math.sin(b), 0]); orb(w, o * 860 + Z * 690, 50, 24, GOLD if q % 2 else W.BLUE, 17) if np.linalg.norm(o * 860 + Z * 690) < 1105 else None
    w.part = "roller on the net"
    for q in range(9):
        b = math.pi + 0.45 + 2.24 * q / 8; o = np.array([math.cos(b), math.sin(b), 0]); t = np.array([-o[1], o[0], 0]); w.ring(o * 830 + Z * 690, t, 52, 80, 24, 12, RUBY if q % 2 else W.BLUE)


def haddock(w, c, g, k=1.0):
    c = np.array(c, float); g = W.unit(np.array(g, float)); f = W.unit(Z - g * g[2]); u = np.cross(f, g); u = u if u[1] > 0 else -u; w.part = "thumb mark"; w.plate(c + g * 46 * k + u * 12 * k + f * 27 * k, f, g, (28 * k, 9, 26 * k), RUBY); w.part = "eye of a haddock"; w.ring(c + g * 104 * k + u * 8 * k + f * 22 * k, f, 14 * k, 10, 9 * k, 9, GOLD); w.part = "haddock"
    for m in range(8):
        t = -118 + 33 * m; h = 46 * math.sin(math.pi * (m + 1.1) / 9.2) ** 0.8; w.plate(c + g * t * k, f, g, (2 * h * k, 38 * k * math.sin(math.pi * (m + 1.2) / 9.4), 31 * k), W.BLUE)
    for e in (-1, 1):
        w.plate(c - g * 150 * k + u * 24 * k * e, f, W.unit(-g + u * 0.8 * e), (20 * k, 9, 62 * k), W.BLUE)
    for t, h in ((52, 34), (-8, 26), (-62, 20)):
        w.plate(c + g * t * k + u * (58 if t > 0 else 52) * k, f, W.unit(u - g * 0.6), (30 * k, 7, h * k), GOLD)


def catch(w):
    r = np.random.default_rng(9)
    for c, g, k in (([-620.0, 420, 500], [1.0, 0.2, 0.2], 1.0), ([-700.0, 200, 560], [1.0, -0.1, 0.1], 0.9), ([-640.0, 610, 330], [1.0, 0.1, 0.3], 0.9), ([600.0, 470, 480], [-1.0, 0.2, 0.2], 1.0), ([720.0, 260, 470], [-1.0, 0, 0.2], 0.9), ([460.0, 660, 420], [-1.0, -0.1, 0.2], 0.85), ([-330.0, 690, 480], [1.0, -0.2, 0.3], 0.9), ([700.0, 40, 560], [-1.0, 0.3, 0.1], 0.85), ([90.0, 760, 420], [-1.0, 0.1, 0.3], 0.85)):
        haddock(w, c, g, k)
    w.part = "front door"; c = np.array([640.0, -330.0, 440.0]); f = W.unit(np.array([-0.6, 0.35, 1.0])); s = W.unit(np.cross(np.array([0.35, 1.0, 0]), f)); u = np.cross(f, s)
    w.plate(c, f, u, (190, 26, 350), RUBY)
    for x in (-1, 1):
        for y in (-1, 1):
            w.plate(c + f * 17 + s * 44 * x + u * (78 * y + 8), f, u, (60, 9, 116), W.BLUE)
    w.plate(c + f * 18 - u * 2, f, s, (18, 12, 66), GOLD); write_(w, "9", c + f * 28 + u * 118, f, u, 7.0, 8, GOLD); w.part = "boot"; c = np.array([-690.0, -330.0, 430.0]); w.rod([c + UP * 170, c + UP * 20], 92, 78, 36, GOLD, normal=Z); w.rod([c, c + np.array([130.0, -30, 30])], 84, 58, 34, GOLD, normal=UP); w.rod([c + np.array([-30.0, -48, 0]), c + np.array([150.0, -72, 34])], 96, 14, 44, RUBY, normal=UP); w.part = "crab with his eyes up"; c = np.array([330.0, -560.0, 640.0]); orb(w, c, np.array([62, 34, 44]), 26, GOLD, 13)
    for e in (-1, 1):
        w.rod([c + np.array([56.0 * e, 6, 10]), c + np.array([104.0 * e, 40, 14]), c + np.array([84.0 * e, 92, 16])], 17, 15, 30, GOLD, normal=Z); w.plate(c + np.array([72.0 * e, 116, 16]), Z, W.unit(UP - X * 0.6 * e), (17, 13, 40), RUBY); w.plate(c + np.array([98.0 * e, 114, 16]), Z, W.unit(UP + X * 0.4 * e), (13, 13, 34), RUBY); w.plate(c + np.array([18.0 * e, 50, 20]), Z, UP, (9, 9, 28), W.BLUE)
        for m in range(3):
            w.rod([c + np.array([50.0 * e, -10, 24 - 24 * m]), c + np.array([92.0 * e, 6, 24 - 28 * m]), c + np.array([116.0 * e, -48, 24 - 30 * m])], 8, 8, 28, RUBY, normal=Z)
    w.part = "bubble"
    for q in range(26):
        c = np.array([r.uniform(-620, 620), r.uniform(-200, 720), r.uniform(560, 720)])
        if math.hypot(c[0], c[1]) > 420 and np.linalg.norm(c) < 1060:
            w.ring(c, Z, r.uniform(10, 26), 9, 8, 9, W.BLUE)
    w.part = "rope that goes up"; w.rod([np.array([0, 840.0, 560.0]), np.array([40.0, 930.0, 330.0]), np.array([-20.0, 1030.0, 100.0])], 24, 24, 40, lambda k, n: GOLD if k % 2 else RUBY, normal=Z)


def build(w):
    octopus(w)
    H, n, g = bicycle(w)
    arm(w, [[-330.0, -400, 330], H + n * 330 - UP * 60 - g * 150, H + n * 225 + UP * 74], 44); arm(w, [[330.0, -400, 330], H - n * 350 - UP * 30 - g * 150, H - n * 225 + UP * 74], 44, 1)
    arm(w, [[-420.0, -250, 330], [-660.0, -170, 420], [-830.0, 20, 400], [-790.0, 190, 330], [-690.0, 130, 310]], 58); arm(w, [[430.0, -240, 330], [650.0, -150, 380], [840.0, -40, 330], [850.0, 120, 260], [760.0, 160, 230]], 58, 1)
    catch(w)
    net(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "bar in his eye", "his eye", "lid of his eye", "bump on his skin", "head of the octopus", "arm of the octopus", "sucker", "front wheel", "front fork", "handlebars", "lamp that still works", "bell", "string of the net", "knot", "float on the net", "roller on the net", "thumb mark", "eye of a haddock", "haddock", "front door", "boot", "crab with his eyes up", "bubble", "rope that goes up")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Trawler", "membrane": "Guestsfordinner", "cytoplasm": ("Buzzerbeater", "streams"), "sky": "Rightthroughthemiddle"}
FLORA = [
    {"species": "GiantKelp", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.4},
    {"species": "Halimeda", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Coccolith", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.52},
    {"species": "Salvinia", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Pagurus", "element": "Mass", "count": 4},
    {"species": "Triturus", "element": "Time", "count": 2},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Caddis", "element": "Space", "count": 4},
]
HIVES = []
