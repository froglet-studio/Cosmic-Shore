"""Over the water at Tacoma, near Seattle, on a Thursday morning in November 1940."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, angle, line

KEY = "bridgewasdancing"
SEED = 5289
NAME = "The Bridge Was Dancing and There Was a Dog on It"
DESCRIPTION = "It had been open for four months. It was the third longest bridge in the world and it was very thin, because that was cheaper, and it looked nice. It had always moved about a bit. People drove a long way to go on it, because you could be behind a car and it would go down in front of you and disappear, and then come up again. That morning the wind was not even very strong. It just happened to be the right wind. The road began to twist, one side up and the other side down, and then the other way, in time, higher than a house, and it did not stop. A man had been driving over with a dog in the back. He got out and he crawled five hundred yards, holding on to the kerb, and his hands bled. The dog would not come. A professor who had been filming it walked out along the yellow line in the middle, because the line was the only part that was keeping still, with a pipe, to get the dog. It bit him. So he had to walk back. It went into the water at two minutes past eleven. Every bridge since then has been blown at in a tunnel first, as a model. The core is the wind. It was not trying to do anything."
ORIGIN = {
    "maker": "a wind that was exactly the wrong speed",
    "today": "if it is dancing then do not go on it",
    "needs": "a great ball of wind with long curls going round it and coming off, a very thin road that goes all the way round it on cables and twists over, one edge up and then the other edge up, with a yellow line down the middle that stays level, lamp posts leaning every way, four tall steel towers with crosses in them, two thick cables that hang from one tower to the next and hundreds of thin ones that hold up the road, one car sideways on it with a dog looking out of the back window, a man on hands and knees at the kerb, a man with a pipe walking along the yellow line, a man on the bank with a film camera on three legs, lumps of road falling, waves, and a man at a gate who has a sign that says closed",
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

FL, DECK, RR = -560.0, -190.0, 790.0


def roll(a):
    return 0.62 * math.sin(4 * a - 0.9)


def deck(a, x=0.0, h=0.0):
    """a point on the road: x across it (out is plus), h above it, at angle a round the core"""
    q = roll(a); y = DECK + 26 * math.sin(2 * a + 1.0); return on_(a, y + x * math.sin(q) + h * math.cos(q), RR + x * math.cos(q) - h * math.sin(q))


def wind(w):
    r = np.random.default_rng(42); w.part = "ball of wind"; coat(w, lambda x, y, d: JADE if math.sin(7 * y + 2.6 * math.sin(math.atan2(d[0], d[2]) * 2 + 3 * y)) > 0.45 else W.BLUE, 900, 482, size=(38, 13, 82)); w.part = "curl of wind"
    for i in range(17):
        y = -0.85 + 1.7 * (i + 0.5) / 17; a0 = 2.39996 * i; Q = []; n = 22; T = (W.BLUE, JADE, W.BLUE, RUBY)[i % 4]
        for q in range(n):
            t = q / (n - 1); R = 516 + 150 * max(0.0, t - 0.55) ** 1.3 * 2; yy = y + 0.14 * math.sin(5 * t + i); h = math.sqrt(max(0.05, 1 - yy * yy)); a = a0 + 2.5 * t; Q.append(np.array([h * math.cos(a), yy, h * math.sin(a)]) * R)
        if any(p[2] > 640 for p in Q):
            Q = [p for p in Q if p[2] <= 640]
        E, D = Q[-1], W.unit(Q[-1] - Q[-2]); N = W.unit(E); V = W.unit(np.cross(D, np.cross(N, D)))
        for q in range(1, 13):
            g = 0.50 * q; e = 46 * (1 - q / 17); Q.append(E + V * 46 + (D * math.sin(g) - V * math.cos(g)) * e)
        w.rod(Q, 21, 13, 40, T, normal=UP)


def bridge(w):
    r = np.random.default_rng(1940); n = 150; w.part = "very thin road"
    for i in range(n):
        a, b = math.tau * i / n, math.tau * (i + 1) / n; m = (a + b) / 2; t = W.unit(deck(b) - deck(a)); s = W.unit(deck(m, 30) - deck(m, -30)); u = W.unit(np.cross(t, s)); u = u if u[1] > 0 else -u; L = float(np.linalg.norm(deck(b) - deck(a))) * 0.96
        if abs(m - 5.62) < 0.10:
            continue
        w.part = "very thin road"
        for x in (-38, 38):
            w.plate(deck(m, x), u, t, (62, 11, L), W.BLUE)
        w.part = "side of the road"
        for e in (-1, 1):
            w.plate(deck(m, 75 * e, 4), s, t, (30, 9, L), RUBY)
        w.part = "yellow line"
        w.plate(deck(m, 0, 2), u, t, (9, 15, L * 0.62), GOLD)
        if i % 10 == 4:
            w.part = "lamp post"
            for e in (-1, 1):
                w.plate(deck(m, 62 * e, 56), s, u, (7, 7, 96), JADE); w.plate(deck(m, 48 * e, 104), u, s, (9, 8, 30), GOLD)
    A = [0.55, math.pi - 0.55, math.pi + 0.95, math.tau - 0.95]
    for a in A:
        o, t = on_(a, 0, 1), on_(a + 1.5708, 0, 1); w.part = "steel tower"
        for e in (-1, 1):
            for q in range(13):
                y = FL + 34 + 66 * q; p = on_(a, y, RR + e * 102)
                if np.linalg.norm(p) > 1080:
                    continue
                w.plate(p, o, UP, (36 - q, 30, 64), W.BLUE if q % 4 else GOLD)
        for q in range(4):
            y = FL + 440 + 110 * q
            if q == 0 or math.hypot(y, RR + 80) > 1080:
                continue
            for e in (-1, 1):
                w.plate(on_(a, y, RR) - t * 6 * e, t, W.unit(o * 172 + UP * 92 * e), (13, 11, 184), JADE)
    for i in range(4):
        a, b = A[i], A[(i + 1) % 4] + (math.tau if i == 3 else 0)
        for e in (-1, 1):
            f = lambda z: on_(a + (b - a) * z, 190 - 310 * 4 * z * (1 - z) * (0.75 + 0.25 * min(1.6, b - a) / 1.6), RR + e * 92); m = max(10, int((b - a) * RR / 46)); w.part = "thick cable"
            for q in range(m):
                P, Q = f(q / m), f((q + 1) / m); w.plate((P + Q) / 2, W.unit(np.cross(Q - P, np.cross(UP, Q - P))), W.unit(Q - P), (15, 15, float(np.linalg.norm(Q - P)) * 0.98), RUBY)
            w.part = "thin cable"
            for q in range(1, m, 1):
                P = f(q / m); g = a + (b - a) * q / m; Q = deck(g, 74 * e, 20); L = float(np.linalg.norm(P - Q))
                if P[1] < Q[1] + 14 or abs((g % math.tau) - 5.62) < 0.12:
                    continue
                w.rod([P - UP * 8, Q], 5, 5, 58, GOLD if q % 2 else JADE, normal=on_(g, 0, 1))


def water(w):
    r = np.random.default_rng(7); w.part = "wave"
    for i in range(-10, 11):
        for j in range(-10, 11):
            x, z = 90.0 * i, 90.0 * j + 45 * (i % 2)
            if x * x + z * z < 890 ** 2:
                h = 15 * math.sin(0.021 * x + 0.012 * z) + 9 * math.sin(0.035 * z); w.plate(np.array([x, FL - 20 + h, z]), W.unit(np.array([-0.30 * math.cos(0.021 * x + 0.012 * z), 1, -0.28 * math.cos(0.035 * z)])), Z, (87, 17, 87), JADE if h > 17 else W.BLUE)
    w.part = "lump of road falling"; c = on_(5.62, 0, RR)
    for i in range(16):
        w.plate(c + np.array([r.uniform(-60, 60), r.uniform(-500, -240), r.uniform(-60, 60)]), W.unit(r.normal(size=3)), W.unit(r.normal(size=3)), (52, 11, 40), (W.BLUE, RUBY, W.BLUE, GOLD)[i % 4])
    w.part = "splash"
    for i in range(12):
        a = math.tau * i / 12; w.plate(c + UP * (FL + 38) + on_(a, 0, 78), W.unit(on_(a, 0.5, 1)), W.unit(UP + on_(a, 0, 0.5)), (24, 9, 74), W.BLUE if i % 2 else JADE)


def frame(a):
    t = on_(a + 1.5708, 0, 1); s = W.unit(deck(a, 30) - deck(a, -30)); u = W.unit(np.cross(t, s)); u = u if u[1] > 0 else -u; return s, u, W.unit(np.cross(s, u))


def folk(w):
    a = 1.30; s, u, t = frame(a); c = deck(a, 4, 12); f = W.unit(t * 0.85 + s * 0.5); g = np.cross(u, f); w.part = "car sideways on the road"
    w.plate(c + u * 26, u, f, (62, 26, 150), RUBY); w.plate(c + u * 78 - f * 8, u, f, (52, 8, 84), RUBY); w.plate(c + u * 34 + f * 78, f, g, (24, 9, 58), GOLD)
    for e in (-1, 1):
        for x in (-50, 48):
            w.ring(c + f * x + g * 39 * e + u * 13, g, 16, 10, 10, 8, JADE)
        for x in (-44, -4, 32):
            w.plate(c + f * x + g * 24 * e + u * 57, g, u, (6, 6, 34), RUBY)
    w.part = "dog looking out of the back"; d = c - f * 56 + u * 60; w.plate(d, f, u, (26, 20, 30), GOLD); w.plate(d + u * 25 - f * 6, f, g, (24, 23, 27), GOLD); w.plate(d + u * 20 - f * 26, f, g, (13, 20, 14), W.BLUE); w.plate(d + u * 26 - f * 38, f, g, (8, 6, 9), RUBY)
    for e in (-1, 1):
        w.plate(d + u * 24 + g * 18 * e, g, u, (14, 7, 24), JADE); w.plate(d + u * 32 - f * 19 + g * 7 * e, f, u, (6, 5, 7), JADE)
    a = 1.92; s, u, t = frame(a); c = deck(a, 0, 12); w.part = "man with a pipe on the yellow line"; man(w, c, -t, JADE, 0.86, GOLD, ((0.25, 0.75), (0.1, 0.1)), W.BLUE); w.plate(c + UP * 186, UP, t, (52, 8, 52), RUBY); w.plate(c + UP * 200, UP, t, (32, 24, 32), RUBY); w.rod([c + UP * 154 - t * 22, c + UP * 148 - t * 46], 6, 6, 20, RUBY, normal=UP); w.ring(c + UP * 156 - t * 49, UP, 7, 14, 5, 7, RUBY)
    a = 0.94; s, u, t = frame(a); c = deck(a, 46, 12); f = -t; w.part = "man on hands and knees"; w.plate(c + u * 40, u, f, (34, 24, 74), W.BLUE); w.plate(c + u * 50 + f * 52, f, u, (26, 25, 27), GOLD)
    for e in (-1, 1):
        w.rod([c + u * 32 + f * 30 + s * 14 * e, c + f * 38 + s * 15 * e + u * 4], 11, 11, 30, GOLD, normal=f); w.rod([c + u * 30 - f * 30 + s * 11 * e, c - f * 28 + s * 11 * e + u * 8, c - f * 66 + s * 11 * e + u * 7], 14, 14, 30, RUBY, normal=s)
    c = np.array([-330.0, FL + 40, 690.0]); w.part = "bank"
    for x0 in (-330.0, 330.0):
        for i in range(4):
            for j in range(3):
                w.plate(np.array([x0 + 72 * (i - 1.5), FL + 26, 640 + 70.0 * j]), UP, Z, (69, 34, 67), GOLD if (i + j) % 3 else W.BLUE)
    w.part = "man with a film camera"; f = W.unit(np.array([0.5, 0.0, -0.8])); man(w, c - f * 40, f, RUBY, 0.72, GOLD, ((0.6, 0.35), (0.6, 0.3)), JADE); k = c + f * 52 + UP * 128; w.plate(k, np.cross(UP, f), f, (40, 24, 56), W.BLUE); w.ring(k + f * 40, f, 10, 22, 7, 8, JADE)
    for x in (-16, 18):
        w.ring(k + UP * 38 + f * x, np.cross(UP, f), 14, 13, 8, 9, GOLD)
    for q in range(3):
        g = math.tau * q / 3; w.rod([k - UP * 22, k - UP * 124 + on_(g, 0, 44)], 7, 7, 44, GOLD, normal=on_(g + 1.5708, 0, 1))
    w.part = "man at a gate"; c = np.array([330.0, FL + 44, 700.0]); man(w, c + X * 74, W.unit(np.array([-0.3, 0, 1.0])), JADE, 0.74, GOLD, ((0.3, 0.9), (0.2, -0.6)), RUBY); w.part = "gate"; w.plate(c - X * 70 + UP * 44, Z, UP, (12, 12, 88), RUBY); w.plate(c - X * 14 + UP * 66, Z, X, (13, 11, 150), RUBY); w.part = "sign that says closed"; w.plate(c - X * 16 + UP * 104 + Z * 6, Z, X, (46, 9, 156), W.BLUE); write_(w, "CLOSED", c - X * 16 + UP * 104 + Z * 14, Z, UP, 4.4, 6, GOLD)


def build(w):
    wind(w)
    folk(w)
    bridge(w)
    water(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "ball of wind", "curl of wind", "very thin road", "side of the road", "yellow line", "lamp post", "steel tower", "thick cable", "thin cable", "wave", "lump of road falling", "splash", "car sideways on the road", "dog looking out of the back", "man with a pipe on the yellow line", "man on hands and knees", "bank", "man with a film camera", "man at a gate", "gate", "sign that says closed")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Windings", "membrane": "Nobodysneeze", "cytoplasm": ("Feather", "streams"), "sky": "Weleftonmonday"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Octopus", "element": "Mass", "count": 4},
    {"species": "Gull", "element": "Time", "count": 4},
    {"species": "Osprey", "element": "Charge", "count": 4},
    {"species": "Seal", "element": "Space", "count": 4},
]
HIVES = []
