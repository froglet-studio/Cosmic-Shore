"""The workshop of a man who mends the wind."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "mostlystringnow"
SEED = 5625
NAME = "It Is Mostly String Now"
DESCRIPTION = "The core is the north one, in for a service. It has come in with a rattle. He has got the little ones hanging up on hooks all along the wall, the draughts and the breezes, whistling, and there is a hot dusty one from the desert that will not lie down, and he will not have the east one in the shop. He has taken the back off, and it is mostly string now. He has mended it for a sailor, and for a miller, and for a boy with a kite, and it always comes back the same way, all full of hats. He keeps the hats. He has got four hundred. He puts them out on the step on a Sunday, with a card, and people come up the hill from miles round to see whether theirs is there. The smallest breeze has never been collected. It sits on his shoulder, and turns over the pages for him, always one too soon."
ORIGIN = {
    "maker": "the north wind",
    "today": "which has come in with a rattle",
    "needs": "a ball of wind made of string with great curls blowing out of it on every side, hats caught in the curls, an old man in goggles with a spanner and a small breeze on his shoulder, a desert wind in a cage, twenty small winds hanging up on hooks, shelves of hats, a kite, a weathercock, a book, a work bench and a floor of boards",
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


def curl(w, c, n, u, R, wide, t, turns=1.7, thick=12, step=30):
    """A flat curl of wind that winds in on itself."""
    n = W.unit(n); u = W.unit(np.asarray(u, float) - n * (np.asarray(u, float) @ n)); s = np.cross(u, n); a = 0.0; P = []
    while a < turns * 2 * math.pi:
        r = R * (1 - a / (turns * 2 * math.pi)) ** 0.8; P.append(c + (u * math.cos(a) + s * math.sin(a)) * r); a += max(0.10, step / max(r, 9))
        if r < wide * 0.6: break
    for x, y in zip(P, P[1:]):
        g = y - x; w.plate((x + y) / 2, n, W.unit(g), (wide, thick, np.linalg.norm(g) * 0.95), t)


def hat(w, c, u, k, t, band, kind):
    u = W.unit(u); f = W.unit(np.cross(u, X + 0.1 * Z)); w.ring(c, u, (46 if kind < 2 else 36) * k, 9, 20 * k, 13, t)
    for m in range((1, 3, 2)[kind]): w.ring(c + u * (16 + 23 * m) * k, u, (27 if kind else 25) * k, 21 * k, 11, 10, band if m == 0 else t)
    w.plate(c + u * (28 + 23 * ((1, 3, 2)[kind] - 1)) * k, u, f, (38 * k, 9, 38 * k), t)


def wind(w):
    w.part = "hat in the wind"; H = [(0.62, 0.42), (-0.55, 0.50), (0.15, -0.55), (-0.75, -0.25), (0.85, -0.20), (-0.05, 0.72)]
    for q, (x, y) in enumerate(H): d = F(x, y); hat(w, d * 545, d + X * 0.4 * (-1) ** q + UP * 0.3, 1.15, (RUBY, GOLD, JADE)[q % 3], (W.BLUE, RUBY, GOLD)[q % 3], q % 3)
    w.part = "gust of the wind"
    for q in range(11):
        a = 2 * math.pi * q / 11 + 0.15; d = X * math.cos(a) + UP * math.sin(a); 
        if d[1] < -0.72: continue
        s = np.cross(Z, d); z = 150 - 60 * (q % 3); P = [(d * math.cos(0.55 * t) + s * math.sin(0.55 * t)) * (505 + 330 * t) + Z * z * (1 - 0.3 * t) for t in np.linspace(0, 1, 9)]; t = (JADE, W.BLUE, GOLD)[q % 3]
        w.rod(P, 46, 14, 40, t, normal=Z); e = W.unit(P[-1] - P[-2]); o = np.cross(Z, e); curl(w, P[-1] + o * 92, Z, -o, 92, 34, t, 1.7)
        P2 = [p - s * 0 + d * 0 + np.cross(Z, W.unit(P[min(i + 1, 8)] - P[max(i - 1, 0)])) * -34 for i, p in enumerate(P[:7])]; w.rod(P2, 15, 11, 32, t, normal=Z)
    w.part = "ball of string"; r = np.random.default_rng(4)
    for q in range(25):
        ax = W.unit(r.normal(0, 1, 3) * np.array([1, 1, 0.7])); u = W.unit(np.cross(ax, np.array([0.2, 0.5, 0.8]))); v = np.cross(ax, u); off = r.uniform(-0.55, 0.55); R = 484 + (q % 4) * 13; rr = R * math.sqrt(1 - off * off); n = int(2 * math.pi * rr / 62)
        for m in range(n): a = 2 * math.pi * m / n; d = u * math.cos(a) + v * math.sin(a); c = d * rr + ax * off * R; w.plate(c, W.unit(c), v * math.cos(a) - u * math.sin(a), (23, 11, 59), (W.BLUE, JADE, W.BLUE, RUBY)[q % 4])


def shop(w):
    h = np.array([350.0, -165.0, 640.0]); f, s, u = look(w, h, (-0.36, 0.12, 0.93), 1.35, GOLD, JADE, "o"); w.part = "goggles"
    for e in (-1, 1): w.ring(h + (f * 58 + s * 20 * e + u * 9) * 1.35, f, 31, 19, 9, 14, RUBY)
    w.ring(h + u * 12, u, 63, 17, 10, 18, RUBY); w.part = "hair of the old man"
    for q in range(9): a = math.pi * (0.45 + 1.1 * q / 8); d = f * math.cos(a) + s * math.sin(a); w.rod([h + d * 52 + u * 20, h + d * 96 + u * (52 + 9 * (q % 2)), h + d * 138 + u * 66 + s * 26], 26, 13, 44, W.BLUE, normal=u)
    w.part = "beard of the old man"
    for q in range(-2, 3): w.rod([h + f * 52 + s * 15 * q - u * 50, h + f * 62 + s * 19 * q - u * 96, h + f * 66 + s * (22 * q + 14) - u * (140 - 8 * abs(q))], 18, 12, 32, W.BLUE, normal=f)
    w.part = "old man who mends the wind"; coat(w, h, 1.35, 8, JADE, (42, 60, 66, 70, 74, 80, 86, 90), RUBY); g = arm(w, h, s, -1, f, 1.35, (104, -104, 30), (96, -40, 66), JADE); arm(w, h, s, 1, f, 1.35, (100, -118, 24), (56, -170, 84), JADE)
    w.part = "spanner"; e = W.unit(UP - s * 0.5); w.rod([g - e * 60, g + e * 70], 19, 13, 42, GOLD, normal=f)
    for q in range(5): a = 0.55 + q * 1.05; d = e * math.cos(a + 0.0) + np.cross(f, e) * math.sin(a); w.plate(g + e * 98 + d * 24, f, W.unit(np.cross(f, d)), (15, 13, 27), GOLD) if q != 5 else None
    w.part = "smallest breeze"; o = h + s * 112 - UP * 40; curl(w, o, f, UP, 44, 15, RUBY, 1.7, 11, 18)
    for e2 in (-1, 1): w.ring(o + s * 13 * e2 + UP * 52 + f * 6, f, 9, 11, 9, 8, W.BLUE)
    w.part = "cage of the desert wind"; o = np.array([-350.0, -350.0, 640.0])
    for q in range(16): a = 2 * math.pi * q / 16; d = np.array([math.cos(a), 0, math.sin(a)]); w.rod([o + d * 118 + UP * y for y in (-190, -80, 60, 150)] + [o + d * 84 + UP * 226, o + d * 24 + UP * 262], 9, 9, 62, GOLD, normal=d)
    for y in (-196, -40, 120): w.ring(o + UP * y, UP, 122, 13, 15, 26, GOLD)
    w.ring(o + UP * 296, Z, 26, 13, 12, 10, GOLD); w.part = "desert wind"
    for m in range(9): w.ring(o + UP * (-160 + 38 * m) + X * 13 * math.sin(m * 1.3), W.unit(UP + X * 0.25 * math.cos(m * 1.3)), 22 + 7.5 * m, 13, 17, 9 + m, RUBY)
    for e in (-1, 1): w.plate(o + np.array([0.3 * 100 + 30 * e, 100, 104.0]), Z, W.unit(X - UP * 0.5 * e), (14, 12, 38), W.BLUE); w.ring(o + np.array([30 + 30 * e, 72, 106.0]), Z, 13, 11, 12, 8, W.BLUE)
    w.part = "book of the winds"; o = np.array([60.0, -455.0, 745.0]); [w.plate(o + X * 44 * e, W.unit(UP + X * 0.25 * e + Z * 0.35), Z - UP * 0.35, (84, 12, 112), W.BLUE) for e in (-1, 1)]; [w.plate(o + X * 44 * e + UP * 11 + Z * (-32 + 21 * m), W.unit(UP + X * 0.25 * e + Z * 0.35), X, (8, 8, 58), RUBY) for e in (-1, 1) for m in range(4)]
    w.part = "work bench"; [w.plate(np.array([60.0 + 74 * q, -490.0, 720.0]), UP, Z, (70, 20, 160), GOLD) for q in (-1, 0, 1)]; [w.rod([np.array([60.0 + 90 * e, -502, 700.0]), np.array([60.0 + 90 * e, -580, 700.0])], 26, 26, 40, GOLD, normal=X) for e in (-1, 1)]


def walls(w):
    r = np.random.default_rng(9)
    for k, y in enumerate((-330.0, -120.0, 90.0, 300.0)):
        for q, p, n in back(905.0 if k < 3 else 880, 20, 0.95, 2.05):
            s = np.cross(UP, n); c = p + UP * y; w.part = "shelf of hats"; w.plate(c, UP, s, (78, 15, 136), GOLD)
            if k in (0, 2): w.part = "hat on a shelf"; hat(w, c + UP * 18 + n * 14, UP + n * 0.35, 0.95 + 0.2 * r.uniform(0, 1), (RUBY, JADE, GOLD, W.BLUE)[(q * 3 + k) % 4], (W.BLUE, GOLD, RUBY, RUBY)[(q * 3 + k) % 4], (q + k) % 3)
            elif q % 2 == 0:
                w.part = "wind on a hook"; o = c - UP * 84 + n * 46; w.rod([c - UP * 6 + n * 46, c - UP * 30 + n * 46], 7, 7, 22, GOLD, normal=n); curl(w, o, n, UP, 52, 17, (JADE, W.BLUE, RUBY)[(q // 2 + k) % 3], 1.8, 11, 22); w.rod([o - UP * 46 + s * 10 * i for i in (0,)] + [o - UP * 84 + s * 22, o - UP * 118 - s * 8], 13, 10, 32, (JADE, W.BLUE, RUBY)[(q // 2 + k) % 3], normal=n)
    w.part = "wall of the workshop"
    for q, p, n in back(962.0, 34, 0.93, 2.07):
        for m in range(4):
            c = p + UP * (-430 + 210 * m)
            if np.linalg.norm(c) < 1030: w.plate(c, n, UP, (86, 13, 203), W.BLUE if (q + m) % 2 else JADE)
    w.part = "kite"; c = np.array([560.0, 480.0, 330.0]); n = W.unit(np.array([-0.4, -0.3, 0.9])); g = W.unit(np.array([0.4, 0.9, 0.3])); g = W.unit(g - n * (g @ n)); s = np.cross(n, g)
    for a, b, t in ((1, 1, RUBY), (1, -1, GOLD), (-1, 1, GOLD), (-1, -1, RUBY)):
        L = 92 if a == 1 else 150
        for m in range(5): x = (m + 0.5) / 5; w.plate(c + g * a * L * x + s * b * 36 * (1 - x), n, s, (L / 5 - 2, 10, 72 * (1 - x) + 4), t)
    for m in range(7): p = c - g * (170 + 34 * m) + s * 22 * math.sin(m); w.plate(p, n, W.unit(s + g * 0.3 * (-1) ** m), (15, 9, 40), (JADE, W.BLUE)[m % 2])
    w.part = "floor of boards"; ground(w, lambda m, q: (GOLD, RUBY, JADE)[(q + 2 * m) % 3])


def build(w):
    wind(w)
    shop(w)
    walls(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "hat in the wind", "gust of the wind", "ball of string", "goggles", "hair of the old man", "beard of the old man", "old man who mends the wind", "spanner", "smallest breeze", "cage of the desert wind", "desert wind", "book of the winds", "work bench", "shelf of hats", "hat on a shelf", "wind on a hook", "kite", "wall of the workshop", "floor of boards")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Windcups", "membrane": "Iusuallycutitup", "cytoplasm": ("Northbyabit", "whorl"), "sky": "Kiteflyers"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Owl", "element": "Charge", "count": 4},
    {"species": "Dragonfly", "element": "Space", "count": 4},
]
HIVES = []
