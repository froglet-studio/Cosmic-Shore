"""The last whale home, on a wet Tuesday."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "rightdowninside"
SEED = 5629
NAME = "Move Right Down Inside, Please"
DESCRIPTION = "The core is the conductor, who is a walrus, and who has the hat. There are benches all the way down both sides between the ribs, and straps to hold on to, and there are herring standing. The lobster is asleep. He has gone past his stop. He goes past it every night, he gets on in Norway and he wakes up in Spain, and he has a very nice job in Spain now. A penguin has got a fish that she says is a parcel. You ring the bell when you want to get down, and it goes the whole length of the inside in one long note, and people up on the ships stop what they are doing, and look out over the water, and say how sad it is, and how old, and what can it mean. It means that a crab wants the next one."
ORIGIN = {
    "maker": "the conductor",
    "today": "who is a walrus and has the hat",
    "needs": "a walrus with two long tusks, whiskers and a cap with a badge whose head is the core, fourteen great ribs one behind another with a backbone along the top, two long benches, straps, herring, a lobster asleep in a scarf, a penguin with a fish done up in string, a strip of tickets, a bell on a cord, round windows with bubbles in them and a floor of boards",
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


def rib(z, a, R=905.0):
    r = R * (1 - 0.18 * max(0, abs(z) / 700.0) ** 2); return np.array([r * math.sin(a), r * math.cos(a) * 0.93 - 20, z])


def walrus(w):
    w.part = "eye of the conductor"
    for e in (-1, 1): disc(w, 0.36 * e, 0.17, ((44, 24, W.BLUE), (22, 20, RUBY)), 508)
    w.part = "eyebrow of the conductor"
    for e in (-1, 1): lay(w, [(e * (0.24 + 0.07 * t), 0.35 + 0.05 * math.sin(0.3 + t * 0.7)) for t in range(5)], 30, W.BLUE, 514)
    w.part = "nose of the conductor"; d = F(0, 0.05); w.ring(d * 560, d, 46, 34, 24, 13, RUBY); w.ring(d * 566, d, 18, 30, 20, 7, RUBY)
    w.part = "cheek of the conductor"
    for e in (-1, 1):
        for r, l in ((112, 512), (92, 530), (66, 546), (36, 556), (12, 560)): d = F(0.235 * e, -0.17); w.ring(d * l, d, r, 22, 26, max(5, r // 5), GOLD)
    w.part = "whisker"
    for e in (-1, 1):
        for q in range(7): d = F(e * (0.20 + 0.05 * (q % 3)), -0.10 - 0.035 * q); g = W.unit(X * e + UP * (0.45 - 0.17 * q) + Z * 0.25); w.rod([d * 580, d * 580 + g * 90, d * 580 + g * 175 - UP * 14], 9, 9, 40, W.BLUE, normal=Z)
    w.part = "tusk"
    for e in (-1, 1): w.rod([np.array([x * e, y, z]) for x, y, z in ((88, -205, 520), (96, -270, 530), (100, -345, 526), (98, -415, 510), (90, -475, 484))], 42, 36, 62, W.BLUE, normal=Z)
    w.part = "cap of the conductor"
    for m in range(4): w.ring(UP * (350 + 38 * m), UP, (392, 400, 412, 402)[m], 26, 35, 46, RUBY if m else GOLD)
    for m in range(6): w.ring(UP * 484, UP, 372 - 62 * m, 58, 15, max(6, 40 - 6 * m), RUBY)
    for q in range(17): a = (q - 8) * 0.105; d = np.array([math.sin(a), 0, math.cos(a)]); w.plate(d * 452 + UP * 338, W.unit(UP + d * 0.35), d, (44, 15, 92), GOLD)
    w.part = "badge on the cap"; c = np.array([0, 424.0, 432.0]); n = W.unit(Z + UP * 0.1); w.ring(c, n, 54, 17, 14, 14, GOLD); w.ring(c, n, 24, 24, 14, 8, W.BLUE)
    w.part = "conductor"; shell(w, lambda d: None if d[1] > 0.66 else GOLD if d[1] < -0.55 else JADE, 23, 484.0, 68)


def passengers(w):
    h = np.array([360.0, -200.0, 660.0]); f = W.unit(np.array([-0.35, 0.10, 0.93])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "face of the lobster"
    for e in (-1, 1): w.plate(h + s * 30 * e + u * 26 + f * 62, f, s, (12, 13, 40), W.BLUE); w.plate(h + s * (30 * e) + u * 20 + f * 62, f, s, (9, 12, 22), JADE)
    w.ring(h - u * 22 + f * 62, f, 13, 11, 13, 8, JADE); w.part = "lobster asleep"; orb(w, h, 64, 30, RUBY, 13)
    for e in (-1, 1): w.rod([h + u * 56 + s * 22 * e, h + u * 130 + s * 74 * e + f * 20, h + u * 150 + s * 160 * e + f * 40, h + u * 110 + s * 230 * e + f * 50], 11, 11, 44, RUBY, normal=f)
    for m in range(9): w.ring(h - UP * (104 + 33 * m) - f * 1.5 * m * m, UP, 84 + 5 * m - 0.9 * m * m * (m > 5), 28, 19, 17, RUBY if m % 3 else GOLD)
    w.part = "scarf of the lobster"; [w.ring(h - UP * (68 + 20 * m) * 1.0, UP, 76 + 5 * m, 17, 22, 15, (W.BLUE, JADE)[m]) for m in range(1)]
    w.part = "claw of the lobster"
    for e in (-1, 1):
        a = h - UP * 150 + s * 112 * e; b = h - UP * 230 + s * 128 * e + f * 74; w.rod([a, b, b + f * 44 + UP * 20 - s * 22 * e], 32, 28, 38, RUBY, normal=f); c = b + f * 66 + UP * 40 - s * 34 * e
        for i in (-1, 1): w.rod([c + s * 14 * i, c + s * 44 * i + UP * 50, c + s * 36 * i + UP * 96, c + s * 8 * i + UP * 126], 33, 26, 34, RUBY, normal=f)
    h = np.array([-355.0, -205.0, 655.0]); f = W.unit(np.array([0.36, 0.10, 0.93])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "face of the penguin"
    for e in (-1, 1): w.ring(h + s * 27 * e + u * 20 + f * 66, f, 19, 12, 13, 10, W.BLUE); w.plate(h + s * 27 * e + u * 20 + f * 69, f, u, (13, 12, 15), RUBY)
    for m in range(3): w.ring(h - u * 14 + f * (72 + 23 * m), f, 22 - 7 * m, 20, 11, 8 - m, GOLD)
    w.part = "penguin"; orb(w, h, 68, 30, JADE, 13)
    for m in range(11):
        r = (62, 74, 86, 96, 104, 110, 114, 116, 116, 114, 110)[m]; c = h - UP * (76 + 33 * m); n = max(12, int(r / 6.2))
        for q in range(n): a = 2 * math.pi * (q + 0.5) / n; d = f * math.cos(a) + s * math.sin(a); d = W.unit(np.array([d[0], 0, d[2]])); w.plate(c + d * r, d, UP, (2 * math.pi * r / n - 3, 17, 29), W.BLUE if d @ f > 0.62 else JADE)
    w.part = "wing of the penguin"
    for e in (-1, 1): w.rod([h + s * 84 * e - UP * 110, h + s * 134 * e - UP * 190 + f * 40, h + s * 92 * e - UP * 262 + f * 118], 48, 15, 44, JADE, normal=s)
    w.part = "fish done up in string"; o = h - UP * 262 + f * 158
    for m in range(9): r = 34 * math.sin(math.pi * (m + 0.8) / 9.6) + 6; w.ring(o + s * (-88 + 22 * m), s, r, 19, 12, 9, RUBY if m not in (3, 6) else W.BLUE)
    for i in (-1, 1): w.plate(o + s * 128 + u * 24 * i, f, W.unit(s + u * 0.7 * i), (26, 12, 48), RUBY)
    for i in (-1, 1): w.ring(o + UP * 48 + s * 17 * i, f, 14, 9, 9, 8, W.BLUE)


def whale(w):
    Zs = [560.0, 420.0, 280.0, 140.0, 0.0, -140.0, -280.0, -420.0, -560.0, -700.0]; w.part = "rib of the whale"
    for k, z in enumerate(Zs):
        P = [p for p in (rib(z, a) for a in np.linspace(-1.95, 1.95, 41)) if np.linalg.norm(p) < 1040]; 
        for a, b in zip(P, P[1:]):
            c = (a + b) / 2; g = b - a
            if np.linalg.norm(g) < 120: w.plate(c, W.unit(c * np.array([1, 1, 0])), W.unit(g), (38, 34, np.linalg.norm(g) * 0.95), W.BLUE)
    w.part = "backbone"
    for m in range(15): z = 520 - 86 * m; p = rib(z, 0) - UP * 44; w.ring(p, Z, 36, 52, 20, 9, GOLD) if np.linalg.norm(p) < 1010 else None
    w.part = "round window"; w_ = []
    for k in range(len(Zs) - 1):
        z = (Zs[k] + Zs[k + 1]) / 2
        for e in (-1, 1):
            c = rib(z, 1.36 * e); n = W.unit(-c * np.array([1, 1, 0])); w.ring(c, n, 52, 20, 18, 15, GOLD); [w.ring(c + UP * (18 - 26 * i) + Z * (12 - 20 * i) + n * 5, n, 11 - 3 * i, 9, 9, 7, JADE) for i in range(2)]
    w.part = "side of the whale"
    for k in range(len(Zs) - 1):
        z = (Zs[k] + Zs[k + 1]) / 2
        for q in range(25):
            a = -1.92 + 0.16 * q; c = rib(z, a, 925.0)
            if abs(abs(a) - 1.36) < 0.05 or np.linalg.norm(c) > 1040 or (q + k) % 3 == 0: continue
            w.plate(c, W.unit(c * np.array([1, 1, 0])), Z, (128, 12, 88), (JADE, RUBY)[(q + k) % 2])
    w.part = "long bench"
    for e in (-1, 1):
        for m in range(12):
            z = 430 - 96 * m; w.plate(np.array([700.0 * e, -372, z]), UP, Z, (118, 20, 88), GOLD); w.plate(np.array([762.0 * e, -296, z]), X, Z, (112, 17, 88), RUBY); w.rod([np.array([690.0 * e, -390, z]), np.array([690.0 * e, -570, z])], 17, 17, 60, GOLD, normal=X) if m % 3 == 1 else None
    w.part = "strap"
    for e in (-1, 1):
        w.rod([np.array([640.0 * e, 470, z]) for z in np.linspace(430, -640, 14)], 15, 15, 78, GOLD, normal=UP)
        for m in range(9): z = 400 - 118 * m; w.rod([np.array([640.0 * e, 456, z]), np.array([640.0 * e, 372, z])], 13, 9, 40, W.BLUE, normal=X); w.ring(np.array([640.0 * e, 336, z]), W.unit(X * 0.3 + Z), 31, 11, 11, 10, RUBY)
    w.part = "herring standing"; r = np.random.default_rng(5)
    for e in (-1, 1):
        for m in range(9):
            z = 380 - 118 * m; c = np.array([(640.0 + 12 * (m % 2)) * e, 150 - 30 * (m % 3), z]); t = (JADE, W.BLUE, GOLD)[m % 3]
            for i in range(8): y = 128 - 34 * i; w.ring(c + UP * y, UP, 9 + 27 * math.sin(math.pi * (i + 0.7) / 8.4), 31, 11, 8, t)
            for i in (-1, 1): w.plate(c - UP * 146 + Z * 26 * i, X, W.unit(-UP + Z * 0.8 * i), (22, 10, 46), t)
            w.ring(c + UP * 108 + X * -24 * e, X, 9, 12, 9, 7, RUBY)
    w.part = "bell on a cord"; c = np.array([-560.0, 560.0, 420.0]); [w.ring(c - UP * 24 * m, UP, (20, 36, 45, 58)[m], 23, 12, 8 + 2 * m, GOLD) for m in range(4)]; w.rod([c + UP * 20, c + UP * 100], 9, 9, 36, W.BLUE, normal=Z); w.ring(c - UP * 104, Z, 15, 20, 12, 7, RUBY)
    w.part = "strip of tickets"
    for q in range(16): t = q / 15; p = np.array([-190.0 + 380 * t, -470 + 60 * math.sin(t * 6.3), 700 + 40 * math.cos(t * 6.3)]); w.plate(p, W.unit(np.array([0.2 * math.sin(6 * t), 0.75, 0.65])), X, (50, 9, 22), GOLD if q % 2 else W.BLUE)
    w.part = "floor of boards"; ground(w, lambda m, q: (RUBY, JADE, W.BLUE)[(q + 2 * m) % 3])


def build(w):
    walrus(w)
    passengers(w)
    whale(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the conductor", "eyebrow of the conductor", "nose of the conductor", "tusk", "whisker", "cheek of the conductor", "badge on the cap", "cap of the conductor", "conductor", "face of the lobster", "scarf of the lobster", "claw of the lobster", "lobster asleep", "face of the penguin", "fish done up in string", "wing of the penguin", "penguin", "strip of tickets", "bell on a cord", "long bench", "strap", "herring standing", "backbone", "rib of the whale", "round window", "side of the whale", "floor of boards")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Ribcage", "membrane": "Fishbones", "cytoplasm": ("Underice", "streams"), "sky": "Aboutthemenu"}
FLORA = [
    {"species": "Lavender", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Penguin", "element": "Mass", "count": 3},
    {"species": "Pelican", "element": "Time", "count": 3},
    {"species": "Otter", "element": "Charge", "count": 3},
    {"species": "Pike", "element": "Space", "count": 4},
]
HIVES = []
