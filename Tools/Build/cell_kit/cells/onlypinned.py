"""A tailor's workroom, up four flights of stairs, at the second fitting."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, limb, loose, seen, line

KEY = "onlypinned"
SEED = 5097
NAME = "Do Not Sit Down, It Is Only Pinned"
DESCRIPTION = "There is half a suit, and it has a person in it. It has one sleeve. It is all white stitches and chalk, and there is a line down the back that will be the back. Arms up. Arms down. Which side does sir keep his sandwiches. On the shelves there are eighty kinds of grey. There is a grey like a wet road and there is one like the inside of a mouse, and people have gone up to that window with two bits of it and come back an hour later, no further on. The tape measure goes round everything. It has gone round the lamp. There are drawers with buttons in, and one drawer for all the ones that there is only one of. The big shears are never, ever to be used on paper. The boy used them on paper, once. We do not talk about the boy. The core is the tailor. He has got fourteen pins in his mouth, and he can hold a whole conversation like that, but it is all in M. He has just stepped back to have a look. He has put his head on one side. He has only got thirteen pins in his mouth."
ORIGIN = {
    "maker": "a man who has never once been seen without a tape round his neck",
    "today": "if there were fourteen then find the other one before you sit down",
    "needs": "a tall round workroom with shelf on shelf of rolled cloth, striped and checked and plain, a tape measure as long as a street that winds through the air with its marks on, a pair of shears as big as a boat, buttons with two holes and four holes, a tailor's dummy with half a jacket on and white stitches showing, a customer standing on a box with his arms out, paper patterns hanging on hooks, a treadle sewing machine, a heavy iron, reels of thread, and in the middle a face with spectacles pushed up and a row of pins sticking out of his mouth",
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


def tailor(w):
    """It is all in M."""
    w.part = "tailor"
    def skin_(x, y, d):
        if d @ FACE > 0:
            if any(math.hypot(x - 0.34 * e, y - 0.10) < 0.15 for e in (-1, 1)):
                return None
            if any(math.hypot(x - 0.58 * e, y + 0.20) < 0.13 for e in (-1, 1)):
                return RUBY
        if d[1] > 0.1 and abs(x) > 0.80 and d @ FACE > -0.8 or (d @ FACE < 0 and 0.62 > d[1] > -0.1):
            return JADE
        return W.BLUE
    coat(w, skin_, 1300, 490)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.34 * e, 0.10, [(78, 22, JADE), (52, 24, W.BLUE), (24, 24, JADE)], 512)
        w.rod([spot(FACE, 0.34 * e + (t - 0.5) * 0.38, 0.33 + 0.07 * math.sin(math.pi * t) + 0.09 * e * (t - 0.5), 522)[0] for t in np.linspace(0, 1, 6)], 38, 30, 36, JADE, normal=FACE)
    w.part = "spectacles"                                            # he will be looking for those later
    for e in (-1, 1):
        p, m = spot(FACE, 0.27 * e, 0.62, 530); w.ring(p, m, 88, 27, 20, 20, GOLD)
    w.rod([spot(FACE, x, 0.64, 536)[0] for x in (-0.08, 0.08)], 20, 20, 40, GOLD, normal=FACE)
    w.part = "nose"
    ball(w, spot(FACE, 0, -0.10, 540)[0], 58, UP, W.BLUE, 25, 18, tall=1.25)
    w.part = "mouth"
    w.rod([spot(FACE, (t - 0.5) * 0.66, -0.42 - 0.05 * math.sin(math.pi * t), 518)[0] for t in np.linspace(0, 1, 11)], 34, 30, 34, RUBY, normal=FACE)
    w.part = "pin"
    for i in range(13):
        x = (i - 6) * 0.046
        p, m = spot(FACE, x, -0.43 - 0.04 * math.cos(2 * x), 535)
        d = W.unit(m + X * (x * 1.5) - UP * (0.12 + 0.10 * math.sin(2.7 * i)))
        w.rod([p, p + d * (120 + 26 * (i % 2))], 9, 9, 60, GOLD, normal=UP); w.plate(p + d * (134 + 26 * (i % 2)), d, UP, (19, 17, 19), (RUBY, W.BLUE, JADE)[i % 3])


def tape(w):
    """It goes round everything."""
    w.part = "tape measure"
    P = []
    for s in np.linspace(0, 1, 130):
        g = math.pi / 2 + 0.75 + math.tau * 1.72 * s
        P.append(np.array([(655 + 60 * math.sin(6 * s)) * math.cos(g), -430 + 1000 * s + 60 * math.sin(11 * s), (655 + 60 * math.sin(6 * s)) * math.sin(g)]))
    i = 0
    for a, b in zip(P[:-1], P[1:]):
        i += 1
        c = (a + b) / 2
        if c[2] > 0 and abs(math.atan2(c[2], c[0]) - math.pi / 2) < 0.45 and abs(c[1]) < 330:
            continue
        f = W.unit(b - a); o = W.unit(np.array([c[0], 0, c[2]]))
        w.plate(c, o, f, (74, 9, np.linalg.norm(b - a) * 0.94), GOLD)
        w.plate(c - o * 11 - UP * (18 if i % 5 else 6), o, UP, (9, 7, 26 if i % 5 else 50), JADE)


def cloth(w):
    A0, A1 = math.pi / 2 + 0.66, math.pi / 2 + math.tau - 0.66
    PAT = [(W.BLUE,), (W.BLUE, W.BLUE, RUBY), (JADE, W.BLUE), (W.BLUE, W.BLUE, W.BLUE, GOLD), (RUBY, RUBY, W.BLUE), (W.BLUE, JADE, W.BLUE, RUBY), (W.BLUE,), (JADE, JADE, JADE, W.BLUE)]
    for q in range(6):
        y = -470 + 190 * q
        r = min(890, math.sqrt(1060 ** 2 - (abs(y) + 70) ** 2) - 30)
        n = int((A1 - A0) * r / 122)
        w.part = "shelf"
        for k in range(n):
            a = A0 + (A1 - A0) * (k + 0.5) / n
            w.plate(on_(a, y - 72, r), UP, on_(a + math.pi / 2, 0, 1), (150, 17, (A1 - A0) * r / n * 0.95), W.BLUE)
        w.part = "roll of cloth"
        for k in range(n):
            a = A0 + (A1 - A0) * (k + 0.5) / n
            if q in (2, 3) and any(abs(a - b) < 0.30 for b in (3.30, 6.12)):
                continue
            o = on_(a, 0, 1); v = on_(a + math.pi / 2, 0, 1)
            pat = PAT[(k * 3 + q * 5) % len(PAT)]
            for (dx, dy, R) in ((-27, -38, 25), (27, -38, 25), (0, 6, 25)):
                c = on_(a, y, r - 40) + v * dx + UP * dy
                g0 = len(pat)
                w.plate(c, -o, UP, (45, 24, 45), pat[0]); w.plate(c - o * 15, -o, W.unit(UP + v), (22, 11, 22), pat[-1] if g0 > 1 else JADE)
                w.plate(c + o * 60, UP, o, (45, 41, 86), pat[g0 // 2])
    w.part = "button"
    for i, (a, y, R, t) in enumerate(((3.30, 40, 86, RUBY), (3.18, -120, 54, GOLD), (3.44, -120, 50, JADE), (6.12, 40, 86, JADE), (6.00, -120, 50, RUBY), (6.25, -120, 54, GOLD))):
        c, o = on_(a, y, 850), -on_(a, 0, 1); v = on_(a + math.pi / 2, 0, 1)
        w.ring(c, o, R, 34, 26, 16, t); w.ring(c - o * 5, o, R - 34, 38, 15, 11, t)
        for e in (-1, 1):
            for f in (-1, 1):
                w.ring(c + v * 17 * e * R / 86 + UP * 17 * f * R / 86 + o * 6, o, 8 * R / 86 + 3, 9, 9, 6, W.BLUE)


def workroom(w):
    w.part = "shears"                                                # never, ever to be used on paper
    c = np.array([470.0, 560.0, 560.0]); o = W.unit(np.array([-0.35, -0.1, 0.9]))
    for e in (-1, 1):
        d = W.unit(X * 0.26 * e - UP); s = W.unit(np.cross(o, d))
        w.rod([c + o * 8 * e, c + d * 150 + o * 8 * e, c + d * 330 + o * 8 * e], 62, 18, 56, W.BLUE, normal=o, taper=lambda t: 1.2 - 0.95 * t)
        h = c - d * 150
        w.rod([c + o * 8 * e, c - d * 80 + o * 8 * e], 40, 24, 44, RUBY, normal=o)
        w.rod([h + (d * math.cos(g) * 78 + s * math.sin(g) * 50) for g in np.linspace(0, math.tau, 15)], 26, 26, 30, RUBY, normal=o)
    w.ring(c + o * 26, o, 17, 17, 16, 7, GOLD)
    for (x, z, half) in ((-600.0, 430.0, True), (560.0, 380.0, False)):
        w.part = "dummy"
        b = np.array([x, -560.0, z]); f = W.unit(np.array([-x * 0.6, 0, z + 250])); s = np.cross(UP, f)
        w.rod([b - UP * 220, b - UP * 40], 26, 26, 60, GOLD, normal=f)
        for g in (0, 2.1, 4.2):
            w.rod([b - UP * 210, b - UP * 250 + (s * math.cos(g) + f * math.sin(g)) * 90], 18, 18, 46, GOLD, normal=UP)
        for q in range(7):
            R = (62, 74, 78, 70, 78, 92, 84)[q]
            n = 14
            for k in range(n):
                g = math.tau * k / n
                d = s * math.cos(g) * 1.15 + f * math.sin(g) * 0.85
                on = math.cos(g) > -0.05 if half else True
                w.part = "half a suit" if on else "dummy"
                t = (JADE if half else RUBY) if on else W.BLUE
                if on and math.sin(g) > 0.8 and q > 3:
                    t = W.BLUE
                w.plate(b + UP * (46 * q) + d * R, W.unit(d), UP, (math.tau * R / n * 0.92, 14, 43), t)
                if on and k % 3 == 0:
                    w.part = "tacking"
                    w.plate(b + UP * (46 * q) + d * (R + 13), W.unit(d), UP, (7, 7, 27), GOLD)
        w.part = "half a suit"
        w.rod([b + UP * 285 + s * 100, b + UP * 170 + s * 150, b + UP * 30 + s * 160], 54, 50, 40, JADE if half else RUBY, normal=f)
        if not half:                                                 # a person: arms up
            w.rod([b + UP * 285 - s * 100, b + UP * 330 - s * 200, b + UP * 350 - s * 300], 54, 50, 40, RUBY, normal=f)
            ball(w, b + UP * 390, 52, UP, W.BLUE, 28, 16, tall=1.2)
        else:
            w.plate(b + UP * 330, UP, f, (44, 30, 44), GOLD)
    w.part = "paper pattern"
    for i, a in enumerate((2.55, 3.80, 4.40, 5.00, 5.60, 6.85)):
        c, o, v = on_(a, 640, 700), -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
        for q in range(4):
            for k in range(2):
                wd = (70, 96, 80, 60)[q] if i % 2 else (96, 70, 62, 78)[q]
                w.plate(c - UP * 74 * q + v * (k - 0.5) * wd, o, UP, (wd * 0.94, 8, 70), W.BLUE)
        w.rod([c - UP * 250 - v * 40, c - UP * 100 + v * 10, c + UP * 30 + v * 30], 9, 9, 34, JADE, normal=o); w.rod([c + UP * 40, c + UP * 110], 12, 12, 32, GOLD, normal=o)
    w.part = "sewing machine"
    c = np.array([-330.0, -640.0, 640.0])
    w.plate(c - UP * 20, UP, X, (120, 22, 260), GOLD); w.rod([c + X * 90, c + X * 90 + UP * 110, c - X * 70 + UP * 120, c - X * 90 + UP * 30], 46, 40, 46, JADE, normal=Z)
    w.ring(c + X * 130 + UP * 100, X, 44, 24, 18, 13, RUBY); w.rod([c - X * 90 + UP * 24, c - X * 90 - UP * 10], 10, 10, 30, GOLD, normal=Z)
    w.part = "reel"
    for i in range(9):
        a = 1.95 + 0.0 * i
        c = np.array([90.0 + 56 * i, -760.0 + 5 * i, 560.0 - 26 * i])
        for q in range(3):
            w.ring(c + UP * 24 * q, UP, 19, 22, 14, 8, (RUBY, JADE, GOLD)[i % 3] if q < 3 else W.BLUE)
        w.plate(c + UP * 64, UP, X, (52, 9, 52), W.BLUE); w.plate(c - UP * 16, UP, X, (52, 9, 52), W.BLUE)


def build(w):
    tailor(w)
    workroom(w)
    tape(w)
    cloth(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "tailor", "eye", "spectacles", "nose", "mouth", "pin", "tape measure", "shelf", "roll of cloth", "button", "shears", "dummy", "half a suit", "tacking", "paper pattern", "sewing machine", "reel")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Sewingmachine", "membrane": "Ranuptheclock", "cytoplasm": ("Haberdashery", "streams"), "sky": "Seamstress"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Earwig", "element": "Charge", "count": 4},
    {"species": "Ladybird", "element": "Space", "count": 2},
]
HIVES = []
