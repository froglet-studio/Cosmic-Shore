"""A room with a lot of candles in Paris, in 1739, with a gold duck on a box."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, seen, line

KEY = "atethecorn"
SEED = 5163
NAME = "It Ate the Corn and Everybody Waited"
DESCRIPTION = "It had four hundred pieces in each wing. It could flap, and it could stretch its neck out, and it could quack, and it could drink. A man called Vaucanson had made it, and you could pay to come in. He put some corn in his hand, and it ate it. Everybody clapped. Then he said, ladies and gentlemen, if you would not mind waiting for a minute. So they all waited. They were dressed very nicely. And then it did what a duck does. Nobody had ever seen anything like it. They told the king. A very clever man called Voltaire said that without the duck there would be nothing to remind you of the glory of France. People came for years. Then it got lost, and somebody found it in an attic, and it had gone quite thin, and a clockmaker spent three years on it, and he had a look inside to see how it worked. There were two boxes. The corn went into one of them. The other one had been filled up before they opened the doors. It was breadcrumbs, dyed green. The man had said that he would explain it one day, and he never did, and he had gone on to make a machine that wove silk, and the weavers threw stones at him. The core is the duck. It does not know about the boxes. It thinks that it is doing rather well."
ORIGIN = {
    "maker": "a man who said that he would explain it one day",
    "today": "if everybody claps then do not look in the other box",
    "needs": "a tall round drawing room with mirrors and gold curly panels and hundreds of candles, a big drum with pins in it and levers and cams under the floor of a stage, wires, two boxes, rows of people in enormous wigs on tiny chairs, one of them with a fan, one asleep, the man bowing with corn in his hand, a pug who knows, and in the middle an enormous gold duck with half of its side open so that you can see the wheels, with feathers like fish scales, a flapping wing of little copper plates, a long bent neck, and a very pleased face",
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



FL = -720.0


def duck(w):
    """It thinks that it is doing rather well."""
    w.part = "feather"
    def open_(d):
        return ((d[0] + 0.02) / 0.52) ** 2 + ((d[1] + 0.02) / 0.40) ** 2 < 1 and d[2] > 0
    rows = 22
    for i in range(rows):
        la = -1.45 + 2.9 * (i + 0.5) / rows; m = max(5, int(math.tau * 500 * math.cos(la) / 66))
        for k in range(m):
            d = at(la, math.tau * (k + 0.5 * (i % 2)) / m)
            if open_(d):
                continue
            t = W.unit(np.cross(np.cross(d, X), d)); w.plate(d * 506, W.unit(d + X * 0.22), W.unit(np.cross(d, X)) if abs(d[0]) < 0.95 else UP, (54, 14, 60), GOLD)
    w.part = "edge of the hole"
    for k in range(44):
        g = math.tau * k / 44; f = lambda g: W.unit(np.array([-0.02 + 0.55 * math.cos(g), -0.02 + 0.43 * math.sin(g), math.sqrt(max(0.05, 1 - (0.55 * math.cos(g)) ** 2 - (0.43 * math.sin(g)) ** 2))])) * 536; p, q = f(g), f(g + math.tau / 44); w.plate(p, W.unit(p), q - p, (30, 30, 0.93 * float(np.linalg.norm(q - p))), RUBY)
    w.part = "inside of the duck"
    for d in W.fibonacci(900):
        if open_(d):
            w.plate(d * 440, d, UP, (50, 9, 50), W.BLUE)
    w.part = "wheel"
    for x, y, R, t in ((-150, 40, 92, JADE), (20, 90, 66, RUBY), (130, -30, 84, JADE), (-20, -100, 60, RUBY), (-190, -110, 36, GOLD), (185, 95, 30, GOLD)):
        c = np.array([float(x), float(y), 0.0]); c[2] = math.sqrt(498 ** 2 - x * x - y * y); d = W.unit(c); d = W.unit(d + Z * 1.4); w.ring(c, d, R - 14, 16, 17, int(R / 3.2), t); w.ring(c, d, 12, 24, 11, 7, GOLD); s, v = W.tangent_pair(d)
        for k in range(5):
            g = math.tau * k / 5; o = s * math.cos(g) + v * math.sin(g); w.rod([c + o * 22, c + o * (R - 26)], 11, 11, 40, t, normal=d)
        nt = int(R / 4.4)
        for k in range(nt):
            g = math.tau * k / nt; o = s * math.cos(g) + v * math.sin(g); w.plate(c + o * R, d, o, (12, 15, 13), t)
    w.part = "neck"
    P = [np.array([430 + 130 * math.sin(2.5 * t), 300 + 420 * t, 60.0 + 40 * t]) for t in np.linspace(0, 1, 11)]
    for q in range(10):
        a, b = P[q], P[q + 1]; w.ring((a + b) / 2, W.unit(b - a), 88 - 30 * math.sin(math.pi * min(1, q / 8)) - 10 * (q > 4), 0.88 * float(np.linalg.norm(b - a)), 17, 13, JADE if q in (6, 7) else GOLD)
    w.part = "head"
    c = np.array([520.0, 760.0, 110.0]); ball(w, c, 92, UP, GOLD, 34, 14)
    w.part = "beak"
    f = W.unit(X * 0.55 + Z * 0.8); s = np.cross(UP, f)
    for q in range(5):
        for e in (-1, 1):
            w.plate(c + f * (100 + 28 * q) - UP * (8 + 5 * q - (6 if q == 4 else 0)) + s * 20 * e, W.unit(UP + f * 0.15), f, (38 + 3 * q, 18, 27), RUBY)
        w.plate(c + f * (96 + 26 * q) - UP * (42 + 9 * q), UP, f, (52, 13, 25), RUBY)
    w.part = "pleased eye"
    for e in (-1, 1):
        d = W.unit(f * 0.62 + s * 0.72 * e + UP * 0.32); w.ring(c + d * 114, d, 26, 17, 13, 12, RUBY); w.plate(c + d * 114, d, UP, (22, 13, 22), W.BLUE)
    w.part = "wing"
    for e in (0,):
        for row in range(4):
            for q in range(9):
                g = 2.05 + 0.13 * q; R = 545 + 0 * row; L = 70 + 62 * row; o = np.array([math.cos(g), math.sin(g), 0.0]); c_ = o * (535 + L) + Z * (90 - 44 * row); w.plate(c_, W.unit(Z + o * 0.25), o, (0.13 * (535 + L) * 0.86, 13, 68), (GOLD, JADE, GOLD, RUBY)[row])
    w.part = "tail"
    for q in range(5):
        d = W.unit(np.array([-0.93, 0.20 + 0.14 * q, 0.1 - 0.05 * q])); w.rod([d * 528, d * 600 + UP * 14 * q, d * 660 + UP * 40 * q], 54, 14, 58, JADE if q % 2 else GOLD, normal=Z)
    w.part = "foot"
    for x in (-150, 170):
        w.rod([np.array([float(x), -492.0, 60.0]), np.array([float(x), -560.0, 60.0])], 40, 40, 34, RUBY, normal=Z)
        for k in (-1, 0, 1):
            w.rod([np.array([float(x), -574.0, 70.0]), np.array([x + 62.0 * k + 30, -582.0, 170.0])], 32, 14, 46, RUBY, normal=UP)


def stage(w):
    w.part = "box that it stands on"
    for q, R in enumerate((330, 420)):
        m = int(math.tau * R / 84)
        for k in range(m):
            a = math.tau * k / m; w.plate(on_(a, -604 - 0 * q, R - 40), UP, on_(a, 0, 1), (76, 13, 80), W.BLUE)
    for k in range(34):
        a = math.tau * k / 34
        if abs(((a - math.pi / 2 + math.pi) % math.tau) - math.pi) > 0.5:
            w.plate(on_(a, -662, 432), on_(a, 0, 1), UP, (74, 14, 92), JADE if k % 2 else W.BLUE)
        w.plate(on_(a, -604, 446), on_(a, 0, 1), on_(a + math.pi / 2, 0, 1), (20, 22, 78), GOLD)
    w.part = "drum with pins in"
    c = np.array([0.0, -668.0, 380.0])
    for q in range(-3, 4):
        w.ring(c + X * 44 * q, X, 34, 41, 13, 9, GOLD if q % 2 else RUBY)
    w.part = "two boxes"
    for x, t in ((-230, JADE), (230, RUBY)):
        c = np.array([float(x), FL, 610.0])
        for d, a, L in ((X, Z, 90), (-X, Z, 90), (Z, X, 90), (-Z, X, 90)):
            pan(w, c + d * 52 + UP * 50, d, a, L, 88, t, 44, 11)
        for k in range(12):
            g = 2.4 * k; w.plate(c + on_(g, 104, 9 * math.sqrt(k)), W.unit(UP + on_(g, 0, 0.5)), on_(g, 0, 1), (15, 11, 18), GOLD if t == JADE else JADE)


def salon(w):
    n = 40
    for k in range(n):
        a = math.tau * (k + 0.5) / n; o = on_(a, 0, 1); t = on_(a + math.pi / 2, 0, 1)
        if math.sin(a) > 0.74:
            continue
        q = k % 5
        for j in range(11):
            y = -640 + 118 * j; R = min(1035, math.sqrt(1110 ** 2 - (abs(y) + 60) ** 2) - 14); wd = math.tau * R / n
            w.part = "mirror" if q in (1, 2, 3) and 3 <= j <= 7 else "wall"; w.plate(on_(a, y, R + (10 if w.part == "mirror" else 0)), o, UP, (wd * 0.95, 11 if w.part == "mirror" else 18, 112), JADE if w.part == "mirror" and (k + j) % 4 == 0 else W.BLUE)
        w.part = "gold curl"
        if q == 0:
            for j in range(5):
                y = -230 + 118 * j; R = min(1010, math.sqrt(1100 ** 2 - (abs(y) + 60) ** 2) - 40)
                for e in (-1, 1):
                    w.rod([on_(a, y, R) + t * e * (10 + 44 * u * math.cos(4.4 * u)) + UP * (52 * u * math.sin(4.4 * u) - 10) for u in np.linspace(0.1, 1, 7)], 11, 13, 21, GOLD, normal=o)
        if q == 2:
            w.rod([on_(a, 344 + 40 * math.cos(1.4 * u), min(1000, 960)) + t * 200 * u for u in np.linspace(-1, 1, 11)], 24, 24, 38, GOLD, normal=o)
        w.part = "candle"
        if k % 2 == 0:
            for e in (-1, 1):
                c = on_(a, 60 if q in (0, 4) else 460, 890) + t * 32 * e; w.rod([c - UP * 40, c + UP * 24], 14, 14, 58, W.BLUE, normal=o); w.plate(c + UP * 46, o, UP, (11, 11, 27), GOLD); w.ring(c - UP * 46, UP, 17, 11, 11, 7, GOLD)
    w.part = "floor"
    for i in range(-9, 10):
        for j in range(-9, 10):
            if (i * i + j * j) * 88 ** 2 < 760 ** 2:
                w.plate(np.array([88.0 * i, FL - 12, 88.0 * j]), UP, W.unit(X + Z * (1 if (i + j) % 2 else -1)), (60, 13, 60) if False else (80, 13, 80), W.BLUE) if (i + j) % 2 else w.plate(np.array([88.0 * i, FL - 12, 88.0 * j]), UP, X, (30, 13, 30), JADE)
    w.part = "somebody in an enormous wig"
    H = (0.18, -0.12, -0.42, -0.78, -1.2, math.pi - 0.18, math.pi + 0.12, math.pi + 0.42, math.pi + 0.78, math.pi + 1.2)
    for q, a in enumerate(H):
        c = on_(a, FL, 750); o = -on_(a, 0, 1); s = np.cross(UP, o); t = (RUBY, JADE)[q % 2]
        for j in range(4):
            w.ring(c + UP * (22 + 42 * j), UP, (92, 78, 60, 36)[j], 39, 15, (16, 14, 12, 9)[j], t)
        w.ring(c + UP * 190, UP, 34, 48, 26, 9, t); ball(w, c + UP * 244, 28, UP, GOLD, 18, 11)
        for j in range(3 + q % 2):
            w.ring(c + UP * (278 + 30 * j) - o * 8, UP, (40, 46, 38, 24)[j], 28, 18, (10, 11, 9, 7)[j], W.BLUE)
        for e in (-1, 1):
            w.rod([c + UP * 206 + s * 40 * e, c + UP * 160 + s * 62 * e + o * 24, c + UP * 170 + s * 26 * e + o * 66], 19, 19, 38, t, normal=UP)
    w.part = "man who said that he would explain"
    p, f, u, s = man(w, np.array([470.0, FL, 480.0]), W.unit(-X * 0.5 + Z * 0.8), RUBY, 1.35, GOLD, ((0.9, 0.7), (0.6, -0.2)), W.BLUE); w.ring(p(0, 336, 0), u, 50, 30, 18, 11, W.BLUE); w.ring(p(120, 290, 60), u, 13, 11, 13, 7, GOLD)
    w.part = "pug who knows"
    c = np.array([-440.0, FL, 560.0]); f = W.unit(X * 0.5 + Z * 0.8); s = np.cross(UP, f); w.rod([c + UP * 14, c + UP * 104 + f * 14], 84, 74, 32, GOLD, normal=f); ball(w, c + UP * 146 + f * 26, 46, UP, GOLD, 25, 13); w.plate(c + UP * 134 + f * 80, f, UP, (44, 13, 34), RUBY)
    for e in (-1, 1):
        w.plate(c + UP * 160 + f * 74 + s * 26 * e, f, UP, (15, 11, 17), W.BLUE); w.plate(c + UP * 186 + f * 20 + s * 42 * e, s, UP, (24, 11, 30), RUBY); w.rod([c + f * 50 + s * 24 * e + UP * 74, c + f * 56 + s * 26 * e + UP * 8], 22, 22, 34, GOLD, normal=s)


def build(w):
    duck(w)
    stage(w)
    salon(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "feather", "edge of the hole", "inside of the duck", "wheel", "neck", "head", "beak", "pleased eye", "wing", "tail", "foot", "box that it stands on", "drum with pins in", "two boxes", "mirror", "wall", "gold curl", "candle", "floor", "somebody in an enormous wig", "man who said that he would explain", "pug who knows")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Ducks", "membrane": "Chandeliers", "cytoplasm": ("Kindling", "whorl"), "sky": "Movement"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Weevil", "element": "Time", "count": 4},
    {"species": "Goose", "element": "Charge", "count": 4},
    {"species": "Lacewing", "element": "Space", "count": 4},
]
HIVES = []
