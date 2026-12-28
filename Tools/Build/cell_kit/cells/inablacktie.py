"""The Duchess's garden party, the hottest day of June anybody can remember."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "inablacktie"
SEED = 5615
NAME = "He Did Not Know That He Would Melt"
DESCRIPTION = "He was invited in January, when it seemed like a reasonable idea, and nobody thought to check the date. The core is him. He is in black tie, because the invitation said black tie, and he is trying very hard not to drip on the canapes. The Duchess has introduced him to three different people now as somebody terribly interesting from the north, which is one way of putting it. His hat did fit him this morning. The waiter has offered him ice, twice, and he could not think what to say. He has not told anybody, and nobody has said anything about it either, which he feels is very British of them, and he has begun to stand a little bit closer to the punch. It has been a lovely afternoon, and he would do it all again. He is not certain that he will be able to."
ORIGIN = {
    "maker": "the snowman in black tie",
    "today": "who would do it all again",
    "needs": "the huge head of a snowman with coal eyes, a worried mouth, a drooping carrot, drips running down him, a top hat slipping off and a spotted bow tie, a wide puddle, a duchess in a hat with feathers, a waiter with a tray of ice, five guests under parasols, a striped marquee with a scalloped edge, two arches of roses and a lawn",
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


def snowman(w):
    w.part = "carrot of the snowman"
    P = [np.array([10.0 * m, 10.0 - 5.0 * m * m, 522.0 + 40 * m]) for m in range(6)]
    for m, p in enumerate(P): w.ring(p, W.unit(np.array([10.0, -5.0 * (2 * m + 1), 40.0])), 62 - 10 * m, 37, 17, 15 - 2 * m, RUBY if m in (2, 4) else GOLD)
    w.part = "eye of the snowman"
    for e in (-1, 1):
        disc(w, 0.37 * e, 0.24, ((82, 26, JADE), (56, 26, JADE), (30, 26, JADE), (9, 28, W.BLUE)), 510); w.part = "eyebrow of the snowman"
        lay(w, [(0.37 * e + 0.20 * t, 0.50 - 0.09 * t * e - 0.03 * t * t) for t in np.linspace(-1, 1, 7)], 32, JADE, 510); w.part = "eye of the snowman"
    w.part = "mouth of the snowman"
    for q in range(-4, 5): d = F(0.082 * q, -0.36 - 0.012 * q * q * 0.6 + 0.03 * (q % 2)); w.ring(d * 510, d, 19, 20, 22, 9, JADE)
    w.part = "drip on the snowman"
    for x, y, l in ((-0.62, 0.42, 0.50), (-0.80, 0.10, 0.62), (0.66, 0.36, 0.72), (0.88, 0.0, 0.42), (-0.14, 0.74, 0.18), (0.14, 0.80, 0.30), (-0.52, -0.28, 0.26), (0.50, -0.34, 0.22), (1.15, 0.3, 0.5), (-1.12, 0.45, 0.6)):
        lay(w, [(x, y - l * t) for t in np.linspace(0, 1, max(3, int(l * 14)))], 17, JADE, 505); d = F(x, y - l - 0.05)
        for r in (25, 10): w.ring(d * 507, d, r, 24, 15, 9, JADE)
    w.part = "head of the snowman"; shell(w, lambda d: W.BLUE, 25)
    w.part = "hat of the snowman"; a = W.unit(UP + X * 0.42 + Z * 0.10)
    for r, b in ((292, 54), (240, 50)): w.ring(a * 474, a, r, 18, b, 30, RUBY)
    for m in range(5): w.ring(a * (515 + 50 * m), a, 196 + 5 * m, 46, 17, 24, GOLD if m == 0 else RUBY)
    for r in (182, 124, 66): w.ring(a * 744, a, r, 14, 54, max(8, r // 9), RUBY)
    w.part = "bow tie of the snowman"
    for e in (-1, 1):
        for m in range(4):
            w.plate(np.array([e * (64 + 52 * m), -440.0, 476.0 - 14 * m]), Z, UP, (48, 15, 60 + 36 * m), JADE); w.ring(np.array([e * (64 + 52 * m), -440.0 + (14 * m - 14) * (-1) ** m, 492.0 - 14 * m]), Z, 13, 12, 11, 7, GOLD)
    w.ring(np.array([0, -440.0, 484.0]), Z, 27, 26, 21, 10, GOLD)
    w.part = "puddle"
    for m in range(7):
        R = 60 + 74 * m; n = max(6, int(2 * math.pi * R / 84))
        for q in range(n):
            a2 = 2 * math.pi * (q + 0.5 * (m % 2)) / n; k = 1 + 0.10 * math.sin(3 * a2) + 0.07 * math.sin(5 * a2 + 1); w.plate(np.array([R * k * math.cos(a2), GROUND + 12, R * k * math.sin(a2)]), UP, np.array([-math.sin(a2), 0, math.cos(a2)]), (66, 12, 2 * math.pi * R / n - 7), W.BLUE)


def party(w):
    h = np.array([350.0, -175.0, 640.0]); f, s, u = look(w, h, (-0.32, 0.12, 0.94), 1.3, GOLD, JADE, "smile"); w.part = "hat of the duchess"
    for r, t in ((92, GOLD), (64, RUBY)): w.ring(h + u * 50 - f * 8, u, r * 1.1, 12, 32, 22, t)
    for m in range(2): w.ring(h + u * (74 + 28 * m) - f * 8, u, 48, 26, 15, 13, RUBY if m else GOLD)
    for q in range(4):
        g = W.unit(s * (0.5 + 0.35 * q) + u * (1.5 - 0.25 * q)); P = [h + u * 90 + s * 40 + g * 40 * m + s * 5 * m * m for m in range(5)]; w.rod(P, 18, 9, 36, (W.BLUE, JADE)[q % 2], normal=f)
    w.part = "pearl of the duchess"
    for q in range(-4, 5): a = q * 0.30; orb(w, h - UP * (96 + 18 * math.cos(a * 1.3)) + (f * math.cos(a) + s * math.sin(a)) * 92, 11, 5, W.BLUE, 7)
    w.part = "duchess"; coat(w, h, 1.3, 9, RUBY, (42, 60, 66, 66, 70, 80, 90, 98, 104), GOLD); g = arm(w, h, s, -1, f, 1.3, (110, -86, 20), (128, -40, 0), GOLD); arm(w, h, s, 1, f, 1.3, (100, -120, 30), (56, -170, 80), GOLD)
    h = np.array([-350.0, -165.0, 640.0]); f, s, u = look(w, h, (0.32, 0.10, 0.94), 1.3, GOLD, JADE, "flat"); w.part = "hair of the waiter"
    for e in (-1, 1): w.ring(h + u * 66 + s * 30 * e - f * 8, W.unit(u + s * 0.35 * e), 27, 30, 20, 9, RUBY)
    w.part = "moustache of the waiter"
    for e in (-1, 1):
        for m in range(4): w.plate(h + (f * (62 - 3 * m) + s * (9 + 13 * m) * e - u * (17 - 2.5 * m * m)) * 1.3, f, W.unit(s * e + u * 0.25 * m), (13 - 2 * m, 11, 17), RUBY)
    w.part = "tray of ice"; g = h + s * 96 + f * 60 - UP * 104
    for r in (78, 48, 18): w.ring(g, UP, r, 12, 28, max(7, r // 5), GOLD)
    for q, (x, z, y) in enumerate(((-34, 10, 0), (4, 34, 0), (30, -14, 0), (-10, -34, 0), (0, 0, 40))): w.plate(g + X * x + Z * z + UP * (26 + y), UP, W.unit(X + Z * (0.5 * q - 1)), (36, 36, 36), JADE)
    w.part = "waiter"; coat(w, h, 1.3, 9, JADE, (42, 62, 68, 68, 68, 70, 72, 76, 80), W.BLUE); arm(w, h, s, 1, f, 1.3, (104, -140, 30), (76, -98, 52), JADE); arm(w, h, s, -1, f, 1.3, (100, -120, 30), (56, -170, 80), JADE)
    for m in range(4): w.plate(h - UP * (112 + 42 * m) + W.unit(np.array([f[0], 0, f[2]])) * 104, W.unit(np.array([f[0], 0, f[2]])), UP, (15, 11, 15), GOLD)
    for q, (x, y, z, t, sk, c2) in enumerate(((620.0, -170.0, 330.0, JADE, GOLD, RUBY), (780.0, -130.0, 60.0, GOLD, W.BLUE, JADE), (-620.0, -170.0, 340.0, GOLD, W.BLUE, RUBY), (-775.0, -130.0, 80.0, RUBY, GOLD, JADE), (-790.0, -100.0, -190.0, JADE, GOLD, GOLD))):
        h = np.array([x, y, z]); f, s, u = look(w, h, (-x / 1300, 0.10, 0.9), 1.1, sk, RUBY, ("smile", "o", "smile")[q % 3]); w.part = "guest"; coat(w, h, 1.1, 9, t, (44, 60, 68, 70, 74, 80, 86, 92, 96), c2); g = arm(w, h, s, 1, f, 1.1, (96, -50, 20), (96, 30, 20), t); w.part = "parasol"; tip = g + UP * 150; w.rod([g, tip], 11, 11, 48, GOLD, normal=f)
        for m in range(12):
            a = 2 * math.pi * m / 12; o = X * math.cos(a) + Z * math.sin(a)
            for k in range(2): 
                c = tip + o * (28 + 50 * k) - UP * (6 + 22 * k)
                if np.linalg.norm(c) < 1040: w.plate(c, W.unit(UP + o * 0.45), o, (15 + 26 * k, 10, 48), (c2, W.BLUE)[m % 2])


def garden(w):
    w.part = "striped marquee"
    for q, p, n in back(925.0, 44, 0.98, 2.02):
        t = (RUBY, W.BLUE)[q // 2 % 2]
        for m in range(8):
            c = p + UP * (-520 + 108 * m)
            if np.linalg.norm(c) < 1040: w.plate(c, n, UP, (63, 14, 102), t)
        w.part = "scalloped edge"; w.plate(p * 0.93 + UP * 330, n, UP, (58, 15, 74 if q % 2 else 48), GOLD if q % 2 else JADE); w.part = "striped marquee"
        for m in range(3):
            c = p * (0.93 - 0.20 * m) + UP * (400 + 135 * m)
            if 600 < np.linalg.norm(c) < 1040 and (m < 2 or q % 2): w.plate(c, W.unit(n + UP * -0.8), W.unit(UP - n * -0.9 - UP * 0.1), (58 * (0.95 - 0.2 * m) * (2 if m == 2 else 1), 13, 158), t)
    w.part = "arch of roses"
    for e in (-1, 1):
        o = np.array([e * 560.0, -120.0, -520.0]); P = [o + X * 120 * math.cos(a) + UP * (170 * math.sin(a) if a > 0 and a < math.pi else 0) for a in np.linspace(0, math.pi, 12)]; P = [o + X * 120 + UP * (-460 + 92 * m) for m in range(5)] + P + [o - X * 120 - UP * (92 * m) for m in range(1, 6)]
        w.rod(P, 26, 26, 60, JADE, normal=Z)
        for q, p in enumerate(P):
            c = p + Z * 34 + X * 14 * (-1) ** q
            for r in (26, 11): w.ring(c, Z, r, 17, 15, 8, RUBY if q % 2 else GOLD)
    w.part = "lawn"; ground(w, lambda m, q: JADE if (q + m) % 3 else GOLD)


def build(w):
    snowman(w)
    party(w)
    garden(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "carrot of the snowman", "eye of the snowman", "eyebrow of the snowman", "mouth of the snowman", "drip on the snowman", "head of the snowman", "hat of the snowman", "bow tie of the snowman", "hat of the duchess", "pearl of the duchess", "duchess", "hair of the waiter", "moustache of the waiter", "tray of ice", "waiter", "guest", "parasol", "puddle", "striped marquee", "scalloped edge", "arch of roses", "lawn")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Splash", "membrane": "Weddingday", "cytoplasm": ("Greenfingers", "streams"), "sky": "Sundown"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Orchid", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Dragonfly", "element": "Mass", "count": 4},
    {"species": "Bee", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
]
HIVES = []
