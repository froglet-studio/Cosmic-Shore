"""A peat bog above the smallest town in Wales, on the last Sunday in August."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "bogswim"
SEED = 5377
NAME = "No Proper Swimming Is Allowed"
DESCRIPTION = "There is a ditch sixty yards long, and it is full of what a bog is full of. You put on flippers and a mask and a snorkel, and you go up it and back. You are not to use your arms in any way that anybody would call swimming. You cannot see anything. You know that you have got to the end when you hit the post. Somebody thought of it in a pub in 1976, so that people would come, and people come from Australia. The record is under a minute and a quarter. There was a man who did it on a bicycle under the water, with lead in the wheels, and that is another day. They hose you down afterwards, and they give you a medal, and you smell of it until Thursday. The core is a frog. He lives here. He has got the time to beat."
ORIGIN = {
    "maker": "two men in a pub",
    "today": "keep your face in it and kick",
    "needs": "a frog as big as a hill in a mask with a snorkel, a long ditch cut in the peat with black water in it, swimmers going both ways with only their snorkels showing, one in a top hat and one with a shark's fin and one dressed as a bumblebee, a post at each end, a man with a stopwatch, a queue in flippers, a hose with somebody under it, a tent with a kettle, sheep who come every year, a brass band on a wagon, a bicycle that went in, a newt being overtaken, a water beetle keeping up, dragonflies, cotton grass, cut blocks of peat drying in stacks, a signpost with a very long name on it, hills, a rain cloud arriving, a rainbow, medals, and a heron who has stopped fishing in order to watch",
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
BOG = -590.0


def frog(w):
    N = 560
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); mouth = d[2] > 0.25 and abs(d[1] + 0.30 - 0.22 * d[0] ** 2) < 0.045
        if mouth:
            continue
        belly = d[2] > 0.1 and d[1] < -0.30 + 0.22 * d[0] ** 2; spot = math.sin(5.1 * d[0] + 2) * math.sin(4.7 * d[1] + 1) * math.sin(4.3 * d[2] + 0.5) > 0.42; w.part = "belly of the frog" if belly else "frog"; w.plate(d * 486, d, W.unit(np.cross(d, UP) + 0.001 * X), (54, 13, 62), W.BLUE if belly else W.BLUE if spot else JADE)
    w.part = "smile of the frog"
    for q in range(25):
        x = -384 + 32.0 * q; y = 486 * (-0.30 + 0.22 * (x / 486) ** 2); p = np.array([x, y, math.sqrt(max(1, 498 ** 2 - x * x - y * y))]); w.plate(p, W.unit(p), W.unit(np.array([1, 0.44 * x / 486, -x / 498])), (17, 17, 31), RUBY)
    w.part = "strap of the mask"
    for q in range(40):
        a = math.pi - 0.50 + (math.pi + 1.0) * q / 39; d = np.array([math.cos(a), 0.0, math.sin(a)]); y = 250.0
        if d[2] < 0.42:
            w.plate(np.array([d[0] * 440, y, d[2] * 440]), W.unit(np.array([d[0], 0.5, d[2]])), np.cross(d, UP), (52, 15, 46), RUBY)
    for e in (-1, 1):
        c = np.array([188.0 * e, 395.0, 330.0]); f = W.unit(np.array([0.22 * e, 0.12, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "eye of the frog"
        for i in range(70):
            v = 1 - 2 * (i + 0.5) / 70; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); p = c + d * 128
            if np.linalg.norm(p) > 500:
                w.plate(p, d, W.unit(np.cross(d, UP) + 0.01 * X), (42, 13, 44), W.BLUE if d @ f > 0.3 else JADE)
        w.plate(c + f * 146, f, s, (40, 16, 104), RUBY); w.part = "mask"
        for q in range(26):
            a = math.tau * q / 26; r = 1.0 / max(abs(math.cos(a)) ** 4 + abs(math.sin(a)) ** 4, 1e-6) ** 0.25; p = c + f * 120 + (s * math.cos(a) * 160 + u * math.sin(a) * 146) * r; w.plate(p, W.unit(s * math.cos(a) + u * math.sin(a)), f, (40, 21, 62), GOLD)
    w.part = "mask"; w.plate(np.array([0.0, 400.0, 480.0]), Z, X, (40, 22, 62), GOLD); w.part = "snorkel"; w.rod([np.array([330.0, -85.0, 420.0]), np.array([470.0, -40.0, 370.0]), np.array([520.0, 110.0, 270.0]), np.array([500.0, 400.0, 230.0]), np.array([478.0, 640.0, 230.0]), np.array([455.0, 830.0, 230.0])], 50, 50, 42, RUBY, normal=Z); w.ring(np.array([452.0, 860.0, 230.0]), UP, 36, 30, 13, 11, GOLD); w.part = "foot of the frog"
    for e in (-1, 1):
        c = np.array([430.0 * e, BOG + 44, 330.0]); w.rod([np.array([505.0 * e, -210, 60]), np.array([640.0 * e, -330, 130]), np.array([560.0 * e, BOG + 70, 200]), c], 104, 96, 58, JADE, normal=Z, taper=lambda t: 1.0 - 0.4 * t)
        for q in range(4):
            g = W.unit(np.array([0.42 * (q - 1.5), 0, 1.0])); w.rod([c + g * 20, c + g * 140 - UP * 10], 28, 22, 38, JADE, normal=UP); w.ring(c + g * 164 - UP * 10, UP, 17, 20, 13, 8, GOLD)


def swimmer(w, c, g, T, what=0):
    """Face down: a mask, a snorkel, a bit of a back and two flippers."""
    s = np.cross(UP, g); w.part = "swimmer"; w.plate(c + UP * 10, UP, g, (44, 26, 78), T); w.plate(c + UP * 12 + g * 60, UP, g, (32, 28, 34), GOLD); w.rod([c + g * 60 + s * 22 + UP * 14, c + g * 58 + s * 24 + UP * 52, c + g * 50 + s * 24 + UP * 88], 10, 10, 34, RUBY if T != RUBY else JADE, normal=g)
    for e in (-1, 1):
        w.plate(c + s * 14 * e - g * 62 + UP * 6, UP, g, (17, 16, 44), T); w.part = "flipper"; w.plate(c + s * 17 * e - g * 112 + UP * (12 + 15 * e), W.unit(UP + g * 0.4 * e), g, (34, 7, 54), GOLD); w.part = "swimmer"
    w.part = "splash"
    for q in range(7):
        w.plate(c - g * (128 + 6 * (q % 3)) + s * 15 * (q - 3) + UP * (26 + 13 * (q % 3)), W.unit(UP + s * 0.3 * (q - 3)), g, (9, 8, 23), W.BLUE)
    if what == 1:
        w.part = "top hat"; w.ring(c + g * 50 + UP * 34, UP, 23, 6, 12, 9, W.BLUE); w.ring(c + g * 50 + UP * 54, UP, 14, 32, 8, 8, W.BLUE)
    elif what == 2:
        w.part = "shark fin"
        for k in range(4):
            w.plate(c + UP * (34 + 17 * k) - g * 8 * k, s, g, (15, 12, 62 - 15 * k), W.BLUE)
    elif what == 3:
        w.part = "dressed as a bumblebee"
        for k in range(4):
            w.plate(c + UP * 33 + g * (18 * k - 28), g, s, (24, 16, 48), GOLD if k % 2 else W.BLUE)
        for e in (-1, 1):
            w.plate(c + UP * 58 + s * 32 * e, W.unit(UP - s * 0.5 * e), W.unit(s * e + g * 0.2), (32, 5, 54), W.BLUE)


def ditch(w):
    r = np.random.default_rng(1976); z0, half = 640.0, 88.0; w.part = "bog"
    for i in range(-14, 15):
        for j in range(-13, 16):
            x, z = 68.0 * i, 68.0 * j; y = BOG + 13 * math.sin(0.017 * x + 0.3) * math.cos(0.02 * z)
            if math.hypot(math.hypot(x, z), y) > 1120 or abs(z - z0) < half + 34:
                continue
            w.plate(np.array([x, y - 10, z]), W.unit(np.array([r.normal(0, 0.06), 1, r.normal(0, 0.06)])), X, (64, 17, 64), JADE if r.random() < 0.22 else W.BLUE)
    for i in range(-14, 15):
        x = 62.0 * i
        for e in (-1, 1):
            for k in range(2):
                p = np.array([x, BOG - 34 - 40 * k, z0 + e * half])
                if np.linalg.norm(p) < 1140:
                    w.part = "side of the ditch"; w.plate(p, Z, X, (36, 20, 57), RUBY if (i + k) % 2 else GOLD)
        for k in range(3):
            p = np.array([x, BOG - 74, z0 + 54.0 * (k - 1)])
            if np.linalg.norm(p) < 1140:
                w.part = "black water"; w.plate(p, UP, X, (50, 10, 58), W.BLUE if (i + k) % 4 else JADE)
    y = BOG - 62; w.part = "swimmer"
    for q, (x, d, what, T) in enumerate(((620, -1, 1, W.BLUE), (330, 1, 0, RUBY), (60, -1, 2, JADE), (-210, 1, 3, RUBY), (-480, -1, 0, JADE))):
        swimmer(w, np.array([float(x), y, z0 + 36 * d]), X * d, T, what)
    w.part = "post at the end"
    for e in (-1, 1):
        c = np.array([780.0 * e, BOG - 60, z0])
        for k in range(5):
            w.plate(c + UP * (24 + 45 * k), X, UP, (34, 34, 42), RUBY if k % 2 else W.BLUE)
    w.part = "newt being overtaken"; c = np.array([470.0, y, z0 + 44]); w.rod([c, c + X * 30, c + X * 64 + Z * 8, c + X * 96 - Z * 6], 15, 9, 24, GOLD, normal=UP, taper=lambda t: 1.0 - 0.6 * t); w.plate(c - X * 14, UP, X, (19, 11, 24), GOLD); w.part = "water beetle keeping up"; c = np.array([190.0, y + 4, z0 + 40]); w.plate(c, UP, X, (30, 13, 44), RUBY)
    for e in (-1, 1):
        for k in range(3):
            w.plate(c + X * (15 * k - 15) + Z * 26 * e, UP, W.unit(Z * e + X * 0.4 * (k - 1)), (4, 4, 22), GOLD)


def people(w):
    y = BOG + 4; w.part = "man with a stopwatch"; c = np.array([660.0, y, 500.0]); folk(w, c, W.unit(np.array([-0.4, 0, 0.8])), W.BLUE, 1.15, GOLD, ((0.7, 0.7), (0.4, 0.0)), RUBY); w.ring(c + np.array([-30.0, 98, 48]), W.unit(np.array([0.4, 0, 0.8])), 17, 9, 8, 9, GOLD); w.part = "person waiting in flippers"
    for q in range(6):
        c = np.array([560.0 - 74 * q, y, 490.0 - 10 * (q % 2)])
        if q == 0:
            c = np.array([590.0, y, 420.0])
        folk(w, c, W.unit(np.array([0.5, 0, 0.8])), (JADE, RUBY, GOLD, W.BLUE)[q % 4], 0.95 + 0.07 * (q % 3), GOLD, ((0.4, 0.0), (0.3, 0.0)), W.BLUE)
        for e in (-1, 1):
            w.plate(c + np.array([15.0 * e, 4, 32]), UP, Z, (24, 7, 56), RUBY if q % 4 != 1 else JADE)
        w.plate(c + UP * 116 + Z * 24, Z, X, (17, 9, 36), RUBY if q % 4 != 1 else JADE)
    w.part = "somebody being hosed down"; c = np.array([-560.0, y, 440.0]); folk(w, c, W.unit(np.array([0.5, 0, 0.6])), W.BLUE, 1.1, GOLD, ((0.2, 1.2), (0.2, 1.2)), RUBY); w.part = "hose"; h = c + np.array([190.0, 0, 20]); folk(w, h, W.unit(np.array([-1.0, 0, 0.1])), JADE, 1.05, GOLD, ((0.7, 0.5), (0.7, 0.4)), W.BLUE); w.rod([h + np.array([90.0, 6, 40]), h + np.array([40.0, 10, 50]), h + np.array([-14.0, 80, 36]), h + np.array([-54.0, 100, 18])], 12, 12, 32, GOLD, normal=Z); w.part = "water out of the hose"
    for q in range(26):
        t = q / 25; p = h + np.array([-66.0 - 110 * t, 104 + 34 * math.sin(3 * t) - 20 * t, 14.0]) + np.array([0, 9 * math.sin(7 * q), 13 * math.cos(5 * q)]) * t; w.plate(p, Z, W.unit(np.array([-1, 0.4 - 1.1 * t, 0])), (8, 8, 21), JADE)
    w.part = "tent with a kettle"; c = np.array([-690.0, y, 160.0]); f = W.unit(np.array([0.5, 0, 0.8])); s = np.cross(UP, f)
    for e in (-1, 1):
        for k in range(3):
            for i in range(3):
                w.plate(c + s * (30 + 42 * k) * e + UP * (150 - 46 * k) + f * (54 * i - 54), W.unit(UP + s * 0.92 * e), f, (57, 10, 50), RUBY if (i + k) % 2 else W.BLUE)
        w.plate(c + s * 134 * e + UP * 20, s, f, (40, 9, 160), GOLD)
    w.plate(c + UP * 40 + f * 40, UP, s, (44, 10, 130), GOLD); w.ring(c + UP * 62 + f * 40, UP, 19, 28, 8, 9, JADE); w.part = "band on a wagon"; c = np.array([720.0, y + 40, 120.0]); f = W.unit(np.array([-0.5, 0, 0.8])); s = np.cross(UP, f); w.plate(c, UP, s, (110, 16, 230), GOLD)
    for e in (-1, 1):
        w.ring(c + s * 78 * e + f * 58 - UP * 14, f, 26, 10, 10, 11, RUBY)
    for q in range(4):
        p = c + s * 54 * (q - 1.5) + UP * 9; folk(w, p, f, RUBY, 0.95, GOLD, ((0.7, 0.8), (0.7, 0.5)), W.BLUE)
        for k in range(3):
            w.ring(p + f * (34 + 15 * k) + UP * 110, f, 8 + 8 * k, 14, 6, 5 + 3 * k, GOLD)
    w.part = "sheep who comes every year"
    for q, (x, z) in enumerate(((-380.0, 500.0), (-300.0, 460.0), (-150.0, 500.0), (780.0, 330.0), (-820.0, 400.0), (-760.0, -300.0), (700.0, -420.0))):
        c = np.array([x, y, z]); g = W.unit(np.array([0.3 * (-1) ** q, 0, 1.0]))
        for i in range(16):
            v = 1 - 2 * (i + 0.5) / 16; m = math.sqrt(1 - v * v); a = 2.4 * i; d = np.array([m * math.cos(a), v, m * math.sin(a)]); w.plate(c + UP * 52 + d * np.array([32, 26, 40]), d, W.unit(np.cross(d, UP) + 0.01 * X), (24, 12, 26), W.BLUE)
        w.plate(c + UP * 64 + g * 56, UP, g, (21, 26, 30), GOLD)
        for e in (-1, 1):
            w.plate(c + UP * 72 + g * 48 + np.cross(UP, g) * 19 * e, UP, np.cross(UP, g), (9, 6, 17), GOLD); w.plate(c + UP * 13 + np.cross(UP, g) * 15 * e + g * 18, g, UP, (9, 9, 26), GOLD); w.plate(c + UP * 13 + np.cross(UP, g) * 15 * e - g * 18, g, UP, (9, 9, 26), GOLD)


def country(w):
    y = BOG; w.part = "block of peat"
    for q, a in enumerate((3.6, 4.1, 4.6, 5.2, 5.7)):
        c = on_(a, y, 760)
        for k in range(4):
            for i in range(4 - k):
                w.plate(c + on_(a + 1.57, 0, 46 * (i - (3 - k) / 2)) + UP * (18 + 32 * k), on_(a, 0, 1), UP, (40, 74, 28), RUBY if (i + k + q) % 3 else GOLD)
    w.part = "cotton grass"
    for q in range(46):
        a = 2.399963 * q; R = 560 + 360 * ((q * 7) % 23) / 23; p = on_(a, y, R)
        if abs(p[2] - 640) < 130 or (p[2] > 380 and abs(p[0]) < 700):
            continue
        h = 60 + 11 * (q % 4); w.plate(p + UP * h / 2, X, UP, (4, 4, h), JADE); w.plate(p + UP * (h + 9), W.unit(UP + X * 0.4), Z, (21, 17, 21), W.BLUE)
    w.part = "hill"
    for m in range(3):
        for q in range(26):
            a = math.pi + 0.05 + (math.pi - 0.1) * q / 25; top = 150 + 90 * m + 84 * math.sin(3.1 * a + 2 * m) + 40 * math.sin(7 * a); R = 850 + 62 * m
            for k in range(6):
                p = on_(a, BOG + 26 + 66 * k * (1.0 + 0.3 * m), R)
                if p[1] < BOG + 40 + top and np.linalg.norm(p) < 1120:
                    w.plate(p, W.unit(-on_(a, 0, 1) + UP * 0.7), on_(a + 1.57, 0, 1), (62, 15, R * 0.118), (JADE, W.BLUE, W.BLUE)[m] if (q + k) % 5 else JADE)
    w.part = "signpost with a very long name"; c = np.array([-820.0, y, 250.0]); f = W.unit(np.array([0.6, 0, 0.8])); s = np.cross(UP, f); w.plate(c + UP * 110, f, UP, (17, 17, 220), W.BLUE)
    for q in range(6):
        w.plate(c + UP * 196 + s * 46 * (q - 1.0), f, s, (42, 9, 43), GOLD); w.plate(c + UP * 196 + s * 46 * (q - 1.0) + f * 9, f, UP, (7, 7, 24), RUBY); w.plate(c + UP * 196 + s * (46 * (q - 1.0) + 14) + f * 9, f, UP, (7, 7, 14 + 5 * (q % 3)), RUBY)
    w.part = "rainbow"
    for m, T in enumerate((RUBY, GOLD, JADE, W.BLUE)):
        R = 1010 - 40 * m; n = 46
        for q in range(n):
            a = 0.10 + (math.pi - 0.2) * q / (n - 1); p = np.array([R * math.cos(a), -60 + 0.86 * R * math.sin(a), -330.0]); w.plate(p, Z, W.unit(np.array([-math.sin(a), 0.86 * math.cos(a), 0])), (34, 12, 62), T)
    w.part = "rain cloud arriving"; c = np.array([-600.0, 640.0, 330.0])
    for q in range(5):
        o = c + np.array([92.0 * (q - 2), 34 * (q % 2), 26 * math.sin(2 * q)]); R = 62 + 16 * (2 - abs(q - 2))
        for i in range(22):
            v = 1 - 2 * (i + 0.5) / 22; m = math.sqrt(1 - v * v); a = 2.4 * i; d = np.array([m * math.cos(a), v, m * math.sin(a)]); w.plate(o + d * R, d, W.unit(np.cross(d, UP) + 0.01 * X), (R * 0.6, 14, R * 0.62), W.BLUE)
    w.part = "rain"
    for q in range(34):
        w.plate(c + np.array([15.0 * q - 250, -140 - 44 * ((q * 5) % 6), 30 * math.sin(q)]), X, W.unit(UP + X * 0.25), (6, 6, 36), JADE)
    w.part = "dragonfly"
    for q in range(6):
        c = np.array([(-300, -120, 180, 330, 620, 760)[q], (-330, -400, -390, -300, -250, 20)[q], (640, 700, 690, 720, 600, 520)[q]], float); g = W.unit(np.array([0.8 * (-1) ** q, 0.1, 0.4])); s = np.cross(UP, g); w.rod([c + g * 20, c - g * 62], 8, 8, 24, RUBY if q % 2 else GOLD, normal=UP); w.plate(c + g * 32, UP, g, (15, 14, 15), JADE)
        for e in (-1, 1):
            for m in (0, 1):
                w.plate(c + s * 40 * e + g * (13 - 20 * m) + UP * 6, W.unit(UP + s * 0.15 * e), W.unit(s * e + g * (0.2 - 0.4 * m)), (14, 4, 62), W.BLUE)
    w.part = "bicycle that went in"; b = np.array([-640.0, BOG - 40, 690.0])
    for e in (-1, 1):
        w.ring(b + X * 50 * e + UP * 26, W.unit(Z + UP * 0.3), 33, 8, 7, 13, W.BLUE)
    w.rod([b - X * 50 + UP * 26, b - X * 14 + UP * 66, b + X * 32 + UP * 66, b + X * 50 + UP * 26], 8, 8, 32, RUBY, normal=Z); w.part = "heron who has stopped fishing"; c = np.array([20.0, y, 790.0]); w.rod([c, c + UP * 74], 7, 7, 30, GOLD, normal=Z); w.plate(c + UP * 92, W.unit(UP + X * 0.3), X, (26, 24, 62), W.BLUE); w.rod([c + UP * 102 - X * 28, c + UP * 140 - X * 20, c + UP * 160 - X * 34], 10, 10, 24, W.BLUE, normal=Z); w.plate(c + UP * 160 - X * 62, UP, X, (8, 7, 40), GOLD); w.part = "medal"
    for q in range(3):
        c = np.array([-250.0 + 90 * q, 700.0 + 26 * (q == 1), 450.0]); w.ring(c, Z, 30, 13, 9, 11, (JADE, GOLD, RUBY)[q]); w.plate(c, Z, UP, (34, 8, 34), (JADE, GOLD, RUBY)[q])
        for e in (-1, 1):
            w.plate(c + np.array([13.0 * e, 62, 0]), Z, W.unit(UP + X * 0.3 * e), (15, 6, 54), RUBY if e > 0 else W.BLUE)


def build(w):
    frog(w)
    ditch(w)
    people(w)
    country(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "frog", "belly of the frog", "smile of the frog", "strap of the mask", "eye of the frog", "mask", "snorkel", "foot of the frog", "swimmer", "flipper", "splash", "top hat", "shark fin", "dressed as a bumblebee", "bog", "side of the ditch", "black water", "post at the end", "newt being overtaken", "water beetle keeping up", "man with a stopwatch", "person waiting in flippers", "somebody being hosed down", "hose", "water out of the hose", "tent with a kettle", "band on a wagon", "sheep who comes every year", "block of peat", "cotton grass", "hill", "signpost with a very long name", "rainbow", "rain cloud arriving", "rain", "dragonfly", "bicycle that went in", "heron who has stopped fishing", "medal")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Nautilus", "membrane": "Frogs", "cytoplasm": ("Tadpole", "streams"), "sky": "Verypatient"}
FLORA = [
    {"species": "CottonGrass", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.65},
    {"species": "Sundew", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Clubmoss", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.43},
    {"species": "BeardLichen", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "FlyingFrog", "element": "Mass", "count": 4},
    {"species": "Ceratophrys", "element": "Time", "count": 3},
    {"species": "Dytiscus", "element": "Charge", "count": 3},
    {"species": "Gerris", "element": "Space", "count": 3},
]
HIVES = []
