"""A sorting office on the bed of the sea, for messages in bottles."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "nevermindnice"
SEED = 5627
NAME = "Never Mind, It Is Rather Nice"
DESCRIPTION = "The core is Doris, who is an octopus, and who does eight islands at a time. Every bottle that was ever thrown off a beach comes down here in the end, and they are three hundred years behind. She puts them up in the big wall of pigeonholes. Most of them only say help. Somebody has written help, and then on the back, never mind, it is rather nice. There is a crab with a rubber stamp, who stamps everything that keeps still, and has stamped Doris. One came down last week that was addressed to the office. It says that they are doing very well, and that somebody was thinking of them. It has been up on the wall over the kettle ever since, and it is the only one in the place that nobody has sorted."
ORIGIN = {
    "maker": "Doris",
    "today": "who does eight islands at a time",
    "needs": "an octopus with her glasses on whose head is the core, eight long arms with suckers that each hold a bottle with a letter in it, a curved wall of pigeonholes with bottles in them, a crab with a rubber stamp, a heap of bottles that have just come down, a letter that says HELP, the mark of a stamp on her forehead, weed and a floor of slabs",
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
GROUND = -590.0


def look(w, h, f, k, skin, eye_t, mouth="smile", nose=True):
    """A head at h that faces f: eyes, nose and mouth first, then the ball. Gives its three directions."""
    f = W.unit(np.array(f, float)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for e in (-1, 1):
        w.ring(h + (f * 46 + s * 18 * e + u * 9) * k, f, 15.5 * k, 10, 9 * k, 11, eye_t); w.plate(h + (f * 46 + s * 18 * e + u * 9) * k, f, u, (12.5 * k, 8, 12.5 * k), W.BLUE)
    if nose:
        w.plate(h + (f * 59 - u * 6) * k, f, u, (17 * k, 14, 14 * k), skin)
    if mouth == "smile":
        for q in (-1, 0, 1):
            w.plate(h + (f * 47 + s * 13 * q - u * (28 - 6 * abs(q))) * k, f, W.unit(s + u * 0.4 * q), (8, 9, 12 * k), RUBY if skin != RUBY else JADE)
    elif mouth == "o":
        w.ring(h + (f * 47 - u * 26) * k, f, 10 * k, 9, 8, 8, RUBY if skin != RUBY else JADE)
    else:
        w.plate(h + (f * 47 - u * 26) * k, f, s, (8, 9, 24 * k), RUBY if skin != RUBY else JADE)
    orb(w, h, 41 * k, 18, skin, 10); return f, s, u


def coat(w, h, k, n, t, radii=(44, 60, 64, 66, 70, 74, 78, 82), neck=None):
    for m in range(n):
        w.ring(h - UP * (62 + 35 * m) * k, UP, radii[min(m, len(radii) - 1)] * k, 32 * k, 17, 14, (neck if neck is not None else t) if m == 0 else t)


def arm(w, h, s, e, f, k, elbow, hand, t):
    """Elbow and hand are (along s times e, up, forwards) from the middle of the head."""
    P = [h + (s * v[0] * e + UP * v[1] + f * v[2]) * k for v in ((62, -86, 0), elbow, hand)]; w.rod(P, 26 * k, 24, 48 * k, t, normal=f); return P[-1]


def brim(w, h, u, f, k, t, band, r=66, back=8, tall=2):
    w.ring(h + (u * 38 - f * back) * k, u, r * k, 11, 30 * k, 15, t)
    for m in range(tall):
        w.ring(h + (u * (60 + 32 * m) - f * back) * k, u, 41 * k, 30 * k, 14, 12, band if m == 0 else t)
    w.plate(h + (u * (48 + 32 * tall) - f * back) * k, u, f, (56 * k, 11, 56 * k), t)


def F(x, y):
    """A way out from the middle by its place on the face: x to the left and y up, in radians."""
    return W.unit(X * math.sin(x) * math.cos(y) + UP * math.sin(y) + Z * math.cos(x) * math.cos(y))


def shell(w, colour, rows=23, R=484.0, wide=66):
    for m in range(rows):
        v = math.pi * (m + 0.5) / rows; r = R * math.sin(v); n = max(5, int(2 * math.pi * r / wide))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.sin(v), math.cos(v), math.sin(a) * math.sin(v)]); t = colour(d)
            if t is not None:
                w.plate(d * R, d, UP, (2 * math.pi * r / n - 3, 13, math.pi * R / rows - 3), t)


def lay(w, pts, wide, t, R=506.0):
    """A line drawn on the ball through places on its face."""
    P = [F(*p) * R for p in pts]
    for a, b in zip(P, P[1:]):
        c = (a + b) / 2; g = b - a; w.plate(c, W.unit(c), W.unit(g), (wide, 13, np.linalg.norm(g) * 0.94), t)


def disc(w, x, y, rings, R=507.0):
    d = F(x, y)
    for r, b, t in rings:
        w.ring(d * R, d, r, 17, b, max(5, int(2 * math.pi * r / 26)), t)


def ground(w, colour, step=104.0, y=GROUND - 6):
    for m in range(9):
        R = 60 + step * m; n = max(6, int(2 * math.pi * R / 104))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; p = np.array([R * math.cos(a), y, R * math.sin(a)])
            if np.linalg.norm(p) < 1045:
                w.plate(p, UP, np.array([-math.sin(a), 0, math.cos(a)]), (step - 6, 13, 2 * math.pi * R / n - 6), colour(m, q))


def back(R, n, lo=1.0, hi=2.0):
    """Places on the far half of a circle: the place on the floor, and the way in from it."""
    for q in range(n):
        a = math.pi * (lo + (hi - lo) * (q + 0.5) / n); d = np.array([math.cos(a), 0, math.sin(a)]); yield q, d * R, -d


def bottle(w, c, u, k, t, note):
    u = W.unit(u); w.part = "letter in a bottle"; f = W.unit(np.cross(u, X + 0.2 * Z)); w.plate(c + u * 6 * k, f, u, (17 * k, 9, 62 * k), note); w.part = "bottle"
    for m in range(4): w.ring(c + u * (-40 + 27 * m) * k, u, 27 * k, 25 * k, 9, 8, t)
    w.ring(c + u * 62 * k, u, 18 * k, 14 * k, 9, 7, t); w.ring(c + u * 84 * k, u, 11 * k, 26 * k, 8, 6, t); w.plate(c + u * 104 * k, f, u, (16 * k, 14 * k, 13 * k), GOLD if t != GOLD else W.BLUE)


def octopus(w):
    w.part = "eye of Doris"
    for e in (-1, 1): disc(w, 0.30 * e, 0.06, ((66, 30, W.BLUE), (38, 24, W.BLUE)), 508); disc(w, 0.27 * e, 0.05, ((13, 26, RUBY),), 530)
    w.part = "glasses of Doris"
    for e in (-1, 1): disc(w, 0.30 * e, 0.06, ((98, 19, GOLD),), 532); lay(w, [(e * (0.50 + 0.12 * t), 0.09 + 0.02 * t) for t in range(5)], 20, GOLD, 520)
    lay(w, [(-0.10, 0.09), (-0.04, 0.12), (0.04, 0.12), (0.10, 0.09)], 20, GOLD, 534)
    w.part = "smile of Doris"; lay(w, [(0.20 * t, -0.27 + 0.09 * t * t) for t in np.linspace(-1, 1, 9)], 24, RUBY, 510)
    w.part = "mark of the stamp"; d = F(-0.30, 0.50); u = W.unit(UP - d * d[1]); u = W.unit(u + np.cross(d, u) * 0.25); w.ring(d * 512, d, 74, 22, 15, 16, RUBY); write_(w, "DONE", d * 514, d, u, 4.6, 12, RUBY)
    w.part = "head of Doris"; shell(w, lambda d: None if d[1] < -0.62 else JADE if d[1] > -0.35 or d[2] < 0.3 else JADE, 23, 484.0, 70)
    w.part = "spot of Doris"
    for q, d in enumerate(W.fibonacci(60)):
        if d[1] > 0.12 and (d[2] < 0.55 or d[1] > 0.72): w.ring(d * 503, d, 25 + 9 * (q % 3), 15, 15, 8 + q % 3, W.BLUE)


def arms(w):
    A = (0.42, 1.12, 1.78, 2.55, 3.72, 4.45, 5.16, 5.86)
    for q, a in enumerate(A):
        d = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, d) * (1 if q % 2 else -1); up = (170, 520, 330, 640, 600, 380, 480, 150)[q]; P = []
        for t in np.linspace(0, 1, 17): r = 470 + 290 * math.sin(math.pi * min(1, t * 1.25) * 0.62); y = -330 - 170 * math.sin(math.pi * min(1, t * 2.2)) + up * max(0, t - 0.35) / 0.65; P.append(d * r + s * 120 * math.sin(4.2 * t) * t + UP * y)
        w.part = "bottle"; e = P[-1]; g = W.unit(P[-1] - P[-3]); bottle(w, e + W.unit(g + UP * 0.8) * 74 + UP * 10, UP + d * 0.25 + s * 0.35, 1.25, (GOLD, RUBY, W.BLUE)[q % 3], (W.BLUE, W.BLUE, RUBY)[q % 3]); w.part = "arm of Doris"
        for i, (x, y) in enumerate(zip(P, P[1:])):
            g = y - x; L = np.linalg.norm(g); g = g / L; r = 47 - 2.0 * i; 
            for m in range(max(1, int(L / 34))): w.ring(x + g * (m + 0.5) * L / max(1, int(L / 34)), g, r, 31, 13, 9, JADE)
        w.part = "sucker"
        for i, (x, y) in enumerate(zip(P[1:], P[2:])): g = W.unit(y - x); o = W.unit(d - g * (d @ g)); c = (x + y) / 2 + o * (45 - 2.0 * i + 21); w.ring(c, o, 17 - 0.5 * i, 14, 12, 7, RUBY)


def office(w):
    w.part = "crab with a stamp"; h = np.array([352.0, -300.0, 690.0]); f = W.unit(np.array([-0.30, 0.10, 0.95])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for m, (r, y) in enumerate(((60, -44), (92, -24), (102, 0), (92, 24), (62, 44))): w.ring(h + u * y, u, r, 25, 20, 9 + 2 * m if m < 3 else 15 - 3 * (m - 3), GOLD)
    for e in (-1, 1):
        w.part = "eye of the crab"; c = h + s * 36 * e + u * 108 + f * 40; w.ring(c, f, 25, 17, 15, 11, W.BLUE); w.plate(c + f * 8, f, u, (17, 13, 17), RUBY); w.part = "crab with a stamp"; w.rod([h + s * 34 * e + u * 56 + f * 36, h + s * 36 * e + u * 84 + f * 40], 15, 15, 26, GOLD, normal=f)
        for m in range(3): w.rod([h + s * e * 96 + f * (30 - 38 * m) - u * 8, h + s * e * (160 + 8 * m) + f * (36 - 46 * m) + u * 26, h + s * e * (196 + 10 * m) + f * (40 - 56 * m) - u * 96, h + s * e * (186 + 10 * m) + f * (40 - 60 * m) - u * 190], 21, 19, 44, GOLD, normal=f)
        o = h + s * e * 112 + f * 96 + u * (70 if e < 0 else 20); w.rod([h + s * e * 78 + f * 70, h + s * e * 116 + f * 92 - u * 6, o], 25, 21, 34, GOLD, normal=f)
        for i in (-1, 1): w.rod([o + s * 16 * i + u * 14, o + s * 38 * i + u * 48, o + s * 15 * i + u * 84], 24, 20, 34, GOLD, normal=f)
    w.part = "rubber stamp"; o = h - s * 112 + f * 96 + u * 160; w.ring(o + u * 32, f, 22, 21, 17, 9, RUBY); w.rod([o + u * 10, o - u * 40], 17, 17, 24, RUBY, normal=f); w.plate(o + u * 78, f, s, (30, 32, 92), RUBY)
    w.part = "bottle"; r = np.random.default_rng(6)
    for q in range(17):
        a = 2.4 * q; rr = 36 * math.sqrt(q); c = np.array([-372 + rr * math.cos(a), GROUND + 52 + max(0, 150 - 1.25 * rr) * (0.35 + 0.65 * (q % 3) / 2), 650 + rr * 0.72 * math.sin(a)]); v = W.unit(r.normal(0, 1, 3) * np.array([1, 0.5, 0.8]) + UP * 0.2)
        if np.linalg.norm(c) < 1020: bottle(w, c, v, 0.95, (JADE, RUBY, W.BLUE, GOLD)[q % 4], (W.BLUE, GOLD, RUBY, W.BLUE)[q % 4])
    w.part = "letter that says help"; c = np.array([20.0, -440.0, 800.0]); n = W.unit(np.array([0, 0.62, 0.78])); u = W.unit(UP - n * n[1]); write_(w, "HELP", c + n * 13, n, u, 8.6, 11, RUBY); w.part = "paper of the letter"
    for a in (-1, 0, 1):
        for b in (-1, 0, 1): w.plate(c + X * 76 * a + u * 50 * b, n, u, (74, 10, 48), W.BLUE)


def wall(w):
    for q, p, n in back(905.0, 22, 0.90, 2.10):
        s = np.cross(UP, n)
        for m in range(6):
            c = p + UP * (-470 + 158 * m)
            if np.linalg.norm(c) > 1010: continue
            w.part = "wall of pigeonholes"; w.plate(c - UP * 74, UP, s, (92, 13, 124), GOLD); w.plate(c + s * 64, s, UP, (92, 13, 128), GOLD); w.plate(c - n * 50, n, UP, (112, 11, 132), JADE if (q + m) % 2 else RUBY)
            if (q * 5 + m * 3) % 4: bottle(w, c - UP * 14 + n * 6, UP + s * (0.25 if q % 2 else -0.2), 0.80, (W.BLUE, JADE, RUBY)[(q + 2 * m) % 3], (RUBY, GOLD, W.BLUE)[(q + 2 * m) % 3])
    w.part = "weed"
    for q in range(16):
        a = 0.25 + q * 0.205; o = np.array([math.cos(a) * 840, GROUND + 4, math.sin(a) * 800]); 
        if abs(math.cos(a)) < 0.42: continue
        w.rod([o + X * 26 * math.sin(1.3 * m + q) + UP * 58 * m for m in range(4 + q % 4)], 30, 11, 56, (JADE, RUBY)[q % 2], normal=Z)
    w.part = "floor of the office"; ground(w, lambda m, q: (RUBY, W.BLUE, GOLD)[(q + m) % 3])


def build(w):
    octopus(w)
    arms(w)
    office(w)
    wall(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of Doris", "glasses of Doris", "smile of Doris", "mark of the stamp", "head of Doris", "spot of Doris", "eye of the crab", "crab with a stamp", "rubber stamp", "letter that says help", "paper of the letter", "letter in a bottle", "bottle", "arm of Doris", "sucker", "wall of pigeonholes", "weed", "floor of the office")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Lamp", "membrane": "Holdthereins", "cytoplasm": ("Envelope", "streams"), "sky": "Shafts"}
FLORA = [
    {"species": "Lavender", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Pike", "element": "Mass", "count": 4},
    {"species": "Otter", "element": "Time", "count": 3},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Lycosa", "element": "Space", "count": 3},
]
HIVES = []
