"""A garden in Hertfordshire with its own museum, in about 1895, and somebody is late for tea."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "anotherlettuce"
SEED = 5188
NAME = "There Was Always Another Lettuce"
DESCRIPTION = "His family had a bank. They had one in every big town that there was, and he was put in it when he was twenty-one, and he was hopeless at it, because he was so shy that he could not speak, and then he would shout. When he was seven he had come in from a walk and told his mother and father that he was going to make a museum. So he had made one. It had two million butterflies in it. It had three hundred thousand birds, and one hundred and forty-four giant tortoises, and a good many of them were alive, and in the garden. He wanted to know how fast one could go. So he put on his top hat, and got on, and he had a stick with a lettuce tied to the end, and he held it out in front. It worked. It worked all afternoon. It is about as quick as somebody looking for their glasses. People said that you could not train a zebra, so he got four, and drove them to the palace, right in at the gates, and he was very worried the whole time that one of them would bite the princess. He counted everything. He had the fleas dressed up by some ladies in Mexico, you need a magnifying glass, one of them has got a hat. The core is the tortoise. It has worked out about the stick. It does not mind. It has got a hundred and ten years, and it likes him."
ORIGIN = {
    "maker": "a boy of seven who had made up his mind",
    "today": "if you want to go a bit further then hold it a bit further out",
    "needs": "a round garden wall made out of tall glass cases with butterflies pinned in rows and birds with long tails, a glass roof, palm trees in tubs, a carriage with four zebras coming in at the gate and one of them looking the wrong way, emus, a tame bear, a gardener with a tray of lettuces, a table laid for tea with a very small flea in a dress under a glass, and in the middle the enormous high shell of a giant tortoise in plates with rings on each, four thick feet, a long neck stretched right out, and on the top of it a stout man in a beard and a top hat holding out a stick with a lettuce on it",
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
F = W.unit(X * 0.95 + Z * 0.31)
S = np.cross(UP, F)


def tortoise(w):
    """It has worked out about the stick. It does not mind."""
    mids = [UP] + [W.unit(UP * math.sin(0.78) + (F * math.cos(g) + S * math.sin(g)) * math.cos(0.78)) for g in np.arange(6) * math.tau / 6] + [W.unit(UP * math.sin(0.18) + (F * math.cos(g) + S * math.sin(g)) * math.cos(0.18)) for g in (np.arange(11) + 0.5) * math.tau / 11]
    M = np.array(mids)
    w.part = "high shell"
    for d in W.fibonacci(2350):
        if d[1] < -0.22:
            continue
        q = np.sort(M @ d)[::-1]; edge = q[0] - q[1]; a = math.acos(min(1, q[0]))
        if edge < 0.044:
            t, r_ = RUBY, 487
        elif a < 0.13:
            t, r_ = JADE, 512
        else:
            t, r_ = GOLD, 502
        w.plate(d * r_, d, np.cross(UP, d) if abs(d[1]) < 0.96 else X, (38, 15, 44), t)
    w.part = "edge of the shell"
    for k in range(38):
        g = math.tau * k / 38; o = F * math.cos(g) + S * math.sin(g); w.plate(o * 545 - UP * (142 - 22 * math.cos(2 * g)), W.unit(UP * 0.8 + o * 0.5), o, (84, 24, 92), RUBY if k % 2 else GOLD)
    w.part = "underneath"
    for d in W.fibonacci(900):
        if d[1] < -0.34:
            w.plate(d * 494, d, np.cross(UP, d) if abs(d[1]) < 0.96 else X, (60, 14, 60), W.BLUE)
    w.part = "thick foot"
    for a, b in ((0.72, 0.72), (0.72, -0.72), (-0.78, 0.62), (-0.78, -0.62)):
        o = F * a + S * b; top = o * 520 - UP * 270
        for j in range(5):
            c = top + o * 14 * j - UP * 74 * j; w.ring(c, UP, 104 - 5 * j + (18 if j == 4 else 0), 70, 26, 16, JADE if j % 2 else W.BLUE)
        for k in range(5):
            v = W.unit(F + S * 0.42 * (k - 2)); w.plate(top + o * 56 - UP * 316 + v * 134, v, UP, (34, 24, 44), GOLD)
    w.part = "long neck"
    P = [F * (500 + 270 * t) + UP * (-120 + 380 * t ** 1.3) for t in np.linspace(0, 1, 7)]
    for q in range(6):
        w.ring((P[q] + P[q + 1]) / 2, P[q + 1] - P[q], 92 - 5 * q, float(np.linalg.norm(P[q + 1] - P[q])) * 0.9, 24, 15, JADE if q % 2 else W.BLUE)
    c = P[-1] + F * 40 + UP * 34; ball(w, c, 112, W.unit(UP - F * 0.1), JADE, 38, 18, tall=0.85)
    w.part = "eye"
    for e in (-1, 1):
        d = W.unit(S * e * 0.95 + F * 0.42 + UP * 0.36); w.ring(c + d * 140, d, 34, 18, 14, 10, GOLD); w.plate(c + d * 144, d, UP, (24, 16, 24), RUBY)
        w.plate(c + d * 146 + UP * 40, d, F, (14, 16, 66), RUBY)
    w.part = "mouth"
    for k in range(7):
        g = -1.2 + 2.4 * k / 6; d = W.unit(F * math.cos(g) + S * math.sin(g) - UP * (0.38 - 0.10 * abs(g))); w.plate(c + d * 124, d, np.cross(UP, d), (12, 18, 36), RUBY)


class Grow:
    """Draws on w, but everything k times as big about c."""

    def __init__(self, w, c, k):
        object.__setattr__(self, "o", (w, np.asarray(c, float), k))

    def __setattr__(self, name, value):
        setattr(self.o[0], name, value)

    def plate(self, p, n, a, size, t):
        w, c, k = self.o; w.plate(c + (p - c) * k, n, a, tuple(k * z for z in size), t)

    def ring(self, p, ax, R, b, h, n, t):
        w, c, k = self.o; w.ring(c + (p - c) * k, ax, R * k, b * k, h * k, n, t)

    def rod(self, pts, b, h, step, t, normal=None, taper=None):
        w, c, k = self.o; w.rod([c + (p - c) * k for p in pts], b * k, h * k, step * k, t, normal=normal, taper=taper)


def rider(w0):
    c = UP * 512; f = F; s = S; w = Grow(w0, c, 1.3)
    w.part = "stout man in a top hat"
    for e in (-1, 1):
        w.rod([c + UP * 34 + s * 26 * e, c + UP * 20 + s * 96 * e + f * 40, c - UP * 74 + s * 150 * e + f * 52], 46, 44, 52, W.BLUE, normal=f); w.plate(c - UP * 96 + s * 156 * e + f * 70, UP + s * 0.5 * e, f, (42, 22, 86), RUBY)
    for j in range(5):
        w.ring(c + UP * (52 + 38 * j), UP, (74, 82, 80, 68, 52)[j], 35, 22, (14, 15, 15, 13, 11)[j], RUBY)
    ball(w, c + UP * 276, 50, UP, GOLD, 24, 14)
    for q in range(3):
        w.ring(c + UP * (246 - 20 * q) + f * (26 + 4 * q), UP, 42 - 9 * q, 19, 17, 9 - q, W.BLUE)
    for e in (-1, 1):
        w.plate(c + UP * 290 + f * 52 + s * 17 * e, f, UP, (13, 10, 15), RUBY)
    for R in (40, 72):
        w.ring(c + UP * 320, UP, R, 13, 29, int(R / 5), JADE)
    for j in range(3):
        w.ring(c + UP * (344 + 36 * j), UP, 48 + 2 * j, 33, 16, 11, JADE if j else GOLD)
    h = c + UP * 176 + f * 150 + s * 20
    w.rod([c + UP * 212 + s * 66, c + UP * 186 + s * 74 + f * 74, h], 36, 34, 40, RUBY, normal=UP); w.rod([c + UP * 212 - s * 66, c + UP * 160 - s * 92 + f * 40, c + UP * 100 - s * 70 + f * 74], 36, 34, 40, RUBY, normal=UP)
    w = w0; h = c + (h - c) * 1.3
    w.part = "stick"
    tip = F * 960 + UP * 470
    w.rod([h - (tip - h) * 0.08 + (tip - h) * 1.08 * t + UP * 60 * math.sin(math.pi * t) for t in np.linspace(0, 1, 16)], 15, 15, 48, GOLD, normal=S)
    w.rod([tip, tip - UP * 40], 6, 6, 20, W.BLUE, normal=S)
    w.part = "lettuce"
    L = tip - UP * 88
    for q in range(20):
        d = list(W.fibonacci(20))[q]; w.plate(L + d * (34 + 9 * (q % 2)), d, np.cross(d, UP) if abs(d[1]) < 0.9 else X, (40, 9, 38), JADE if q % 4 else W.BLUE)


def garden(w):
    n = 34
    for k in range(n):
        a = math.tau * (k + 0.5) / n; o = on_(a, 0, 1); t = np.cross(UP, o)
        if math.sin(a) > 0.74:
            continue
        for j in range(9):
            y = -620 + 130 * j; R = min(1030, math.sqrt(1122 ** 2 - (abs(y) + 68) ** 2) - 14)
            w.part = "back of a glass case"; w.plate(on_(a, y, R), o, UP, (math.tau * R / n * 0.94, 12, 124), W.BLUE)
            if k % 2 == 0 and j % 2 == 0:
                w.part = "case"; w.plate(on_(a, y - 65, R - 16), UP, t, (26, 13, 2 * math.tau * R / n * 0.95), GOLD)
            if (k + j) % 3 == 0:
                w.part = "butterfly on a pin"; c = on_(a, y, R - 18); col = (JADE, RUBY, GOLD)[(k // 3 + 2 * j) % 3]
                for e in (-1, 1):
                    w.plate(c + t * 34 * e + UP * 18, o, t * e + UP * 0.6, (30, 7, 44), col); w.plate(c + t * 27 * e - UP * 22, o, t * e - UP * 0.6, (22, 7, 30), col)
                w.plate(c, o, UP, (8, 11, 46), GOLD if col != GOLD else RUBY)
            elif (k + j) % 3 == 1 and j in (2, 5) :
                w.part = "bird with a long tail"; c = on_(a, y + 10, R - 26); ball(w, c + UP * 14, 22, UP, JADE if k % 2 else RUBY, 14, 9); w.rod([c - UP * 10, c - UP * 44 + t * 9, c - UP * 74 + t * 26], 13, 7, 27, GOLD, normal=o)
    w.part = "glass roof"
    for k in range(17):
        a = math.tau * k / 17; P = [on_(a, 1095 * math.sin(la), 1095 * math.cos(la)) for la in np.linspace(0.62, 1.42, 11)]
        if math.sin(a) < 0.72:
            w.rod(P, 22, 22, 78, JADE, normal=on_(a, 0, 1))
    for la in (0.86, 1.12):
        for k in range(44):
            a = math.tau * k / 44
            if math.sin(a) < 0.80:
                w.plate(on_(a, 1095 * math.sin(la), 1095 * math.cos(la)), on_(a, 1, 1), on_(a + math.pi / 2, 0, 1), (18, 18, math.tau * 1095 * math.cos(la) / 44 * 0.92), JADE)
    w.part = "gravel"
    for R in range(80, 820, 84):
        m = int(math.tau * R / 98)
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 84) % 2)) / m; w.plate(on_(a, FL - 13, R), UP, on_(a, 0, 1), (92, 15, 79), W.BLUE)


def guests(w):
    w.part = "zebra"
    for q, (x, z) in enumerate(((-620, 330), (-740, 260), (-600, 90), (-720, 30))):
        c = np.array([float(x), FL, float(z)]); f = W.unit(Z + X * 0.35); s = np.cross(UP, f)
        for k in range(6):
            w.ring(c + f * (-70 + 27 * k) + UP * 126, f, 41 - 2 * abs(k - 2.5), 24, 17, 10, RUBY if k % 2 else W.BLUE)
        for a_ in (-1, 1):
            for b_ in (-1, 1):
                w.rod([c + f * 56 * a_ + s * 22 * b_ + UP * 3, c + f * 54 * a_ + s * 22 * b_ + UP * 92], 15, 15, 29, lambda k, n: RUBY if k % 2 else W.BLUE, normal=f)
        h = s if q == 1 else f; w.rod([c + f * 74 + UP * 150, c + f * 100 + UP * 220], 32, 28, 25, lambda k, n: RUBY if k % 2 else W.BLUE, normal=s); w.rod([c + f * 102 + UP * 232, c + f * 102 + h * 74 + UP * 206], 30, 28, 25, lambda k, n: W.BLUE if k % 2 else RUBY, normal=UP)
        for e in (-1, 1):
            w.plate(c + f * 96 + UP * 260 + s * 12 * e, f, UP, (11, 8, 28), RUBY)
    w.part = "gardener with a tray of lettuces"
    p, f, u, s = man(w, np.array([-330.0, FL, 760.0]), W.unit(X * 0.6 + Z * 0.5), JADE, 1.05, GOLD, ((0.9, 0.0), (0.9, 0.0)), W.BLUE)
    for R in (20, 58):
        w.ring(p(0, 346, 0), u, R, 9, 34, max(7, int(R / 5)), GOLD)
    w.plate(p(140, 258, 0), u, s, (90, 11, 170), GOLD)
    for q in range(4):
        for d in W.fibonacci(9):
            if d[1] > -0.4:
                w.plate(p(140, 288, -58 + 39 * q) + d * 20, d, np.cross(d, X), (20, 7, 20), JADE)
    w.part = "table laid for tea"
    c = np.array([560.0, FL, 560.0]); 
    for R in (30, 88):
        w.ring(c + UP * 100, UP, R, 12, 56, int(R / 6) + 2, W.BLUE)
    w.rod([c, c + UP * 90], 20, 20, 42, GOLD, normal=X); ball(w, c + UP * 142 - X * 40, 30, UP, RUBY, 17, 10); w.rod([c + UP * 142 - X * 70, c + UP * 164 - X * 104], 11, 11, 20, RUBY, normal=Z)
    for q in range(3):
        w.ring(c + UP * 118 + on_(2.1 * q, 0, 62), UP, 14, 20, 7, 7, JADE)
    w.part = "flea in a dress"
    b = c + UP * 110 + X * 26 + Z * 10
    for g in range(6):
        w.rod([b + on_(math.tau * g / 6, 0, 36), b + on_(math.tau * g / 6, 56, 33), b + UP * 78], 4, 4, 28, W.BLUE, normal=on_(math.tau * g / 6, 0, 1))
    w.ring(b + UP * 14, UP, 13, 19, 6, 6, RUBY); w.plate(b + UP * 36, Z, UP, (11, 11, 13), GOLD); w.plate(b + UP * 47, UP, X, (22, 6, 22), JADE)


def build(w):
    tortoise(w)
    rider(w)
    guests(w)
    garden(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "high shell", "edge of the shell", "underneath", "thick foot", "long neck", "eye", "mouth", "stout man in a top hat", "stick", "lettuce", "back of a glass case", "case", "butterfly on a pin", "bird with a long tail", "glass roof", "gravel", "zebra", "gardener with a tray of lettuces", "table laid for tea", "flea in a dress")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Hareandtortoise", "membrane": "Hourglasses", "cytoplasm": ("Afterrain", "layers"), "sky": "Glasshouse"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Ladybird", "element": "Mass", "count": 2},
    {"species": "Hedgehog", "element": "Time", "count": 4},
    {"species": "Hare", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
