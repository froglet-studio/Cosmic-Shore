"""A very small spacecraft on its second time round the world, in March 1965."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "pocketsandwich"
SEED = 5366
NAME = "Where Did That Come From, He Said"
DESCRIPTION = "There was proper space food. It was in little cubes, and it came in tubes, and a lot of people had spent a long time on it. An hour and fifty two minutes after they had left, one of the two men took a corned beef sandwich out of his pocket. It was on rye. A friend of theirs had bought it from a shop near the launch pad two days before. He asked the other one if he would like it. The other one had a bite, and it began to come apart, and there is nothing in space to stop a crumb. They go behind the switches. So he put it away again. It had lasted about thirty seconds. There was a meeting in Congress about it, and somebody there called it the thirty million dollar sandwich, and somebody very senior had to stand up and say that they had taken steps to prevent corned beef sandwiches in future. The core is what was in it, and it can see out through the bite."
ORIGIN = {
    "maker": "an astronaut with a pocket, and a friend near a sandwich shop",
    "today": "take something nice in case the dinner is not",
    "needs": "one very big corned beef sandwich on rye with a bite out of it, crumbs going everywhere, two men in space suits strapped in on the left and on the right who are not looking at each other, walls all covered with switches and dials with the crumbs behind them, a round window with the world in it, cubes of proper dinner in bags, a tube with a straw, a slice of gherkin that has got away, mustard in beads, a glove, a pencil on a string, a checklist with nothing on it about sandwiches, a table far below with nine men round it having a meeting, a photograph of the sandwich on an easel, a man standing up to promise, a hammer for keeping order, a shop with a queue, and one ant",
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
FLOOR = -800.0


def slab(x, y):
    """Below zero inside the outline of a slice of a loaf, square below and round above."""
    if y > 120:
        return max(math.hypot(x / 545, (y - 120) / 400) - 1, abs(x) / 545 - 1)
    return max(abs(x) / (500 + 45 * max(0, y + 60) / 180) - 1, (-y - 500) / 500)


def bitten(x, y):
    return min(math.hypot(x + 395, y - 345) - 205, math.hypot(x + 235, y - 470) - 125, math.hypot(x + 520, y - 175) - 120)


TURN = np.array([[math.cos(0.62), 0, math.sin(0.62)], [0, 1, 0], [-math.sin(0.62), 0, math.cos(0.62)]])     # so that you can see what is in it


def sandwich(w):
    def put(c, n, u, size, team):
        w.plate(TURN @ c, TURN @ n, TURN @ u, size, team)

    r = np.random.default_rng(1965)
    for side in (1, -1):
        z = 512.0 * side
        for i in range(-11, 12):
            for j in range(-10, 11):
                x, y = 50.0 * i, 51.0 * j; s = slab(x, y); hole = bitten(x, y) if side > 0 else 99
                if s > -0.02 or hole < 0:
                    continue
                edge = s > -0.10; w.part = "crust" if edge else "slice of rye bread"; put(np.array([x, y, z + side * 5 * math.sin(3 * i + 2 * j)]), W.unit(np.array([0.03 * r.normal(), 0.03 * r.normal(), side])), UP, (49, 34, 48), GOLD if edge else W.BLUE)
                if not edge and (i * 5 + j * 3) % 4 == 0 and side > 0:
                    w.part = "seed in the bread"; put(np.array([x + r.uniform(-14, 14), y + r.uniform(-14, 14), z + 27]), Z, np.array([r.normal(), r.normal(), 0.01]), (9, 8, 22), RUBY)
                if side > 0 and hole < 34:
                    w.part = "tooth mark"; put(np.array([x, y, z + 25]), Z, UP, (26, 12, 26), GOLD)
    w.part = "corned beef"
    for k in range(8):
        z = -420 + 118 * k; n = 78
        for q in range(n):
            a = math.tau * q / n; ca, sa = math.cos(a), math.sin(a); R = 540 + 34 * math.sin(7 * a + 2.1 * k) + 16 * math.sin(17 * a + k); x, y = ca * R * 1.02, sa * R * (0.98 if sa > 0 else 0.99); p = np.array([x, y, z + 30 * math.sin(5 * a + k)])
            if bitten(x, y) < -20 and z > 150:
                continue
            put(p, W.unit(np.array([ca, sa, 0.5 * math.sin(9 * a + k)])), np.array([-sa, ca, 0.001]), (92, 16, 44), RUBY if (q // 6 + k) % 4 else W.BLUE)
    w.part = "mustard"
    for q in range(20):
        a = math.tau * q / 20; R = 585; p = np.array([math.cos(a) * R, math.sin(a) * R, 330 + 60 * math.sin(3 * q)])
        if bitten(p[0], p[1]) > 0:
            put(p, W.unit(p * np.array([1, 1, 0])), UP + 0.01 * X, (30, 18, 40), GOLD)


def crumbs(w):
    r = np.random.default_rng(3); w.part = "crumb"
    for q in range(300):
        d = W.unit(TURN @ np.array([-0.62, 0.62, 0.65]) + r.normal(0, 0.62, 3)) if q % 3 else W.unit(r.normal(0, 1, 3)); p = d * r.uniform(700, 1060)
        if (abs(p[0]) < 300 and abs(p[1]) < 330 and p[2] > 700) or p[1] < -720:
            continue
        k = r.uniform(9, 24); w.plate(p, W.unit(r.normal(0, 1, 3)), W.unit(r.normal(0, 1, 3)), (k, k * 0.8, k), GOLD if q % 4 else W.BLUE)
    w.part = "bead of mustard"
    for q in range(9):
        p = np.array([-300.0 - 42 * q, 560 - 30 * q + 34 * (-1) ** q, 640 - 14 * q])
        for i in range(8):
            v = 1 - 2 * (i + 0.5) / 8; t = math.sqrt(1 - v * v); d = np.array([t * math.cos(2.4 * i), v, t * math.sin(2.4 * i)]); w.plate(p + d * 13, d, W.unit(np.cross(d, UP) + 0.01 * X), (13, 5, 13), GOLD)
    w.part = "gherkin that got away"; c = np.array([-450.0, 690.0, 420.0]); g = W.unit(np.array([0.4, 0.3, 1.0])); w.ring(c, g, 52, 16, 13, 18, JADE); w.ring(c, g, 26, 13, 22, 9, JADE); w.plate(c, g, UP, (22, 11, 22), W.BLUE)


def spaceman(w, x, look):
    """Strapped into a seat, looking out of the way."""
    e = 1 if x > 0 else -1; c = np.array([x, -300.0, 560.0]); f = W.unit(np.array([-0.75 * e, 0, 0.6])); s = np.cross(UP, f); w.part = "seat"
    for k in range(5):
        w.plate(c - f * 74 + UP * (62 * k - 60), f, s, (58, 18, 190), JADE if k % 2 else W.BLUE)
    w.plate(c - UP * 96 + f * 10, UP, s, (170, 18, 190), JADE); w.part = "man in a space suit"
    for k in range(4):
        w.ring(c + UP * (44 * k - 60), UP, 62 + 8 * (k == 2), 41, 14, 14, W.BLUE)
    for t in (-1, 1):
        w.rod([c - UP * 70 + s * 34 * t, c - UP * 62 + s * 42 * t + f * 92, c - UP * 150 + s * 44 * t + f * 118, c - UP * 220 + s * 44 * t + f * 112], 46, 46, 44, W.BLUE, normal=s); w.plate(c - UP * 236 + s * 44 * t + f * 132, UP, f, (46, 26, 82), GOLD); w.rod([c + UP * 74 + s * 74 * t, c + UP * 10 + s * 96 * t + f * 40, c - UP * 10 + s * 58 * t + f * 112], 38, 38, 42, W.BLUE, normal=s); w.plate(c - UP * 8 + s * 52 * t + f * 134, UP, f, (30, 24, 34), RUBY); w.plate(c + UP * 20 + s * 26 * t + f * 76, f, UP, (15, 8, 150), GOLD)
    h = c + UP * 156; g = W.unit(f + s * look); w.ring(c + UP * 98, UP, 48, 15, 15, 14, RUBY); w.part = "helmet"
    for i in range(54):
        v = 1 - 2 * (i + 0.5) / 54; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)])
        if d @ g < 0.55:
            w.plate(h + d * 62, d, W.unit(np.cross(d, UP) + 0.01 * X), (28, 9, 28), W.BLUE)
    w.part = "face in the helmet"; w.plate(h + g * 14, g, UP, (62, 40, 66), GOLD)
    for t in (-1, 1):
        w.plate(h + g * 38 + np.cross(UP, g) * 14 * t + UP * 9, g, UP, (9, 6, 10), JADE)
    w.plate(h + g * 38 - UP * 15, g, np.cross(UP, g), (5, 6, 24), RUBY)


def cabin(w):
    r = np.random.default_rng(12); w.part = "wall of switches"
    for q in range(26):
        a = 2.42 + 4.58 * q / 25
        for k in range(9):
            y = -470 + 112 * k; R = 960 - 0.00042 * (y - 20) ** 2; p = on_(a, y, R)
            if np.linalg.norm(p) > 1085:
                p = p * 1085 / np.linalg.norm(p)
            f = W.unit(-p * np.array([1, 0.4, 1])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "wall of switches"; w.plate(p, f, s, (106, 13, 148), W.BLUE); m = (q * 3 + k * 5) % 6
            if m == 0:
                w.part = "dial"; w.ring(p + f * 13, f, 31, 11, 9, 14, GOLD); g = s * math.cos(q + k) + u * math.sin(q + k); w.plate(p + f * 15 + g * 11, f, g, (6, 5, 25), RUBY)
            elif m in (1, 4):
                w.part = "switch"
                for i in range(4):
                    w.plate(p + f * 19 + s * (31 * i - 46) + u * 14, W.unit(f + u * (0.5 if (i + q) % 3 else -0.5)), u, (11, 10, 26), JADE if m == 1 else GOLD)
                    w.plate(p + f * 11 + s * (31 * i - 46) - u * 24, f, s, (9, 5, 20), W.BLUE if i % 2 else RUBY)
            elif m == 3:
                w.part = "light"
                for i in range(6):
                    w.plate(p + f * 11 + s * (38 * (i % 3) - 38) + u * (22 - 44 * (i // 3)), f, s, (20, 8, 26), (RUBY, JADE, GOLD)[(i + q) % 3])
    c = np.array([-690.0, 330.0, 420.0]); f = W.unit(-c * np.array([1, 0.5, 0.4])); w.part = "round window"; w.ring(c, f, 152, 34, 30, 30, GOLD); w.part = "world in the window"
    for i in range(80):
        v = (i + 0.5) / 80; R = 128 * math.sqrt(v); a = 2.399963 * i; s = W.unit(np.cross(UP, f)); u = np.cross(f, s); p = c + (s * math.cos(a) + u * math.sin(a)) * R - f * 10; w.plate(p, f, s, (27, 7, 27), JADE if math.sin(0.04 * R * math.cos(a) + 1) * math.sin(0.05 * R * math.sin(a)) > 0.12 else W.BLUE)
    w.part = "cube of dinner"
    for q in range(10):
        p = np.array([560.0 - 34 * (q % 5), 540.0 + 62 * (q // 5) + 9 * (q % 2), 520.0 + 12 * (q % 3)]); w.plate(p, W.unit(r.normal(0, 1, 3)), W.unit(r.normal(0, 1, 3)), (30, 28, 30), (RUBY, JADE, GOLD)[q % 3])
    w.part = "tube with a straw"; c = np.array([400.0, 660.0, 480.0]); g = W.unit(np.array([0.6, 0.6, 0.3])); w.rod([c, c + g * 60, c + g * 120], 44, 26, 38, W.BLUE, normal=Z); w.rod([c + g * 122, c + g * 160, c + g * 170 + X * 40], 11, 11, 24, RUBY, normal=Z); w.part = "pencil on a string"; c = np.array([330.0, -560.0, 600.0]); w.rod([c, c + np.array([30.0, 50, 10]), c + np.array([60.0, 100, 20])], 15, 15, 34, GOLD, normal=Z); w.rod([c, c + np.array([-60.0, -20, 0]), c + np.array([-90.0, 50, -10]), c + np.array([-160.0, 30, -10])], 4, 4, 30, W.BLUE, normal=Z); w.part = "glove"; c = np.array([-330.0, -590.0, 610.0]); w.plate(c, W.unit(Z + UP * 0.4), UP, (44, 17, 50), RUBY)
    for q in range(4):
        w.plate(c + np.array([13.0 * (q - 1.5), 42 + 4 * (q % 2), -14]), W.unit(Z + UP * 0.4), W.unit(UP + X * 0.12 * (q - 1.5)), (10, 13, 34), RUBY)
    w.plate(c + np.array([33.0, 6, 0]), Z, W.unit(UP + X), (11, 13, 32), RUBY); w.part = "checklist"; c = np.array([60.0, -640.0, 640.0]); n = W.unit(Z + UP * 0.9); w.plate(c, n, UP, (92, 6, 74), W.BLUE); u = W.unit(UP - n * n[1])
    for k in range(5):
        w.plate(c + n * 7 + u * (34 - 16 * k) + X * 8, n, X, (6, 5, 46), JADE); w.plate(c + n * 7 + u * (34 - 16 * k) - X * 27, n, X, (9, 5, 9), RUBY)


def meeting(w):
    y = FLOOR; w.part = "floor of the meeting"
    for i in range(-10, 11):
        for j in range(-10, 11):
            x, z = 74.0 * i, 74.0 * j
            if math.hypot(x, z) < 780:
                w.plate(np.array([x, y - 10, z]), UP, X, (71, 13, 71), W.BLUE if (i + j) % 4 else JADE)
    w.part = "table for a meeting"
    for q in range(11):
        a = math.pi / 2 + 0.17 * (q - 5); w.plate(on_(a, y + 46, 560), UP, on_(a, 0, 1), (92, 12, 84), GOLD); w.plate(on_(a, y + 20, 590), on_(a, 0, 1), UP, (92, 9, 40), RUBY)
    w.part = "man at the meeting"
    for q in range(9):
        a = math.pi / 2 + 0.20 * (q - 4); c = on_(a, y, 475)
        folk(w, c, on_(a, 0, 1), (JADE, RUBY, W.BLUE)[q % 3], 0.92, GOLD, ((0.8, 0.0), (0.8, 0.9 if q == 6 else 0.0)), W.BLUE)
    w.part = "hammer for order"; c = on_(math.pi / 2, y + 70, 575); w.plate(c, UP, X, (20, 20, 44), RUBY); w.plate(c + Z * 34, UP, Z, (9, 9, 50), GOLD); w.part = "easel"; c = np.array([-330.0, y, 700.0])
    for e in (-1, 1):
        w.rod([c + UP * 190, c + UP * 90 + X * 26 * e, c + X * 54 * e], 9, 9, 50, RUBY, normal=Z)
    w.part = "photograph of the sandwich"; w.plate(c + UP * 124 + Z * 16, Z, X, (96, 7, 120), W.BLUE)
    for h, T in ((24, GOLD), (8, RUBY), (-8, JADE), (-24, GOLD)):
        w.plate(c + UP * (124 + h) + Z * 23, Z, X, (13, 6, 84 if T != RUBY else 94), T)
    w.part = "man who promises"; c = np.array([-190.0, y, 720.0]); folk(w, c, W.unit(np.array([0.5, 0, -0.8])), W.BLUE, 1.0, GOLD, ((0.15, 1.0), (0.3, 0.0)), W.BLUE); w.part = "shop"; c = np.array([500.0, y, 520.0]); f = W.unit(np.array([-0.45, 0, 0.9])); s = np.cross(UP, f)
    for e in (-1, 1):
        w.plate(c + s * 70 * e + UP * 70, f, UP, (12, 14, 140), W.BLUE)
    for q in range(6):
        w.plate(c + UP * 142 + s * 28 * (q - 2.5) + f * 18, W.unit(UP + f * 0.5), f, (26, 7, 76), RUBY if q % 2 else W.BLUE)
    w.plate(c + UP * 34, UP, s, (44, 62, 128), JADE); folk(w, c - f * 44, f, W.BLUE, 0.9, GOLD, ((0.7, 0.5), (0.4, 0.0)), W.BLUE)
    for q in range(4):
        p = c + f * (66 + 46 * q) - s * 14; folk(w, p, -f, (GOLD, RUBY, JADE, GOLD)[q], 0.85, GOLD, ((0.4, 0.0), (0.2, -0.2)), W.BLUE)
    w.part = "ant"; c = np.array([40.0, y + 9, 760.0])
    for k, R in ((-17, 10), (0, 7), (14, 8)):
        w.plate(c + X * k, UP, X, (R, R, R * 1.5), RUBY)
    for k in range(3):
        for e in (-1, 1):
            w.plate(c + np.array([9.0 * k - 9, -3, 15 * e]), UP, W.unit(Z * e + X * 0.3 * (k - 1)), (3, 3, 19), RUBY)
    w.plate(c + np.array([28.0, 12, 0]), UP, X, (17, 14, 17), GOLD)


def build(w):
    sandwich(w)
    spaceman(w, 690.0, -0.5)
    spaceman(w, -690.0, 0.6)
    cabin(w)
    meeting(w)
    crumbs(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "crust", "slice of rye bread", "seed in the bread", "tooth mark", "corned beef", "mustard", "crumb", "bead of mustard", "gherkin that got away", "seat", "man in a space suit", "helmet", "face in the helmet", "wall of switches", "dial", "switch", "light", "round window", "world in the window", "cube of dinner", "tube with a straw", "pencil on a string", "glove", "checklist", "floor of the meeting", "table for a meeting", "man at the meeting", "hammer for order", "easel", "photograph of the sandwich", "man who promises", "shop", "ant")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Rockets", "membrane": "Knitting", "cytoplasm": ("Kitchen", "whorl"), "sky": "Eggtimers"}
FLORA = [
    {"species": "Turnip", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Barley", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Boojum", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Clio", "element": "Mass", "count": 3},
    {"species": "Kerygmachela", "element": "Time", "count": 3},
    {"species": "Tardigrade", "element": "Charge", "count": 4},
    {"species": "Caprella", "element": "Space", "count": 2},
]
HIVES = []
