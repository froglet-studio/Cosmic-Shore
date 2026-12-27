"""A laboratory in Copenhagen in April 1940, with soldiers looking in all of the drawers."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "onthetopshelf"
SEED = 5151
NAME = "It Is on the Top Shelf, Behind the Vinegar"
DESCRIPTION = "Two men in another country had won a very big prize. It was a medal, and it was gold, and it had their names on. They were not allowed to have it at home, because of who was in charge there, so they had sent it here to be looked after. And now the soldiers were coming up the street. You could hear the boots. If they found it then those two would be in terrible trouble. It is too heavy to throw. You cannot bury a thing with somebody's name on. There was a man called George, and he said, give it here. He put the medals in a jug of something horrible. Gold does not melt in anything. It took all afternoon. It went, very slowly, and he kept on looking at the door, and in the end there was only a big jar of orange water. He put it on the shelf with the others. Then they came in. They looked in every drawer. They looked in the clock. One of them picked it up and he put it down again. It was there for five years. When it was all over he came back, and it was still on the shelf, and nobody had even dusted it. He took the gold out of the water, and he sent it to the people who give the prize, and they made the same two medals again. The core is the jar. It does look a bit like squash. It says, do not drink, and it means it."
ORIGIN = {
    "maker": "a man called George who could think while somebody was knocking",
    "today": "if you cannot hide a thing then turn it into something else",
    "needs": "a tall old laboratory with shelves of glass bottles and flasks and jars to the ceiling in hundreds, a ladder on wheels, soldiers in helmets pulling out drawers and looking in a clock, papers all over the floor, one soldier holding a jar up to the light, a man in a white coat who is whistling and not looking at anything, a stuffed owl, scales, a skeleton, a sink with a tap, tall windows, and in the middle an enormous round glass flask with a neck and a stopper, half full of bright orange water with bubbles going up and the ghost of a medal in it",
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



FL = -730.0


def jar_(w):
    """It does look a bit like squash."""
    w.part = "orange water"
    def top(x, d):
        return 0.20 + 0.018 * math.sin(7 * math.atan2(d[0], d[2]))
    def skin_(x, y, d):
        if d[1] < top(x, d):
            return GOLD
        return JADE if abs(math.sin(4 * math.atan2(d[0], d[2]) + 0.4)) > 0.55 or d[1] > 0.86 else None
    coat(w, skin_, 1600, 490)
    w.part = "top of the water"
    for q in (0.93, 0.76, 0.58, 0.40):
        R = 470 * q; w.ring(UP * 96, UP, R, 11, 70, int(math.tau * R / 74), GOLD) if False else None
    n = 60
    for k in range(n):
        a = math.tau * k / n; w.plate(on_(a, 104 + 8 * math.sin(7 * a), 500), on_(a, 0, 1), np.cross(UP, on_(a, 0, 1)), (24, 22, 49), W.BLUE)
    w.part = "neck and stopper"
    for j in range(9):
        r = 150 - 5 * j if j < 7 else 164; w.ring(UP * (486 + 40 * j), UP, r, 38, 15, int(math.tau * r / 44), JADE)
    for j, r in enumerate((118, 128, 150, 128, 84)):
        w.ring(UP * (846 + 34 * j), UP, r, 32, 26, int(math.tau * r / 50), W.BLUE if j != 2 else RUBY)
    w.part = "bubble"
    for k in range(30):
        x = 0.95 * math.sin(2.7 * k); y = -0.85 + 1.0 * ((k * 0.37) % 1); p, m = spot(FACE, x, y, 516); w.ring(p, m, 11 + 9 * ((k * 0.61) % 1), 13, 8, 9, W.BLUE)
    w.part = "ghost of a medal"
    p, m = spot(FACE, 0.0, -0.30, 518); s, v = np.cross(UP, m), None; s = W.unit(s); v = np.cross(m, s)
    for R, b in ((138, 16), (112, 9)):
        w.ring(p, m, R, 14, b, int(math.tau * R / 26), RUBY)
    for (x, y, dx, dy, L, b) in ((-10, 58, 0.2, 1, 40, 46), (22, 52, 1, -0.3, 24, 18), (-14, 16, -0.1, 1, 34, 28), (-30, -28, 0.5, 1, 42, 72), (20, -40, -0.3, 1, 40, 56), (-36, 70, -0.3, 1, 44, 13)):
        w.plate(p + s * x + v * y + m * 3, m, W.unit(s * dx + v * dy), (b, 13, L), RUBY)
    w.part = "label"
    p, m = spot(FACE, 0.0, 0.52, 516)
    for i in range(-2, 3):
        for j in range(2):
            q, mm = spot(FACE, 0.118 * i, 0.42 + 0.115 * j, 512); w.plate(q, mm, UP, (56, 12, 54), W.BLUE)
    for i in range(-3, 4):
        q, mm = spot(FACE, 0.078 * i, 0.475, 526); w.plate(q, mm, UP, (15, 9, 50 if i % 2 else 34), RUBY)


def bottle(w, c, m, t):
    k = 1.0 + 0.12 * math.sin(3 * m)
    if m % 4 == 0:
        prof = ((14, 42), (42, 42), (70, 42), (96, 28), (118, 14), (140, 18))
    elif m % 4 == 1:
        prof = ((12, 30), (36, 48), (60, 50), (84, 38), (106, 16), (130, 13), (150, 17))
    elif m % 4 == 2:
        prof = ((14, 52), (42, 52), (70, 50), (96, 56))
    else:
        prof = ((14, 28), (42, 28), (70, 28), (98, 28), (124, 14), (146, 18))
    lv = 1 + m % 3
    for j, (h, r) in enumerate(prof):
        w.ring(c + UP * h * k, UP, r, 25, 9, max(7, int(r / 4.4)), t if j <= lv else JADE if j < len(prof) - 1 else W.BLUE)


def shelves(w):
    n = 38
    w.part = "back of the shelves"
    for j in range(13):
        y = -650 + 98 * j; R = min(1050, math.sqrt(1112 ** 2 - (abs(y) + 49) ** 2) - 8)
        for k in range(n):
            a = math.tau * (k + 0.5) / n
            if math.sin(a) < 0.72:
                w.plate(on_(a, y, R), on_(a, 0, 1), UP, (math.tau * R / n * 0.95, 13, 93), W.BLUE)
    m = 0
    for y in (-330, -90, 150, 390, 610):
        R = min(985, math.sqrt(1075 ** 2 - (abs(y) + 60) ** 2)); N = int(math.tau * R / 120)
        w.part = "shelf"
        for k in range(N):
            a = math.tau * (k + 0.5) / N
            if math.sin(a) < 0.70:
                w.plate(on_(a, y, R), UP, on_(a + math.pi / 2, 0, 1), (110, 16, 113), GOLD if y in (-90, 390) else W.BLUE)
        w.part = "bottle"
        N = int(math.tau * R / 150)
        for k in range(N):
            a = math.tau * (k + 0.5) / N; m += 1
            if math.sin(a) < 0.66 and m % 7:
                bottle(w, on_(a, y + 10, R - 8), (m * 5) % 11, (RUBY, JADE, RUBY, W.BLUE, GOLD)[m % 5])
    w.part = "drawer"
    N = 34
    for k in range(N):
        a = math.tau * (k + 0.5) / N; o = on_(a, 0, 1); t = on_(a + math.pi / 2, 0, 1)
        if math.sin(a) > 0.66:
            continue
        for j, y in enumerate((-650, -545, -440)):
            out = 150 if (k * 5 + j * 3) % 7 == 0 else 0; R = 860; wd = math.tau * R / N
            w.plate(on_(a, y, R - out), o, t, (92, 20, wd * 0.90), GOLD if out else W.BLUE); w.ring(on_(a, y, R - out - 22), o, 11, 13, 9, 7, RUBY)
            if out:
                w.plate(on_(a, y - 34, R - out / 2), UP, o, (wd * 0.84, 10, out), GOLD)
                for q in range(3):
                    w.plate(on_(a, y + 52 + 12 * q, R - out + 40) + t * (14 * q - 14), W.unit(UP + 0.5 * t * (q - 1)), o, (52, 6, 72), W.BLUE)
    w.part = "floor"
    for i in range(-8, 9):
        for j in range(-8, 9):
            if i * i + j * j < 64:
                w.plate(np.array([98.0 * i, FL - 10, 98.0 * j]), UP, X, (93, 14, 93), W.BLUE if (i + j) % 2 else JADE if (i * 3 + j) % 4 == 0 else W.BLUE)
    w.part = "paper on the floor"
    r = np.random.default_rng(5)
    for k in range(34):
        a = 2.39996 * k; q = on_(a, FL + 9, 330 + 460 * math.sqrt((k + 0.5) / 34)); w.plate(q, W.unit(UP + 0.25 * on_(3 * k, 0, 1)), on_(1.7 * k, 0, 1), (50, 6, 70), (W.BLUE, W.BLUE, JADE, RUBY)[k % 4])


def soldier(w, c, f, k, hands):
    p, f, u, s = man(w, np.asarray(c, float), f, RUBY, k, GOLD, hands, RUBY)
    w.part = "helmet"; w.ring(p(2, 316 * k), UP, 58 * k, 15, 18, 14, W.BLUE); w.ring(p(2, 334 * k), UP, 46 * k, 26, 14, 12, W.BLUE); w.plate(p(2, 352 * k), UP, f, (58 * k, 13, 58 * k), W.BLUE)
    w.part = "belt"; w.ring(p(0, 152 * k), UP, 62 * k, 20, 11, 14, GOLD)
    return p, f, u, s


def people(w):
    w.part = "soldier"
    p, f, u, s = soldier(w, (-540, FL, 400), W.unit(X * 0.8 + Z * 0.4), 1.3, ((0.7, 0.8), (0.5, -0.4)))
    w.part = "jar that he is holding up"
    bottle(w, p(110, 390, -62), 1, GOLD)
    for x, z, fx, fz in ((-660, -260, -1, -0.3), (700, -120, 1, 0.1), (560, -520, 0.6, -1)):
        w.part = "soldier"; soldier(w, (x, FL, z), W.unit(X * fx + Z * fz), 1.15, ((0.9, -0.3), (0.9, -0.3)))
    w.part = "George"
    p, f, u, s = man(w, np.array([590.0, FL, 330.0]), W.unit(-X * 0.35 + Z), JADE, 1.3, W.BLUE, ((-0.2, -0.9), (-0.2, -0.9)), W.BLUE)
    for e in (-1, 1):
        w.rod([p(-6, 420, 30 * e), p(-20, 392, 56 * e), p(-10, 360, 58 * e)], 20, 20, 24, GOLD, normal=f)
    w.ring(p(66, 368), f, 13, 13, 9, 8, RUBY)
    w.part = "tune that he is whistling"
    for k in range(4):
        q = p(100 + 44 * k, 400 + 46 * k, -40 - 34 * k); w.ring(q, Z, 14, 13, 13, 8, GOLD); w.rod([q + X * 14, q + X * 14 + UP * 62], 7, 7, 30, GOLD, normal=Z); w.plate(q + X * 26 + UP * 56, Z, X - UP * 0.5, (9, 7, 26), GOLD)
    w.part = "ladder on wheels"
    a0 = np.array([330.0, FL + 20, -760.0]); d = W.unit(UP + Z * -0.10)
    for e in (-1, 1):
        w.rod([a0 + X * 50 * e, a0 + X * 50 * e + d * 1050], 22, 26, 88, GOLD, normal=Z); w.ring(a0 + X * 50 * e, X, 19, 16, 10, 8, RUBY)
    for k in range(14):
        w.plate(a0 + d * (70 + 72 * k), Z, X, (15, 22, 84), GOLD)
    w.part = "stuffed owl"
    c = np.array([-190.0, FL, 760.0]); w.ring(c + UP * 14, UP, 54, 26, 36, 13, GOLD); w.rod([c + UP * 30, c + UP * 130], 80, 62, 36, W.BLUE, normal=Z, taper=lambda t: 0.8 + 0.3 * t); ball(w, c + UP * 168, 46, UP, W.BLUE, 22, 12)
    for e in (-1, 1):
        w.ring(c + UP * 174 + X * 22 * e + Z * 44, Z, 20, 12, 11, 11, GOLD); w.plate(c + UP * 214 + X * 30 * e, Z, W.unit(UP + X * 0.5 * e), (17, 11, 34), W.BLUE); w.rod([c + UP * 130 + X * 44 * e, c + UP * 56 + X * 54 * e], 20, 50, 40, RUBY, normal=X)
    w.plate(c + UP * 158 + Z * 54, Z, UP, (13, 16, 22), RUBY)
    w.part = "sink with a tap"
    c = np.array([220.0, FL, 740.0])
    for q in range(20):
        g = math.tau * q / 20; w.plate(c + np.array([110 * math.cos(g), 96.0, 70 * math.sin(g)]), W.unit(np.array([math.cos(g) / 110, 0, math.sin(g) / 70])), UP, (27, 14, 62), W.BLUE)
    w.rod([c, c + UP * 64], 60, 50, 32, W.BLUE, normal=Z); w.rod([c + UP * 90 - Z * 76, c + UP * 200 - Z * 76, c + UP * 214 - Z * 40, c + UP * 180 - Z * 18], 19, 19, 30, GOLD, normal=X); w.plate(c + UP * 212 - Z * 78, UP, X, (13, 13, 60), RUBY)
    w.part = "clock"
    c = np.array([-800.0, FL, 90.0]); f = W.unit(X + Z * 0.3); t = np.cross(UP, f)
    pan(w, c + UP * 260, f, UP, 480, 130, GOLD, 90, 16); w.ring(c + UP * 420 + f * 18, f, 52, 16, 14, 16, W.BLUE); w.rod([c + UP * 370 + f * 22, c + UP * 170 + f * 22], 11, 11, 44, W.BLUE, normal=f); w.ring(c + UP * 160 + f * 22, f, 28, 15, 18, 10, RUBY); w.plate(c + UP * 440 + f * 26, f, UP, (8, 8, 40), RUBY); w.plate(c + UP * 420 + f * 26 + t * 14, f, t, (8, 8, 28), RUBY)


def build(w):
    jar_(w)
    people(w)
    shelves(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "orange water", "top of the water", "neck and stopper", "bubble", "ghost of a medal", "label", "back of the shelves", "shelf", "bottle", "drawer", "floor", "paper on the floor", "soldier", "helmet", "belt", "jar that he is holding up", "George", "tune that he is whistling", "ladder on wheels", "stuffed owl", "sink with a tap", "clock")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Druse", "membrane": "Laboratory", "cytoplasm": ("Laboratory", "clumps"), "sky": "Pantry"}
FLORA = [
    {"species": "FallFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.75},
    {"species": "LanternCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "VelvetWorm", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
]
HIVES = []
