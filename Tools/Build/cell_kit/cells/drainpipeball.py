"""The inside of a drainpipe at the end of a garden, about four feet down, on the first of August."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "drainpipeball"
SEED = 5398
NAME = "They Can Hear It but They Cannot Get It"
DESCRIPTION = "It went over the greenhouse, and it bounced on the coal bunker, and it went straight down the pipe, and nobody could do that again if they tried all summer. They have been trying. It is the only ball. They can hear it when they shout, because it hums. She has got the longest arm, and it is this much too short. He has gone and got a coat hanger. The little one has let down a sausage on a string, and nobody has asked why, and a frog is thinking about it. There are things in here from other summers. There is a marble, and a soldier with a parachute, and a shuttlecock, and a tooth brush, and a ball from before the war with moss on it. The core is the ball. It is quite dry in here, and it is out of the sun, and a snail has been very kind. It has not told them that it would come out at the other end if somebody ran the bath."
ORIGIN = {
    "maker": "one very good shot",
    "today": "nearly",
    "needs": "a tennis ball with its white seam and its fur, the inside of an old pipe with a joint in it and iron bolts, three children looking in with their chins on the edge, a hand that does not reach, a coat hanger pulled out straight, a sausage on a string, a frog thinking about it, a snail, a marble, a soldier with a parachute, a shuttlecock, a tooth brush, an older ball with moss on it, moss, small ferns, a trickle along the bottom, a cobweb with a spider, a dandelion that has come in through a crack, a worm, a beetle, a lolly stick, and the sky",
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
def ball_of_felt(w):
    """The seam of a tennis ball is one line that goes round twice."""
    S = []
    for q in range(400):
        t = math.tau * q / 400; a = 0.44; x = (1 - a) * math.cos(t) + a * math.cos(3 * t); y = (1 - a) * math.sin(t) - a * math.sin(3 * t); z = 2 * math.sqrt(a * (1 - a)) * math.sin(2 * t); S.append(W.unit(np.array([x, y, z])))
    turn = W.unit(np.array([0.3, 0.2, 1.0])); s = W.unit(np.cross(UP, turn)); u = np.cross(turn, s); S = [p[0] * s + p[1] * u + p[2] * turn for p in S]; A = np.array(S); w.part = "seam of the ball"; n = 104
    for q in range(n):
        p = S[int(400 * q / n)]; g = W.unit(S[int(400 * (q + 1) / n) % 400] - S[int(400 * (q - 1) / n)]); w.plate(p * 500, p, g, (52, 18, 500 * np.linalg.norm(S[int(400 * (q + 1) / n) % 400] - S[int(400 * q / n)]) - 3), W.BLUE)
    w.part = "fur of the ball"; N = 620
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)])
        if np.min(np.linalg.norm(A - d, axis=1)) < 0.115:
            continue
        g, _ = W.tangent_pair(d); g = W.unit(g * math.cos(i * 1.7) + np.cross(d, g) * math.sin(i * 1.7)); w.plate(d * 497, W.unit(d + g * 0.25), g, (40, 14, 66), GOLD)


def pipe(w):
    """Clay in rings, a joint with bolts, and a mouth that has the sky in it."""
    for k in range(12):
        z = 730.0 - 74 * k; joint = k in (3, 4); r = 905.0 if k == 0 else 900.0 if joint else 940.0; n = 44
        if math.hypot(r + 25, z + 37) > 1172:
            r = math.sqrt(1165 ** 2 - (abs(z) + 40) ** 2) - 26
        for q in range(n):
            b = math.tau * (q + 0.5 * (k % 2)) / n; o = np.array([math.cos(b), math.sin(b), 0]); crack = k == 6 and q in (5, 6)
            if crack:
                continue
            w.part = "joint in the pipe" if joint else "pipe"; w.plate(o * r + Z * z, o, Z, (math.tau * r / n - 7, 24, 66), (RUBY if q % 2 else W.BLUE) if joint else JADE if (math.sin(3 * b + 0.9) > 0.35 + 0.05 * k or (k % 3 == 2 and q % 4 == 0)) else W.BLUE)
        if k == 3:
            w.part = "iron bolt"
            for q in range(11):
                b = math.tau * (q + 0.5) / 11; o = np.array([math.cos(b), math.sin(b), 0]); w.ring(o * (r - 34) + Z * (z - 37), o, 30, 24, 17, 6, GOLD); w.plate(o * (r - 48) + Z * (z - 37), o, Z, (22, 14, 22), W.BLUE)
    w.part = "edge of the pipe"
    for q in range(40):
        b = math.tau * q / 40; o = np.array([math.cos(b), math.sin(b), 0]); w.plate(o * 915 - Z * 170, Z, o, (128, 44, 100), RUBY)


class Larger:
    """Lays what it is given k times as large, away from one point."""

    def __init__(self, w, c, k):
        self.w = w; self.c = c; self.k = k; self.part = ""

    def put(self, p):
        self.w.part = self.part; return self.c + (np.asarray(p, float) - self.c) * self.k

    def plate(self, p, n, a, size, T):
        self.w.plate(self.put(p), n, a, tuple(self.k * np.array(size, float)), T)

    def ring(self, p, a, r, wide, thick, n, T):
        self.w.ring(self.put(p), a, r * self.k, wide * self.k, thick * self.k, n, T)

    def rod(self, P, a, b, step, T, normal=None):
        self.w.rod([self.put(p) for p in P], a * self.k, b * self.k, step * self.k, T, normal=normal)


def child(w, a, hair, T, kind):
    """A head looking in round the ball, the right way up, with fingers on the edge."""
    o = np.array([math.cos(a), math.sin(a), 0]); c = o * 750 - Z * 110; f = W.unit(Z * 1.0 - o * 0.25); u = W.unit(UP * 0.8 + o * 0.6); u = W.unit(u - f * (u @ f)); s = np.cross(u, f); real = w; w = Larger(real, c, 1.42); w.part = "face of a child"
    for i in range(70):
        v = 1 - 2 * (i + 0.5) / 70; m = math.sqrt(1 - v * v); b = 2.399963 * i; d = s * m * math.cos(b) + u * v + f * m * math.sin(b)
        if d @ f > -0.25:
            w.plate(c + d * 122, d, W.unit(np.cross(d, u) + 0.01 * s), (43, 12, 43), W.BLUE)
    w.part = "eye of a child"
    for e in (-1, 1):
        p = c + f * 126 + s * 44 * e + u * 20; w.ring(p, f, 27, 10, 14, 12, W.BLUE); w.plate(p + f * 12 - W.unit(o) * 5, f, u, (22, 10, 26), RUBY); w.plate(p + f * 6 + u * 44, f, W.unit(s + u * 0.25 * e), (10, 11, 44), hair)
    w.part = "nose of a child"; w.plate(c + f * 140 - u * 14, f, u, (17, 13, 24), T); w.part = "mouth of a child"
    if kind == 0:
        w.ring(c + f * 122 - u * 58, f, 22, 9, 12, 10, RUBY)
    else:
        for q in range(5):
            t = q / 2 - 1; w.plate(c + f * (122 - 6 * t * t) + s * 40 * t - u * (64 - 14 * t * t * (1 if kind == 1 else -1)), f, W.unit(s + u * 0.6 * t * (1 if kind == 1 else -1)), (11, 11, 21), RUBY)
    w.part = "freckle"
    for e in (-1, 1):
        for q in range(3):
            w.plate(c + f * 121 + s * (60 + 13 * (q % 2)) * e - u * (16 + 12 * q), f, u, (7, 7, 7), GOLD)
    w.part = "hair of a child"
    for i in range(46):
        b = math.tau * i / 23; h = 0.42 + 0.42 * (i // 23); d = W.unit(s * math.cos(b) * math.cos(h) + f * math.sin(b) * math.cos(h) + u * math.sin(h) * 1.15)
        w.plate(c + d * 138, d, W.unit(u - d * (u @ d)), (34, 15, 62), hair)
    if kind == 1:
        for e in (-1, 1):
            w.rod([c + s * 128 * e + u * 20, c + s * 172 * e - u * 40, c + s * 176 * e - u * 120], 40, 34, 34, hair, normal=f)
    if kind == 2:
        w.ring(c + u * 118, u, 104, 22, 34, 18, T); w.plate(c + u * 122 + f * 134, u, s, (76, 13, 120), T)
    w = real; w.part = "fingers on the edge"
    for e in (-1, 1):
        for q in range(4):
            p = o * 800 + s * (250 * e + 34 * (q - 1.5)) - o * 30 - Z * 92
            if math.hypot(p[0], p[1]) > 600:
                w.plate(p, Z, o, (28, 34, 86), W.BLUE)


def reaching(w):
    w.part = "arm that does not reach"; P = [np.array([830.0, 250.0, 60.0]), np.array([770.0, 90.0, 250.0]), np.array([640.0, -20.0, 420.0])]; w.rod(P, 74, 64, 52, JADE, normal=W.unit(X), taper=lambda t: 1.1 - 0.35 * t); w.part = "hand that does not reach"; c = P[-1]; g = W.unit(np.array([-0.62, -0.10, 0.28])); s = W.unit(np.cross(Z, g)); f = np.cross(g, s); w.plate(c + g * 34, f, g, (70, 24, 60), W.BLUE)
    for q in range(4):
        b = c + g * 66 + s * (25.5 - 17 * q); h = W.unit(g + s * (0.16 - 0.11 * q)); w.rod([b, b + h * (72 + 9 * (q in (1, 2)))], 14, 16, 36, W.BLUE, normal=f)
    w.rod([c + g * 20 - s * 38, c + g * 52 - s * 78], 16, 17, 40, W.BLUE, normal=f)
    w.part = "coat hanger"; w.rod([np.array([-800.0, 330.0, 110.0]), np.array([-690.0, 280.0, 330.0]), np.array([-560.0, 300.0, 500.0]), np.array([-440.0, 330.0, 590.0])], 17, 17, 62, RUBY, normal=UP); c = np.array([-440.0, 285.0, 600.0])
    for q in range(9):
        b = 1.55 - 3.7 * q / 8; w.plate(c + np.array([math.cos(b), math.sin(b), 0]) * 48, Z, np.array([-math.sin(b), math.cos(b), 0]), (16, 16, 23), RUBY)
    w.part = "string"; a = np.array([-235.0, 830.0, 140.0]); b = np.array([-300.0, -180.0, 720.0]); a2 = np.array([-300.0, 650.0, 700.0]); w.rod([a, a2, b + UP * 90], 8, 8, 52, W.BLUE, normal=X); w.part = "sausage"; w.rod([b + UP * 74 - X * 44, b + X * 0, b - UP * 78 + X * -34], 54, 50, 34, GOLD, normal=Z); w.part = "string"; w.ring(b + UP * 20, UP, 40, 10, 9, 12, W.BLUE)


def on_the_floor(w, p, up=0.0):
    """A place on the bottom of the pipe: x, z to a point and its normal."""
    y = -math.sqrt(max(1.0, (902 if p[1] < 540 else 800) ** 2 - p[0] ** 2)); n = W.unit(np.array([-p[0], -y, 0])); return np.array([p[0], y, p[1]]) + n * up, n


def lost_things(w):
    w.part = "frog thinking about it"; c, n = on_the_floor(w, (-250.0, 640.0), 70); orb(w, c, np.array([74, 52, 64]), 40, JADE, 13); orb(w, c + np.array([14.0, 48, 30]), np.array([54, 34, 46]), 24, JADE, 12)
    for e in (-1, 1):
        w.ring(c + np.array([14.0 + 32 * e, 84, 44]), Z, 17, 9, 14, 9, GOLD); w.plate(c + np.array([14.0 + 32 * e, 84, 52]), Z, X, (9, 7, 16), RUBY); w.rod([c + X * 60 * e, c + np.array([112.0 * e, 14, 10]), c + np.array([98.0 * e, -46, 44])], 24, 24, 40, JADE, normal=Z)
    w.part = "older ball"; c, n = on_the_floor(w, (330.0, 600.0), 96); orb(w, c, 92, 74, W.BLUE, 14); w.part = "moss"
    for q in range(16):
        b = 2.4 * q; h = math.sqrt(q / 16) * 0.95; d = W.unit(np.array([math.cos(b) * h, 1.0, math.sin(b) * h])); w.plate(c + d * 109, d, X, (30, 24, 30), JADE)
    w.part = "marble"; c, n = on_the_floor(w, (90.0, 720.0), 46); orb(w, c, 42, 28, RUBY, 11); w.ring(c, W.unit(X + Z * 0.4), 54, 14, 8, 14, GOLD); w.part = "soldier with a parachute"; c = np.array([500.0, 560.0, 520.0])
    for q in range(12):
        for m in range(3):
            b = math.tau * q / 12; h = 0.3 + 0.42 * m; d = np.array([math.cos(b) * math.cos(h), math.sin(h), math.sin(b) * math.cos(h)]); w.plate(c + d * 122, d, np.cross(UP, d), (54, 10, 122 * math.cos(h) * math.tau / 12 - 4), (RUBY, W.BLUE)[q % 2])
    for q in range(6):
        b = math.tau * q / 6; w.rod([c + np.array([math.cos(b) * 112, 26, math.sin(b) * 112]), c - UP * 118], 5, 5, 60, W.BLUE, normal=W.unit(X + 0.1 * Z))
    p = c - UP * 190; w.plate(p + UP * 26, Z, UP, (38, 24, 58), JADE); w.plate(p + UP * 72, Z, UP, (24, 22, 26), W.BLUE); w.ring(p + UP * 90, UP, 20, 13, 9, 9, JADE)
    for e in (-1, 1):
        w.plate(p + np.array([12.0 * e, -34, 0]), Z, UP, (16, 18, 60), JADE); w.plate(p + np.array([32.0 * e, 56, 0]), Z, W.unit(UP + X * 0.4 * e), (12, 14, 62), JADE)
    w.part = "shuttlecock"; c, n = on_the_floor(w, (600.0, 420.0), 92); f = W.unit(np.array([-0.5, 0.5, 0.7])); orb(w, c - f * 80, 34, 20, GOLD, 11); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for q in range(14):
        b = math.tau * q / 14; o = s * math.cos(b) + u * math.sin(b); w.plate(c + o * 62 + f * 14, W.unit(o - f * 0.45), W.unit(f + o * 0.45), (24, 8, 132), W.BLUE)
    w.ring(c + f * 0, f, 58, 9, 9, 16, RUBY); w.part = "tooth brush"; c, n = on_the_floor(w, (-560.0, 480.0), 44); g = W.unit(np.array([0.45, -0.30, 0.8])); g = W.unit(g - n * (g @ n)); w.plate(c, n, g, (24, 15, 280), RUBY)
    for q in range(5):
        w.plate(c + g * (134 - 22 * q) + n * 28, W.unit(np.cross(g, n)), n, (17, 24, 38), W.BLUE)
    w.part = "lolly stick"; c, n = on_the_floor(w, (-20.0, 560.0), 26); g = W.unit(np.array([1.0, 0, 0.35])); w.plate(c, n, g, (32, 9, 190), GOLD)


def alive(w):
    r = np.random.default_rng(5); w.part = "snail"; c = np.array([265.0, 372.0, 440.0]); d = W.unit(c); c = d * 560; g = W.unit(np.array([0.7, -0.5, 0.1])); g = W.unit(g - d * (g @ d)); s = np.cross(d, g)
    for q in range(26):
        b = 0.62 * q; h = 70 * math.exp(-0.078 * q); o = g * math.cos(b) + d * math.sin(b); w.plate(c + d * 52 + o * h, o, s, (12 + 24 * h / 70, 14, 62 * h / 70 + 10), RUBY if q % 3 else GOLD)
    w.plate(c + d * -20, d, g, (40, 18, 220), W.BLUE); w.plate(c + g * 118 + d * 0, W.unit(d + g * 0.4), g, (34, 26, 50), W.BLUE)
    for e in (-1, 1):
        w.rod([c + g * 124 + s * 12 * e + d * 12, c + g * 158 + s * 28 * e + d * 58], 7, 7, 30, W.BLUE, normal=s); w.plate(c + g * 160 + s * 29 * e + d * 64, d, g, (12, 10, 12), GOLD)
    w.part = "trickle"
    for q in range(30):
        z = 780.0 - 34 * q; x = 60 * math.sin(0.5 * q) - 90; y = -math.sqrt(898 ** 2 - x * x) if z < 640 else -math.sqrt(max(1, 1140 ** 2 - (z + 20) ** 2 - x * x)) + 8
        for m in range(2):
            w.plate(np.array([x + 40 * m - 20, y + 8, z]), UP, W.unit(np.array([30 * math.cos(0.5 * q), 0, -34])), (36, 9, 44), JADE)
    w.part = "moss"
    for q in range(230):
        a = r.uniform(0, math.tau); z = r.uniform(-60, 690); thick = 0.5 + 0.5 * math.sin(a * 3 + z * 0.012)
        if r.random() > thick ** 2 or abs(math.sin(a) + 1) < 0.02:
            continue
        o = np.array([math.cos(a), math.sin(a), 0]); k = 902 if z < 560 else 800; w.plate(o * (k - 10 * r.random()), W.unit(-o + r.normal(size=3) * 0.2), Z, (r.uniform(26, 48), 20, r.uniform(28, 56)), JADE)
    w.part = "small fern"
    for a, z in ((2.55, 560.0), (0.62, 600.0), (3.6, 620.0), (5.75, 560.0), (1.9, 640.0)):
        o = np.array([math.cos(a), math.sin(a), 0]); b = o * (870 if z < 600 else 800) + Z * z * 1.0
        for m in range(3):
            g = W.unit(-o * 0.9 + np.cross(Z, o) * 0.85 * (m - 1) + Z * 0.25); 
            for q in range(7):
                p = b + g * (18 + 21 * q) - UP * 1.3 * q * q; s = W.unit(np.cross(g, Z)); 
                for e in (-1, 1):
                    w.plate(p + s * e * (22 - 2.2 * q), W.unit(Z + 0.2 * o), W.unit(s * e + g * 0.3), (17, 6, 38 - 4 * q), JADE)
    w.part = "dandelion through the crack"; a = math.tau * 5.8 / 44; o = np.array([math.cos(a), math.sin(a), 0]); b = o * 930 + Z * 286; h = o * 690 + Z * 360 + UP * 60; w.rod([b, o * 800 + Z * 300, h], 13, 13, 44, JADE, normal=Z)
    for m in range(3):
        for q in range(16 - 4 * m):
            t = math.tau * q / (16 - 4 * m); f = W.unit(Z - o * 0.5); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); d = s * math.cos(t) + u * math.sin(t); w.plate(h + d * (50 - 15 * m) + f * 11 * m, W.unit(f - d * 0.3), d, (15, 8, 48 - 9 * m), GOLD)
    w.part = "cobweb"; c = np.array([-640.0, 520.0, 300.0]); f = W.unit(np.array([0.5, -0.4, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for q in range(11):
        t = math.tau * q / 11; w.rod([c, c + (s * math.cos(t) + u * math.sin(t)) * 185], 5, 5, 60, W.BLUE, normal=f)
        for m in range(4):
            h = 40 + 42 * m; t2 = math.tau * (q + 0.5) / 11; w.plate(c + (s * math.cos(t2) + u * math.sin(t2)) * h * 0.95, f, -s * math.sin(t2) + u * math.cos(t2), (5, 5, h * 0.54), W.BLUE)
    w.part = "spider"; orb(w, c + f * 20 + u * 22, 24, 14, RUBY, 9); w.plate(c + f * 20 - u * 14, f, u, (20, 14, 24), RUBY)
    for e in (-1, 1):
        for q in range(4):
            w.rod([c + f * 20 + s * 12 * e, c + f * 34 + s * 52 * e + u * (26 * q - 38), c + f * 14 + s * 78 * e + u * (36 * q - 58)], 6, 6, 34, RUBY, normal=f)
    w.part = "worm"; P = [on_the_floor(w, (150.0 + 34 * q, 400.0 + 34 * math.sin(1.1 * q)), 26)[0] for q in range(9)]; w.rod(P, 24, 22, 26, RUBY, normal=UP); w.part = "beetle"; c, n = on_the_floor(w, (-420.0, 590.0), 40); orb(w, c, np.array([34, 22, 46]), 20, GOLD, 10)
    for e in (-1, 1):
        for q in range(3):
            w.plate(c + np.array([44.0 * e, -10, 30.0 * (q - 1)]), Z, W.unit(X * e - UP * 0.4), (7, 7, 36), W.BLUE)


def build(w):
    ball_of_felt(w)
    pipe(w)
    child(w, math.pi / 2 - 0.05, GOLD, RUBY, 1)
    child(w, math.pi * 0.10, RUBY, JADE, 0)
    child(w, math.pi * 0.92, JADE, RUBY, 2)
    reaching(w)
    lost_things(w)
    alive(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "seam of the ball", "fur of the ball", "pipe", "joint in the pipe", "iron bolt", "edge of the pipe", "face of a child", "eye of a child", "nose of a child", "mouth of a child", "freckle", "hair of a child", "fingers on the edge", "arm that does not reach", "hand that does not reach", "coat hanger", "string", "sausage", "frog thinking about it", "older ball", "moss", "marble", "soldier with a parachute", "shuttlecock", "tooth brush", "lolly stick", "snail", "trickle", "small fern", "dandelion through the crack", "cobweb", "spider", "worm", "beetle")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Rootball", "membrane": "Isthatyours", "cytoplasm": ("Afterrain", "rings"), "sky": "Allinone"}
FLORA = [
    {"species": "NestFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.41},
    {"species": "StarMoss", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Liverwort", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "TreeFrog", "element": "Mass", "count": 4},
    {"species": "Earwig", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Triturus", "element": "Space", "count": 2},
]
HIVES = []
