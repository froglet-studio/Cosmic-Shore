"""The weigh house in Oudewater, in Holland, in about 1590, on a Thursday."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "normalweight"
SEED = 5203
NAME = "She Has a Paper to Say That She Is Normal"
DESCRIPTION = "Everybody knew that a witch weighed nothing. She had to, or how would the broom get off the ground. So if somebody did not like you, they said that you looked light. In most towns they had a man with a pair of scales, and he had his thumb on it, and you paid him, or your neighbour did. In Oudewater they had a weigh house for the cheese. It was a big one. It was a very good pair of scales, and people came from all over for it, because the man there did not have a thumb. And someone thought of that. They walked for weeks, some of them, from Germany, and from Hungary. They took off their shoes. They stood on it, in a long shirt, with their hair down, and he put the iron weights on the other side, one at a time, and he looked at the pointer, and he said how much it was. Then he looked at them, and he said, well, that is what I would have thought. And a clerk wrote it down, on a paper with a stamp on. It said that this person weighs the right amount for their size. You could take it home, and show it to people. In all of the years that they did it, not one person was too light. You can still have it done. The core is the weigh master. He is only doing the cheese, and then he will be with you."
ORIGIN = {
    "maker": "a weigh master who did not have a thumb",
    "today": "if you do it properly then nobody is a witch",
    "needs": "a tall brick hall going round with great wooden beams and a stepped front with small windows, an enormous pair of scales hanging down with a beam right across, on one side of it a woman in a long shirt sitting on the board and holding her cat, on the other a neat pile of iron weights with rings on, a long queue going round the wall of people with bundles, some of them with a broom and looking as if they wished that they had left it, round cheeses in heaps, a clerk writing papers and a boy waving them dry, a goose, wooden shoes in a row by the door, and in the middle, frowning at the pointer, a big square honest face in a tall black hat and a white frilled collar like a plate",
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



FL = -700.0
FACE = Z


def master(w):
    """He is only doing the cheese, and then he will be with you."""
    def skin_(x, y, d):
        if d @ FACE < 0.12:
            return RUBY if y > -0.35 else W.BLUE
        if (x / 0.42) ** 2 + ((y + 0.62) / 0.36) ** 2 < 1 and y < -0.32:
            return RUBY
        return GOLD
    w.part = "honest face"
    coat(w, skin_, 2400, 490)
    w.part = "tall black hat"
    for q, R in enumerate((520, 600, 680)):
        m = int(math.tau * R / 88)
        for k in range(m):
            a = math.tau * (k + 0.5 * (q % 2)) / m; w.plate(on_(a, 318 + 8 * q, R), UP, on_(a, 0, 1), (math.tau * R / m * 0.94, 20, 76), JADE)
    for j in range(5):
        y = 372 + 84 * j; R = 440 - 22 * j; m = int(math.tau * R / 86)
        if j == 0:
            continue
        for k in range(m):
            a = math.tau * (k + 0.5 * (j % 2)) / m; w.plate(on_(a, y, R), on_(a, 0, 1), UP, (math.tau * R / m * 0.94, 18, 80), JADE if j != 1 else GOLD)
    for R in (60, 150, 240, 320):
        m = max(5, int(math.tau * R / 86))
        for k in range(m):
            w.plate(on_(math.tau * k / m, 750, R), UP, on_(math.tau * k / m, 0, 1), (math.tau * R / m * 0.92, 16, 78), JADE)
    w.part = "buckle"
    for i in range(4):
        for j in range(3):
            if i in (0, 3) or j in (0, 2):
                w.plate(np.array([40.0 * (i - 1.5), 456 + 38 * (j - 1), 446.0]), Z, UP, (36, 20, 35), RUBY)
    w.part = "frilled collar"
    for q in range(2):
        for k in range(72):
            a = math.tau * k / 72; e = 1 if k % 2 else -1; c = on_(a, -455 - 46 * q, 420 + 40 * q)
            w.plate(on_(a, -462 - 52 * q + 14 * e, 470 + 34 * q), W.unit(UP + on_(a + math.pi / 2, 0, 1) * 1.1 * e), on_(a, 0, 1), (54, 8, 250), W.BLUE)
    w.part = "eye frowning"
    for e in (-1, 1):
        round_eye(w, 0.29 * e, 0.10, ((66, 24, W.BLUE), (36, 22, JADE), (17, 20, RUBY)), 514)
        for k in range(8):
            g = -1 + 2 * (k + 0.5) / 8; p, n = spot(FACE, 0.30 * e + 0.20 * g, 0.275 + 0.05 * g * e, 538); w.plate(p, n, X + UP * 0.25 * e, (42, 34, 32), RUBY)
        for k in range(5):
            g = -1 + 2 * (k + 0.5) / 5; p, n = spot(FACE, 0.30 * e + 0.13 * g, -0.065 - 0.025 * (1 - g * g), 508); w.plate(p, n, X, (11, 20, 27), RUBY)
    w.part = "square nose"
    for j in range(6):
        p, n = spot(FACE, 0.0, 0.10 - 0.052 * j, 530 + 14 * j); w.plate(p, n, UP, (58 + 13 * j, 40 + 12 * j, 29), GOLD)
    w.part = "mouth that is thinking"
    for k in range(9):
        g = -1 + 2 * (k + 0.5) / 9; p, n = spot(FACE, 0.19 * g, -0.375 + 0.02 * g, 520); w.plate(p, n, X, (24, 26, 24), W.BLUE)


def scales(w):
    w.part = "beam of the scales"
    w.rod([np.array([x, 545 - 0.00006 * x * x, 540.0 - 0.00030 * x * x]) for x in np.linspace(-800, 800, 19)], 50, 40, 82, RUBY, normal=Z, taper=lambda t: 1.35 - 0.7 * abs(2 * t - 1))
    w.part = "pointer"
    w.rod([np.array([0.0, 560.0 + 34 * i, 560.0]) for i in range(5)], 14, 14, 32, GOLD, normal=Z)
    for e in (-1, 1):
        w.part = "chain"
        t_ = np.array([770.0 * e, 500.0, 362.0]); b = np.array([690.0 * e, -330.0, 420.0])
        for dx, dz in ((-130, -90), (130, -90), (-130, 90), (130, 90)):
            q = b + np.array([dx, 0.0, dz]); d = q - t_; m = 14
            for i in range(m):
                w.plate(t_ + d * (i + 0.5) / m, Z if i % 2 else X, W.unit(d), (17, 9, 52), GOLD)
        w.part = "board to stand on"
        for i in range(5):
            w.plate(b + X * 58 * (i - 2) - UP * 14, UP, Z, (55, 18, 226), RUBY if i % 2 else W.BLUE)
    w.part = "iron weight with a ring on"
    b = np.array([-690.0, -330.0, 420.0])
    for x, z, k in ((-72, -40, 1.0), (62, -30, 1.0), (0, 58, 0.8), (-90, 70, 0.55), (92, 72, 0.5)):
        c = b + np.array([x, 0.0, z])
        for j in range(2):
            w.ring(c + UP * (30 + 54 * j) * k, UP, (56 - 12 * j) * k, 50 * k, 20 * k, 10, JADE)
        w.plate(c + UP * 112 * k, UP, X, (62 * k, 12 * k, 62 * k), JADE); w.ring(c + UP * 142 * k, Z, 20 * k, 12 * k, 11 * k, 9, GOLD)
    w.part = "woman with her cat"
    c = np.array([690.0, -326.0, 420.0]); f = W.unit(Z - X * 0.5); s = np.cross(UP, f)
    for j in range(5):
        w.ring(c + UP * (24 + 42 * j), UP, (104, 90, 70, 58, 46)[j], 40, 18, (16, 14, 12, 11, 9)[j], W.BLUE)
    ball(w, c + UP * 262, 44, UP, GOLD, 25, 13)
    for g in np.linspace(-2.2, 2.2, 13):
        o = -f * math.cos(g) + s * math.sin(g); w.rod([c + UP * 300 + o * 30, c + UP * 262 + o * 58, c + UP * 170 + o * 70, c + UP * 100 + o * 80], 25, 12, 56, RUBY, normal=o)
    q = c + f * 96 + UP * 92; ball(w, q, 36, UP, JADE, 21, 11); ball(w, q + UP * 48 + f * 8, 26, UP, JADE, 16, 9)
    for e in (-1, 1):
        w.plate(q + UP * 78 + s * 14 * e + f * 8, f, UP, (12, 9, 20), JADE); w.plate(q + UP * 52 + s * 10 * e + f * 36, f, UP, (8, 7, 10), GOLD); w.rod([c + UP * 190 + s * 54 * e, c + UP * 140 + s * 78 * e + f * 40, q + s * 34 * e], 22, 22, 40, W.BLUE, normal=UP)


def hall(w):
    n = 34
    for k in range(n):
        a = math.tau * (k + 0.5) / n; o = on_(a, 0, 1)
        if math.sin(a) > 0.74:
            continue
        for j in range(15):
            y = -652 + 86 * j; R = min(1040, math.sqrt(1125 ** 2 - (abs(y) + 45) ** 2) - 12); w.part = "brick"
            if k % 5 == 2 and j in (5, 6, 7, 10, 11):
                if j in (6, 10):
                    w.part = "window with small panes"; t = np.cross(UP, o)
                    for u_ in (-1, 0, 1):
                        w.rod([on_(a, y - 70, R - 4) + t * 44 * u_, on_(a, y + 104, R - 4) + t * 44 * u_], 8, 9, 58, GOLD, normal=o)
                continue
            w.plate(on_(a + (math.pi / n if j % 2 and k % 5 not in (1, 2) else 0), y, R), o, UP, (math.tau * R / n * 0.90, 14, 81), W.BLUE)
    w.part = "wooden beam"
    for q in range(8):
        a = 0.60 - q * (math.pi + 1.20) / 7; w.rod([on_(a, y, min(985, math.sqrt(1100 ** 2 - (abs(y) + 40) ** 2) - 40)) for y in np.linspace(-690, 540, 14)], 42, 26, 88, RUBY, normal=on_(a, 0, 1))
    w.part = "stone floor"
    for R in range(80, 850, 84):
        m = int(math.tau * R / 98)
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 84) % 2)) / m
            if math.hypot(R + 40, FL - 20) < 1118:
                w.plate(on_(a, FL - 13, R), UP, on_(a, 0, 1), (92, 15, 79), W.BLUE)
    for q in range(17):
        a = 0.36 - q * (math.pi + 0.72) / 16; f = W.unit(on_(a - 0.6, 0, 1) - on_(a, 0, 1)); t = (JADE, RUBY, W.BLUE)[q % 3]
        w.part = "somebody waiting"; p, fw, u, s = man(w, on_(a, FL, 800), f, t, 0.80, GOLD, ((0.3, 0.6), (0.4, 0.9)), t)
        if q % 4 == 1:
            w.part = "broom they wish they had left"; b = p(120, 0, 40); w.rod([b + UP * 90, b + UP * 370], 11, 11, 54, GOLD, normal=fw)
            for g in range(7):
                w.plate(b + UP * 50 + on_(g, 0, 16), on_(g, 0, 1), W.unit(UP - on_(g, 0, 0.3)), (9, 9, 78), GOLD)
    w.part = "cheese"
    for x, z in ((-420, 610), (420, 610)):
        for i, (dx, dy, dz) in enumerate(((-46, 0, 0), (46, 0, 0), (0, 0, -76), (0, 64, -26))):
            w.ring(np.array([x + dx, FL + 30 + dy, float(z + dz)]), UP, 38, 52, 14, 10, GOLD); w.plate(np.array([x + dx, FL + 58 + dy, float(z + dz)]), UP, X, (54, 9, 54), GOLD)


def build(w):
    master(w)
    scales(w)
    hall(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "honest face", "tall black hat", "buckle", "frilled collar", "eye frowning", "square nose", "mouth that is thinking", "beam of the scales", "pointer", "chain", "board to stand on", "iron weight with a ring on", "woman with her cat", "brick", "window with small panes", "wooden beam", "stone floor", "somebody waiting", "broom they wish they had left", "cheese")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Kusudama", "membrane": "Masonry", "cytoplasm": ("Feather", "whorl"), "sky": "Hearth"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Peafowl", "element": "Time", "count": 2},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
