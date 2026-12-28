"""The inside of a street organ, on the corner outside a bank."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, limb, loose, line

KEY = "onlyninesongs"
SEED = 5080
NAME = "It Only Knows Nine Songs"
DESCRIPTION = "There is a drum, and there are pins in it. When a pin comes round it lifts a little hook, and the hook opens a little door, and a pipe that has been waiting for that goes toot. That is all it is. There are nine thousand pins, and a man in Paris put in each of them with a hammer, humming. He got one wrong in the fourth song. It has been wrong on every corner in the city for a hundred and ten years, and people who grew up here sing it like that, and they think that everybody else is out of tune. It smells of glue and warm leather. The bellows go up and down like somebody asleep. There is a monkey who sits on top with a small hat and a tin cup, and he does not care for music at all. He is saving up. If the old man goes quickly then they all go quickly, and if he stops for a pastry in the middle of a note then the whole street has to wait. The core is the drum. It knows nine songs. It is quite sure that there are only nine."
ORIGIN = {
    "maker": "a man in Paris with a hammer, who was humming",
    "today": "if you know the fourth song then sing it wrong",
    "needs": "a wooden box as big as a hall with rows of pipes standing all round it from short to tall like a fence, each with a mouth, brass trumpets, a long row of hooks touching a drum, two great leather bellows folded like fans, a wheel with a handle and a belt, painted scrolls and flowers and two wooden ladies with bells, a drum and a cymbal, a monkey in a round hat on top with a tin cup, coins falling in, and in the middle a wide drum stuck all over with pins in rows, and the pins have made a face that is pleased with itself",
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


def drum(w):
    """It is quite sure that there are only nine."""
    w.part = "drum"
    def skin_(x, y, d):
        if abs(d[0]) > 0.90:
            return GOLD
        return JADE if int((d[0] + 1) * 9.5) % 5 == 4 and d @ FACE < 0.2 else W.BLUE
    coat(w, skin_, 1300, 490)
    w.part = "pin"
    def inked(x, y):
        for e in (-1, 1):
            r = math.hypot(x - 0.36 * e, y - 0.22)
            if 0.12 < r < 0.21 or r < 0.05:
                return RUBY
        r = math.hypot(x, (y - 0.06) * 1.05)
        if 0.52 < r < 0.66 and y < -0.14:
            return GOLD
        if math.hypot(x, y + 0.08) < 0.08:
            return GOLD
        if any(math.hypot(x - 0.68 * e, y + 0.14) < 0.10 for e in (-1, 1)):
            return RUBY
    for i in range(-15, 16):
        x = i * 0.060
        for q in range(46):
            g = math.tau * q / 46
            s = math.sqrt(max(0, 1 - x * x))
            d = X * x + UP * s * math.sin(g) + Z * s * math.cos(g)
            fx, fy = d @ W.unit(np.cross(UP, FACE)), d @ np.cross(FACE, W.unit(np.cross(UP, FACE)))
            t = inked(fx, fy) if d @ FACE > 0.2 else None
            if t is None:
                if (i * 7 + q * 5 + (i * q) % 3) % 13:
                    continue
                w.plate(d * 524, X, d, (15, 13, 44), W.BLUE if d @ FACE > 0.2 else JADE)
            else:
                w.plate(d * 536, X, d, (24, 24, 66), t)
    w.part = "axle"
    for e in (-1, 1):
        for q in range(3):
            w.ring(X * e * (500 + 26 * q), X, 150 - 34 * q, 38, 24, 18 - 4 * q, RUBY if q % 2 else GOLD)
        w.rod([X * e * 560, X * e * 830], 58, 58, 54, GOLD, normal=UP)


def works(w):
    w.part = "hook"                                                  # when a pin comes round
    for i in range(27):
        x = -390 + 30 * i
        z = math.sqrt(max(0, 560 ** 2 - x * x * 0.9))
        c = np.array([x, 420.0, 0.0])
        s = math.sqrt(max(0, 575 ** 2 - x * x))
        a = np.array([x, s * 0.93, s * 0.36])
        up = 26 if i % 4 == 1 else 0
        w.rod([a + UP * up, a + UP * (54 + up) + Z * 20, a + UP * (96 + up * 0.4) - Z * 90, a + UP * 100 - Z * 230], 17, 15, 44, GOLD if i % 4 == 1 else W.BLUE, normal=X)
    w.rod([np.array([-440.0, 640.0, 120.0]), np.array([440.0, 640.0, 120.0])], 30, 30, 66, RUBY, normal=UP)
    w.part = "bellows"                                               # like somebody asleep
    for e in (-1, 1):
        for q in range(9):
            y = -590 - 0 * q + 34 * q
            sp = 1 + 0.10 * (q % 2)
            c = np.array([e * 640.0, y, 330.0 - 5 * q])
            for ax, L in ((X, 150), (Z, 190)):
                for s in (-1, 1):
                    bx = Z if ax is X else X
                    M = 190 if ax is X else 150
                    for m in (-0.5, 0.5):
                        w.plate(c + ax * s * L * sp + bx * m * M, W.unit(ax * s + UP * (0.8 if q % 2 else -0.8)), bx, (32, 11, M * 0.94), RUBY if q % 2 else JADE)
        for m in (-1, 0, 1):
            w.plate(np.array([e * 640.0 + m * 104, -590.0 + 34 * 9, 290.0]), UP, Z, (96, 15, 390), GOLD)
    w.part = "wheel"
    c = np.array([900.0, 0.0, 0.0])
    w.ring(c, X, 250, 44, 26, 30, JADE)
    for k in range(6):
        g = math.tau * k / 6
        d = UP * math.sin(g) + Z * math.cos(g)
        w.rod([c + d * 40, c + d * 226], 26, 20, 46, GOLD, normal=X)
    w.rod([c + UP * 230 + X * 10, c + UP * 230 + X * 130], 44, 44, 42, RUBY, normal=UP)


def front(w):
    w.part = "pipe"
    A0, A1 = math.pi / 2 + 0.66, math.pi / 2 + math.tau - 0.66
    n = 44
    for k in range(n):
        s = (k + 0.5) / n
        a = A0 + (A1 - A0) * s
        if min(abs(a - math.pi), abs(a - math.tau)) < 0.17:
            continue
        r = 860
        H = 300 + 420 * abs(math.sin(math.pi * s * 4)) ** 0.8
        o, v = -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
        c = on_(a, -430, r)
        t = GOLD if k % 11 == 5 else JADE if k % 11 in (4, 6) else W.BLUE
        m = int(H / 92)
        for q in range(m):
            p = c + UP * (H * (q + 0.5) / m)
            for g in (-1, 0, 1):
                w.plate(p + v * 33 * g + o * (22 - 18 * abs(g)), W.unit(o + v * g * 0.9), UP, (37, 11, H / m * 0.93), t)
        w.plate(c - UP * 14 + o * 30, W.unit(o + UP * 0.8), v, (44, 12, 52), RUBY)
        w.rod([c - UP * 40, c - UP * 130], 40, 40, 44, t, normal=o, taper=lambda s: 1.1 - 0.6 * s)
    w.part = "case"
    for q, (y, r, h) in enumerate(((-610, 900, 90), (-690, 860, 60), (430, 930, 70), (520, 900, 90), (610, 850, 60))):
        m = 58
        for k in range(m):
            a = A0 + (A1 - A0) * (k + 0.5) / m
            w.plate(on_(a, y + (24 * math.sin(6 * a) if q == 4 else 0), r), on_(a, 0, 1), UP, ((A1 - A0) * r / m * 0.88, 26, h), (RUBY, GOLD, GOLD, RUBY if k % 8 < 4 else W.BLUE, GOLD)[q])
    w.part = "scroll"
    for i in range(8):
        a = A0 + (A1 - A0) * (i + 0.5) / 8
        o, v = -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
        for e in (-1, 1):
            P = [on_(a, 700, 740) + v * e * (20 + (96 - 11 * s) * math.sin(0.9 * s) * 0.9 + 9 * s) + UP * (84 - 9 * s) * math.cos(0.9 * s) for s in np.linspace(0, 6.4, 12)]
            w.rod(P, 26, 20, 34, JADE if i % 2 else GOLD, normal=o)
    w.part = "trumpet"
    for i, a in enumerate((2.52, 3.9, 5.5, 0.62)):
        c = on_(a, 250, 720); o = -on_(a, 0, 1)
        for q in range(5):
            w.ring(c + o * (-90 + 34 * q), o, 26 + 5 * q * q, 37, 13, 8 + 2 * q, GOLD)
    w.part = "lady"                                                  # with a bell
    for e in (-1, 1):
        c = np.array([e * 600.0, -240.0, 560.0]); f = W.unit(np.array([-e * 0.35, 0.0, 0.8]))
        for q in range(4):
            w.ring(c + UP * 30 * q, UP, 74 - 13 * q, 32, 16, 13 - 2 * q, RUBY)
        person(w, c + UP * 50, UP, f, RUBY, legs=RUBY, k=1.55, arms=((1.4, 0.2), (0.4, -0.3)))
        s = np.cross(UP, f)
        b = c + UP * 300 + f * 56 + s * 52
        w.ring(b, UP, 30, 26, 14, 8, GOLD); w.ring(b + UP * 26, UP, 20, 24, 14, 6, GOLD)


def monkey(w):
    w.part = "monkey"                                                # he is saving up
    c = np.array([-330.0, 560.0, 520.0]); f = W.unit(np.array([0.15, 0.05, 0.95])); s = np.cross(UP, f)
    w.rod([c, c + UP * 70, c + UP * 140], 104, 86, 46, RUBY, normal=f, taper=lambda t: 1.15 - 0.35 * t)
    h = c + UP * 206
    ball(w, h, 58, UP, W.BLUE, 28, 14)
    for e in (-1, 1):
        w.ring(h + s * 74 * e, f, 25, 17, 12, 8, GOLD)
        w.plate(h + s * 21 * e + f * 62 + UP * 12, f, UP, (18, 11, 22), JADE)
        w.rod([c + s * 46 * e + UP * 10 + f * 20, c + s * 80 * e - UP * 6 + f * 84, c + s * 56 * e - UP * 70 + f * 104], 30, 28, 40, RUBY, normal=f)
        w.rod([c + s * 48 * e + UP * 120, c + s * 104 * e + UP * 80 + f * 40, c + s * (60 if e < 0 else 90) * e + UP * 94 + f * 116], 26, 24, 36, RUBY, normal=UP)
    for q in range(3):
        w.ring(h + UP * (56 + 22 * q), UP, 38 - 3 * q, 26, 20, 9, GOLD)
    cup = c + s * 90 + UP * 104 + f * 140
    for q in range(2):
        w.ring(cup + UP * 26 * q, UP, 30, 22, 23, 9, JADE)
    w.part = "coin"
    for i in range(9):
        p = cup + UP * (90 + 62 * i) + X * 34 * math.sin(2 * i) + Z * 24 * math.cos(3 * i)
        w.plate(p, W.unit(np.array([math.sin(i), 0.4, math.cos(1.7 * i)])), W.unit(np.array([math.cos(i), 0.3, -math.sin(1.7 * i)])), (30, 9, 30), GOLD)


def build(w):
    drum(w)
    works(w)
    monkey(w)
    front(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "drum", "pin", "axle", "hook", "bellows", "wheel", "pipe", "case", "scroll", "trumpet", "lady", "monkey", "coin")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Piedpiper", "membrane": "Churchorgan", "cytoplasm": ("Birdsong", "streams"), "sky": "Recitals"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Ladybird", "element": "Time", "count": 2},
    {"species": "Swallow", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
