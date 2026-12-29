"""A field behind the garage, second lesson."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "dangerousbit"
SEED = 5602
NAME = "They Have Let Her Do the Dangerous Bit"
DESCRIPTION = "It is a course. There were twelve places, and they were all taken by the same bridge club. The core is the ring of fire, and in the middle of it you can see where she is going to come out. She is eighty four. She has got her good coat on and her hand bag is over her arm, because she is not leaving that there with all these people about. The scooter does eight miles an hour. It does rather more off the ramp. Mr Lance Danger, who runs it, has jumped nineteen buses, and he has got his clip board up in front of his eyes. He did say that they would begin with falling off a chair. The others are in a row in their crash hats with a flask going along. Joan has got a stop watch and Betty has got the first aid tin and a sponge. There is somebody by the barrel with a bucket of water. It is the vicar. She has just shouted something, up there, and they all think that it was that she has left the oven on."
ORIGIN = {
    "maker": "the lady on the scooter",
    "today": "who has kept her hand bag on her arm",
    "needs": "a great ring of fire, a ramp in stripes with flags, a scooter in the air with a basket and a lady in a crash hat with a hand bag, a stunt man in a suit with stars and a collar who hides behind a clip board, a row of ladies in crash hats on chairs, a vicar with a bucket, a barrel, seven buses in a row, a scoring board, cones and a field of grass",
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


def ring_of_fire(w):
    w.part = "iron ring"; w.ring(Z * 120, Z, 520, 46, 30, 44, JADE); w.part = "flame of the ring"
    for q in range(54):
        a = 2 * math.pi * q / 54; d = np.array([math.cos(a), math.sin(a), 0]); s = np.array([-math.sin(a), math.cos(a), 0]); L = 62 + 26 * ((q * 7) % 5) / 4; up = W.unit(d + UP * 0.5)
        for m in range(3):
            w.plate(d * 566 + up * (L * 0.72 * m) + Z * (120 + 24 * math.sin(q * 2.1)), Z, W.unit(up + s * 0.35 * math.sin(q * 1.7 + m)), (48 - 15 * m, 18, L * 0.68), GOLD if m < 1 + q % 2 else RUBY)
        w.plate(d * 566 + Z * 158, W.unit(Z + d * 0.4), d, (44, 14, 60), GOLD if q % 3 else RUBY)
    w.part = "smoke in the ring"
    for m in range(1, 10):
        v = m * 0.155; r = 480 * math.sin(v); n = max(6, int(2 * math.pi * r / 92))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.sin(v), math.sin(a) * math.sin(v), math.cos(v)]); w.plate(d * 480, d, np.array([-math.sin(a), math.cos(a), 0]), (70, 12, 2 * math.pi * r / n - 6), W.BLUE)
    for m in range(1, 9):
        v = math.pi - m * 0.19; r = 480 * math.sin(v); n = max(5, int(2 * math.pi * r / 118))
        for q in range(n):
            a = 2 * math.pi * q / n; d = np.array([math.cos(a) * math.sin(v), math.sin(a) * math.sin(v), math.cos(v)]); w.plate(d * 480, d, np.array([-math.sin(a), math.cos(a), 0]), (86, 13, 2 * math.pi * r / n - 6), RUBY if m % 2 else GOLD)


def crash(w, h, u, f, s, k, t, stripe):
    w.part = "crash hat"
    for m, r in enumerate((56, 50, 34)):
        w.ring(h + (u * (22 + 26 * m) - f * 8) * k, u, r * k, 27 * k, 14, (15, 13, 9)[m], t)
    w.plate(h + (u * 86 - f * 8) * k, u, f, (24 * k, 13, 66 * k), stripe)
    for m in range(2):
        w.plate(h + (u * (34 + 28 * m) + f * (54 - 10 * m)) * k, W.unit(f + u * 0.4 * m), u, (22 * k, 14, 26 * k), stripe)


def field(w):
    w.part = "scooter"; c = np.array([150.0, 70.0, 640.0]); d = W.unit(np.array([-0.88, 0.22, 0.42])); s = W.unit(np.cross(UP, d)); u = np.cross(d, s)
    for i in range(-2, 3):
        w.plate(c + d * 48 * i, u, s, (45, 22, 84), RUBY)
    for a, r in ((-106, 40), (106, 34)):
        for e in (-1, 1):
            w.ring(c + d * a - u * 28 + s * 44 * e, s, r, 22, 16, 12, W.BLUE); w.plate(c + d * a - u * 28 + s * 44 * e, s, u, (32, 14, 32), GOLD)
    w.rod([c + d * 104 + u * 14, c + d * 92 + u * 80, c + d * 70 + u * 152], 18, 18, 66, RUBY, normal=s); w.rod([c + d * 66 + u * 158 - s * 58, c + d * 66 + u * 158 + s * 58], 14, 14, 56, W.BLUE, normal=u); w.ring(c + d * 122 + u * 92, d, 17, 20, 12, 9, GOLD); w.part = "basket of the scooter"
    for m in range(2):
        w.ring(c + d * 152 + u * (40 + 28 * m), u, 34 + 4 * m, 25, 10, 11, GOLD)
    w.part = "seat of the scooter"
    for m in range(2):
        w.plate(c - d * (52 + 34 * m) + u * (66 + 44 * m), W.unit(u + d * (0.0 if m == 0 else 2.0)), s, (74, 18, 80), JADE)
    w.part = "lady on the scooter"; h = c - d * 26 + u * 282; f = W.unit(d * 0.55 + Z * 0.80 - UP * 0.05); f, s2, u2 = look(w, h, f, 1.1, GOLD, JADE, "o"); crash(w, h, u2, f, s2, 1.1, RUBY, W.BLUE); w.part = "lady on the scooter"
    for m in range(5):
        w.ring(h - u * (66 + 35 * m) - d * 5 * m, u, (46, 64, 70, 74, 80)[m], 33, 17, 14, JADE if m else W.BLUE)
    for e in (-1, 1):
        w.rod([h - u * 96 + s * 64 * e, h - u * 140 + s * 84 * e + d * 40, c + d * 60 + u * 164 + s * 50 * e], 26, 24, 56, JADE, normal=u); w.rod([c - d * 10 + u * 74 + s * 34 * e, c + d * 40 + u * 74 + s * 34 * e, c + d * 56 + u * 24 + s * 34 * e], 32, 28, 50, W.BLUE, normal=s)
    w.part = "scarf that streams out"; p = h - u * 60 - d * 50
    for m in range(5):
        w.plate(p - d * 46 * m + u * 12 * math.sin(m * 1.4), W.unit(u + d * 0.3 * math.cos(m * 1.4)), d, (40, 11, 44), GOLD if m % 2 else RUBY)
    w.part = "hand bag"; p = h - u * 190 + s2 * 100 + f * 40
    if p[2] < h[2]:
        p = h - u * 190 - s2 * 100 + f * 40
    for i in (-1, 1):
        for j in (0, 1):
            w.plate(p + X * 26 * i - UP * 34 * j, Z, UP, (48, 36, 32), GOLD)
    w.ring(p + UP * 46, Z, 26, 11, 8, 10, GOLD); w.part = "ramp"
    for i in range(6):
        t = i / 5.0; c2 = np.array([760.0 - 76 * i, GROUND + 60 + 330 * t ** 1.7, 420.0 + 32 * i]); g = W.unit(np.array([-76.0, 330 * 1.7 * max(0.02, t) ** 0.7 / 5, 32.0])); v = W.unit(np.cross(g, UP))
        for j in (-1, 0, 1):
            w.plate(c2 + v * 74 * j, W.unit(np.cross(v, g)), g, (71, 16, np.linalg.norm([76, 330 * 1.7 * max(0.02, t) ** 0.7 / 5, 32]) - 4), RUBY if i % 2 else W.BLUE)
        for j in (-1, 1):
            p = c2 + v * 104 * j
            if p[1] - GROUND > 90:
                w.rod([p - UP * 18, np.array([p[0], (p[1] + GROUND) / 2, p[2]]), np.array([p[0], GROUND + 22, p[2]])], 15, 15, max(30, (p[1] - GROUND) / 2 - 20), GOLD, normal=Z)
    w.part = "stunt man"; h = np.array([-400.0, -170.0, 610.0]); f = W.unit(np.array([0.42, 0.18, 0.88])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); fl = W.unit(np.array([f[0], 0, f[2]])); w.part = "clip board"; p = h + f * 82 - u * 12; w.plate(p, f, u, (92, 12, 118), GOLD); w.plate(p + f * 12 - u * 6, f, u, (74, 9, 88), W.BLUE); w.plate(p + f * 14 + u * 52, f, s, (18, 11, 44), JADE); w.part = "stunt man"; orb(w, h, 44, 19, GOLD, 10); w.part = "hair of the stunt man"
    for q in range(8):
        a = 0.785 * q; w.plate(h + u * 66 + (f * math.cos(a) + s * math.sin(a)) * 36, W.unit(u + (f * math.cos(a) + s * math.sin(a)) * 0.8), f, (34, 22, 44), RUBY)
    w.part = "collar of the stunt man"
    for q in range(10):
        a = math.pi * (0.35 + 1.3 * q / 9); o = f * math.cos(a) + s * math.sin(a); w.plate(h + o * 78 - UP * 34, W.unit(o * 0.5 + UP * 0.8), o, (32, 11, 64), W.BLUE)
    w.part = "stunt man"
    for m in range(6):
        w.ring(h - UP * (70 + 37 * m), UP, (50, 76, 80, 72, 66, 66)[m], 35, 18, 15, W.BLUE)
    for e in (-1, 1):
        for m in range(4):
            w.ring(h - UP * (286 + 34 * m) + s * 36 * e, UP, 34 + 4 * (m == 3), 32, 15, 11, W.BLUE if m < 3 else RUBY); 
        w.rod([h - UP * 98 + s * 74 * e, h - UP * 80 + s * 118 * e + f * 40, p + s * 50 * e - u * 30], 28, 26, 60, W.BLUE, normal=f)
    w.part = "star on the suit"
    for m in range(3):
        c2 = h - UP * (122 + 56 * m) + fl * 96
        for q in range(5):
            a = 1.2566 * q; d2 = s * math.sin(a) + UP * math.cos(a); w.plate(c2 + d2 * 15, fl, d2, (12, 10, 21), RUBY if m % 2 else GOLD)
    for q, (x, z, t, hat, sk) in enumerate(((-600.0, 400.0, RUBY, JADE, GOLD), (-720.0, 210.0, GOLD, RUBY, W.BLUE), (-790.0, 0.0, JADE, GOLD, GOLD), (-790.0, -220.0, RUBY, W.BLUE, GOLD), (-700.0, -430.0, W.BLUE, RUBY, GOLD))):
        h = np.array([x, -215.0, z]); w.part = "lady in the row"; f, s, u = look(w, h, (0.60, 0.20, 0.72), 1.0, sk, JADE if hat != JADE else RUBY, "o" if q % 2 else "smile"); crash(w, h, u, f, s, 1.0, hat, W.BLUE if hat != W.BLUE else GOLD); w.part = "lady in the row"; coat(w, h, 1.0, 6, t, (44, 60, 66, 72, 84, 90), W.BLUE if t != W.BLUE else RUBY); arm(w, h, s, 1, f, 1.0, (92, -130, 26), (44, -150, 96), t); arm(w, h, s, -1, f, 1.0, (92, -130, 26), (44, -150, 96), t); w.part = "folding chair"; fl = W.unit(np.array([f[0], 0, f[2]]))
        for m in range(3):
            w.plate(h - fl * 100 - UP * (110 + 60 * m), fl, s, (44, 13, 150), GOLD if t != GOLD else JADE)
        for e in (-1, 1):
            w.rod([h - UP * 270 + s * 80 * e - fl * 60, np.array([(h + s * 84 * e)[0], GROUND + 24, (h + s * 84 * e)[2]])], 13, 13, 60, W.BLUE, normal=s)
    w.part = "vicar"; h = np.array([110.0, -345.0, 720.0]); h = np.array([-95.0, -350.0, 715.0]); f, s, u = look(w, h, (0.40, 0.44, 0.80), 0.95, GOLD, JADE, "flat"); w.ring(h + u * 18 - f * 16, u, 46, 18, 12, 13, W.BLUE); coat(w, h, 0.95, 5, RUBY, (40, 60, 64, 68, 72), W.BLUE); a1 = arm(w, h, s, -1, f, 0.95, (96, -110, 24), (110, -90, 80), RUBY); w.part = "bucket"
    for m in range(3):
        w.ring(a1 - UP * (30 + 26 * m) + f * 8, UP, 40 - 5 * m, 24, 11, 11, JADE)
    w.part = "bus in a row"
    for q in range(5):
        c2 = np.array([-560.0 + 285 * q, -400.0, -700.0 - 40 * (1 - abs(q - 2) / 2.0)])
        for i in (-1, 1):
            for m, (y, t) in enumerate(((-90, RUBY), (0, GOLD), (90, RUBY), (180, GOLD), (262, RUBY))):
                if np.linalg.norm(c2 + X * 64 * i + UP * y) < 1050:
                    w.plate(c2 + X * 64 * i + UP * y, Z, UP, (122, 14, 84), t if q % 2 else (JADE if t == RUBY else W.BLUE))
    w.part = "barrel"; c2 = np.array([560.0, GROUND + 62, 640.0])
    for m, r in enumerate((52, 62, 62, 52)):
        w.ring(c2 + UP * (38 * m - 40), UP, r, 35, 15, 14, GOLD if m in (1, 2) else JADE)
    w.part = "cone"
    for q, (x, z) in enumerate(((330.0, 760.0), (420.0, 730.0), (-230.0, 780.0), (850.0, 130.0), (880.0, -60.0), (870.0, -260.0))):
        for m in range(4):
            w.ring(np.array([x, GROUND + 34 + 27 * m, z]), UP, (40, 29, 20, 11)[m], 25, 12, (11, 9, 7, 5)[m], W.BLUE if m == 2 else RUBY)
    w.part = "scoring board"; c2 = np.array([800.0, 90.0, -260.0]); n = W.unit(np.array([-0.70, 0, 0.71])); s = W.unit(np.cross(UP, n)); write_(w, "9.5", c2 + n * 18, n, UP, 17, 13, GOLD)
    for i in range(-2, 3):
        for j in (-1, 0, 1):
            w.plate(c2 + s * 78 * i + UP * 74 * j, n, UP, (75, 12, 71), JADE if j else W.BLUE)
    for i in (-1, 1):
        w.rod([c2 + s * 160 * i + UP * y for y in (-120, -220, -320, -420, -520, -620)], 20, 20, 96, W.BLUE, normal=n)
    w.part = "field of grass"
    for m in range(9):
        R = 70 + 112.0 * m; n2 = max(6, int(2 * math.pi * R / 116))
        for q in range(n2):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n2; p = np.array([R * math.cos(a), GROUND, R * math.sin(a)])
            if np.linalg.norm(p) < 1052 and p[2] < 860:
                w.plate(p, UP, np.array([-math.sin(a), 0, math.cos(a)]), (106, 14, 2 * math.pi * R / n2 - 7), JADE if (q + m) % 3 else W.BLUE)


def build(w):
    ring_of_fire(w)
    field(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "iron ring", "flame of the ring", "smoke in the ring", "scooter", "basket of the scooter", "seat of the scooter", "lady on the scooter", "crash hat", "scarf that streams out", "hand bag", "ramp", "clip board", "stunt man", "hair of the stunt man", "collar of the stunt man", "star on the suit", "lady in the row", "folding chair", "vicar", "bucket", "bus in a row", "barrel", "cone", "scoring board", "field of grass")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Balloons", "membrane": "Flames", "cytoplasm": ("Umbrella", "rays"), "sky": "Sunburst"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Goose", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
]
HIVES = []
