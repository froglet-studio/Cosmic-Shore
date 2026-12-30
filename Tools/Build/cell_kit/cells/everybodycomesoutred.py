"""A mine that is forty thousand years old, and what they were digging for was paint."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "everybodycomesoutred"
SEED = 4493
NAME = "Everybody Comes Out Red"
DESCRIPTION = "Before anybody had thought of a wheel, or a cow, somebody had thought of red. They found it in a hill. It comes off on you. So they went in with the horn off a deer and a stone lamp, and they dug, and they brought it out in baskets, and other people walked for a month to come and get some. It is not good for anything. You cannot eat it. You can only put it on. They were very serious about it. They went on for so long that the hole is a cave now, and everybody who ever went in has come out red, and has wiped a hand on the wall on the way past. Little ones as well, low down. The core is the last big lump. It is still there because somebody said to leave some for the next lot. The next lot had a look at it, and thought about it, and they left it as well."
ORIGIN = {
    "maker": "one red hill, the horn off a deer and a great deal of time",
    "today": "if you find something good then leave some for the next lot",
    "needs": "a round red cave with hundreds of painted hands all over its walls, big ones high up and little ones low down, a long bending ramp of steps cut in the rock with red footprints going up, people carrying baskets one behind another, a heap of worn antlers, stone lamps with small flames in holes in the wall, pots of powder spilled in fans, a horse and a deer painted large, and one huge knobbly lump of ore in the middle with bands round it and a single hand on the front",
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


def hand(w, c, n, up, k, t, left=1):
    """Has wiped a hand on the wall on the way past."""
    s = np.cross(up, n) * left
    up = np.cross(n, np.cross(up, n))
    for x in (-1, 0, 1):
        w.plate(c + s * 14 * x * k - up * 2 * k, n, up, (13 * k, 9, 42 * k), t)
    for q, (x, L) in enumerate(((-22, 34), (-7, 44), (8, 42), (23, 32))):
        o = W.unit(up + s * (x / 95))
        w.plate(c + s * x * 0.9 * k + up * 22 * k + o * (L / 2 + 3) * k, n, o, (10 * k, 8, L * k), t)
    o = W.unit(s * 0.9 + up * 0.55) * 1.0
    w.plate(c + s * 21 * k - up * 9 * k + o * 21 * k, n, o, (11 * k, 8, 32 * k), t)


def lump(w):
    """Leave some for the next lot."""
    w.part = "ore"
    F = W.fibonacci(64)
    for i in range(1500):
        y = 1 - 2 * (i + 0.5) / 1500
        g = 2.39996 * i
        d = np.array([math.sqrt(1 - y * y) * math.cos(g), y, math.sqrt(1 - y * y) * math.sin(g)])
        q = np.sort(F @ d)[::-1]
        dome = max(0.0, (q[0] - 0.93) / 0.07)
        if d @ FACE > 0.90:
            dome = 0.35
        band = math.sin(9 * (d[1] + 0.25 * math.sin(3 * d[0]) + 0.12 * math.sin(7 * d[2])))
        n = W.unit(d + (d - F[int((F @ d).argmax())]) * 1.5 * (d @ FACE < 0.9))
        w.plate(d * (492 + 44 * dome), n, W.tangent_pair(d)[0], (39, 15, 43), RUBY if band > 0.05 else GOLD if band > -0.45 else JADE if band > -0.72 else W.BLUE)
    w.part = "one"
    p, n = spot(FACE, 0.02, 0.0, 541)
    hand(w, p + n * 8, n, UP, 3.6, GOLD)


def hands(w):
    w.part = "hand"
    r = np.random.default_rng(17)
    for i in range(112):
        la = -0.62 + 1.42 * ((i * 0.618) % 1)
        d = at(la, 2.39996 * i)
        if d @ Z > 0.86:
            continue
        k = 1.4 + 1.0 * (la + 0.62) / 1.42 + r.uniform(-0.1, 0.25)  # little ones as well, low down
        n = -d
        up = W.unit(UP + W.tangent_pair(d)[0] * r.normal(0, 0.35))
        hand(w, d * 1096, n, W.unit(up - n * (up @ n)), k, (RUBY, RUBY, GOLD, RUBY, JADE)[i % 5], 1 if i % 2 else -1)


def way(t):
    a = 1.02 + 1.86 * math.pi * t * 0.86
    return on_(a, -560 + 900 * t, 850 + 40 * math.sin(6 * t))


def ramp(w):
    n = 74
    for i in range(n):
        a, b = way(i / n), way((i + 1) / n)
        f = W.unit((b - a) * np.array([1, 0, 1]))
        s = np.cross(UP, f)
        c = (a + b) / 2
        w.part = "step"
        for e in (-1, 1):
            w.plate(c + s * 43 * e, UP, f, (82, 24, np.linalg.norm(b - a) * 0.93), W.BLUE if i % 6 else RUBY)
        w.part = "print"
        w.plate(c + UP * 18 + s * 19 * (-1) ** i, UP, f, (17, 8, 38), RUBY)
        if i % 9 == 4 and c[2] < 780:
            person(w, c + UP * 16, UP, f * (1 if i % 2 else -1), (GOLD, JADE, RUBY)[(i // 9) % 3], k=1.6, arms=((0.3, 1.15), (0.3, 1.15)))
            w.part = "basket"
            b0 = c + UP * (16 + 1.6 * 104)
            w.ring(b0, UP, 33, 26, 13, 9, GOLD)
            w.ring(b0 + UP * 24, UP, 42, 18, 13, 10, GOLD)
            for z in range(5):
                w.plate(b0 + UP * 34 + on_(1.26 * z, 0, 18), W.unit(UP + on_(1.26 * z, 0, 0.6)), on_(1.26 * z, 0, 1), (22, 16, 26), RUBY)


def things(w):
    r = np.random.default_rng(4)
    c = np.array([-420.0, -690.0, 520.0])                            # worn antlers
    w.part = "antler"
    for i in range(17):
        o = on_(2.39996 * i, 0, 1)
        a = c + o * r.uniform(10, 130) + UP * (12 + 9 * i)
        f = W.unit(on_(2.39996 * i + 1.3, 0.3, 1))
        s = np.cross(UP, f)
        w.rod([a - f * 80, a + UP * 18, a + f * 86 + UP * 46], 17, 15, 44, GOLD if i % 3 else W.BLUE, normal=s, taper=lambda t: 1.2 - 0.6 * t)
        for q in (0, 1):
            b = a + f * (6 + 44 * q) + UP * (22 + 12 * q)
            w.rod([b, b + s * 34 + UP * 30 + f * 12], 13, 12, 30, GOLD if i % 3 else W.BLUE, normal=f, taper=lambda t: 1.1 - 0.6 * t)
    for i in range(6):                                               # pots of powder spilled in fans
        a = 0.35 + math.tau * i / 6
        if math.sin(a) > 0.93:
            continue
        p = on_(a, -760, 610)
        w.part = "pot"
        for q, R in enumerate((36, 47, 44, 31)):
            w.ring(p + UP * 26 * q, UP, R, 24, 11, 10, (JADE, GOLD)[i % 2])
        w.part = "powder"
        f = np.cross(UP, on_(a, 0, 1))
        for q in range(4):
            for z in range(-q - 1, q + 2):
                g = 0.23 * z
                o = f * math.cos(g) + on_(a, 0, 1) * math.sin(g)
                w.plate(p + o * (78 + 38 * q) - UP * 12, W.unit(UP + o * 0.2), o, (0.23 * (78 + 38 * q) * 0.9, 9, 34), RUBY)
    w.part = "lamp"
    for i in range(16):
        d = at(0.12 + 0.55 * ((i * 0.618) % 1) - 0.4 * (i % 2), 2.39996 * i + 0.7)
        if d @ Z > 0.84:
            continue
        p = d * 1080
        for q in range(5):
            o = on_(1.26 * q, 0, 1)
            w.plate(p + o * 26, W.unit(o + UP * 0.5), np.cross(UP, o), (17, 11, 30), W.BLUE)
        w.rod([p + UP * 6, p + UP * 34, p + UP * 70], 24, 20, 30, GOLD, normal=d, taper=lambda t: 1.25 - 1.05 * t)


def beast(w, d, k, t, horns):
    """Painted large."""
    n = -d
    s = W.unit(np.cross(UP, n))
    v = np.cross(n, s)
    c = d * 1086
    P = lambda x, y: c + (s * x + v * y) * k
    w.part = "beast"
    w.rod([P(-130, 34), P(-60, 46), P(20, 38), P(90, 58), P(130, 104), P(156, 150)], 24, 12, 44, t, normal=n)
    w.rod([P(156, 150), P(204, 122), P(222, 100), P(196, 92), P(146, 92), P(112, 20), P(96, -22)], 20, 12, 38, t, normal=n)
    w.rod([P(96, -22), P(20, -46), P(-70, -40), P(-126, -20), P(-146, 14), P(-130, 34)], 24, 12, 42, t, normal=n)
    for x, l in ((92, 20), (66, -16), (-84, 14), (-120, -20)):
        w.rod([P(x, -28), P(x + l, -88), P(x + l * 0.4, -146)], 18, 11, 40, t, normal=n, taper=lambda q: 1.2 - 0.5 * q)
    w.rod([P(-142, 20), P(-176, -10), P(-186, -60)], 16, 11, 36, t, normal=n)
    if horns:
        for e in (0, 1):
            w.rod([P(150, 160), P(130 - 30 * e, 220), P(150 - 60 * e, 270)], 14, 11, 38, t, normal=n)
            for q in (0, 1):
                w.rod([P(140 - 30 * e, 200 + 34 * q), P(176 - 40 * e, 236 + 34 * q)], 12, 10, 34, t, normal=n)
    else:
        for q in range(6):
            w.plate(P(98 + 11 * q, 84 + 17 * q), n, W.unit(v - s * 0.6), (9, 9, 34 * k), t)


def build(w):
    lump(w)
    ramp(w)
    beast(w, W.unit(np.array([0.86, 0.26, -0.05])), 1.7, JADE, False)
    beast(w, W.unit(np.array([-0.86, 0.30, -0.02])), 1.6, JADE, True)
    beast(w, W.unit(np.array([0.1, 0.25, -0.95])), 1.7, GOLD, True)
    hands(w)
    things(w)
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, base=1156, tall=102, wide=138)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "ore", "one", "hand", "print", "basket", "antler", "pot", "powder", "lamp", "beast")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Flock", "membrane": "Stitches", "cytoplasm": ("Procession", "braid"), "sky": "Eggtimers"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Echidna", "element": "Mass", "count": 4},
    {"species": "Gecko", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Kangaroo", "element": "Space", "count": 4},
]
HIVES = []
