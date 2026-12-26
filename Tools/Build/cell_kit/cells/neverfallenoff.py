"""The inside of the wall of death, at a fair, on a wet Tuesday."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, stare, line

KEY = "neverfallenoff"
SEED = 4063
NAME = "She Has Only Fallen Off Twice"
DESCRIPTION = "It is a barrel. It is made of planks, and it is thirty feet across, and you stand round the top and look down into it. Then Maureen comes in at the bottom on a motorcycle and rides up the side. She is sixty-eight. She goes round until she is lying flat on the air with her arms folded, and she takes a banknote off the rail, and she says thank you. The whole barrel moves when she goes past. You can feel it in your teeth. It is held together with a wire rope and a man called Den. Nobody is allowed to be insured. The core is the lion. There used to be a lion, he went in the sidecar, everybody had one. He has been retired since before the war. He still comes in and sits in the middle and goes round with his eyes, and at the end he is the one who is sick."
ORIGIN = {
    "maker": "some planks, a motorcycle and somebody who will not stop",
    "today": "if you go fast enough then the wall is the floor",
    "needs": "the inside of a huge wooden barrel at a fair, planks standing all the way round with bands of coloured paint, tyre tracks winding up the walls, three motorcycles riding sideways with their riders leaning, one with no hands, a sidecar with nobody in it, a rail round the top with a crowd leaning over holding out money, strings of bulbs up to the point of the tent, and a big dizzy lion in the middle",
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


TOP = 470.0


def on(a, y, r):
    return np.array([r * math.cos(a), y, r * math.sin(a)])


def lion(w):
    """He is the one who is sick."""
    s = np.cross(UP, FACE)
    w.part = "mane"
    for j, (big, n, long) in enumerate(((1.02, 26, 120), (1.28, 30, 104))):
        for k in range(n):
            g = math.tau * (k + 0.5 * j) / n
            e = s * math.cos(g) + UP * math.sin(g)
            d = W.unit(FACE * math.cos(big) + e * math.sin(big))
            o = W.unit(d * 0.62 + e)
            w.plate(d * 498 + o * long * 0.34, np.cross(o, np.cross(d, o)), o, (74, 24, long), RUBY if (k + j) % 2 else GOLD)
    for e in (-1, 1):
        stare(w, FACE, UP, 0.27 * e, 0.16, [(15, JADE, 30), (42, W.BLUE, 24), (70, GOLD, 25), (98, JADE, 21)])       # going round
        w.part = "ear"
        d = W.unit(FACE * 0.45 + UP * 0.86 + s * 0.58 * e)
        w.ring(d * 560, FACE, 48, 28, 30, 13, GOLD)
    w.part = "nose"
    p, n = spot(FACE, 0.0, -0.08, 492)
    for q in range(3):
        w.plate(p - UP * 26 * q + n * 6, n, UP, (96 - 32 * q, 24, 24), RUBY)
    arc(w, FACE, UP, [(-0.27, -0.33), (-0.16, -0.27), (-0.05, -0.33), (0.05, -0.28), (0.16, -0.34), (0.27, -0.28)], 28, 22, RUBY, lift=490)
    w.part = "whisker"
    for e in (-1, 1):
        for q in range(3):
            p, n = spot(FACE, 0.16 * e, -0.12 - 0.06 * q, 498)
            w.rod([p, p + s * 150 * e + UP * (24 - 34 * q) + n * 40], 9, 9, 50, W.BLUE, normal=UP)


def rider(w, a, y, coat, hands, side=False):
    """She is lying flat on the air."""
    R = 1050 - 30
    c = on(a, y, R)
    u = -W.unit(on(a, 0, 1))                                          # up, to her, is the middle of the barrel
    f = W.unit(np.cross(UP, u) + UP * 0.12)
    s = np.cross(u, f)
    w.part = "bike"
    for e in (-1, 1):
        w.ring(c + f * 82 * e + u * 50, s, 48, 22, 21, 13, W.BLUE)
        w.ring(c + f * 82 * e + u * 50, s, 17, 26, 14, 7, GOLD)
    w.rod([c - f * 82 + u * 50, c - f * 10 + u * 62, c + f * 52 + u * 104, c + f * 82 + u * 50], 24, 21, 40, GOLD, normal=s)
    ball(w, c - f * 4 + u * 40, 23, u, RUBY, 18, 8)
    w.rod([c - f * 58 + u * 98, c + f * 22 + u * 106], 38, 19, 40, RUBY, normal=u)
    w.rod([c + f * 58 + u * 134 - s * 44, c + f * 58 + u * 134 + s * 44], 11, 11, 44, GOLD, normal=u)
    w.rod([c - f * 20 + u * 26 + s * 26, c - f * 140 + u * 34 + s * 26], 15, 15, 40, W.BLUE, normal=u)
    w.part = "rider"
    h = c - f * 26 + u * 118
    limb(w, [h, h + u * 78 + f * 14], 22, coat, 24)
    ball(w, h + u * 118 + f * 22, 22, u, GOLD, 16, 8)
    for e in (-1, 1):
        limb(w, [h + s * 22 * e, h + f * 44 + s * 34 * e - u * 8, h + f * 22 + s * 32 * e - u * 58], 10, W.BLUE, 24)
        o = h + u * 72 + f * 12 + s * 24 * e
        if hands:
            limb(w, [o, o + s * 62 * e + u * 26, o + s * 108 * e + u * 62], 9, coat, 24)
        else:
            limb(w, [o, o + f * 38 + s * 18 * e - u * 14, c + f * 54 + u * 136 + s * 38 * e], 9, coat, 24)
    w.part = "scarf"
    pts = [h + u * 96 - f * (12 + 30 * q) + s * 12 * math.sin(1.1 * q) for q in range(6)]
    w.rod(pts, 30, 9, 30, JADE, normal=u, taper=lambda t: 0.7 + 0.5 * t)
    if side:                                                         # everybody had one
        w.part = "sidecar"
        for q, big in enumerate((22, 34, 40, 38, 28)):
            w.ring(c + s * 98 + u * 50 + f * (q - 2) * 40, f, big, 37, 14, 11, JADE)
        w.ring(c + s * 142 + u * 40, s, 34, 18, 18, 10, W.BLUE)


def barrel(w):
    """It is made of planks."""
    w.part = "plank"
    n = 66
    for k in range(n):
        a = math.tau * k / n
        for j, y in enumerate(np.arange(-430.0, 440.0, 124.0)):
            q = on(a, y, 1082)
            if W.unit(q) @ Z > 0.80 or np.linalg.norm(q) > 1160:
                continue
            w.plate(q, on(a, 0, 1), UP, (95, 22, 118), W.BLUE if (k // 2) % 3 else JADE)
    w.part = "line"                                                  # the red line that you do not go over
    for y, tm in ((TOP - 62, RUBY), (-300.0, GOLD)):
        for k in range(88):
            a = math.tau * (k + 0.5) / 88
            q = on(a, y, 1058 if y < 0 else 1044)
            if W.unit(q) @ Z < 0.80:
                w.plate(q, on(a, 0, 1), UP, (69, 14, 34), tm)
    w.part = "track"
    for k in range(2):
        for e in (-1, 1):
            run = []
            for t in list(np.linspace(0, 1, 90)) + [None]:
                if t is not None:
                    a = 0.9 + math.pi * k + 7.0 * t
                    q = on(a, -400 + 700 * t + 11 * e, 1052)
                    if W.unit(q) @ Z < 0.80:
                        run.append(q)
                        continue
                if len(run) > 3:
                    w.rod(run, 12, 9, 62, W.BLUE, normal=lambda q: W.unit(q * np.array([1, 0, 1])))
                run = []


def crowd(w):
    """She takes a banknote off the rail."""
    w.part = "rail"
    for k in range(60):
        a = math.tau * k / 60
        q = on(a, TOP, 958)
        if W.unit(q) @ Z > 0.84:
            continue
        w.plate(q, UP, np.cross(UP, on(a, 0, 1)), (62, 24, 92), GOLD)
        if k % 2 == 0:
            w.rod([on(a, TOP - 14, 966), on(a, TOP - 84, 985)], 14, 14, 36, GOLD, normal=on(a, 0, 1))
    r = np.random.default_rng(5)
    for k in range(38):
        a = math.tau * k / 38
        q = on(a, TOP - 28, 1010)
        if W.unit(q) @ Z > 0.80:
            continue
        o = on(a, 0, 1)
        t = (JADE, RUBY, GOLD)[int(r.integers(3))]
        person(w, q, W.unit(UP - o * 0.30), -o, t, k=1.45, arms=((0.8, -0.2), (0.9, 0.9 if k % 3 else -0.3)))
        if k % 4 == 1:                                               # and she says thank you
            w.part = "money"
            w.plate(on(a, TOP + 46, 905), UP, o, (38, 8, 62), JADE)


def tent(w):
    w.part = "tent"
    for k in range(24):
        a = math.tau * k / 24
        for j, la in enumerate(np.linspace(0.66, 1.42, 9)):
            d = at(la, a)
            m = 1128 * math.cos(la) * math.tau / 24
            if d @ Z < 0.80:
                w.plate(d * 1128, d, np.cross(np.cross(UP, d), d), (max(26, m * 0.93), 18, 101), RUBY if k % 2 else W.BLUE)
    w.part = "bulb"
    for k in range(8):
        a = math.tau * (k + 0.5) / 8
        p, q = on(a, 560, 850), UP * 985
        for i in range(12):
            t = (i + 0.5) / 12
            c = p + (q - p) * t - UP * 120 * math.sin(math.pi * t)
            if np.linalg.norm(c) > 590 and W.unit(c) @ Z < 0.80:
                ball(w, c, 13, UP, (GOLD, JADE, RUBY)[i % 3], 17, 6)


def ring_(w):
    w.part = "mat"
    for j, r in enumerate(np.arange(300.0, 1040.0, 82.0)):
        n = int(math.tau * r / 104)
        for k in range(n):
            a = math.tau * (k + 0.5 * (j % 2)) / n
            q = on(a, -500, r)
            if np.linalg.norm(q) < 1130:
                w.plate(q, UP, on(a, 0, 1), (97, 20, 76), GOLD if j in (3, 8) else (W.BLUE if (k + j) % 6 else JADE))
    w.part = "bucket"                                                # that is for the lion
    c = np.array([300.0, -486.0, 640.0])
    for q in range(3):
        w.ring(c + UP * (20 + 30 * q), UP, 36 + 7 * q, 28, 13, 10, JADE)
    w.ring(c + UP * 120, Z, 46, 13, 11, 12, W.BLUE)
    person(w, np.array([-330.0, -490.0, 640.0]), UP, FACE, GOLD, k=2.0, arms=((0.8, 1.0), (0.9, -0.2)))


def build(w):
    lion(w)
    rider(w, 2.55, 60, RUBY, True)
    rider(w, 0.42, -90, JADE, False, side=True)
    rider(w, 4.45, 200, GOLD, False)
    ring_(w)
    crowd(w)
    tent(w)
    barrel(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "nose", "face", "ear", "mane", "whisker", "bike", "rider", "scarf", "sidecar", "money", "rail", "bucket", "bulb", "line", "track", "mat", "tent")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Armillary", "membrane": "Plumage", "cytoplasm": ("Feather", "streams"), "sky": "Stormfront"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Ladybird", "element": "Mass", "count": 2},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Flittermouse", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
