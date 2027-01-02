"""A shop at the top of a very steep street, open when it is dull."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "fluffysort"
SEED = 5601
NAME = "Half a Pound of the Fluffy Sort"
DESCRIPTION = "They come in on Tuesdays, over the roofs, and he gets them down with a hook. The core is the big one. It has been in the shop since his father's day and it is tied down with six ropes, and it is not for sale. The rest are up on the shelves and round the ceiling, by sort. There is fluffy, and there is flat, and there is a small amount of thunder in a jar with the lid screwed on. The farmer wants two of the grey for his top field, and could they be delivered. The painter would like a pink one, and has brought a bit of cloth to match it to. The old lady has half a pound of the fluffy sort every week. She does not say what it is for. Her umbrella has got a dent in it. He weighs it, and it weighs nothing, and he takes the money, and he puts it in a paper bag with string round it, and she goes out of the door with her heels just off the ground."
ORIGIN = {
    "maker": "the old lady with the paper bag",
    "today": "whose heels are just off the ground",
    "needs": "a very large cloud with six ropes and pegs, clouds on shelves on both walls, clouds under the ceiling with labels on strings, a man on steps with a long hook, a farmer with a hat and a crook, a painter with a cap and a brush, an old lady with a hat who floats under a bag, a counter with scales, a jar with thunder in it, a till and a floor of squares",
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


def cloud(w, c, k, t, seed=0, under=None):
    """A small cloud: three rows of round balls, flat below."""
    r = np.random.default_rng(seed + 40)
    for x, y, q in ((-62, 0, 34), (-22, 8, 42), (24, 6, 44), (66, -2, 32), (-34, 42, 30), (10, 50, 34), (42, 38, 26)):
        orb(w, c + np.array([x + r.uniform(-5, 5), y, r.uniform(-14, 14)]) * k, q * k, 13, t, 11)
    if under is not None:
        for x in (-46, 0, 46):
            w.plate(c + np.array([x, -38.0, 0]) * k, UP, X, (52 * k, 11, 44 * k), under)


def big_cloud(w):
    r = np.random.default_rng(77); C = []
    for q in range(46):
        y = 1 - 2 * (q + 0.5) / 46; a = q * 2.399963; h = math.sqrt(1 - y * y); C.append((np.array([math.cos(a) * h, y, math.sin(a) * h]), r.uniform(80, 128)))
    w.part = "rope over the cloud"
    for q in range(6):
        a = 1.047 * q; d = np.array([math.cos(a), 0, math.sin(a)]); P = [d * 640 * math.cos(v) + UP * 640 * math.sin(v) for v in np.linspace(1.45, 0.0, 9)] + [d * 655 + UP * -190, d * 700 + UP * -400, d * 745 + UP * (GROUND + 40)]; w.rod(W.resample(P, 74), 15, 15, 72, GOLD, normal=np.cross(UP, d)); w.plate(d * 748 + UP * (GROUND + 46), d, UP, (30, 24, 72), RUBY)
    w.part = "great cloud"
    for d, R in C:
        g = W.unit(np.cross(d, UP + 0.02 * X)); v = np.cross(d, g); n0 = 3
        for m in range(n0):
            t = 0.26 + 0.42 * m; rr = R * math.sin(t); n = max(5, int(2 * math.pi * rr / 46))
            for q in range(n):
                a = 2 * math.pi * q / n; o = d * math.cos(t) + (g * math.cos(a) + v * math.sin(a)) * math.sin(t); p = d * 494 + o * R * 0.92
                if all(np.linalg.norm(p - (e * 494)) > S * 0.90 or e is d for e, S in C):
                    w.plate(p, o, -g * math.sin(a) + v * math.cos(a), (R * 0.40, 14, 2 * math.pi * rr / n - 3), W.BLUE if d[1] > -0.25 else JADE)
        w.plate(d * 494 + d * R * 0.94, d, g, (40, 14, 40), W.BLUE if d[1] > -0.25 else JADE)
    for q in range(230):
        y = 1 - 2 * (q + 0.5) / 230; a = q * 2.399963; h = math.sqrt(1 - y * y); d = np.array([math.cos(a) * h, y, math.sin(a) * h]); w.plate(d * 484, d, UP, (88, 13, 88), W.BLUE if y > -0.25 else JADE)


def shop(w):
    w.part = "old lady who floats"; h = np.array([330.0, -160.0, 640.0]); f, s, u = look(w, h, (-0.36, 0.20, 0.91), 1.1, GOLD, JADE); w.part = "hat with a flower"; brim(w, h, u, f, 1.05, RUBY, JADE, 58, 8, 1); orb(w, h + u * 62 + f * 40 + s * 16, 15, 6, GOLD, 7); w.part = "old lady who floats"; coat(w, h, 1.1, 8, RUBY, (44, 60, 64, 68, 76, 84, 90, 94), W.BLUE); g = arm(w, h, s, -1, f, 1.1, (88, -20, 20), (92, 74, 40), RUBY); k = arm(w, h, s, 1, f, 1.1, (96, -130, 20), (92, -190, 60), RUBY)
    for e in (-1, 1):
        w.plate(h - UP * 382 + s * 34 * e + f * 26, W.unit(UP + f * 0.7), f, (36, 20, 66), JADE)
    w.part = "umbrella with a dent"; w.rod([k + UP * 14, k - UP * 60, k - UP * 130], 20, 20, 66, JADE, normal=f); w.rod([k - UP * 130, k - UP * 172], 11, 11, 40, GOLD, normal=f); w.part = "paper bag with string"; b = g + UP * 112
    for i in range(4):
        a = i * math.pi / 2 + 0.5; d = np.array([math.cos(a), 0, math.sin(a)])
        for m in range(2):
            w.plate(b + d * 46 + UP * (52 * m - 26), d, UP, (80, 10, 50), GOLD if m == 0 else W.BLUE)
    w.rod([g, b - UP * 58], 7, 7, 44, RUBY, normal=f); orb(w, b + UP * 76, 34, 12, W.BLUE, 10); w.part = "farmer"; h = np.array([-395.0, -180.0, 600.0]); f, s, u = look(w, h, (0.42, 0.20, 0.88), 1.1, GOLD, JADE, "flat"); w.part = "beard of the farmer"
    for q in range(-2, 3):
        a = 0.42 * q; w.rod([h + (f * 50 * math.cos(a) + s * 44 * math.sin(a) - u * 30) * 1.1, h + (f * 60 * math.cos(a) + s * 38 * math.sin(a) - u * 84) * 1.1], 21, 14, 58, W.BLUE, normal=f)
    w.part = "hat of the farmer"; brim(w, h, u, f, 1.15, JADE, GOLD, 74, 8, 1); w.part = "farmer"; coat(w, h, 1.1, 9, JADE, (46, 64, 68, 70, 72, 76, 78, 80, 82), RUBY); g = arm(w, h, s, 1, f, 1.1, (102, -124, 20), (112, -100, 80), JADE); arm(w, h, s, -1, f, 1.1, (100, -140, 0), (70, -180, 50), JADE); w.part = "crook"; w.rod(W.resample([np.array([g[0], GROUND + 30, g[2]]), g, g + UP * 160, g + UP * 214 + s * 26, g + UP * 226 + s * 66, g + UP * 188 + s * 86], 48), 14, 14, 48, GOLD, normal=f)
    w.part = "painter"; h = np.array([-655.0, -150.0, 390.0]); f, s, u = look(w, h, (0.50, 0.06, 0.86), 1.1, W.BLUE, JADE, "o"); w.ring(h + u * 42 - f * 6 + s * 10, W.unit(u + s * 0.35), 60, 20, 30, 15, RUBY); w.plate(h + u * 56 - f * 6 + s * 14, W.unit(u + s * 0.35), s, (70, 13, 70), RUBY); coat(w, h, 1.1, 9, GOLD, (44, 66, 74, 80, 84, 86, 86, 84, 82), RUBY); g = arm(w, h, s, 1, f, 1.1, (106, -90, 20), (126, -10, 60), GOLD); w.part = "piece of pink cloth"
    for m in range(3):
        w.plate(g - UP * (34 * m - 30) + f * 12, W.unit(f + s * 0.2 * (-1) ** m), UP, (72, 9, 32), RUBY)
    w.part = "steps"; q0 = np.array([700.0, -120.0, 230.0]); d = W.unit(np.array([-0.45, 0, 0.89])); s = np.cross(UP, d)
    for e in (-1, 1):
        for k2 in (-1, 1):
            w.rod([q0 + s * 66 * e, np.array([(q0 + s * 90 * e + d * 90 * k2)[0], GROUND + 24, (q0 + s * 90 * e + d * 90 * k2)[2]])], 18, 18, 70, GOLD, normal=s)
    for m in range(6):
        w.plate(q0 - UP * 74 * m + d * (6 + 14 * m), UP, s, (40, 14, 132 + 6 * m), GOLD if m else RUBY)
    w.part = "man with the hook"; h = q0 + UP * 336; f, s, u = look(w, h, (-0.48, 0.30, 0.83), 1.05, GOLD, JADE); w.ring(h + u * 18 - f * 12, u, 50, 20, 13, 14, W.BLUE); coat(w, h, 1.05, 7, W.BLUE, (42, 58, 62, 60, 60, 62, 62), RUBY); w.part = "apron"
    fl = W.unit(np.array([f[0], 0, f[2]]))
    for i in (-1, 0, 1):
        for m in range(4):
            a = 0.42 * i; o = fl * math.cos(a) + s * math.sin(a); w.plate(h - UP * (128 + 42 * m) + o * 86, o, UP, (34, 11, 40), JADE)
    w.part = "man with the hook"; g = arm(w, h, s, 1, f, 1.05, (96, -40, 20), (90, 34, 60), W.BLUE); g2 = arm(w, h, s, -1, f, 1.05, (90, -50, 30), (40, 0, 90), W.BLUE); w.part = "long hook"; dd = W.unit(np.array([-0.55, 0.80, 0.24])); P = [g2 - dd * 60, g2, g2 + dd * 120, g2 + dd * 230]; w.rod(W.resample(P + [P[-1] + UP * 20 + s * -34, P[-1] - UP * 14 - s * 58], 52), 13, 13, 52, RUBY, normal=f); w.part = "cloud under the ceiling"
    for q, (x, y, z, k, t) in enumerate(((-560.0, 500.0, 420.0, 1.1, RUBY), (260.0, 640.0, 330.0, 1.0, W.BLUE), (-150.0, 700.0, 200.0, 0.95, GOLD), (-480.0, 640.0, -160.0, 1.1, JADE), (560.0, 600.0, -200.0, 1.2, RUBY), (640.0, 430.0, 420.0, 0.95, JADE))):
        w.part = "cloud under the ceiling"; c = np.array([x, y, z]); cloud(w, c, k, t, q, W.BLUE if t != W.BLUE else JADE); w.part = "label on a string"; w.rod([c - UP * 46, c - UP * 104], 5, 5, 54, GOLD, normal=Z); w.plate(c - UP * 132, Z, X, (46, 9, 74), W.BLUE); w.plate(c - UP * 132 + Z * 11, Z, X, (8, 7, 46), RUBY)
    w.part = "shelf"
    for e in (-1, 1):
        for y in (-330.0, -110.0, 110.0, 330.0):
            for j in range(9):
                p = np.array([890.0 * e, y, 380.0 - 116 * j])
                if np.linalg.norm(p) < 1045:
                    w.part = "shelf"; w.plate(p, UP, Z, (104, 16, 111), GOLD)
            for j in range(5):
                p = np.array([876.0 * e, y + 44, 330.0 - 206 * j])
                if np.linalg.norm(p) < 980 and not (e > 0 and j < 1 and y < 200):
                    w.part = "cloud on a shelf"; q = int(j + (y + 330) / 220 + (e > 0)); t = (W.BLUE, RUBY, W.BLUE, JADE)[q % 4]
                    for x2, y2, R in ((-46, 0, 32), (0, 8, 40), (46, 0, 30), (-14, 46, 26)):
                        orb(w, p + Z * x2 + UP * y2, R, 9, t, 11)
    w.part = "counter"; C = np.array([-70.0, -390.0, 700.0])
    w.part = "jar with thunder in it"; c = np.array([60.0, GROUND + 60, 745.0]); w.part = "stool"; w.ring(c - UP * 14, UP, 62, 20, 40, 15, GOLD)
    w.part = "jar with thunder in it"
    for m in range(3):
        w.ring(c + UP * (18 + 34 * m), UP, 50, 30, 9, 15, JADE)
    w.ring(c + UP * 116, UP, 46, 22, 26, 13, RUBY); w.rod([c + UP * 96, c + UP * 66 + X * 16, c + UP * 56 - X * 14, c + UP * 18], 14, 12, 34, GOLD, normal=Z); w.part = "counter"
    for i in range(4):
        c = np.array([-560.0 - 88 * i, -395.0, 110.0]); w.plate(c, UP, X, (110, 18, 84), GOLD)
        for m in range(2):
            w.plate(c + np.array([0, -52.0 - 78 * m, 52.0]), Z, UP, (84, 14, 74), RUBY if (i + m) % 2 else JADE)
    w.part = "scales on the counter"; c = np.array([-640.0, -385.0, 120.0]); w.rod([c, c + UP * 70, c + UP * 140], 18, 18, 68, JADE, normal=Z); w.rod([c + UP * 146 - X * 96 + UP * 24, c + UP * 146 + X * 96 - UP * 24], 14, 14, 98, JADE, normal=Z)
    for e in (-1, 1):
        p = c + UP * (146 - 24 * e) + X * 96 * e; w.rod([p, p - UP * 50], 6, 6, 48, W.BLUE, normal=Z); w.ring(p - UP * 58, UP, 42, 12, 30, 12, JADE)
    w.part = "floor of the shop"
    for i in range(-8, 9):
        for j in range(14):
            p = np.array([i * 112.0, GROUND, 800.0 - 112 * j])
            if np.linalg.norm(p) < 1052:
                w.plate(p, UP, X, (107, 14, 107), (JADE, GOLD, JADE, RUBY)[(i * 3 + j) // 2 % 4 if j > 6 else 0] if (i + j) % 2 else W.BLUE)


def build(w):
    big_cloud(w)
    shop(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "rope over the cloud", "great cloud", "old lady who floats", "hat with a flower", "umbrella with a dent", "paper bag with string", "farmer", "beard of the farmer", "hat of the farmer", "crook", "painter", "piece of pink cloth", "steps", "man with the hook", "apron", "long hook", "cloud under the ceiling", "label on a string", "shelf", "cloud on a shelf", "stool", "jar with thunder in it", "counter", "scales on the counter", "floor of the shop")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Parasols", "membrane": "Brollies", "cytoplasm": ("Feather", "streams"), "sky": "Upstairsatthefront"}
FLORA = [
    {"species": "Honesty", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.41},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Goose", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Dragonfly", "element": "Space", "count": 4},
]
HIVES = []
