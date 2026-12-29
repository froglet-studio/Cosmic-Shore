"""The inside of a parked car in Churchill, in Manitoba, in the last week of October, with nine people in it, counting you."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "bearpatrol"
SEED = 5388
NAME = "Nobody Locks Their Car in Churchill"
DESCRIPTION = "The town is on the edge of the sea, and the bears live on the ice, and in October the ice has not come yet. So they wait. There are about as many bears as people. They walk down the main street and look in the bins. Nobody in the town locks a car, or a front door, so that whoever is coming round the corner in a hurry can get into the first one there is. It does not matter whose it is. There is a gaol for bears who will not go away, and when they have calmed down they are given a lift home under a helicopter. On the thirty-first the children go round for sweets with a fire engine and a man with a torch at every corner, and the one rule is that nobody is to dress up in white. The core is the bear. It has its nose on the glass. It is not cross. Somebody in here has got a sandwich."
ORIGIN = {
    "maker": "a town that leaves its doors open",
    "today": "get in, whoever you are, and shut it behind you",
    "needs": "a white bear as big as a hill with its nose flat against a car window and two paws up on the glass, its breath on the inside of the glass where it ought not to be, a dashboard with a steering wheel and dials and a radio, a mirror with a pair of eyes in it, wipers, frost in the corners, a paper tree on a string, a sandwich, nine people packed in down both sides who have not all met, a postman, a hockey player, a cook with a ladle, a woman with a bag of shopping and a cat in it, a dog who has seen the bear, children dressed as a pumpkin and a witch, a street of small houses in the snow, a gaol with a bear looking out, a second bear with a bin on its head, a helicopter with a bear asleep in a net, a man with a torch, a sign with a bear on it, and green lights in the sky",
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


def furry(w, c, R, n, T, name, squash=(1, 1, 1), cut=None):
    """A round thing with its hair lying down and back."""
    w.part = name
    for i in range(n):
        v = 1 - 2 * (i + 0.5) / n; m = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([m * math.cos(a), v, m * math.sin(a)])
        if cut and cut(d):
            continue
        p = c + d * R * np.array(squash); size = R * 3.3 / math.sqrt(n); w.plate(p, W.unit(d + 0.12 * UP), W.unit(-UP * 0.8 + np.array([d[0], 0, 0]) - d * (d @ (-UP * 0.8 + np.array([d[0], 0, 0]))) + 0.001 * X), (size * 0.82, 14, size * 1.2), T)


def bear(w):
    furry(w, np.zeros(3), 488, 460, W.BLUE, "white bear")
    furry(w, np.array([0, -120.0, 480.0]), 190, 120, W.BLUE, "muzzle of the bear", (1.0, 0.78, 0.7), lambda d: d[2] < -0.45); w.part = "nose on the glass"; c = np.array([0, -62.0, 622.0])
    for i in range(-3, 4):
        for j in range(-2, 3):
            if abs(i) + max(0, -j) * 1.4 < 4.3:
                w.plate(c + np.array([37.0 * i, 34.0 * j, 0]), Z, UP, (35, 24, 32), RUBY)
    for e in (-1, 1):
        w.ring(c + np.array([62.0 * e, 0, 17]), Z, 22, 12, 13, 9, W.BLUE)
    w.part = "mouth of the bear"
    for q in range(3):
        w.plate(np.array([0, -152.0 - 25 * q, 630.0 - 4 * q]), Z, UP, (24, 20, 23), RUBY)
    for e in (-1, 1):
        for q in range(5):
            t = q / 4; p = np.array([(20 + 150 * t) * e, -212 + 46 * t * t - 14 * math.sin(math.pi * t), 612 - 52 * t * t]); w.plate(p + Z * 10, W.unit(Z + X * 0.7 * t * e), W.unit(X * e + UP * (0.8 * t - 0.2)), (28, 24, 38), RUBY)
    w.part = "eye of the bear"
    for e in (-1, 1):
        d = W.unit(np.array([0.36 * e, 0.28, 0.89])); s = W.unit(np.cross(UP, d)); u = np.cross(d, s); c = d * 520; w.ring(c, d, 70, 26, 20, 16, GOLD); w.plate(c + d * 6, d, u, (92, 34, 98), RUBY); w.plate(c + d * 28 + u * 22 + s * 16, d, u, (28, 12, 30), W.BLUE); w.part = "eyebrow of the bear"
        for q in range(3):
            w.plate(c + u * (108 - 9 * (q - 1) * e) + s * 44 * (q - 1), d, W.unit(s - u * 0.22 * e), (26, 24, 42), RUBY)
        w.part = "eye of the bear"
    for e in (-1, 1):
        w.part = "ear of the bear"; o = np.array([365.0 * e, 412.0, 60.0]); g = W.unit(np.array([0.66 * e, 0.75, 0])); s = np.cross(Z, g)
        for q in range(9):
            b = -1.55 + 0.3875 * q; w.plate(o + (g * math.cos(b) + s * math.sin(b)) * 92 + g * 20, Z, -g * math.sin(b) + s * math.cos(b), (44, 60, 40), W.BLUE)
        w.part = "inside of the ear"
        for q in range(3):
            w.plate(o + g * (36 + 20 * (q == 1)) + s * 38 * (q - 1) + Z * 16, Z, g, (35, 16, 60), RUBY)
        w.part = "paw on the glass"; o = np.array([452.0 * e, -90.0, 560.0]); w.plate(o, Z, UP, (124, 30, 104), W.BLUE); w.plate(o + Z * 19 - UP * 12, Z, X, (62, 12, 88), RUBY)
        for q in range(4):
            t = (q - 1.5) / 1.5; p = o + np.array([54.0 * t, 84 - 15 * t * t, 0]); w.plate(p, Z, UP, (31, 30, 58), W.BLUE); w.plate(p + Z * 19, Z, UP, (20, 11, 26), RUBY); w.plate(p + UP * 40 + Z * 8, Z, UP, (9, 14, 23), GOLD)
    w.part = "breath on the glass"; r = np.random.default_rng(7)
    for k in range(4):
        for q in range(22 + 6 * k):
            a = math.tau * q / (22 + 6 * k); p = np.array([math.cos(a) * (240 + 26 * k), -90 + math.sin(a) * (190 + 24 * k), 664.0])
            if k < 3 and p[1] > -230 and r.uniform() > 0.18 * k and np.linalg.norm(p) < 850:
                w.plate(p, Z, W.unit(np.array([-math.sin(a), math.cos(a), 0])), (7, 5, 20), JADE)


def car(w):
    """You are in the back. The window is a frame round the bear, and everything else is hung on it."""
    def edge(a):
        c, s = math.cos(a), math.sin(a); return np.array([690 * math.copysign(abs(c) ** 0.55, c), 40 + 540 * math.copysign(abs(s) ** 0.62, s), 620.0])
    w.part = "frame of the window"
    for q in range(84):
        A, B = edge(math.tau * q / 84), edge(math.tau * (q + 1) / 84); c = (A + B) / 2; g = W.unit(B - A); o = np.cross(g, Z)
        for k in range(3):
            p = c + o * 34 * k + Z * 26 * k
            if np.linalg.norm(p) < 1120:
                w.plate(p, Z, g, (31, 26, np.linalg.norm(B - A) - 3), (RUBY, JADE, JADE)[k])
    w.part = "roof of the car"
    for i in range(-5, 6):
        for k in range(4):
            p = np.array([104.0 * i, 700.0 - 1.1 * i * i * 4 + 20 * k, 640.0 + 74 * k])
            if np.linalg.norm(p) < 1105:
                w.plate(p, UP, X, (68, 14, 98), W.BLUE if (i + k) % 5 else GOLD)
    w.part = "dashboard"
    for i in range(-6, 7):
        for k in range(4):
            p = np.array([96.0 * i, -535.0 - 30 * k + 1.2 * i * i, 650.0 + 58 * k])
            if np.linalg.norm(p) < 1120:
                w.plate(p, W.unit(UP + Z * 0.9), X, (52, 18, 91), RUBY if k == 0 else W.BLUE)
    F = W.unit(UP + Z * 0.9); V = W.unit(np.cross(F, X)); w.part = "steering wheel"; c = np.array([330.0, -440.0, 790.0]); w.ring(c, F, 148, 21, 24, 26, RUBY); w.plate(c, F, X, (62, 26, 84), GOLD)
    for b in (0.3, math.pi - 0.3, -math.pi / 2):
        g = X * math.cos(b) + V * math.sin(b); w.plate(c + g * 88, F, g, (21, 16, 92), RUBY)
    w.part = "dial on the dashboard"
    for x, R in ((330.0, 40), (190.0, 34), (450.0, 34)):
        c = np.array([x, -505.0, 690.0]) + F * 12; w.ring(c, F, R, 13, 9, 13, GOLD); w.plate(c, F, V, (R, 8, R), W.BLUE); w.plate(c + F * 9 + X * 6, F, W.unit(V + X * 0.8), (6, 6, R), RUBY)
    w.part = "radio"; c = np.array([0.0, -535.0, 712.0]) + F * 16; w.plate(c, F, X, (52, 16, 170), GOLD)
    for q in range(5):
        w.plate(c + F * 12 + X * (30 * q - 60) - V * 11, F, X, (15, 9, 22), RUBY)
    w.plate(c + F * 12 + V * 12, F, X, (14, 8, 124), JADE); w.part = "sandwich"; c = np.array([-200.0, -470.0, 700.0])
    for k, (T, h) in enumerate(((GOLD, 17), (JADE, 8), (RUBY, 10), (W.BLUE, 8), (GOLD, 17))):
        w.plate(c + F * (12 + 15 * k), F, X, (92 - 5 * (k == 4), h, 112 - 5 * (k == 4)), T)
    w.part = "wiper"
    for x in (-330.0, 250.0):
        g = W.unit(np.array([0.80, 0.62, 0])); w.plate(np.array([x, -430.0, 650]) + g * 128, Z, g, (12, 11, 250), GOLD); w.plate(np.array([x, -430.0, 636]) + g * 150, Z, g, (7, 8, 280), RUBY)
    w.part = "mirror with a pair of eyes in it"; c = np.array([0.0, 566.0, 690.0]); f = W.unit(Z - UP * 0.25); u = np.cross(f, X); w.plate(c, f, X, (96, 20, 270), GOLD); w.plate(c + f * 14, f, X, (74, 9, 246), W.BLUE); w.plate(c + UP * 74, Z, UP, (13, 13, 60), GOLD)
    for e in (-1, 1):
        w.ring(c + f * 22 + X * 56 * e, f, 24, 8, 8, 12, RUBY); w.plate(c + f * 24 + X * 56 * e - u * 4, f, u, (15, 9, 17), RUBY); w.plate(c + f * 24 + X * 56 * e + u * 34, f, W.unit(X + u * 0.25 * e), (7, 8, 46), RUBY)
    w.part = "paper tree on a string"; c = np.array([0.0, 455.0, 720.0]); w.plate(c + UP * 34, Z, UP, (4, 4, 66), W.BLUE)
    for k in range(4):
        w.plate(c - UP * (6 + 21 * k), Z, X, (18, 7, 26 + 21 * k), JADE)
    w.plate(c - UP * 88, Z, UP, (15, 7, 16), GOLD); w.part = "frost on the glass"; r = np.random.default_rng(9)
    for ex in (-1, 1):
        for ey in (-1, 1):
            o = np.array([610.0 * ex, 40 + 460.0 * ey, 640])
            for q in range(9):
                b = -0.2 + 1.95 * q / 8; g = np.array([-ex * math.cos(b), -ey * math.sin(b), 0]); L = r.uniform(70, 170); w.plate(o + g * L / 2, Z, g, (6, 6, L), W.BLUE)
                for t in (0.45, 0.7, 0.9):
                    for e in (-1, 1):
                        h = W.unit(g + e * np.array([-g[1], g[0], 0])); w.plate(o + g * L * t + h * 13, Z, h, (5, 5, 24), W.BLUE)


def head(w, c, T, hair, name, look, big=1.0):
    """Somebody in the car: a round head turned to the bear, shoulders under it."""
    f = W.unit(look - c); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = name; keep = name
    for i in range(44):
        v = 1 - 2 * (i + 0.5) / 44; m = math.sqrt(1 - v * v); a = 2.399963 * i; d = s * m * math.cos(a) + u * v + f * m * math.sin(a); w.plate(c + d * 56 * big, d, W.unit(np.cross(d, u) + 0.01 * s), (27 * big, 11, 27 * big), hair if v > 0.45 or (d @ f) < -0.1 else GOLD if hair != GOLD else W.BLUE)
    for e in (-1, 1):
        w.ring(c + (f * 60 + s * 21 * e + u * 8) * big, f, 12 * big, 7, 6, 7, W.BLUE); w.plate(c + (f * 63 + s * 21 * e + u * 8) * big, f, u, (9 * big, 7, 9 * big), RUBY)
    w.ring(c + (f * 57 - u * 24) * big, f, 10 * big, 8, 6, 7, RUBY); w.plate(c - UP * 88 * big, f, s, (74 * big, 58 * big, 118 * big), T)
    return f, s, u


def people(w):
    L = np.array([0, 60.0, 330.0]); f, s, u = head(w, np.array([600.0, -250.0, 800.0]), RUBY, GOLD, "driver who was here first", L); f, s, u = head(w, np.array([-590.0, -270.0, 810.0]), JADE, RUBY, "postman in the car", L); w.part = "postman in the car"; c = np.array([-590.0, -270.0, 810.0]); w.ring(c + UP * 54, UP, 46, 22, 13, 12, JADE); w.plate(c + UP * 46 + f * 56, UP, s, (34, 8, 66), JADE)
    c = np.array([800.0, -60.0, 570.0]); f, s, u = head(w, c, JADE, JADE, "hockey player in the car", L, 1.05); w.part = "cage on his helmet"
    for q in range(-2, 3):
        w.plate(c + f * 78 + s * 17 * q, f, u, (4, 4, 82), W.BLUE); w.plate(c + f * 78 + u * 17 * q, f, s, (4, 4, 82), W.BLUE)
    w.part = "hockey stick"; w.plate(c + np.array([-70.0, -60, 80]), Z, W.unit(UP + X * 0.3), (15, 9, 270), GOLD); w.plate(c + np.array([-134.0, -196, 80]), Z, W.unit(X + UP * 0.2), (27, 9, 74), GOLD); c = np.array([-800.0, -80.0, 570.0]); f, s, u = head(w, c, W.BLUE, W.BLUE, "cook in the car", L, 1.05); w.part = "cook in the car"
    for q in range(7):
        a = math.tau * q / 7; w.plate(c + UP * 96 + on_(a, 0, 30), on_(a, 0.5, 1), UP, (36, 14, 54), W.BLUE)
    w.part = "ladle"; w.plate(c + np.array([96.0, 10, 70]), Z, UP, (10, 8, 150), GOLD); w.ring(c + np.array([96.0, 92, 82]), W.unit(Z + UP), 21, 17, 9, 9, GOLD); c = np.array([770.0, 230.0, 520.0]); f, s, u = head(w, c, GOLD, RUBY, "woman with the shopping", L, 0.95); w.part = "bag with a cat in it"; o = c + np.array([-60.0, -118, 100]); w.plate(o, Z, UP, (84, 60, 84), GOLD); w.plate(o + UP * 60, Z, UP, (44, 36, 36), RUBY)
    for e in (-1, 1):
        w.plate(o + UP * 84 + X * 14 * e, Z, W.unit(UP + X * 0.3 * e), (13, 9, 20), RUBY); w.plate(o + UP * 64 + X * 11 * e + Z * 20, Z, UP, (9, 7, 10), JADE)
    c = np.array([-770.0, 230.0, 520.0]); f, s, u = head(w, c, RUBY, JADE, "somebody nobody knows", L, 0.95); w.part = "dog who has seen the bear"; c = np.array([-330.0, -400.0, 850.0]); f = W.unit(L - c); s = W.unit(np.cross(UP, f)); w.plate(c, f, UP, (66, 60, 64), RUBY); w.plate(c + f * 48 - UP * 12, UP, f, (34, 30, 50), RUBY); w.plate(c + f * 74 - UP * 3, f, UP, (15, 10, 15), W.BLUE); w.plate(c - UP * 74 - f * 20, f, UP, (74, 58, 88), RUBY)
    for e in (-1, 1):
        w.plate(c + UP * 52 + s * 28 * e, f, W.unit(UP + s * 0.2 * e), (22, 13, 58), RUBY); w.ring(c + f * 34 + UP * 15 + s * 17 * e, f, 11, 7, 6, 7, W.BLUE)
    w.part = "child dressed as a pumpkin"; c = np.array([140.0, -560.0, 880.0]); orb(w, c, np.array([52, 44, 46]), 34, GOLD, 11); w.plate(c + UP * 52, Z, UP, (13, 13, 25), JADE)
    for e in (-1, 1):
        w.plate(c + Z * 48 + X * 17 * e + UP * 8, Z, UP, (15, 9, 15), RUBY)
    w.plate(c + Z * 48 - UP * 15, Z, X, (13, 9, 44), RUBY); w.part = "child dressed as a witch"; c = np.array([-90.0, -570.0, 890.0]); orb(w, c, 34, 22, JADE, 10)
    for q in range(4):
        w.ring(c + UP * (30 + 19 * q), UP, 30 - 7 * q, 18, 8, max(5, 9 - q), RUBY)
    w.ring(c + UP * 24, UP, 50, 7, 18, 14, RUBY)


def outside(w):
    y = -470.0; w.part = "snow"
    for k in range(5):
        R = 560 + 84.0 * k; n = int(R * math.tau / 96)
        for q in range(n):
            a = math.tau * (q + 0.5 * (k % 2)) / n; p = on_(a, y - 9, R)
            if p[2] < 380 and np.linalg.norm(p) < 1110:
                w.plate(p, UP, on_(a + 1.57, 0, 1), (78, 14, R * math.tau / n - 5), W.BLUE)
    w.part = "small house in the snow"
    for a, R, T in ((0.05, 900, RUBY), (3.09, 900, JADE), (5.95, 940, GOLD), (3.5, 940, RUBY), (5.35, 900, JADE), (4.1, 900, GOLD)):
        c = on_(a, y, R); f = W.unit(-on_(a, 0, 1)); s = np.cross(UP, f)
        for i in (-1, 0, 1):
            for j in range(2):
                w.plate(c + s * 56 * i + UP * (34 + 58 * j), f, UP, (52, 52, 54), GOLD if (i and j and T != GOLD) else T)
        for e in (-1, 1):
            for k in range(2):
                w.plate(c + s * e * (72 - 44 * k) + UP * (146 + 36 * k), W.unit(UP + s * e * 0.8), f, (52, 20, 92), W.BLUE)
    w.part = "gaol for bears"; c = np.array([-660.0, y, -330.0]); f = W.unit(np.array([0.7, 0, 1.0])); s = np.cross(UP, f)
    for k in range(3):
        for q in range(9):
            b = math.pi * q / 8; w.plate(c + s * 130 * math.cos(b) + UP * 130 * math.sin(b) - f * 62 * k + UP * 8, s * math.cos(b) + UP * math.sin(b), f, (48, 14, 58), GOLD)
    for q in range(-3, 4):
        w.plate(c + s * 31 * q + UP * 56 + f * 32, f, UP, (9, 9, 114), W.BLUE)
    w.part = "bear in the gaol"; o = c + UP * 60 + f * 2; orb(w, o, np.array([46, 42, 42]), 26, W.BLUE, 11)
    w.plate(o + f * 44 - UP * 6, f, s, (14, 9, 18), RUBY)
    w.part = "bear with a bin on its head"; c = np.array([680.0, y, -190.0]); g = W.unit(np.array([-0.3, 0, 1.0])); s = np.cross(UP, g); orb(w, c + UP * 92, np.array([72, 62, 84]), 44, W.BLUE, 13)
    for e in (-1, 1):
        for m in (-1, 1):
            w.plate(c + g * 46 * m + s * 34 * e + UP * 22, g, UP, (36, 36, 48), W.BLUE)
    for q in range(3):
        w.ring(c + g * (92 + 26 * q) + UP * 116, g, 40 + 3 * q, 24, 9, 11, RUBY)
    w.part = "helicopter"; c = np.array([-520.0, 640.0, 330.0]); g = W.unit(np.array([0.95, -0.05, 0.3])); s = np.cross(UP, g); s = W.unit(s); orb(w, c, np.array([88, 56, 60]), 46, RUBY, 12); w.plate(c + g * 66 + UP * 12 + Z * 24, W.unit(g + UP * 0.3 + Z * 0.6), UP, (58, 10, 52), W.BLUE); w.rod([c - g * 82 + UP * 10, c - g * 230 + UP * 32], 19, 19, 48, RUBY, normal=UP); w.plate(c - g * 232 + UP * 58, s, UP, (31, 7, 66), GOLD); w.plate(c + UP * 74, UP, g, (15, 32, 15), GOLD)
    for q in range(4):
        b = math.pi / 2 * q + 0.4; h = on_(b, 0, 1); w.plate(c + UP * 92 + h * 104, UP, h, (17, 6, 184), GOLD)
    w.part = "net under the helicopter"; o = c - UP * 196
    for q in range(8):
        b = math.tau * q / 8; w.plate((o + on_(b, 24, 62) + c - UP * 56) / 2, on_(b, 0, 1), W.unit(c - UP * 56 - o - on_(b, 24, 62)), (4, 4, 84), GOLD); w.plate(o + on_(b, -10, 66), on_(b, 0, 1), UP, (5, 5, 64), GOLD)
    w.ring(o + UP * 24, UP, 66, 6, 6, 14, GOLD); w.part = "bear asleep in the net"; orb(w, o - UP * 14, np.array([56, 38, 44]), 32, W.BLUE, 12, 0.85); w.part = "man with a torch"; c = np.array([-560.0, y, 250.0]); f = W.unit(np.array([0.7, 0, 0.6])); folk(w, c, f, GOLD, 1.0, RUBY, ((0.9, 0.5), (0.3, 0.1)), GOLD); w.part = "light of his torch"
    for q in range(4):
        w.ring(c + f * (74 + 26 * q) + UP * (92 + 6 * q), f, 10 + 8 * q, 7, 6, 8 + 2 * q, GOLD)
    w.part = "sign with a bear on it"; c = np.array([545.0, -330.0, 330.0]); w.plate(c - UP * 84, Z, UP, (13, 13, 104), W.BLUE); w.plate(c + UP * 30, Z, W.unit(X + UP), (106, 11, 106), GOLD); w.plate(c + UP * 26 + Z * 10, Z, X, (28, 9, 58), RUBY); w.plate(c + UP * 40 + X * 34 + Z * 10, Z, X, (20, 9, 21), RUBY)
    for m in (-22, -6, 8, 22):
        w.plate(c + UP * 6 + X * m + Z * 10, Z, UP, (9, 9, 21), RUBY)
    w.part = "green light in the sky"
    for band in range(3):
        for q in range(34):
            a = math.pi + math.pi * (q + 0.5) / 34; R = 900 + 50 * math.sin(3 * a + 2 * band); p = on_(a, 330 + 150 * band + 60 * math.sin(4 * a + band), R - 110 * band)
            if 560 < np.linalg.norm(p) < 1060:
                w.plate(p, on_(a, 0, 1), UP, (22, 6, 120 - 40 * ((q * 3 + band) % 3) / 2), JADE)


def build(w):
    bear(w)
    car(w)
    people(w)
    outside(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "white bear", "muzzle of the bear", "nose on the glass", "mouth of the bear", "eye of the bear", "eyebrow of the bear", "ear of the bear", "inside of the ear", "paw on the glass", "breath on the glass", "frame of the window", "roof of the car", "dashboard", "steering wheel", "dial on the dashboard", "radio", "sandwich", "wiper", "mirror with a pair of eyes in it", "paper tree on a string", "frost on the glass", "driver who was here first", "postman in the car", "hockey player in the car", "cage on his helmet", "hockey stick", "cook in the car", "ladle", "woman with the shopping", "bag with a cat in it", "somebody nobody knows", "dog who has seen the bear", "child dressed as a pumpkin", "child dressed as a witch", "snow", "small house in the snow", "gaol for bears", "bear in the gaol", "bear with a bin on its head", "helicopter", "net under the helicopter", "bear asleep in the net", "man with a torch", "light of his torch", "sign with a bear on it", "green light in the sky")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Husk", "membrane": "Itwasonlydamp", "cytoplasm": ("Picnicthief", "streams"), "sky": "Hehasntgotalicence"}
FLORA = [
    {"species": "ReindeerLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.9},
    {"species": "CottonGrass", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.65},
    {"species": "Saxifrage", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.35},
    {"species": "GlacierMouse", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "Delphinapterus", "element": "Mass", "count": 2},
    {"species": "Wolf", "element": "Time", "count": 4},
    {"species": "Seal", "element": "Charge", "count": 4},
    {"species": "Bear", "element": "Space", "count": 4},
]
HIVES = []
