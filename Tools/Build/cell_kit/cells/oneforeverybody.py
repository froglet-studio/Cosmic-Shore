"""A village at the top of a valley in Japan, with about thirty people in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, limb, loose, line

KEY = "oneforeverybody"
SEED = 5283
NAME = "She Made One for Everybody Who Had Left"
DESCRIPTION = "There were three hundred people here once. There was a dam being built and there was a school. Then the dam was finished. The young ones went to Osaka, and the old ones died, and it got so quiet that you could hear the river in the kitchen. She came home to look after her father. The birds were eating her seeds, so she made a scarecrow, and put her father's clothes on it, and the neighbours said good morning to it. So she thought, oh. She made the neighbour next, who was dead, and sat her on the wall where she used to sit. She made two men who fished. There are more than three hundred of them now. They are waiting for a bus and they are mending the road. There is one up a pole. When the last two children left the school they each made a doll of themselves, in their own clothes, and sat it down at the desk, and it is still paying attention. She talks to all of them. She says that the lips are the hardest, and that if you get those wrong nobody looks alive. The core is the next one. She has not decided yet who it is."
ORIGIN = {
    "maker": "somebody with a needle and a lot of old clothes",
    "today": "if there is nobody there then say good morning all the same",
    "needs": "a big cloth head with button eyes, a stitched mouth that is only half done, a needle with a long thread hanging from it, and a spotted headscarf with a knot, a valley with steps cut in it for rice, wooden houses with heavy straw roofs, dolls everywhere with straw coming out at the wrists, two of them fishing, four waiting at a bus stop, three mending the road, one up a pole, a whole class of them at desks looking at a doll with a stick, one old couple on a wall, two scarecrows with their arms out and a bird on each, a line of washing, and one woman sitting on a box, sewing, who is the only one that is real",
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



FL = -500.0


def head(w):
    """a stuffed head: cloth in panels with a seam, a scarf round it, a face that is being sewn"""
    r = np.random.default_rng(300); w.part = "headscarf"
    dots = [W.unit(np.array(d)) for d in ((0.0, 0.9, 0.42), (-0.55, 0.74, 0.38), (0.55, 0.74, 0.38), (-0.88, 0.30, 0.35), (0.88, 0.30, 0.35), (-0.86, -0.25, 0.44), (0.86, -0.25, 0.44), (0.0, 0.75, -0.66), (0.7, 0.4, -0.6), (-0.7, 0.4, -0.6), (0.0, 0.0, -1.0), (0.75, -0.3, -0.6), (-0.75, -0.3, -0.6), (0.0, -0.7, -0.7))]
    def skin(x, y, d):
        if d[2] > 0.30 and (d[0] / 0.66) ** 2 + ((d[1] + 0.10) / 0.62) ** 2 < 1:
            return W.BLUE
        return GOLD if any(float(d @ q) > 0.965 for q in dots) else RUBY
    coat(w, skin, 1100, 484, size=(46, 15, 64)); w.part = "edge of the scarf"
    for i in range(46):
        a = math.tau * i / 46; f = lambda g: W.unit(np.array([0.68 * math.cos(g), 0.64 * math.sin(g) - 0.10, 0.0]) + Z * math.sqrt(max(0.05, 1 - min(0.93, (0.68 * math.cos(g)) ** 2 + (0.64 * math.sin(g) - 0.10) ** 2)))); d, e = f(a), f(a + 0.05); w.plate(d * 512, d, W.unit(e - d), (44, 26, 46), RUBY)
    K = lambda x, y: W.unit(np.array([x, y, math.sqrt(max(0.02, 1 - x * x - y * y))]))
    w.part = "knot"; d = K(0, -0.86)
    for e in (-1, 1):
        for q in range(3):
            w.plate(np.array([e * (46 + 40 * q), -490 - 16 * q * q * 0.5, 330 + 14 * q]), W.unit(np.array([0.2 * e, -0.5, 1.0])), W.unit(np.array([e, -0.35, 0])), (40 + 16 * q, 17, 38), RUBY if q != 1 else GOLD)
    w.plate(np.array([0, -486.0, 350.0]), W.unit(np.array([0, -0.5, 1.0])), X, (42, 26, 40), GOLD); w.part = "button eye"
    for e in (-1, 1):
        d = K(0.27 * e, 0.08); s = W.unit(np.cross(UP, d)); u = np.cross(d, s); w.ring(d * 524, d, 58, 22, 20, 17, JADE); w.plate(d * 514, d, u, (84, 12, 84), JADE)
        for a in (-1, 1):
            w.plate(d * 530, d, W.unit(s + u * a), (12, 9, 62 if a > 0 else 25), GOLD)
        w.part = "eyebrow"
        for q in range(4):
            b = K((0.15 + 0.08 * q) * e, 0.30 + 0.03 * math.sin(math.pi * q / 3)); w.plate(b * 508, b, W.unit(np.cross(UP, b)), (24, 22, 39), RUBY)
        w.part = "button eye"
    w.part = "nose"; ball(w, K(0, -0.06) * 506, 32, K(0, -0.06), RUBY, 17, 12); w.part = "stitched mouth that is half done"; M = [K(-0.33 + 0.055 * i, -0.33 - 0.10 * math.sin(math.pi * i / 12)) for i in range(13)]
    for i, (a, b) in enumerate(zip(M[:8], M[1:9])):
        w.plate((a + b) * 0.5 * 514, W.unit(a + b), W.unit(b - a), (34, 26, 32), GOLD)
        if i % 2 == 0:
            w.plate(a * 530, a, W.unit(np.cross(a, b - a)), (12, 9, 66), RUBY)
    w.part = "needle"; e0 = M[8] * 516; v = W.unit(np.array([0.72, 0.30, 0.62])); w.rod([e0 + v * 18, e0 + v * 190], 20, 20, 44, JADE, normal=UP); w.ring(e0 + v * 212, W.unit(np.cross(v, UP)), 22, 12, 10, 9, JADE); w.part = "long thread"; A = e0 + v * 212; w.rod([A, A + np.array([30.0, -60, 40]), A + np.array([10.0, -170, 60]), A + np.array([60.0, -290, 40]), A + np.array([30.0, -400, 60])], 10, 10, 34, GOLD, normal=Z)
    w.part = "stitch down the side"
    for i in range(15):
        g = -0.9 + 1.8 * i / 14
        for e in (-1, 1):
            d = W.unit(np.array([math.cos(g) * e, math.sin(g), -0.12])); w.plate(d * 508, d, Z, (9, 9, 44), GOLD)


def doll(w, c, f, T, H, k=0.62, hands=((0.3, -0.5), (0.3, -0.5)), sit=False, real=False):
    """a stuffed person: square head with a cloth hat, straw at the wrists and ankles"""
    f = W.unit(np.asarray(f, float)); s = np.cross(UP, f); w.part = "the one who is real" if real else "doll"; y = 34 * k if sit else 92 * k; b = c + UP * y
    w.plate(b + UP * 40 * k, f, UP, (62 * k, 40 * k, 84 * k), T); w.plate(b + UP * 112 * k, f, UP, (46 * k, 44 * k, 48 * k), W.BLUE); w.plate(b + UP * 141 * k, UP, f, (78 * k, 13 * k, 78 * k), H); w.plate(b + UP * 156 * k, UP, f, (42 * k, 18 * k, 42 * k), H)
    for e in (-1, 1):
        w.plate(b + UP * 117 * k + f * 26 * k + s * 11 * k * e, f, UP, (8 * k, 7 * k, 10 * k), JADE if H != JADE else RUBY); p = b + UP * 72 * k + s * 38 * k * e; h = hands[0 if e < 0 else 1]; q = p + (f * h[0] + UP * h[1] + s * 0.25 * e) * 62 * k; w.rod([p, q], 19 * k, 19 * k, 40 * k, T, normal=UP); w.plate(q + W.unit(q - p) * 13 * k, UP if abs((q - p)[1]) < 20 * k else f, W.unit(q - p), (17 * k, 9 * k, 24 * k), GOLD)
        if sit:
            w.rod([b + s * 17 * k * e + f * 20 * k, b + s * 17 * k * e + f * 66 * k, b + s * 17 * k * e + f * 68 * k - UP * 44 * k], 23 * k, 21 * k, 40 * k, H, normal=s)
        else:
            w.plate(b + s * 17 * k * e - UP * 38 * k, f, UP, (25 * k, 23 * k, 70 * k), H); w.plate(b + s * 17 * k * e - UP * 81 * k, f, UP, (19 * k, 15 * k, 16 * k), GOLD)


def valley(w):
    r = np.random.default_rng(30); w.part = "steps cut for rice"
    for k, R in enumerate((610, 700, 790, 880, 970)):
        n = int(math.tau * R / 92)
        for i in range(n):
            a = math.tau * i / n; y = FL + 46 * k * (1 if math.sin(a) < 0.55 else 0.0); c = on_(a, y, R)
            if np.linalg.norm(c) > 1080 or (math.sin(a) > 0.90 and R > 900):
                continue
            w.plate(c, UP, on_(a, 0, 1), (88, 17, 87), W.BLUE if (i // 5 + k) % 4 else JADE)
            if math.sin(a) < 0.55 and k:
                w.plate(on_(a, y - 25, R - 46), on_(a, 0, 1), UP, (88, 13, 32), W.BLUE)
            if (i // 5 + k) % 4 == 0:
                w.part = "rice"
                for q in range(3):
                    w.plate(c + on_(a + 1.5708, 26, 26 * (q - 1)), on_(a, 0, 1), UP, (7, 7, 36), GOLD)
                w.part = "steps cut for rice"


def house(w, a, R, y, T):
    o, t = on_(a, 0, 1), on_(a + 1.5708, 0, 1); c = on_(a, y, R); w.part = "wooden house"
    for x in (-1, 0, 1):
        w.plate(c - o * 56 + t * 66 * x + UP * 48, o, UP, (62, 12, 92), T if x else GOLD)
    for e in (-1, 1):
        w.plate(c + t * 102 * e + UP * 48, t, UP, (112, 12, 92), T)
    w.part = "heavy straw roof"
    for e in (-1, 1):
        for q in range(3):
            w.plate(c + o * e * (92 - 34 * q) + UP * (98 + 36 * q), W.unit(UP + o * e * 0.95), t, (54, 27, 262 - 34 * q), GOLD if q % 2 else W.BLUE)
    w.plate(c + UP * 206, UP, t, (30, 20, 200), RUBY)


def dolls(w):
    r = np.random.default_rng(5); up_ = lambda R: FL + 46 * [610, 700, 790, 880, 970].index(R) + 10
    house(w, 0.34, 880, up_(880), RUBY); house(w, math.pi - 0.36, 880, up_(880), RUBY); house(w, -0.28, 880, up_(880), W.BLUE); house(w, math.pi + 0.34, 880, up_(880), W.BLUE); house(w, -1.2, 880, up_(880), RUBY); house(w, math.pi + 1.15, 880, up_(880), RUBY)
    g = FL + 10
    w.part = "bus stop"; c = np.array([330.0, g, 640.0]); w.plate(c + UP * 96, Z, UP, (9, 9, 190), W.BLUE); w.ring(c + UP * 206, Z, 30, 10, 11, 11, RUBY); w.plate(c + UP * 206, Z, X, (32, 7, 11), GOLD); w.plate(c + X * 120 + UP * 26, UP, X, (40, 10, 190), GOLD)
    for i in range(3):
        doll(w, c + np.array([60.0 + 60 * i, 32, 4]), Z, (JADE, RUBY, GOLD)[i], (RUBY, GOLD, JADE)[i], 0.58, sit=True)
    doll(w, c + np.array([-54.0, 0, 20]), np.array([0.5, 0, 0.8]), JADE, GOLD, 0.62)
    for i, x in enumerate((-430.0, -330.0, -220.0)):
        c = np.array([x, g, 650.0 + 40 * (i % 2)]); doll(w, c, np.array([(0.8, -0.6, -0.8)[i], 0, 0.7]), (GOLD, JADE, RUBY)[i], (RUBY, GOLD, W.BLUE)[i], 0.66, ((0.7, 0.1), (0.7, -0.1))); w.part = "shovel"; f = W.unit(np.array([(0.8, -0.6, -0.8)[i], 0, 0.7])); w.rod([c + f * 52 + UP * 124, c + f * 78 + UP * 20], 8, 8, 40, GOLD, normal=np.cross(UP, f)); w.plate(c + f * 82 + UP * 14, f, UP, (28, 7, 32), W.BLUE)
    for i in range(3):
        for j in range(2):
            c = np.array([-90.0 + 96 * i, g, 660.0 + 92 * j]); doll(w, c - Z * 6, -Z + 0.001 * X, (RUBY, JADE, GOLD)[(i + j) % 3], (GOLD, RUBY, JADE)[(i + j) % 3], 0.46, ((0.6, 0.2), (0.6, 0.2) if i != 1 else (0.2, 1.0)), sit=True); w.part = "desk"; w.plate(c - Z * 50 + UP * 44, UP, X, (32, 7, 60), W.BLUE); w.plate(c - Z * 50 + UP * 20, Z, UP, (44, 7, 40), W.BLUE)
    doll(w, np.array([10.0, g, 540.0]), Z, W.BLUE, RUBY, 0.72, ((0.4, 0.7), (0.2, -0.5))); w.part = "stick"; w.rod([np.array([-22.0, g + 150, 560.0]), np.array([-60.0, g + 230, 580.0])], 6, 6, 30, GOLD, normal=Z)
    w.part = "pole"; c = on_(0.12, 0, 700) + UP * (up_(700)); w.plate(c + UP * 190, X, UP, (15, 15, 380), W.BLUE); w.plate(c + UP * 352, UP, Z, (12, 12, 130), RUBY); doll(w, c + UP * 176 - X * 34, X, JADE, RUBY, 0.62, ((0.5, 0.7), (0.5, 0.5)))
    for e, a in ((1, math.pi - 0.08), (-1, math.pi - 0.24)):
        o = on_(a, 0, 1); c = on_(a, up_(700) + 4, 690); doll(w, c, -o, (RUBY, JADE)[e > 0], GOLD, 0.62, ((0.7, 0.2), (0.7, 0.2)), sit=True); w.part = "fishing rod"; h = c - o * 48 + UP * 78; w.rod([h, h - o * 80 + UP * 74, h - o * 128 + UP * 88], 7, 6, 36, GOLD, normal=on_(a + 1.5708, 0, 1)); w.rod([h - o * 128 + UP * 86, h - o * 130 - UP * 150], 5, 5, 40, W.BLUE, normal=o)
    for a in (0.52, 0.60):
        doll(w, on_(a, up_(700) + 26, 720), -on_(a, 0, 1), (GOLD, RUBY)[a > 0.55], JADE, 0.6, sit=True)
    w.part = "wall to sit on"; w.plate(on_(0.56, up_(700) + 12, 728), UP, on_(0.56 + 1.5708, 0, 1), (42, 24, 170), W.BLUE)
    for a in (-0.72, math.pi + 0.75, -1.57, 0.02, math.pi + 0.08):
        o = on_(a, 0, 1); t = on_(a + 1.5708, 0, 1); c = on_(a, up_(790), 770); w.part = "scarecrow"; w.plate(c + UP * 74, o, UP, (12, 12, 150), GOLD); w.plate(c + UP * 108, o, t, (24, 21, 170), JADE); w.plate(c + UP * 92, o, UP, (58, 25, 70), RUBY); w.plate(c + UP * 154, o, UP, (36, 34, 38), W.BLUE); w.plate(c + UP * 178, UP, t, (72, 11, 72), GOLD); w.part = "bird"; b = c + t * 66 + UP * 132; w.plate(b, W.unit(UP + t * 0.3), t, (16, 18, 28), JADE); w.plate(b + UP * 15 + t * 11, t, UP, (13, 13, 14), JADE); w.plate(b + UP * 15 + t * 22, UP, t, (6, 6, 11), GOLD)
    w.part = "washing"; A, B = on_(math.pi - 0.62, up_(790) + 130, 800), on_(math.pi - 0.88, up_(790) + 130, 800)
    for p in (A, B):
        w.plate(p - UP * 60, Z, UP, (9, 9, 130), GOLD)
    w.rod([A, B], 5, 5, 50, W.BLUE, normal=UP)
    for q in range(4):
        p = A + (B - A) * (q + 0.5) / 4 - UP * 32; w.plate(p, W.unit(np.cross(UP, B - A)), UP, (38, 7, 54), (RUBY, JADE)[q % 2])
    c = np.array([190.0, g, 770.0]); w.part = "box to sit on"; w.plate(c + UP * 15, UP, X, (50, 32, 50), GOLD); f = W.unit(np.array([-0.45, 0, 0.9])); w.part = "the one who is real"; man(w, c - f * 10, f, JADE, 0.86, GOLD, ((0.6, 0.0), (0.6, 0.1)), RUBY); w.part = "sewing"; w.plate(c + f * 72 + UP * 96, W.unit(UP + f), f, (46, 12, 50), W.BLUE); w.rod([c + f * 84 + UP * 108, c + f * 92 + UP * 140], 6, 6, 20, GOLD, normal=X)


def build(w):
    head(w)
    dolls(w)
    valley(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "headscarf", "edge of the scarf", "knot", "button eye", "eyebrow", "nose", "stitched mouth that is half done", "needle", "long thread", "stitch down the side", "steps cut for rice", "rice", "wooden house", "heavy straw roof", "doll", "bus stop", "shovel", "desk", "stick", "pole", "fishing rod", "wall to sit on", "scarecrow", "bird", "washing", "box to sit on", "the one who is real", "sewing")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Fiveroofs", "membrane": "Carpstreamers", "cytoplasm": ("Teahouse", "even"), "sky": "Gateways"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Crane", "element": "Time", "count": 4},
    {"species": "Hedgehog", "element": "Charge", "count": 4},
    {"species": "Silkmoth", "element": "Space", "count": 4},
]
HIVES = []
