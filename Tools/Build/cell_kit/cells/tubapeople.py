"""The inside of a tuba, on top of a wardrobe, looking up the big end."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "tubapeople"
SEED = 5510
NAME = "The Neighbours Have Been Very Good About It"
DESCRIPTION = "It is a lovely place, and the rent was low. There is a front door as big as you like, and it is warm, and there is a round window with a view of the ceiling. There are eleven mice. They have been here since the autumn. The core is the note. It is Thursday. It starts a long way down, round three bends, and you feel it in your feet first. Grandmother says hold on. It comes round the corner, very big and very slow, and all the washing goes out flat, and the curtains go out flat, and grandfather goes along the hall holding on to his hat with one hand and the lamp with the other. The best plates have been glued down. The baby loves it. She has got a small pair of ear muffs, and she says it before it comes. It is only the one note. He is learning it. He has got a concert in June, and there are two notes in it, and nobody has had the heart to tell them."
ORIGIN = {
    "maker": "the mouse",
    "today": "who says hold on",
    "needs": "a very big round note with a stem and a flag on it and rings of sound, the inside of a brass tuba that opens out in rings, shelves on both sides that go away from you with small rooms, beds, tables and round doors, a washing line with shirts and socks blown out flat, curtains blown out flat, a mouse in the air who holds his hat and a lamp, a mouse with ear muffs, a grandmother on a chair in a shawl, plates on a dresser, music on lines, three round valves with pearl tops, and a teapot",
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
def note(w):
    ax = W.unit(np.array([0.30, 0.95, 0.0])); w.part = "stem of the note"; b = np.array([-500.0, 130.0, 120.0]); w.rod([b, b + UP * 620], 62, 50, 70, RUBY, normal=Z); w.part = "flag of the note"; t = b + UP * 620
    for k in range(2):
        q = t - UP * 150 * k; w.rod([q + X * 20, q + np.array([120.0, -40, 20]), q + np.array([230.0, -70, 30]), q + np.array([300.0, -160, 30])], 92, 26, 52, RUBY, normal=Z, taper=lambda s: 1 - 0.6 * s)
    w.part = "light on the note"
    for q in range(9):
        a = 0.35 + 0.13 * q; d = W.unit(np.array([math.cos(a) * 0.72, math.sin(a) * 0.72, 0.78])); w.plate(d * 512, d, W.unit(np.cross(Z, d)), (40, 14, 58), W.BLUE)
    w.part = "round note"
    for m in range(15):
        b = -1.36 + 0.194 * m; R = 486 * math.cos(b); n = max(6, int(2 * math.pi * R / 92))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)]); w.plate(d * 488, d, np.array([-math.sin(a), 0, math.cos(a)]), (89, 20, 2 * math.pi * R / n - 5), RUBY if m % 4 else JADE)
    w.part = "ring of sound"
    for m, R in enumerate((590.0, 640.0)):
        for q in range(30):
            a = 2 * math.pi * q / 30; o = np.array([math.cos(a), math.sin(a), 0])
            if q % 5 < 3:
                w.plate(o * R + Z * (170 + 60 * m), Z, W.unit(np.array([-math.sin(a), math.cos(a), 0])), (13, 12, 118), W.BLUE)


def brass(w):
    prof = ((620.0, 905.0), (520.0, 850.0), (410.0, 905.0), (290.0, 940.0), (150.0, 930.0), (0.0, 900.0), (-150.0, 850.0), (-290.0, 780.0), (-420.0, 690.0), (-540.0, 590.0), (-640.0, 480.0), (-720.0, 370.0)); w.part = "ridge of the brass"
    for z, R in ((345.0, 905.0), (-75.0, 850.0), (-480.0, 615.0)):
        for q in range(48):
            a = 2 * math.pi * q / 48; o = np.array([math.cos(a), math.sin(a), 0]); w.plate(o * R + Z * z, o, np.array([-math.sin(a), math.cos(a), 0]), (30, 24, 2 * math.pi * R / 48 - 6), JADE)
    w.part = "inside of the brass"
    for m in range(1, len(prof) - 1):
        (z0, r0), (z1, r1) = prof[m], prof[m + 1]; R = (r0 + r1) / 2; n = max(14, int(2 * math.pi * R / 170)); L = math.hypot(z1 - z0, r1 - r0)
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; o = np.array([math.cos(a), math.sin(a), 0]); g = W.unit(Z * (z1 - z0) + o * (r1 - r0)); p = o * R + Z * (z0 + z1) / 2
            if 640 < np.linalg.norm(p) < 1080:
                w.plate(p, W.unit(np.cross(g, np.array([-math.sin(a), math.cos(a), 0]))), g, (2 * math.pi * R / n - 6, 15, L - 6), GOLD)


def small(w, h, k, T):
    w.part = "eye of a mouse"
    for e in (-1, 1):
        w.plate(h + np.array([13.0 * e, 7, 36]), Z, UP, (12, 10, 15), RUBY if T != RUBY else W.BLUE)
    w.plate(h + np.array([0, -9.0, 40]), Z, X, (10, 14, 13), RUBY if T != RUBY else GOLD); w.part = "mouse"
    for e in (-1, 1):
        w.ring(h + np.array([29.0 * e, 29, 0]), Z, 19, 10, 9, 10, T); w.ring(h + np.array([29.0 * e, 29, 0]), Z, 7, 8, 12, 7, RUBY if T != RUBY else W.BLUE)
    orb(w, h, np.array([30, 27, 29]), 15, T, 9)


def rooms(w):
    k = 0
    for e in (-1, 1):
        for lv, y in enumerate((-330.0, -20.0, 290.0)):
            for q in range(3):
                x, z = (715.0 - 8 * q) * e, 420.0 - 240 * q; c = np.array([x, y, z])
                if np.linalg.norm(c) < 650:
                    c[0] = 655.0 * e
                j = k % 5; k += 1; f = X * -e
                if j == 0:
                    w.part = "small bed"; w.plate(c + UP * 34, UP, Z, (80, 22, 130), W.BLUE); w.plate(c + np.array([0, 52.0, -20]), UP, Z, (84, 12, 84), RUBY); w.plate(c + np.array([0, 60.0, 74]), Z, UP, (92, 11, 92), JADE); small(w, c + np.array([0, 82.0, 40]), k, JADE)
                elif j == 1:
                    w.part = "small table"; w.ring(c + UP * 72, UP, 34, 11, 56, 12, JADE); w.ring(c + UP * 42, UP, 12, 46, 12, 7, JADE); w.part = "teapot"; orb(w, c + UP * 104, np.array([25, 21, 25]), 12, W.BLUE, 9); w.rod([c + np.array([24.0, 102, 0]), c + np.array([48.0, 116, 0])], 11, 11, 18, W.BLUE, normal=Z)
                elif j == 2:
                    w.part = "plate on the dresser"
                    for h in (62.0, 122.0):
                        for d in (-46.0, 0.0, 46.0):
                            w.ring(c + UP * h + Z * d + f * 16, f, 13, 8, 14, 9, W.BLUE)
                    w.part = "dresser"; w.plate(c + UP * 94 - f * 4, f, UP, (156, 12, 164), JADE)
                    for h in (34.0, 92.0):
                        w.plate(c + UP * h + f * 14, UP, Z, (32, 9, 156), RUBY)
                elif j == 3:
                    w.part = "round door"; w.ring(c + UP * 92 + f * 10, f, 33, 14, 64, 14, RUBY); w.ring(c + UP * 92 + f * 14, f, 74, 22, 15, 18, W.BLUE); w.ring(c + UP * 92 + f * 26 + Z * 34, f, 7, 10, 12, 7, JADE)
                else:
                    w.part = "curtain blown out flat"
                    for m in range(3):
                        w.rod([c + np.array([0, 60.0 + 42 * m, -60]), c + np.array([-16.0 * e, 72.0 + 42 * m, 10]), c + np.array([6.0 * e, 58 + 42 * m, 70]), c + np.array([-14.0 * e, 70 + 42 * m, 130])], 38, 9, 42, RUBY if m % 2 else W.BLUE, normal=X)
                w.part = "shelf for a room"; w.plate(c, UP, Z, (170, 16, 226), RUBY if lv % 2 else JADE)


def wind(w):
    w.part = "washing line"; a, b = np.array([-600.0, 560.0, 470.0]), np.array([600.0, 560.0, 470.0]); L = [a + (b - a) * t + Z * 120 * math.sin(math.pi * t) + UP * 20 * math.sin(math.pi * t) for t in np.linspace(0, 1, 9)]; w.rod(L, 8, 8, 70, W.BLUE, normal=UP)
    for q in range(7):
        t = (q + 0.8) / 7.6; p = a + (b - a) * t + Z * 120 * math.sin(math.pi * t) + UP * (20 * math.sin(math.pi * t) + 4); d = W.unit(Z + UP * 0.35); n_ = W.unit(np.cross(d, X)); w.part = "peg"; w.plate(p + UP * 12, Z, UP, (11, 11, 22), GOLD); w.part = "washing blown out flat"; T = (W.BLUE, RUBY, JADE)[q % 3]
        if q % 2 == 0:
            w.plate(p + d * 64, n_, d, (68, 9, 104), T)
            for e in (-1, 1):
                w.plate(p + d * 34 + X * 54 * e, n_, W.unit(X * e + d * 0.4), (34, 9, 50), T)
        else:
            w.rod([p + d * 14, p + d * 70, p + d * 90 + X * 40], 32, 11, 34, T, normal=n_)
    w.part = "hat he holds on to"; h = np.array([-420.0, 330.0, 720.0]); w.ring(h + np.array([14.0, 42, 0]), W.unit(UP + X * 0.3), 34, 10, 16, 11, RUBY); w.ring(h + np.array([22.0, 64, 0]), W.unit(UP + X * 0.3), 19, 32, 13, 8, RUBY); small(w, h, 1, W.BLUE); w.part = "mouse who goes along the hall"; w.rod([h + np.array([-24.0, -20, 0]), h + np.array([-70.0, -40, 0]), h + np.array([-120.0, -36, 0])], 46, 40, 30, JADE, normal=Z)
    for y in (-20.0, -56.0):
        w.rod([h + np.array([-120.0, y, 0]), h + np.array([-180.0, y + 10, 0])], 14, 14, 26, W.BLUE, normal=Z)
    w.rod([h + np.array([-30.0, -34, 16]), h + np.array([6.0, -76, 24]), h + np.array([50.0, -84, 24])], 13, 13, 26, W.BLUE, normal=Z); w.part = "lamp"; p = h + np.array([74.0, -90, 24]); w.ring(p + UP * 26, UP, 28, 32, 9, 10, GOLD); w.rod([p - UP * 40, p + UP * 6], 12, 12, 24, JADE, normal=Z); w.ring(p - UP * 48, UP, 19, 10, 12, 8, JADE); w.part = "ear muff"; h = np.array([330.0, -400.0, 740.0])
    for e in (-1, 1):
        w.ring(h + np.array([43.0 * e, 0, 8]), X, 14, 22, 16, 10, RUBY)
    w.rod([h + np.array([40.0 * math.cos(t), 42 * math.sin(t) + 6, 14]) for t in np.linspace(0.3, 2.84, 7)], 10, 10, 20, GOLD, normal=Z); small(w, h, 2, W.BLUE); w.part = "mouse with ear muffs"
    for m in range(3):
        w.ring(h - UP * (42 + 25 * m), UP, 22 + 8 * m, 23, 13, 9, JADE)
    for e in (-1, 1):
        w.rod([h + np.array([26.0 * e, -40, 6]), h + np.array([66.0 * e, -14, 12]), h + np.array([90.0 * e, 26, 12])], 11, 11, 22, W.BLUE, normal=Z)
    w.part = "grandmother in a shawl"; h = np.array([-330.0, -370.0, 740.0]); small(w, h, 3, JADE); w.ring(h + UP * 34 - Z * 6, Z, 10, 12, 10, 8, W.BLUE); w.part = "grandmother in a shawl"
    for m in range(3):
        w.ring(h - UP * (40 + 25 * m), UP, 25 + 11 * m, 23, 13, 10, RUBY if m < 2 else W.BLUE)
    w.part = "chair"; w.plate(h + np.array([0, -30.0, -52]), Z, UP, (116, 14, 150), GOLD); w.rod([h + np.array([64.0 * math.sin(t) * 1.4, -136 - 30 * math.cos(t) + 14, 0]) for t in np.linspace(-1.1, 1.1, 7)], 14, 30, 28, GOLD, normal=Z)


def works(w):
    w.part = "pearl on the valve"
    for k in range(3):
        c = np.array([150.0 * k - 150, -560.0, 640.0]); w.ring(c + UP * 62, UP, 16, 13, 30, 9, W.BLUE); w.part = "valve"; w.ring(c + UP * 40, UP, 40, 20, 14, 12, GOLD); w.ring(c + UP * 8, UP, 14, 40, 14, 8, JADE); w.ring(c - UP * 40, UP, 46, 50, 16, 13, GOLD); w.part = "pearl on the valve"
    w.part = "line of music"; c = np.array([640.0, 130.0, 660.0]); g = W.unit(np.array([-0.4, 0, 1.0])); s = W.unit(np.cross(UP, g)); u = W.unit(np.cross(g, s) + s * 0.14); s = W.unit(np.cross(u, g))
    for m in range(5):
        w.plate(c + g * 12 + u * (18 * m - 36), g, s, (5, 7, 176), RUBY)
    w.part = "note on the paper"; w.ring(c + g * 24 - u * 18, g, 9, 9, 16, 9, GOLD); w.plate(c + g * 24 + u * 24 + s * 16, g, u, (7, 9, 66), GOLD); w.part = "paper of music"; w.plate(c, g, s, (144, 9, 212), W.BLUE)


def build(w):
    note(w)
    wind(w)
    works(w)
    rooms(w)
    brass(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "stem of the note", "flag of the note", "light on the note", "round note", "ring of sound", "ridge of the brass", "inside of the brass", "eye of a mouse", "mouse", "small bed", "small table", "teapot", "plate on the dresser", "dresser", "round door", "curtain blown out flat", "shelf for a room", "washing line", "peg", "washing blown out flat", "hat he holds on to", "mouse who goes along the hall", "lamp", "ear muff", "mouse with ear muffs", "grandmother in a shawl", "chair", "pearl on the valve", "valve", "line of music", "note on the paper", "paper of music")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "MusicBox", "membrane": "Attic", "cytoplasm": ("Note", "rays"), "sky": "Sunburst"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Cicada", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
