"""The river Thames in London, on a Thursday in February 1814, when it had stopped."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "frostfair"
SEED = 5259
NAME = "An Elephant Went Across to See If It Would Hold"
DESCRIPTION = "It was so cold that the river stopped. It does not do that. So everybody got down off the bridge and stood on it, and then somebody lit a fire on it, and then there was a street on it with a name, and tents made out of sails, and you could buy gingerbread, and roast mutton, and it was a shilling to look at the mutton. The boatmen had nothing to row on so they charged you to get on to the ice, and they charged you to get off. There were ten printing presses, and what they printed was a card that said that it had been printed on the ice. Somebody said that it was not safe. So they fetched an elephant. They walked it across next to the bridge, and everybody watched it, and it got to the other side, and they all said well there you are then, and went and stood on it even closer together. It lasted four days. On the Saturday it rained, and there was a noise. The core is the elephant. It is putting its feet down very slowly. It is listening to something."
ORIGIN = {
    "maker": "four cold nights and a bridge with legs too close together",
    "today": "if one elephant holds then try a town",
    "needs": "a wide river of white ice with cracks in it, and a stone bridge across the back with a lot of legs and houses and lamps, two rows of tents with flags on them, a man turning a printing press, a fire with a pot over it, people skating and one who has sat down, skittles, a swing boat, a row of boats stuck fast, a dark line of a crack that starts behind the elephant and goes under all of the tents, fish underneath looking up, snow, and in the middle an elephant with a blanket on and its trunk down, feeling the ice",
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



FL = -530.0


def elephant(w):
    w.part = "elephant"
    def skin(x, y, d):
        if d[2] > 0.2 and y > 0.55 and abs(x) < 0.44:
            return GOLD if (int((y - 0.55) * 14) + int(abs(x) * 9)) % 2 else RUBY
        return W.BLUE
    coat(w, skin, 1050, 490, size=(52, 16, 64))
    w.part = "blanket on its head"
    for i in range(15):
        g = -0.62 + 1.24 * i / 14; d = W.unit(np.array([math.sin(g), 0.72, math.cos(g) * 0.95])); w.plate(d * 512, d, np.cross(UP, d), (34, 20, 44), GOLD); w.rod([d * 516 - UP * 14, d * 524 - UP * 52], 13, 13, 40, RUBY, normal=d)
    w.part = "ear"
    for e in (-1, 1):
        for i in range(7):
            for j in range(9):
                g = -1.25 + 2.5 * j / 8; R = 70 + 66 * i; k = math.cos(g * 0.75); q = np.array([(430 + R * k * 0.98) * e, 80 + R * math.sin(g) * 0.98 - 24 * i * (g < 0), 250 - 0.22 * R + 20 * math.sin(2.4 * g + i * 0.5)])
                if np.linalg.norm(q) > 505:
                    w.plate(q, W.unit(np.array([0.24 * e, 0.10 * math.cos(2.4 * g), 1])), W.unit(np.array([-math.sin(g) * e, math.cos(g), 0])), (68, 15, 0.31 * R * 0.98 + 6), W.BLUE if i in (0, 5, 6) else RUBY)
    w.part = "trunk"
    P = [(0, 60, 490), (0, -20, 560), (4, -130, 592), (10, -220, 604), (8, -320, 612), (-10, -406, 630), (-44, -476, 664), (-96, -496, 694)]
    P = [np.array(p, float) for p in P]; T = 46
    for i in range(T):
        t = i / (T - 1) * (len(P) - 1.001); k = int(t); f = t - k; f = f * f * (3 - 2 * f) * 0.4 + f * 0.6; c = P[k] * (1 - f) + P[k + 1] * f; d = W.unit(P[k + 1] - P[k]); r = 96 - 58 * i / T; w.ring(c, d, r, 18, 16, max(9, int(17 - 8 * i / T)), W.BLUE if i % 4 else RUBY)
    w.part = "tusk"
    for e in (-1, 1):
        w.rod([np.array([150 * e, -110, 500]), np.array([190 * e, -240, 580]), np.array([196 * e, -330, 680]), np.array([170 * e, -350, 770])], 44, 44, 34, GOLD, normal=X, taper=lambda t: 1 - 0.7 * t)
    w.part = "eye that is not sure"
    for e in (-1, 1):
        d = W.unit(np.array([0.47 * e, 0.27, 0.84])); eye_ = W.unit(d); w.ring(d * 506, d, 46, 30, 16, 14, GOLD)
        for q in range(6):
            w.plate(d * 512 + (W.unit(np.cross(UP, d)) * math.cos(q * 1.047) + UP * math.sin(q * 1.047)) * 20, d, UP, (19, 12, 19), JADE)
        w.plate(d * 522 - UP * 14, d, UP, (18, 14, 18), RUBY); b = W.unit(np.array([0.45 * e, 0.42, 0.80])); w.plate(b * 516, b, W.unit(X * e - UP * 0.45), (17, 22, 104), RUBY)
    w.part = "foot"
    for x, z in ((-250.0, 330.0), (250.0, 300.0), (-230.0, -330.0), (230.0, -330.0)):
        for j in range(3):
            w.ring(np.array([x, FL + 40 + 58 * j, z]), UP, 78, 55, 18, 15, W.BLUE)
        for q in range(4):
            g = 1.5708 + (q - 1.5) * 0.42; w.plate(np.array([x, FL + 26, z]) + on_(g, 0, 90), on_(g, 0.2, 1), UP, (30, 14, 32), GOLD)


def ice(w):
    r = np.random.default_rng(1814); w.part = "ice"; crack = lambda z: 120 * math.sin(z * 0.006) + 46 * math.sin(z * 0.021) + 150
    for i in range(-9, 10):
        for j in range(-9, 10):
            x, z = 104.0 * i + 52 * (j % 2), 104.0 * j
            if x * x + z * z > 955 ** 2:
                continue
            if abs(x - crack(z)) < 44:
                continue
            w.plate(np.array([x, FL - 8, z]), W.unit(np.array([r.uniform(-0.03, 0.03), 1, r.uniform(-0.03, 0.03)])), Z, (98, 18, 98), JADE if r.random() < 0.10 else W.BLUE)
    w.part = "crack that nobody has mentioned"
    for i in range(38):
        z = -880 + 1760 * i / 37; x = crack(z)
        if x * x + z * z < 935 ** 2:
            z2 = z + 47; d = W.unit(np.array([crack(z2) - x, 0, 47.0])); w.plate(np.array([x + 9 * (-1) ** i, FL - 4, z]), UP, W.unit(d + X * 0.5 * (-1) ** i), (17, 13, 52), RUBY)
            if i % 4 == 1:
                w.plate(np.array([x + 48, FL + 6, z]), UP, W.unit(X + 0.4 * Z), (10, 9, 62), RUBY)
    w.part = "fish looking up"
    for i in range(12):
        a = 2.39996 * i; q = on_(a, FL - 90 - 34 * (i % 3), 180 + 48 * i); s = on_(a + 1, 0.45, 1); w.plate(q, np.cross(W.unit(s), W.unit(np.cross(UP, s))), s, (22, 34, 74), GOLD); w.plate(q - W.unit(s) * 52, W.unit(np.cross(UP, s)), UP, (34, 9, 44), GOLD)


def tent(w, x, z, team, flag):
    c = np.array([x, FL + 4, z]); w.part = "tent made of a sail"; f = W.unit(np.array([-x, 0.0, 300 - z])); s = np.cross(UP, f)
    for e in (-1, 1):
        for i in range(3):
            for j in range(3):
                h = 38 + 62 * j; w.plate(c + f * (-66 + 66 * i) + s * e * (102 - 32 * j) + UP * h, W.unit(s * e * 0.9 + UP * 0.45), f, (66, 12, 63), team if i % 2 == 0 else W.BLUE)
    w.rod([c + f * 70 + UP * 186, c + f * 70 + UP * 290], 11, 11, 50, GOLD, normal=f); w.part = "flag"
    for q in range(3):
        w.plate(c + f * 70 + UP * (270 + 5 * math.sin(q * 2)) + s * (22 + 27 * q), f, s, (36 - 9 * q, 8, 26), flag)
    w.part = "gingerbread"
    for q in range(4):
        w.plate(c + f * 92 + s * (-48 + 32 * q) + UP * 58, f, UP, (24, 10, 30), GOLD)
    w.plate(c + f * 84 + UP * 36, UP, s, (40, 12, 150), GOLD); man(w, c + f * 36, f, RUBY if team != RUBY else JADE, 0.44, GOLD, ((0.8, 0.2), (0.6, 0.0)), W.BLUE)


def fair(w):
    for i, (x, z) in enumerate(((-560, 470), (-700, 250), (-800, 30), (-840, 330), (580, 460), (720, 220), (810, 10), (850, 330))):
        tent(w, float(x), float(z), (RUBY, GOLD, JADE, RUBY)[i % 4], (JADE, RUBY, GOLD, JADE)[i % 4])
    w.part = "printing press"; c = np.array([-300.0, FL, 640.0])
    for e in (-1, 1):
        w.plate(c + X * 62 * e + UP * 92, X, UP, (34, 18, 184), JADE)
    w.plate(c + UP * 186, UP, X, (38, 20, 150), JADE); w.plate(c + UP * 58, UP, X, (70, 14, 106), JADE); w.plate(c + UP * 78, UP, X, (58, 8, 80), W.BLUE); w.rod([c + UP * 172, c + UP * 108], 20, 20, 32, GOLD, normal=Z); w.plate(c + UP * 98, UP, X, (60, 16, 92), RUBY); w.rod([c + UP * 132 + Z * 14, c + UP * 126 + Z * 60 - X * 84], 11, 11, 40, GOLD, normal=UP)
    man(w, c - X * 122 + Z * 40, W.unit(X), RUBY, 0.55, GOLD, ((0.8, 0.0), (0.8, 0.1)), W.BLUE)
    w.part = "fire on the ice"; c = np.array([330.0, FL, 640.0])
    for q in range(6):
        g = q * 1.047; w.plate(c + on_(g, 8, 26), UP, on_(g, 0, 1), (14, 14, 62), JADE); w.rod([c + on_(g, 16, 24), c + on_(g + 0.5, 64, 10)], 17, 12, 26, GOLD if q % 2 else RUBY, normal=on_(g, 0, 1), taper=lambda t: 1 - 0.6 * t)
    for e in (-1, 1):
        w.rod([c + X * 78 * e, c + UP * 168], 11, 11, 46, W.BLUE, normal=Z)
    for q in range(3):
        w.ring(c + UP * (94 + 15 * q), UP, 26 + 5 * q, 13, 9, 11, JADE)
    man(w, c + X * 122, -X, JADE, 0.5, GOLD, ((0.7, 0.1), (0.8, 0.0)), RUBY)
    w.part = "somebody skating"
    for i, (x, z, a) in enumerate(((-60, 760, 0.3), (120, 820, 2.8), (-460, 700, 1.0), (470, 740, 2.2))):
        man(w, np.array([float(x), FL + 10, float(z)]), on_(a, 0, 1), (GOLD, RUBY, JADE)[i % 3], 0.46, GOLD if i % 3 else JADE, ((0.4, 0.8), (0.2, 0.9)), RUBY if i % 3 != 1 else JADE)
    w.part = "somebody who has sat down"; c = np.array([20.0, FL + 6, 900.0]); w.plate(c + UP * 40, Z, UP, (40, 28, 56), RUBY); ball(w, c + UP * 88, 20, UP, GOLD, 13, 8)
    for e in (-1, 1):
        w.plate(c + X * (52 + 0) + Z * 14 * e + UP * 10, UP, X, (15, 15, 74), JADE)


def bridge(w):
    w.part = "bridge"; n = 11; Zb = -230.0
    for i in range(n):
        x = -950 + 190 * i
        if x * x + Zb * Zb > 1000 ** 2 or abs(x) < 520:
            continue
        for j in range(5):
            w.plate(np.array([x, FL + 50 + 80 * j, Zb]), Z, UP, (74, 100, 77), W.BLUE)
        w.part = "bridge arch"
        for q in range(7):
            g = math.pi * (q + 0.5) / 7; w.plate(np.array([x + 95, FL + 372, Zb]) + (X * math.cos(g) + UP * math.sin(g)) * 74, np.array([math.cos(g), math.sin(g), 0]), W.unit(np.array([-math.sin(g), math.cos(g), 0])), (100, 18, 36), GOLD)
        w.part = "bridge"
    for i in range(20):
        x = -950 + 100 * i
        if x * x + Zb * Zb < 1000 ** 2 and abs(x) > 520:
            w.plate(np.array([x, FL + 480, Zb]), UP, X, (130, 26, 96), W.BLUE); w.plate(np.array([x, FL + 520, Zb + 62]), Z, X, (40, 13, 96), JADE)
    w.part = "house on the bridge"
    for i in range(10):
        x = -855 + 190 * i
        if x * x + Zb * Zb > 960 ** 2 or abs(x) < 560:
            continue
        h = (180, 240, 150, 210)[i % 4]; T = (RUBY, JADE, GOLD)[i % 3]
        for k in range(h // 60):
            for e in (-1, 1):
                w.plate(np.array([x + 32 * e, FL + 530 + 60 * k, Zb - 10]), Z, X, (57, 60, 60), T); w.plate(np.array([x + 32 * e, FL + 530 + 60 * k, Zb + 26]), Z, UP, (26, 8, 32), GOLD if T != GOLD else JADE)
        for e in (-1, 1):
            w.plate(np.array([x + 34 * e, FL + 530 + h - 8, Zb - 10]), W.unit(UP + X * 0.8 * e), Z, (92, 12, 84), W.BLUE)
    w.part = "boat stuck fast"
    for i, (x, z, a) in enumerate(((-430, -430, 0.5), (420, -440, 2.4), (-870, 150, 1.3), (880, 130, 1.8))):
        c = np.array([float(x), FL + 26, float(z)]); f = on_(a, 0.12, 1); f = W.unit(f); s = W.unit(np.cross(UP, f))
        for k in range(-3, 4):
            b = 46 * math.sqrt(max(0.05, 1 - (k / 3.6) ** 2)); w.plate(c + f * 40 * k, UP, f, (2 * b, 12, 38), RUBY)
            for e in (-1, 1):
                w.plate(c + f * 40 * k + s * b * e + UP * 22, W.unit(s * e - UP * 0.3), f, (40, 11, 40), JADE)
    r = np.random.default_rng(4); w.part = "snow"
    for i in range(150):
        d = W.unit(r.normal(size=3)); q = d * r.uniform(640, 1120)
        if q[1] > FL + 60:
            w.plate(q, W.unit(r.normal(size=3)), W.unit(r.normal(size=3)), (13, 9, 13), W.BLUE)


def build(w):
    elephant(w)
    fair(w)
    ice(w)
    bridge(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "elephant", "blanket on its head", "ear", "trunk", "tusk", "eye that is not sure", "foot", "ice", "crack that nobody has mentioned", "fish looking up", "tent made of a sail", "flag", "gingerbread", "printing press", "fire on the ice", "somebody skating", "somebody who has sat down", "bridge", "bridge arch", "house on the bridge", "boat stuck fast", "snow")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Shattered", "membrane": "Shutthedoorplease", "cytoplasm": ("Backwardsonpurpose", "even"), "sky": "Notthefishone"}
FLORA = [
    {"species": "Mistletoe", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "GlacierMouse", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "Snowdrop", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Elephant", "element": "Mass", "count": 4},
    {"species": "Swan", "element": "Time", "count": 4},
    {"species": "Hare", "element": "Charge", "count": 4},
    {"species": "Pike", "element": "Space", "count": 4},
]
HIVES = []
