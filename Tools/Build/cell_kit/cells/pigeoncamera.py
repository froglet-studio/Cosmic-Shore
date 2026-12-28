"""The sky over a small town in Germany in 1908, at about a hundred metres, on the way home."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "pigeoncamera"
SEED = 5310
NAME = "In Every One of Them You Can See the Ends of His Wings"
DESCRIPTION = "He was a chemist, and he used to send out medicines by pigeon, because it was quicker. One day one of the pigeons got lost in the fog, and came back after four weeks, very fat, and he began to wonder where they went. So he made a camera. It weighed about as much as three eggs. It had a rubber ball full of air that went down slowly, and when it was empty the shutter clicked, and it went on the front of a pigeon on a small leather harness with the lens in the middle. You could not tell him what to take. He took a roof, and then a river, and then a very good one of a palace garden, all on a slope, because he was going round a corner. In most of them there is a wing down each side that is out of focus. They showed them at the great exhibitions, and when the pigeon came back in to his loft you could buy the pictures as postcards. Then aeroplanes learned to do it. The core is the pigeon. He is not interested in photography. He is going home for his dinner, and all the pictures are of the way there."
ORIGIN = {
    "maker": "a chemist who had lost one in the fog",
    "today": "if the ball is empty then the shutter goes",
    "needs": "a fat round pigeon coming straight at you with a small camera strapped to the front of him and his two wings out, a town far down below with rows of roofs and a square with a church, a palace with a garden in patterns, a river with two bridges and a barge, a train with smoke, seven photographs hung round the wall that all lean and have a wing on each side, a loft on a pole with pigeons at its little doors, a man with a watch and a bag of corn, clouds, two postcards with stamps, a small old aeroplane, a rubber ball with a tube, and a bottle of medicine that did not get there",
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


def pigeon(w):
    w.part = "breast of the pigeon"; n = 1000
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n; q = math.sqrt(1 - y * y); a = 2.399963 * i; d = np.array([q * math.cos(a), y, q * math.sin(a)]); down = W.unit(-UP + d * d[1] + 0.001 * X)
        T = RUBY if 0.50 < d[1] < 0.80 else W.BLUE; w.plate(d * (478 + 6 * (i % 3)), W.unit(d - 0.30 * down), down, (40, 9, 56), T)
    w.part = "head of the pigeon"; c = np.array([0.0, 540.0, 210.0]); m = 330
    for i in range(m):
        y = 1 - 2 * (i + 0.5) / m; q = math.sqrt(1 - y * y); a = 2.399963 * i; d = np.array([q * math.cos(a), y, q * math.sin(a)]); p = c + d * np.array([164, 172, 176])
        if np.linalg.norm(p) > 508:
            w.plate(p, d, W.unit(np.cross(d, X) + 0.01), (30, 12, 36), JADE if d[1] > -0.35 else RUBY)
    for e in (-1, 1):
        w.part = "eye of the pigeon"; d = W.unit(np.array([0.82 * e, 0.18, 0.62])); p = c + d * np.array([170, 178, 182]); w.ring(p + d * 6, d, 32, 12, 18, 13, GOLD); w.plate(p + d * 12, d, UP, (36, 12, 36), JADE)
    w.part = "beak"
    for q in range(4):
        w.plate(c + np.array([0.0, -22 - 11 * q, 184 + 26 * q]), W.unit(np.array([0, -0.3, 1.0])), X, (40 - 7 * q, 26, 48 - 9 * q), GOLD)
    for e in (-1, 1):
        w.plate(c + np.array([18.0 * e, 14, 186]), Z, UP, (26, 18, 30), W.BLUE)
    def arm(e, t):
        return np.array([e * (455 + 585 * t), 150 + 330 * math.sin(2.05 * t) - 170 * t, 70 - 150 * t])

    for e in (-1, 1):
        w.part = "wing of the pigeon"; n = 24
        for q in range(n):
            t = (q + 0.5) / n; b = arm(e, t); v = W.unit(np.array([e * (-0.12 + 1.15 * max(0, t - 0.45)), -1.0, -0.15])); L = 235 + 50 * math.sin(math.pi * t) - 40 * max(0, t - 0.8) * 5
            for k in range(3):
                p = b + v * (24 + L * (k + 0.5) / 3)
                if 520 < np.linalg.norm(p) < 1120:
                    w.plate(p + Z * 8 * (q % 2), Z, v, (30 - 2 * k, 9, L / 3 * 0.95), JADE if k == 2 else W.BLUE if q % 2 else RUBY)
        w.part = "bone of the wing"; w.rod([arm(e, q / 10) + UP * 12 for q in range(11)], 40, 26, 54, W.BLUE, normal=Z)
    w.part = "foot of the pigeon"
    for e in (-1, 1):
        b = np.array([110.0 * e, -478, 190]); w.rod([b, b + np.array([4.0 * e, -52, 30])], 16, 16, 40, GOLD, normal=Z)
        for q in (-1, 0, 1):
            w.rod([b + np.array([4.0 * e, -58, 34]), b + np.array([4.0 * e + 30 * q, -72, 74])], 9, 9, 26, GOLD, normal=UP)


def camera(w):
    c = np.array([0.0, -70.0, 540.0]); w.part = "camera on the front of him"
    w.plate(c, Z, X, (150, 70, 236), RUBY)
    for y in (-72, 72):
        w.plate(c + UP * y + Z * 38, Z, X, (13, 9, 236), GOLD)
    for x in (-112, 112):
        w.plate(c + X * x + Z * 38, Z, UP, (13, 9, 130), GOLD)
    w.part = "lens"; w.ring(c + Z * 50, Z, 56, 24, 32, 22, GOLD); w.ring(c + Z * 58, Z, 38, 12, 34, 16, JADE); w.plate(c + Z * 46, Z, UP, (58, 8, 58), JADE); w.plate(c + np.array([13.0, 15, 54]), Z, UP, (16, 7, 16), W.BLUE); w.part = "strap of the harness"
    for e in (-1, 1):
        for s in (-1, 1):
            p = []
            for q in range(7):
                t = q / 6; d = W.unit(np.array([e * (0.24 + 0.72 * t), -0.14 + s * (0.14 + 0.52 * t), 1.0 - 0.75 * t])); p.append(d * 510)
            w.rod(p, 26, 10, 56, GOLD, normal=W.unit(np.array([0.6 * e, 0.3 * s, 1.0])))
    w.part = "rubber ball with a tube"; b = c + np.array([-172.0, -46, 0]); w.rod([c + np.array([-120.0, -20, 0]), c + np.array([-140.0, -14, 14]), b + UP * 30], 8, 8, 20, JADE, normal=Z)
    for i in range(34):
        y = 1 - 2 * (i + 0.5) / 34; q = math.sqrt(1 - y * y); a = 2.399963 * i; d = np.array([q * math.cos(a), y, q * math.sin(a)]); w.plate(b + d * 28, d, W.unit(np.cross(d, UP) + 0.01 * X), (16, 7, 16), JADE)


def town(w):
    r = np.random.default_rng(9)
    river = lambda x: 640 + 60 * math.sin(x / 170.0)
    w.part = "river"
    for q in range(34):
        x = -590 + 36 * q; z = river(x)
        for k in (-1, 1):
            w.plate(np.array([x, FL - 6, z + 24 * k]), UP, W.unit(np.array([1.0, 0, 60 / 170 * math.cos(x / 170)])), (46, 9, 34), JADE)
    w.part = "bridge"
    for x in (-250.0, 230.0):
        for q in range(5):
            w.plate(np.array([x, FL + 14 + 8 * (2 - abs(q - 2)), river(x) - 52 + 26 * q]), UP, Z, (30, 10, 25), GOLD)
    w.part = "barge"; w.plate(np.array([20.0, FL + 8, river(20) + 4]), UP, X, (24, 14, 74), RUBY); w.plate(np.array([-14.0, FL + 22, river(-14) + 4]), UP, X, (18, 12, 18), GOLD)
    w.part = "house a long way down"
    for i in range(-14, 15):
        for j in range(-14, 15):
            x, z = 60.0 * i + 12 * math.sin(j), 60.0 * j + 12 * math.sin(1.7 * i); R = math.hypot(x, z)
            if R > 850 or abs(z - river(x)) < 78 and abs(x) < 640 or (x + 300) ** 2 + (z - 480) ** 2 < 130 ** 2 or (x - 330) ** 2 + (z - 430) ** 2 < 165 ** 2 or 758 < z < 806 or (i * 5 + j * 3) % 11 == 0:
                continue
            t = 0.4 * math.sin(i * 0.5 + j * 0.3); d = np.array([math.cos(t), 0, math.sin(t)]); s = np.cross(UP, d); h = 16 + 10 * r.random(); w.part = "house a long way down"; w.plate(np.array([x, FL + h / 2 - 8, z]), UP, d, (24, h, 38), W.BLUE); w.part = "roof"
            for e in (-1, 1):
                w.plate(np.array([x, FL + h + 1, z]) + s * 9 * e, W.unit(UP + s * 0.95 * e), d, (24, 5, 44), RUBY if (i + 2 * j) % 5 else GOLD)
    w.part = "church in the square"; c = np.array([-300.0, FL, 480.0]); w.plate(c + UP * 34, UP, X, (44, 70, 90), W.BLUE); w.plate(c + X * 62 + UP * 58, UP, X, (36, 118, 36), W.BLUE); w.plate(c + X * 62 + UP * 136, UP, X, (22, 40, 22), JADE); w.plate(c + X * 62 + UP * 172, UP, X, (9, 34, 9), GOLD)
    for e in (-1, 1):
        w.plate(c + UP * 84 + Z * 14 * e, W.unit(UP + Z * e), X, (42, 8, 92), RUBY)
    for q in range(9):
        a = math.tau * q / 9; w.part = "tree in the square"; w.plate(c + on_(a, 12, 104), UP, X, (22, 26, 22), JADE)
    w.part = "palace"; c = np.array([330.0, FL, 350.0])
    for x in (-72, 0, 72):
        w.plate(c + X * x + UP * 26, UP, X, (44, 52, 68), W.BLUE); w.plate(c + X * x + UP * 57, UP, X, (50, 9, 70), JADE if x else GOLD)
    w.part = "palace garden in patterns"; c = np.array([330.0, FL, 480.0])
    for R, n, T in ((24, 9, GOLD), (52, 16, JADE), (82, 24, RUBY)):
        w.ring(c + UP * 2, UP, R, 9, 13, n, T)
    for q in range(8):
        a = math.tau * q / 8; w.plate(c + on_(a, 2, 110), UP, on_(a, 0, 1), (10, 9, 26), JADE)
    w.part = "train with smoke"
    for q in range(6):
        w.plate(np.array([-170.0 + 66 * q, FL + 14, 782.0]), UP, X, (24, 24, 56), RUBY if q else JADE)
    w.plate(np.array([-184.0, FL + 34, 782.0]), UP, X, (11, 16, 11), GOLD)
    for q in range(6):
        w.ring(np.array([-178.0 + 22 * q, FL + 58 + 11 * q, 782.0]), UP, 8 + 3 * q, 8, 7, 7 + q, W.BLUE)
    w.part = "railway line"
    for q in range(30):
        x = -390 + 27 * q; w.plate(np.array([x, FL - 4, 782.0]), UP, Z, (9, 6, 34), GOLD)


def photographs(w):
    for i in range(8):
        a = (0.12, -0.42, -0.98, -1.5, -2.1, -2.68, 3.05, 0.60)[i]; y = (-190, -130, 120, -60, 150, -120, -190, -260)[i]; c = on_(a, y, 900); o = -on_(a, 0, 1); s = np.cross(o, UP); tilt = (0.16, -0.2, 0.12, 0.2, -0.14, 0.22, -0.18, -0.12)[i]; x = W.unit(s * math.cos(tilt) + UP * math.sin(tilt)); u = W.unit(np.cross(x, o)); u = u if u[1] > 0 else -u; w.part = "photograph"
        w.plate(c, o, x, (150, 8, 240), W.BLUE); w.part = "edge of a photograph"
        for e in (-1, 1):
            w.plate(c + u * 80 * e + o * 3, o, x, (10, 14, 256), GOLD); w.plate(c + x * 124 * e + o * 3, o, u, (10, 14, 148), GOLD)
        w.part = "wing in a photograph"
        for e in (-1, 1):
            for q in range(4):
                w.plate(c + o * 10 + x * e * (102 - 15 * q) + u * (12 - 13 * q), o, W.unit(u - x * 0.35 * e), (12, 7, 74 - 13 * q), JADE)
        w.part = "place in a photograph"
        for q in range(5 + i % 3):
            w.plate(c + o * 9 + x * (-38 + 19 * (q % 5)) + u * (-34 + 34 * ((q * 2 + i) % 3)), o, W.unit(x + u * 0.5 * (q % 2)), (17, 7, 17 + 9 * (q % 3)), (RUBY, GOLD, RUBY)[(q + i) % 3])


def small_things(w):
    w.part = "loft on a pole"; b = np.array([600.0, FL, 330.0]); w.rod([b, b + UP * 270], 24, 24, 56, RUBY, normal=Z); c = b + UP * 330; f = W.unit(np.array([-0.5, 0, 0.86])); s = np.cross(UP, f)
    for x in (-1, 0, 1):
        for q in range(2):
            w.plate(c + s * 52 * x + UP * (-28 + 54 * q), f, UP, (50, 86, 52), W.BLUE); w.part = "little door"; w.plate(c + s * 52 * x + UP * (-32 + 54 * q) + f * 46, f, UP, (20, 6, 28), JADE); w.plate(c + s * 52 * x + UP * (-50 + 54 * q) + f * 54, UP, s, (16, 5, 34), GOLD); w.part = "loft on a pole"
    for e in (-1, 1):
        w.plate(c + UP * 78 + s * 44 * e, W.unit(UP + s * 0.55 * e), f, (106, 11, 122), RUBY)
    w.part = "pigeon at his door"
    for x, q in ((-1, 0), (1, 1)):
        p = c + s * 52 * x + UP * (-36 + 54 * q) + f * 62; w.plate(p, f, UP, (17, 24, 19), W.BLUE); w.plate(p + UP * 15 + f * 8, f, UP, (11, 12, 11), JADE)
    w.part = "man with a watch and a bag of corn"; folk(w, np.array([500.0, FL + 2, 560.0]), W.unit(np.array([-0.4, 0, 0.9])), JADE, 1.05, GOLD, ((0.8, 0.5), (0.3, -0.8)), RUBY); w.plate(np.array([470.0, FL + 36, 590.0]), Z, UP, (30, 24, 38), GOLD); w.ring(np.array([533.0, FL + 100, 610.0]), Z, 11, 6, 6, 9, GOLD)
    w.part = "cloud"
    for a, y, R in ((0.35, 330, 850), (2.8, 370, 850), (4.3, 300, 850), (5.4, 380, 850)):
        c = on_(a, y + 130, R - 60); s = on_(a + 1.57, 0, 1)
        for q in range(5):
            w.ring(c + s * (-104 + 52 * q) + UP * 20 * (q % 2), UP, 34 + 8 * (2 - abs(q - 2)), 22, 24, 11, W.BLUE)
    w.part = "small old aeroplane"; c = np.array([-430.0, 560.0, 430.0]); g = W.unit(np.array([0.9, 0.05, 0.4])); s = W.unit(np.cross(UP, g)); w.plate(c, UP, g, (18, 18, 130), GOLD)
    for y in (-20, 26):
        for e in (-1, 1):
            w.plate(c + g * 30 + UP * y + s * 60 * e, UP, s, (38, 6, 112), RUBY)
    for e in (-1, 1):
        w.plate(c + g * 30 + UP * 3 + s * 84 * e, s, UP, (7, 7, 38), GOLD)
    w.plate(c - g * 66 + UP * 4, UP, s, (24, 5, 66), RUBY); w.plate(c - g * 70 + UP * 24, s, UP, (24, 5, 30), RUBY); w.plate(c + g * 72, g, W.unit(UP + s), (9, 5, 74), JADE)
    w.part = "bottle of medicine"; c = np.array([-470.0, FL + 4, 640.0]); w.ring(c + UP * 38, UP, 24, 66, 9, 11, JADE); w.ring(c + UP * 82, UP, 9, 24, 7, 8, JADE); w.plate(c + UP * 100, UP, X, (20, 12, 20), GOLD); w.plate(c + UP * 38 + Z * 32, Z, UP, (30, 5, 34), W.BLUE)
    w.part = "postcard with a stamp"
    for x, z, t in ((-360.0, 730.0, 0.4), (-430.0, 740.0, -0.3)):
        c = np.array([x, FL + 40, z]); d = np.array([math.cos(t), 0, math.sin(t)]); w.plate(c, UP, d, (54, 5, 84), W.BLUE); q = np.cross(UP, d); w.plate(c + UP * 6 + d * 28 - q * 14, UP, d, (18, 5, 15), RUBY)
        for k in range(3):
            w.plate(c + UP * 6 - d * 14 + q * (-12 + 12 * k), UP, d, (4, 5, 42), JADE)


def build(w):
    pigeon(w)
    camera(w)
    photographs(w)
    small_things(w)
    town(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "breast of the pigeon", "head of the pigeon", "eye of the pigeon", "beak", "wing of the pigeon", "bone of the wing", "foot of the pigeon", "camera on the front of him", "lens", "strap of the harness", "rubber ball with a tube", "river", "bridge", "barge", "house a long way down", "roof", "church in the square", "tree in the square", "palace", "palace garden in patterns", "train with smoke", "railway line", "photograph", "edge of a photograph", "wing in a photograph", "place in a photograph", "loft on a pole", "little door", "pigeon at his door", "man with a watch and a bag of corn", "cloud", "small old aeroplane", "bottle of medicine", "postcard with a stamp")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Reels", "membrane": "Postroom", "cytoplasm": ("Feather", "rings"), "sky": "Hewasageneral"}
FLORA = [
    {"species": "QuakingGrass", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Lupin", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Birch", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hops", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.51},
]
FAUNA = [
    {"species": "Agapornis", "element": "Mass", "count": 3},
    {"species": "Merops", "element": "Time", "count": 2},
    {"species": "Fregata", "element": "Charge", "count": 3},
    {"species": "Weaver", "element": "Space", "count": 4},
]
HIVES = []
