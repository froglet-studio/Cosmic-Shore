"""The inside of a rowing boat, upside down, at the top of the beach."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, turned, hull, line

KEY = "onlyleaksupwards"
SEED = 5461
NAME = "It Only Leaks Upwards Now"
DESCRIPTION = "She sank it four times, and then she turned it over, and she has lived in it ever since. It is called the Good Idea. You can read it from outside if you stand on your head. The seats are the shelves. The oars hold the washing. The core is the lamp. It is a glass float that came off somebody's net, a green one, from Norway or the moon, and she has put a candle in it, and it hangs from the place where your feet would go. When it blows, the whole house rocks a bit, and she says that she is under way. She has got a crab who comes in for his dinner. There is a gull asleep on the bottom, which is the top. Last night the sea came up as far as the step and had a look in. She told it that it was too late."
ORIGIN = {
    "maker": "the crab",
    "today": "who comes in for his dinner",
    "needs": "a big ball of green glass in a net of rope with a candle in it, the ribs of a boat over your head, planks in long lines that come together at the bow, two seats up there with plates and jars on them, a hole with a tin lid nailed on it, oars across with washing over them, a stove with a pipe that goes out of the plug hole, a kettle, a crab with a napkin on, a row of shells, a fish on a string, an old lady in a chair with a cat, a pair of gull's feet through a gap, a pot of sea pinks, wet sand with ripples, and the sea having a look in",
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
def lamp(w):
    """The glass is a ball of ribs and curved panes; the rope goes over it in big diamonds."""
    n, K = 14, 9
    def P(k, q, R):
        b = -1.40 + 2.80 * k / K; a = 2 * math.pi * (q + 0.5 * (k % 2)) / n; return R * np.array([math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)])
    w.part = "knot in the net"
    for k in range(1, K):
        for q in range(n):
            a = P(k, q, 560); d = W.unit(a); t = W.unit(np.cross(UP, d))
            if abs(k - K / 2.0) < 3.6:
                w.plate(a, d, t, (36, 40, 36), RUBY); w.plate(a + d * 24, d, W.unit(t + np.cross(d, t)), (24, 16, 24), RUBY)
    for k in range(K):
        for q in range(n):
            a = P(k, q, 552)
            for s in ((0, 1) if k % 2 else (-1, 0)):
                b = P(k + 1, q + s, 552); m = (a + b) / 2; L = np.linalg.norm(b - a); g = W.unit(b - a); j = max(1, int(round(L / 62)))
                if L < 60:
                    continue
                w.part = "rope of the net"
                for i in range(j):
                    c = a + (b - a) * (24 + (L - 48) * (i + 0.5) / j) / L; c = W.unit(c) * 552; w.plate(c, W.unit(c), W.unit(g + np.cross(W.unit(c), g) * 0.35), (26, 26, (L - 48) / j - 5), GOLD)
    w.part = "rope it hangs on"; w.rod([UP * 580, UP * 760], 44, 44, 40, GOLD, normal=Z); w.part = "shine on the glass"; f = W.unit(np.array([0.55, 0.62, 0.80])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for q in range(8):
        a = 0.3 + 0.24 * q; o = s * math.cos(a) + u * math.sin(a); d = W.unit(f + o * 0.26 - (s + u) * 0.10); w.plate(d * 520, d, W.unit(-s * math.sin(a) + u * math.cos(a)), (30 - 4 * abs(q - 3.5), 11, 34), W.BLUE)
    w.part = "green glass"
    for i in range(440):
        v = 1 - 2 * (i + 0.5) / 440; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); flame = d[2] > 0 and (d[0] / (0.20 * max(0.05, 1 - max(0, d[1] + 0.05) / 0.62))) ** 2 + (min(0, d[1] + 0.05) / 0.26) ** 2 < 1 and d[1] < 0.55
        w.plate(d * 484, d, W.unit(np.cross(d, UP) + 0.01 * X), (62, 15, 64), GOLD if flame else JADE)


def hull(w):
    """An arch of planks that narrows to the bow, a long way behind the lamp."""
    def H(z):
        t = (700.0 - z) / 1550.0; k = math.cos(max(0, t - 0.25) * 1.62) ** 0.8 if t < 1.2 else 0.05; return 900 * k + 20, 800 * (0.55 + 0.45 * k)
    A = lambda z, a: np.array([H(z)[0] * math.cos(a) * (1 + 0.10 * math.sin(2 * a) * 0), -330.0 + (H(z)[1] + 330) * math.sin(a) ** 0.72 if math.sin(a) > 1e-6 else -330.0, z])
    n = 13
    for k in range(9):
        z0, z1 = 640.0 - 140 * k, 640.0 - 140 * (k + 1)
        for q in range(n):
            a0, a1 = math.pi * q / n, math.pi * (q + 1) / n; am = (a0 + a1) / 2; p = (A(z0, am) + A(z1, am)) / 2; g = W.unit(A(z1, am) - A(z0, am)); t = W.unit(A((z0 + z1) / 2, a1) - A((z0 + z1) / 2, a0)); N = W.unit(np.cross(t, g)); N = N if np.dot(N, p) > 0 else -N; W0 = np.linalg.norm(A((z0 + z1) / 2, a1) - A((z0 + z1) / 2, a0))
            hole = (q, k) in ((9, 1), (4, 2))
            if 640 < np.linalg.norm(p) < 1095 and not hole:
                w.part = "plank"; w.plate(p + N * 20, W.unit(N + t * 0.14), g, (W0 - 12, 17, np.linalg.norm(A(z1, am) - A(z0, am)) - 7), (GOLD, JADE, GOLD)[(q + (k // 2)) % 3])
            elif hole and np.linalg.norm(p) < 1095:
                w.part = "tin lid nailed on a hole"; w.ring(p - N * 14, N, 52, 10, 50, 14, W.BLUE)
                for j in range(6):
                    o = t * math.cos(j * 1.047) + g * math.sin(j * 1.047); w.plate(p - N * 24 + o * 58, N, o, (10, 12, 10), RUBY)
        if k % 2 == 0:
            w.part = "rib of the boat"
            for q in range(2 * n):
                a0, a1 = math.pi * q / (2 * n), math.pi * (q + 1) / (2 * n); p0, p1 = A(z0, a0), A(z0, a1); p = (p0 + p1) / 2; t = W.unit(p1 - p0); N = np.array([t[1], -t[0], 0]); N = N if np.dot(N, p) > 0 else -N
                if 640 < np.linalg.norm(p) < 1090:
                    w.plate(p - N * 24, N, t, (44, 38, np.linalg.norm(p1 - p0) - 4), RUBY)
    w.part = "edge of the boat"
    for e in (0.0, math.pi):
        for k in range(9):
            p = (A(640.0 - 140 * k, e) + A(500.0 - 140 * k, e)) / 2; g = W.unit(A(500.0 - 140 * k, e) - A(640.0 - 140 * k, e))
            if 640 < np.linalg.norm(p) < 1090:
                w.plate(p, UP, g, (66, 40, 134), W.BLUE)
    return A


def home(w):
    w.part = "seat for a shelf"
    for z, y in ((470.0, 560.0), (-330.0, 520.0)):
        for q in range(8):
            x = -420.0 + 120 * q
            for m in range(2):
                c = np.array([x, y, z - 66 * m])
                if np.linalg.norm(c) > 640:
                    w.plate(c, UP, X, (60, 20, 114), GOLD)
    w.part = "jar on a seat"
    for q in range(6):
        c = np.array([-350.0 + 140 * q, 606.0, 470.0]); T = (RUBY, JADE, W.BLUE)[q % 3]
        for m in range(3):
            w.ring(c + UP * 22 * m, UP, 30 if m < 2 else 22, 20, 9, 10, T)
    w.part = "oar"
    for y, z, e in ((330.0, 640.0, 1), (380.0, 560.0, -1)):
        w.rod([np.array([-640.0 * e, y, z]), np.array([500.0 * e, y + 20, z])], 20, 20, 72, GOLD, normal=Z)
        for m in range(3):
            w.plate(np.array([(540.0 + 50 * m) * e, y + 22, z]), Z, X, (64, 13, 47), RUBY if m == 1 else GOLD)
    w.part = "washing over an oar"
    for q in range(6):
        x = -560.0 + 90 * q + (240 if q > 2 else 0); L = 74 + 24 * (q % 2); w.plate(np.array([x, 306.0 - L / 2, 662.0]), Z, UP, (66, 9, L), (W.BLUE, RUBY, JADE)[q % 3]); w.plate(np.array([x, 292.0 - L, 662.0]), Z, X, (10, 10, 60), GOLD)
    w.part = "stove with a pipe"; c = np.array([620.0, -270.0, 480.0])
    for m in range(5):
        w.ring(c + UP * (36 * m - 70), UP, 78, 33, 20, 16, RUBY if m % 2 else W.BLUE)
    w.ring(c + W.unit(np.array([-0.4, 0, 1.0])) * 96 - UP * 14, W.unit(np.array([-0.4, 0, 1.0])), 30, 10, 26, 11, GOLD); w.rod([c + UP * 110, c + UP * 330, c + np.array([-60.0, 480, -60]), c + np.array([-60.0, 640, -60])], 38, 38, 50, W.BLUE, normal=Z); w.part = "kettle"; k = c + np.array([-10.0, 138, 40]); orb(w, k, np.array([42, 34, 40]), 20, JADE, 11); w.rod([k + X * -38, k + np.array([-76.0, 28, 0])], 13, 13, 24, JADE, normal=Z); w.rod([k + np.array([-26.0, 30, 0]), k + np.array([0.0, 62, 0]), k + np.array([26.0, 30, 0])], 8, 8, 24, GOLD, normal=Z)
    w.part = "old lady with a cat"; folk(w, np.array([-560.0, -440.0, 560.0]), W.unit(np.array([0.5, 0, 1.0])), JADE, 1.7, W.BLUE); c = np.array([-500.0, -330.0, 660.0]); orb(w, c, np.array([40, 26, 28]), 16, RUBY, 10); orb(w, c + np.array([36.0, 22, 8]), 20, 11, RUBY, 9)
    for e in (-1, 1):
        w.plate(c + np.array([36.0 + 11 * e, 46, 8]), Z, W.unit(UP + X * 0.3 * e), (11, 7, 17), RUBY)
    w.part = "back of a chair"
    for q in range(5):
        w.plate(np.array([-650.0 + 44 * q, -300.0, 490.0]), Z, UP, (15, 14, 250), GOLD)
    w.part = "crab with a napkin on"; c = np.array([170.0, -540.0, 740.0]); orb(w, c, np.array([66, 34, 46]), 28, RUBY, 13); w.plate(c + np.array([0, -10, 50]), W.unit(Z + UP * 0.2), W.unit(UP + X), (44, 8, 44), W.BLUE)
    for e in (-1, 1):
        w.rod([c + np.array([60.0 * e, 6, 10]), c + np.array([110.0 * e, 44, 16]), c + np.array([88.0 * e, 100, 18])], 18, 16, 30, RUBY, normal=Z); w.plate(c + np.array([74.0 * e, 124, 18]), Z, W.unit(UP - X * 0.6 * e), (18, 13, 42), RUBY); w.plate(c + np.array([102.0 * e, 122, 18]), Z, W.unit(UP + X * 0.4 * e), (13, 13, 36), RUBY); w.plate(c + np.array([19.0 * e, 48, 24]), Z, UP, (8, 8, 30), RUBY); orb(w, c + np.array([19.0 * e, 70, 24]), 10, 6, W.BLUE, 7)
        for m in range(3):
            w.rod([c + np.array([52.0 * e, -10, 24 - 24 * m]), c + np.array([96.0 * e, 8, 24 - 28 * m]), c + np.array([122.0 * e, -50, 24 - 30 * m])], 9, 9, 28, RUBY, normal=Z)
    w.part = "shell in a row"
    for q in range(6):
        c = np.array([-330.0 + 66 * q, -560.0 - 6 * abs(q - 3), 690.0 + 8 * q])
        for m in range(5):
            a = 0.5 + 0.535 * m; o = np.array([math.cos(a), math.sin(a), 0]); w.plate(c + o * 19, Z, o, (9, 9, 34), (W.BLUE, GOLD, JADE)[q % 3])
    w.part = "fish on a string"; c = np.array([360.0, 160.0, 690.0]); w.rod([c + UP * 74, c + UP * 170], 5, 5, 40, W.BLUE, normal=Z)
    for m in range(6):
        h = (16, 34, 42, 38, 26, 12)[m]; w.plate(c + UP * (56 - 24 * m), Z, UP, (h, 20, 22), JADE)
    for e in (-1, 1):
        w.plate(c + np.array([15.0 * e, -92, 0]), Z, W.unit(X * e - UP), (15, 8, 38), JADE)
    w.part = "gull's feet through a gap"
    for x in (-250.0, -190.0):
        c = np.array([x, 690.0, 560.0]); w.plate(c + UP * 34, Z, UP, (11, 11, 74), GOLD)
        for q in (-1, 0, 1):
            w.plate(c + np.array([20.0 * q, -14, 12]), Z, W.unit(X * 0.7 * q - UP), (13, 7, 38), GOLD)
    w.part = "pot of sea pinks"; c = np.array([420.0, -500.0, 690.0])
    for m in range(3):
        w.ring(c + UP * 22 * m, UP, 34 + 5 * m, 20, 10, 11, RUBY)
    for q in range(6):
        a = 2 * math.pi * q / 6; b = c + UP * 60; t = b + np.array([math.cos(a) * 36, 66 + 12 * (q % 2), math.sin(a) * 26]); w.rod([b, t], 6, 6, 30, JADE, normal=Z); orb(w, t + UP * 12, 15, 9, RUBY if q % 2 else W.BLUE, 8)
    w.part = "ripple in the sand"
    for k in range(8):
        z = 640.0 - 150 * k
        for q in range(11):
            x = -700.0 + 140 * q; p = np.array([x, -650.0 + 12 * math.sin(q * 1.1 + k), z + 26 * math.sin(q * 0.9 + 2 * k)])
            if 700 < np.linalg.norm(p) < 1085:
                w.plate(p, W.unit(UP + Z * 0.3), W.unit(X + Z * 0.25 * math.cos(q * 0.9 + 2 * k)), (44, 12, 118), GOLD if k % 2 else W.BLUE)
    w.part = "the sea having a look in"
    for q in range(13):
        a = -0.6 + 0.1 * q; w.rod([np.array([760.0 - 0 * q, -560.0 + 0.0 * q, 330.0 - 60 * q]), np.array([690.0 - 24 * (q % 2), -530.0 + 16 * (q % 2), 330.0 - 60 * q]), np.array([640.0 - 24 * (q % 2), -560.0, 330.0 - 60 * q])], 50, 18, 40, W.BLUE if q % 2 else JADE, normal=UP)


def build(w):
    lamp(w)
    home(w)
    hull(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "rope of the net", "knot in the net", "rope it hangs on", "shine on the glass", "green glass", "plank", "tin lid nailed on a hole", "rib of the boat", "edge of the boat", "seat for a shelf", "jar on a seat", "oar", "washing over an oar", "stove with a pipe", "kettle", "old lady with a cat", "back of a chair", "crab with a napkin on", "shell in a row", "fish on a string", "gull's feet through a gap", "pot of sea pinks", "ripple in the sand", "the sea having a look in")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Flotilla", "membrane": "Starfish", "cytoplasm": ("Scallop", "streams"), "sky": "Moonrise"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaHolly", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.49},
    {"species": "Halimeda", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Salvinia", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Pagurus", "element": "Mass", "count": 4},
    {"species": "Goose", "element": "Time", "count": 4},
    {"species": "Swallow", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
]
HIVES = []
