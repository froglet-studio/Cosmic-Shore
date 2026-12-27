"""A beach on an island a very long way from anywhere, with a barrel on it, and the barrel is the post office."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "goingyourway"
SEED = 5304
NAME = "You Take the Ones That Are Going Your Way"
DESCRIPTION = "The whaling ships used to be away for three years. They would stop here for water and tortoises, and somebody put up a barrel. If you were on your way out you put a letter in it. If you were on your way home you had a look through, and took any that were for somewhere near you, and when you got there you walked round and gave it to them yourself. That was all it was. There was no stamp, and nobody was in charge. Some of them took years. One captain went through it in 1813 to see which ships were about, and then he went and caught them. The whales are mostly left alone these days, but the barrel is still there. It is not the same one. People get off a boat and put in a postcard with an address on it, and look through all of the others, and somebody says, oh, that is only two streets from me. It works better than you would think. A woman in Germany had one brought to the door by a man who had cycled. The iguanas have never had any post, and they do not mind. The core is what is in the barrel. There is one in there for you, I should think. Somebody has to be going that way."
ORIGIN = {
    "maker": "somebody who was three years from home",
    "today": "if there is no postman then you are the postman",
    "needs": "a huge ball of letters and postcards that lie over each other every way, with writing and pictures on them, tied round twice with string and a bow, a barrel on a post with a little roof and a door in it, letters blowing out of it, boards of driftwood nailed up all round with the names of ships on them, a man in a sun hat who is reading other people's postcards, a woman with a bicycle, giant tortoises, black iguanas in a heap, a sea lion asleep on the bench, birds with blue feet doing a dance, cactus trees with trunks, a row of small volcanoes, a whaling ship with three masts, a rowing boat pulled up on the sand, shells, red crabs, and a flamingo with a letter",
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



FL = -690.0
GLYPH = {"A": "01110100011000111111100011000110001", "B": "11110100011000111110100011000111110", "C": "01110100011000010000100001000101110", "D": "11110100011000110001100011000111110", "F": "11111100001000011110100001000010000", "G": "01110100011000010111100011000101110", "H": "10001100011000111111100011000110001", "I": "01110001000010000100001000010001110", "K": "10001100101010011000101001001010001", "L": "10000100001000010000100001000011111", "M": "10001110111010110101100011000110001", "N": "10001110011010110011100011000110001", "P": "11110100011000111110100001000010000", "R": "11110100011000111110101001001010001", "S": "01111100001000001110000010000111110", "T": "11111001000010000100001000010000100", "V": "10001100011000110001100010101000100", "X": "10001100010101000100010101000110001", "Y": "10001100010101000100001000010000100", "Z": "11111000010001000100010001000011111", "0": "01110100011000110001100011000101110", "1": "00100011000010000100001000010001110", "2": "01110100010000100110010001000011111", "3": "11110000010000101110000010000111110", "4": "00010001100101010010111110001000010", "5": "11111100001111000001000011000101110", "6": "01110100001000011110100011000101110", "7": "11111000010001000100010000100001000", "8": "01110100011000101110100011000101110", "9": "01110100011000101111000010000101110", "E": "11111100001000011110100001000011111", "Q": "01110100011000110001101011001001101", "U": "10001100011000110001100011000101110", "J": "00111000100001000010000101001001100", "W": "10001100011000110101101011010101010", "O": "01110100011000110001100011000101110", "!": "00100001000010000100001000000000100"}


def write_(w, text, c, n, up, size, thick, t):
    """a line of letters made of upright and level strokes; c is its middle, size is one dot"""
    n = W.unit(n); s = W.unit(np.cross(n, up)); up = np.cross(s, n); wide = 6 * len(text) - 1
    for q, ch in enumerate(text):
        g = GLYPH[ch]
        for row in range(7):
            col = 0
            while col < 5:
                if g[row * 5 + col] == "0":
                    col += 1; continue
                e = col
                while e < 5 and g[row * 5 + e] == "1":
                    e += 1
                w.plate(c + s * size * (q * 6 + (col + e - 1) / 2 - (wide - 1) / 2) + up * size * (3 - row), n, s, (size * 0.86, thick, size * (e - col) * 0.95), t); col = e

FL = -590.0


def letters(w):
    """a ball of cards: three coats of them, each lying a little crooked, and big ones with a picture on the front"""
    r = np.random.default_rng(1813); n = 340
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n; q = math.sqrt(1 - y * y); a = 2.399963 * i; d = np.array([q * math.cos(a), y, q * math.sin(a)])
        if abs(d @ W.unit(np.array([0.30, 0.95, 0.05]))) < 0.035 or abs(d @ W.unit(np.array([0.95, -0.28, 0.1]))) < 0.035:
            continue
        s = W.unit(np.cross(d, W.unit(r.normal(size=3)))); nn = W.unit(d + 0.10 * r.normal(size=3)); s = W.unit(np.cross(nn, np.cross(s, nn))); u = np.cross(nn, s); lay = i % 3; c = d * (480 + 17 * lay); T = (W.BLUE, W.BLUE, W.BLUE, W.BLUE, W.BLUE, W.BLUE, GOLD, JADE)[int(r.integers(8))]; w.part = "letter in the heap"; w.plate(c, nn, s, (66, 9, 100), T); k = 9
        if i % 3 == 0:
            w.part = "flap of a letter"
            for e in (-1, 1):
                w.plate(c + nn * k + s * 22 * e + u * 12, nn, W.unit(s * e + u * 0.75), (5, 5, 50), RUBY if T != RUBY else GOLD)
        elif i % 3 == 1:
            w.part = "writing on a postcard"
            for z in range(3):
                w.plate(c + nn * k + s * 20 + u * (14 - 14 * z), nn, s, (5, 5, 38 - 8 * z), JADE if T != JADE else GOLD)
        else:
            w.part = "picture on a postcard"
            w.plate(c + nn * k - u * 16, nn, s, (15, 6, 82), JADE if T != JADE else GOLD); w.plate(c + nn * k + s * 20 + u * 12, nn, s, (17, 6, 17), GOLD if T != GOLD else RUBY); w.plate(c + nn * k - s * 18 + u * 4, nn, u, (20, 6, 22), RUBY if T != RUBY else W.BLUE)
    w.part = "string round the letters"
    for ax in (np.array([0.30, 0.95, 0.05]), np.array([0.95, -0.28, 0.1])):
        w.ring(0 * X, W.unit(ax), 528, 17, 17, 74, RUBY)
    w.part = "bow in the string"; c = W.unit(np.cross(W.unit(np.array([0.30, 0.95, 0.05])), W.unit(np.array([0.95, -0.28, 0.1])))); c = c if c[2] > 0 else -c; s = W.unit(np.cross(UP, c)); u = np.cross(c, s); p = c * 546; w.plate(p, c, s, (34, 26, 34), RUBY)
    for e in (-1, 1):
        w.rod([p + s * 14 * e, p + s * 92 * e + u * 52, p + s * 132 * e + u * 6, p + s * 84 * e - u * 28, p + s * 14 * e - u * 6], 20, 12, 38, RUBY, normal=c); w.rod([p - u * 12 + s * 8 * e, p + s * 46 * e - u * 84, p + s * 40 * e - u * 140], 18, 11, 44, RUBY, normal=c)


def office(w):
    c = np.array([-250.0, FL, 650.0]); f = W.unit(np.array([0.42, 0, 1.0])); s = np.cross(UP, f); w.part = "post under the barrel"; w.plate(c + UP * 42, f, UP, (28, 28, 86), RUBY); w.part = "barrel that is a post office"; m = c + UP * 152
    for i in range(16):
        a = math.tau * i / 16; v = s * math.cos(a) + UP * math.sin(a)
        for q in range(4):
            t = -0.75 + 0.5 * q; w.plate(m + v * (66 - 13 * t * t) + f * 38 * (q - 1.5), W.unit(v + f * 0.36 * t), f, (26, 9, 40), GOLD if i % 4 else JADE)
    for t in (-54, 54):
        w.ring(m + f * t, f, 70, 11, 8, 18, RUBY)
    w.part = "door in the barrel"; w.plate(m + f * 84, f, UP, (58, 9, 66), W.BLUE); w.plate(m + f * 91 + UP * 6, f, s, (9, 6, 36), RUBY); w.part = "little roof over it"
    for e in (-1, 1):
        w.plate(m + UP * 100 + s * 42 * e, W.unit(UP + s * 0.6 * e), f, (92, 11, 190), JADE)
    w.part = "letter blowing about"; r = np.random.default_rng(4)
    for i in range(24):
        p = m + UP * (30 + 17 * i) + s * (60 + 15 * i) * math.cos(0.7 * i) + X * 9 * i - f * 4 * i
        if np.linalg.norm(p) < 575 or np.linalg.norm(p) > 1080:
            continue
        w.plate(p, W.unit(r.normal(size=3)), W.unit(r.normal(size=3)), (24, 5, 36), W.BLUE if i % 3 else GOLD)
    w.part = "board with the name of a ship"; N = ("ROSE", "ESSEX", "HOPE", "ANNA", "SWAN", "OTTER", "JOHN", "MARY", "GULL")
    for i in range(9):
        a = math.pi / 2 + (0.62 + 0.25 * (i // 2)) * (1 if i % 2 else -1); o = -on_(a, 0, 1); h = np.cross(UP, o); b = on_(a, FL + 92 + 40 * (i % 3), 800); T = (RUBY, JADE, GOLD)[i % 3]; w.part = "board with the name of a ship"; tilt = W.unit(h + UP * 0.13 * (-1) ** i); w.plate(b, o, tilt, (54, 11, 168), W.BLUE); w.plate(b - UP * (46 + 20 * (i % 3)) - o * 12, o, UP, (14, 12, 92 + 40 * (i % 3)), RUBY); write_(w, N[i], b + o * 10, o, np.cross(o, tilt) * (1 if np.cross(o, tilt)[1] > 0 else -1), 5.6, 7, T)


def beach(w):
    r = np.random.default_rng(1793); w.part = "sand of the beach"
    for i in range(-10, 11):
        for j in range(-10, 11):
            x, z = 90.0 * i, 90.0 * j + 45 * (i % 2); R = math.hypot(x, z)
            if R > 880:
                continue
            sea = z < -260 + 70 * math.sin(0.006 * x); y = FL - 14 + 6 * math.sin(0.03 * x + 0.02 * z); w.part = "sea" if sea else "sand of the beach"; w.plate(np.array([x, y - (12 if sea else 0), z]), W.unit(np.array([0.05 * r.normal(), 1, -0.22 * math.cos(0.03 * z) if sea else 0.03])), X, (89, 16, 88), (JADE if (i + 2 * j) % 3 else W.BLUE) if sea else (W.BLUE if (3 * i + j) % 8 else GOLD))
    w.part = "small volcano"
    for a, R, h in ((3.4, 900, 170), (3.85, 930, 250), (5.6, 930, 230), (6.05, 900, 150), (4.7, 960, 120)):
        b = on_(a, FL, R)
        for q in range(4):
            k = (h * 0.95 - h * 0.19 * q); w.ring(b + UP * (h / 4 * (q + 0.5)), W.unit(UP), k * 0.72, h / 4 * 0.95, 26, max(8, int(k * 0.72 * 6.28 / 70)), RUBY if q % 2 else W.BLUE)
        w.plate(b + UP * h, UP, X, (h * 0.42, 12, h * 0.42), GOLD)
    w.part = "cactus tree"
    for i, (x, z) in enumerate(((610.0, 420.0), (-640.0, 400.0), (720.0, 120.0), (-740.0, 60.0), (560.0, -60.0))):
        b = np.array([x, FL, z]); w.rod([b, b + UP * 90 + X * 7, b + UP * 190], 36, 36, 46, RUBY, normal=Z)
        for k in range(9):
            a = 2.4 * k; v = W.unit(on_(a, 0.7, 0.8)); p = b + UP * 200 + v * (34 + 34 * (k // 3)); w.plate(p, W.unit(np.cross(v, UP) + 0.3 * r.normal(size=3)), v, (44, 14, 58), JADE)


def animals(w):
    w.part = "giant tortoise"
    for x, z, a, k in ((330.0, 700.0, 2.7, 1.0), (450.0, 560.0, 2.2, 0.85), (-470.0, 560.0, 0.2, 0.9)):
        c = np.array([x, FL + 2, z]); f = on_(a, 0, 1); s = np.cross(UP, f)
        for q in range(4):
            R = (70, 60, 42, 20)[q] * k
            w.ring(c + UP * (30 + 20 * q) * k, UP, R, 20 * k, 18 * k, (12, 11, 9, 6)[q], JADE if q % 2 else RUBY)
        w.plate(c + UP * 104 * k, UP, f, (30 * k, 13 * k, 30 * k), RUBY); w.rod([c + f * 66 * k + UP * 36 * k, c + f * 104 * k + UP * 62 * k, c + f * 114 * k + UP * 100 * k], 20 * k, 20 * k, 30 * k, GOLD, normal=s); w.plate(c + f * 130 * k + UP * 112 * k, UP, f, (24 * k, 22 * k, 38 * k), GOLD)
        for e in (-1, 1):
            for v in (-1, 1):
                w.plate(c + f * 40 * v * k + s * 52 * e * k + UP * 10 * k, UP, f, (30 * k, 26 * k, 34 * k), GOLD)
    w.part = "iguana in a heap"; r = np.random.default_rng(6)
    for i in range(9):
        c = np.array([60.0 + 46 * (i % 4) - 20 * (i // 4), FL + 8 + 25 * (i // 4), 770.0 + 9 * (i % 3) - 24 * (i // 4)]); f = on_(math.pi / 2 + 0.5 * r.normal(), 0, 1); s = np.cross(UP, f); w.plate(c + UP * 6, UP, f, (25, 17, 52), W.BLUE); w.plate(c + f * 38 + UP * 12, UP, f, (18, 16, 24), W.BLUE); w.plate(c - f * 52 + UP * 2, UP, f, (9, 8, 52), W.BLUE)
        for q in range(4):
            w.plate(c + f * (26 - 17 * q) + UP * 21, s, UP, (8, 4, 13), JADE)
    w.part = "bench"; c = np.array([-110.0, FL, 810.0]); w.plate(c + UP * 34, UP, X, (44, 9, 170), GOLD)
    for x in (-66, 66):
        w.plate(c + X * x + UP * 14, X, UP, (38, 10, 28), GOLD)
    w.part = "sea lion asleep on the bench"
    for q in range(5):
        k = (24, 40, 46, 38, 22)[q]; w.plate(c + np.array([72.0 - 34 * q, 40 + k / 2, 0]), X, UP, (k, 33, k), RUBY)
    w.plate(c + np.array([96.0, 52, 0]), UP, X, (24, 22, 26), RUBY); w.plate(c + np.array([20.0, 46, 28]), W.unit(Z + UP), X, (32, 7, 18), RUBY); w.plate(c + np.array([-92.0, 48, 0]), UP, X, (34, 7, 24), RUBY)
    w.part = "bird with blue feet, dancing"
    for x, z, a in ((190.0, 620.0, 2.6), (90.0, 590.0, 0.4)):
        c = np.array([x, FL, z]); f = on_(a, 0, 1); s = np.cross(UP, f); w.plate(c + UP * 62, s, W.unit(UP + f * 0.6), (36, 30, 62), W.BLUE); w.plate(c + UP * 102 + f * 26, s, W.unit(UP + f * 0.3), (21, 21, 26), W.BLUE); w.plate(c + UP * 122 + f * 42, s, W.unit(f + UP), (9, 9, 32), GOLD); w.plate(c + UP * 44 - f * 34, s, W.unit(-f + UP * 0.7), (16, 8, 38), RUBY)
        for e in (-1, 1):
            w.plate(c + s * 30 * e + UP * 78 - f * 12, W.unit(s * e + f * 0.3), W.unit(UP + s * 0.6 * e - f * 0.4), (22, 6, 62), GOLD); w.plate(c + s * 11 * e + UP * (20 + 9 * e), s, UP, (6, 6, 30), JADE); w.plate(c + s * 13 * e + UP * (5 + 13 * (e + 1) * 0.6) + f * 8, UP, f, (24, 6, 32), JADE)
    w.part = "red crab"
    for i in range(8):
        a = math.pi / 2 + 0.17 * (i - 3.5); c = on_(a, FL + 9, 640 + 26 * (i % 3)); w.plate(c, UP, on_(a + 1.57, 0, 1), (17, 11, 25), RUBY)
        for e in (-1, 1):
            w.plate(c + on_(a + 1.57, 4, 20 * e) + on_(a, 0, 10), UP, on_(a, 0, 1), (9, 7, 15), GOLD)
    w.part = "flamingo with a letter"; c = np.array([-390.0, FL, 480.0]); f = X; w.plate(c + UP * 66, Z, UP, (6, 6, 128), RUBY); w.plate(c + UP * 150, UP, X, (38, 40, 70), RUBY); w.rod([c + np.array([30.0, 162, 0]), c + np.array([60.0, 196, 0]), c + np.array([40.0, 236, 0]), c + np.array([64.0, 266, 0])], 13, 13, 34, RUBY, normal=Z); w.plate(c + np.array([84.0, 260, 0]), Z, W.unit(X - UP * 0.5), (14, 13, 34), GOLD); w.plate(c + np.array([104.0, 236, 0]), Z, X, (30, 5, 44), W.BLUE)


def people(w):
    w.part = "man reading other people's postcards"; c = np.array([-120.0, FL + 2, 640.0]); f = W.unit(np.array([-0.2, 0, 1.0])); man(w, c, f, JADE, 0.90, GOLD, ((0.7, 0.9), (0.7, 0.9)), RUBY); w.ring(c + UP * 162, UP, 30, 7, 22, 10, GOLD); w.plate(c + UP * 172, UP, X, (34, 14, 34), GOLD); w.plate(c + UP * 126 + f * 58, W.unit(f + UP * 0.6), X, (34, 5, 48), W.BLUE)
    w.part = "woman with a bicycle"; c = np.array([480.0, FL + 2, 330.0]); man(w, c, W.unit(np.array([-0.7, 0, 0.7])), RUBY, 0.88, GOLD, ((0.6, 0.3), (0.6, 0.3)), JADE); b = c + np.array([-60.0, 0, 90.0]); g = W.unit(np.array([-0.75, 0, 0.66])); s = np.cross(UP, g)
    for x in (-48, 48):
        w.ring(b + g * x + UP * 34, s, 32, 7, 7, 14, W.BLUE)
    w.rod([b - g * 48 + UP * 34, b - g * 14 + UP * 74, b + g * 34 + UP * 74, b + g * 48 + UP * 34], 7, 7, 40, GOLD, normal=s); w.rod([b - g * 14 + UP * 74, b + UP * 34, b + g * 34 + UP * 74], 7, 7, 36, GOLD, normal=s); w.plate(b - g * 16 + UP * 88, UP, g, (16, 8, 28), RUBY); w.plate(b + g * 36 + UP * 92, UP, s, (7, 7, 50), RUBY)
    w.part = "rowing boat on the sand"; c = np.array([330.0, FL + 16, 470.0]); g = W.unit(np.array([0.9, 0, -0.45])); s = np.cross(UP, g)
    for e in (-1, 1):
        for q in range(2):
            w.rod([c - g * 96 + s * 20 * e + UP * (12 + 20 * q), c + s * (38 + 9 * q) * e + UP * (4 + 20 * q), c + g * 106 + s * 5 * e + UP * (18 + 20 * q)], 18, 8, 52, JADE if q else W.BLUE, normal=W.unit(s * e + UP * 0.3))
    for x in (-40, 20):
        w.plate(c + g * x + UP * 20, UP, s, (22, 7, 70), GOLD)
    w.part = "whaling ship"; c = np.array([0.0, FL + 40, -800.0])
    for q in range(9):
        t = -1 + 2 * (q + 0.5) / 9
        for e in (-1, 1):
            w.plate(c + X * 200 * t + Z * 40 * math.sqrt(1 - 0.75 * t * t) * e + UP * 18 * t * t, W.unit(Z * e - UP * 0.2), X, (76, 11, 43), RUBY if q % 2 else W.BLUE)
        w.plate(c + X * 200 * t + UP * (30 + 18 * t * t), UP, X, (62, 9, 43), GOLD)
    for x in (-130, 0, 130):
        w.plate(c + X * x + UP * 210, X, UP, (11, 11, 350), RUBY)
        for q in range(3):
            w.plate(c + X * x + UP * (120 + 92 * q) + Z * 16, W.unit(Z + UP * 0.15), X, (76, 6, 112 - 20 * q), W.BLUE)


def build(w):
    letters(w)
    office(w)
    people(w)
    animals(w)
    beach(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "letter in the heap", "flap of a letter", "writing on a postcard", "picture on a postcard", "string round the letters", "bow in the string", "post under the barrel", "barrel that is a post office", "door in the barrel", "little roof over it", "letter blowing about", "board with the name of a ship", "sand of the beach", "sea", "small volcano", "cactus tree", "giant tortoise", "iguana in a heap", "bench", "sea lion asleep on the bench", "bird with blue feet, dancing", "red crab", "flamingo with a letter", "man reading other people\'s postcards", "woman with a bicycle", "rowing boat on the sand", "whaling ship")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Icecreamvan", "membrane": "Treasuremap", "cytoplasm": ("Envelope", "streams"), "sky": "Oasis"}
FLORA = [
    {"species": "PricklyPear", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Saguaro", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Lotus", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "SeaGrapes", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Amblyrhynchus", "element": "Mass", "count": 2},
    {"species": "Albatross", "element": "Time", "count": 3},
    {"species": "Pagurus", "element": "Charge", "count": 4},
    {"species": "Jacana", "element": "Space", "count": 3},
]
HIVES = []
