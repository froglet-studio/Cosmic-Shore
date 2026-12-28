"""A long room over a harbour, where they make sails, on the day before the ship goes."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "nearlygotitthen"
SEED = 5095
NAME = "He Nearly Got It Then"
DESCRIPTION = "The ship goes on Saturday and it is Friday. There is an acre and a half of canvas in here, and it has all got to be joined to the rest of itself, eight stitches to the width of your hand. It comes down off the beams in hills. If you lose your sandwich in it then that is that. There are five of them sewing, and they sit on the thing that they are making, and push the needle with a bit of iron strapped to the palm. They sing, slowly, because you sew in time with it. There are brass rings going in along the edge, and rope, and a boy with a bucket of wax. The mast is outside of the window, going up and down a bit, with nothing on. It looks cold. The core is Mr Penhaligon, who is the best there has ever been. He is threading the needle. He has been threading it since twenty past nine. He has licked the end. He has shut one eye. He has tried shutting the other one. The singing has got quieter. Everybody in the room is holding their breath, and looking very hard at something else."
ORIGIN = {
    "maker": "the best eyes in the harbour, a good while ago",
    "today": "if he misses then look at the ceiling",
    "needs": "a long loft with great white sails hung from the beams and pouring down in folds with lines of stitches across them, five sail makers sitting in the canvas and sewing, rows of brass rings, coils of thick rope, bolts of cloth on a shelf, big hooks and wooden pegs, a square window with a bare mast and rigging outside, gulls, a bucket of wax, and in the middle a face with one eye shut, the other very close to it and the tip of the tongue out, holding up an enormous needle and a thread that is not in it",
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


def penhaligon(w):
    """He has licked the end. He has shut one eye."""
    w.part = "mr penhaligon"
    def skin_(x, y, d):
        if d @ FACE > 0:
            if math.hypot(x + 0.34, y - 0.16) < 0.17:
                return None
            if any(math.hypot(x - 0.60 * e, y + 0.14) < 0.13 for e in (-1, 1)):
                return RUBY
        if d[1] < -0.40 + 0.2 * abs(x) and d @ FACE > -0.5 and not (abs(x) < 0.30 and y > -0.62):
            return JADE                                              # a beard, with a bit of thread in it
        return W.BLUE
    coat(w, skin_, 1300, 490)
    w.part = "eye"
    round_eye(w, -0.34, 0.16, [(106, 22, GOLD), (78, 24, W.BLUE), (30, 28, JADE)], 512)
    w.rod([spot(FACE, 0.34 + 0.19 * math.cos(g), 0.12 + 0.07 * math.sin(g), 522)[0] for g in np.linspace(0, math.pi, 8)], 36, 30, 34, RUBY, normal=FACE)
    for q in (-1, 0, 1):
        w.rod([spot(FACE, 0.56, 0.13 + 0.03 * q, 522)[0], spot(FACE, 0.68, 0.14 + 0.09 * q, 520)[0]], 15, 15, 42, RUBY, normal=FACE)
    w.part = "eyebrow"
    w.rod([spot(FACE, -0.34 + (t - 0.5) * 0.44, 0.50 + 0.10 * math.sin(math.pi * t), 522)[0] for t in np.linspace(0, 1, 6)], 46, 34, 38, JADE, normal=FACE); w.rod([spot(FACE, 0.34 + (t - 0.5) * 0.44, 0.33 - 0.05 * math.sin(math.pi * t), 526)[0] for t in np.linspace(0, 1, 6)], 46, 34, 38, JADE, normal=FACE)
    w.part = "nose"
    ball(w, spot(FACE, 0, -0.06, 540)[0], 66, UP, W.BLUE, 27, 20)
    w.part = "tongue"
    w.rod([spot(FACE, (t - 0.5) * 0.46, -0.38 - 0.03 * math.sin(math.pi * t), 518)[0] for t in np.linspace(0, 1, 8)], 30, 26, 34, RUBY, normal=FACE)
    for q in range(3):
        p, m = spot(FACE, 0.10, -0.47 - 0.07 * q, 540 + 8 * q)
        for j in (-1, 0, 1):
            w.plate(p + X * 26 * j, m, UP, (24, 24, 34 - 8 * abs(j) * (q == 2)), RUBY)
    w.part = "woolly hat"
    for q in range(5):
        th = 0.12 + 0.145 * q
        n = max(5, int(math.tau * 536 * math.sin(th) / 60))
        for k in range(n):
            a = math.tau * k / n
            d = np.array([math.sin(th) * math.cos(a), math.cos(th), math.sin(th) * math.sin(a)])
            w.plate(d * (536 if q < 4 else 546), d, np.cross(d, UP), (70, 24, math.tau * 536 * math.sin(th) / n * 0.86), RUBY if q < 4 else GOLD)
    ball(w, UP * 590, 58, UP, GOLD, 26, 18)


def needle(w):
    w.part = "needle"                                                # it is a very small hole
    a, b = np.array([-250.0, -470.0, 730.0]), np.array([-250.0, 190.0, 790.0])
    d = W.unit(b - a)
    w.rod([a, a + (b - a) * 0.80], 34, 26, 56, GOLD, normal=Z, taper=lambda t: 0.25 + 1.1 * t)
    c = a + (b - a) * 0.80 + d * 62
    P = [c + d * 66 * math.cos(g) + X * 25 * math.sin(g) for g in np.linspace(0, math.tau, 15)]
    w.rod(P, 17, 24, 26, GOLD, normal=Z)
    w.part = "thread"
    e = c - X * 74 + UP * 26 + Z * 12
    w.rod([e, e - X * 60 + UP * 8, e - X * 130 - UP * 40, e - X * 210 - UP * 170, e - X * 200 - UP * 330, e - X * 110 - UP * 480, e - X * 170 - UP * 620, e - X * 330 - UP * 640 - Z * 80, e - X * 420 - UP * 560 - Z * 200], 17, 17, 40, JADE, normal=Z, taper=lambda t: 0.6 + 0.7 * min(1, 5 * t))


def canvas(w):
    """It comes down off the beams in hills."""
    w.part = "sail"
    for i, (a0, a1, ph) in enumerate(((2.18, 3.02, 0.0), (3.16, 4.02, 1.3), (4.90, 5.62, 2.2), (5.76, 6.44, 0.7), (6.55, 7.16, 1.9))):
        nu, nv = 13, 17
        def S(u, v):
            a = a0 + (a1 - a0) * u
            y = 640 - 1230 * v
            r = 900 + 44 * math.sin(3 * math.pi * u + ph) * (0.35 + v) - 330 * max(0, v - 0.66) ** 1.25 * 2.0 + 24 * math.sin(7 * v + ph)
            r = min(r, math.sqrt(max(0, 1075 ** 2 - y * y)))
            return on_(a, y + 50 * math.sin(2 * math.pi * u + ph) * v * v, r)
        for q in range(nv):
            for k in range(nu):
                u, v = (k + 0.5) / nu, (q + 0.5) / nv
                p = S(u, v)
                du = (S(u + 0.02, v) - S(u - 0.02, v)) / 0.04 / nu; dv = (S(u, v + 0.02) - S(u, v - 0.02)) / 0.04 / nv
                n = W.unit(np.cross(du, dv))
                if np.linalg.norm(p) < 575:
                    continue
                t = (RUBY, JADE, GOLD)[i % 3] if i in (1, 3) and k in (5, 6, 7) and 4 <= q <= 8 and (k == 6 or q == 6) else W.BLUE
                w.part = "sail"
                w.plate(p, n, dv, (np.linalg.norm(du) * 0.93, 13, np.linalg.norm(dv) * 0.93), t)
                if k % 4 == 3 and q % 1 == 0:                        # eight to the width of your hand
                    w.part = "stitches"
                    pp = S((k + 1) / nu, v)
                    s = -1 if n @ pp > 0 else 1
                    w.plate(pp + n * 17 * s, n, W.unit(dv + du * 0.7), (12, 11, 40), GOLD)
        w.part = "brass ring"
        for k in range(7):
            p = S((k + 0.5) / 7, 0.0) + UP * 22
            a = math.atan2(p[2], p[0])
            w.ring(p - on_(a, 0, 16), on_(a, 0, 1), 23, 16, 14, 8, GOLD)


def loft(w):
    w.part = "beam"
    for i in range(7):
        a = 2.05 + 0.87 * i
        w.rod([on_(a, 690, 860), on_(a, 850, 560), on_(a, 990, 200)], 60, 54, 96, GOLD if i % 3 == 1 else W.BLUE, normal=on_(a + math.pi / 2, 0, 1))
    n = 44
    for k in range(n):
        a = math.tau * k / n
        if math.sin(a) > 0.80:
            continue
        w.plate(on_(a, 700, 830), UP, on_(a + math.pi / 2, 0, 1), (56, 50, math.tau * 830 / n * 0.92), W.BLUE)
    w.part = "window"                                                # it looks cold
    c, o, v = on_(4.46, 60, 930), -on_(4.46, 0, 1), on_(4.46 + math.pi / 2, 0, 1)
    for e in (-1, 1):
        w.rod([c + v * 230 * e - UP * 260, c + v * 230 * e + UP * 260], 40, 34, 86, RUBY, normal=o); w.rod([c - v * 230 + UP * 270 * e, c + v * 230 + UP * 270 * e], 40, 34, 90, RUBY, normal=o)
    w.rod([c - UP * 240, c + UP * 240], 20, 18, 78, RUBY, normal=o); w.rod([c - v * 214, c + v * 214], 20, 18, 84, RUBY, normal=o)
    m = c - o * 90
    w.part = "mast"
    w.rod([m - UP * 330 + v * 70, m + UP * 400 + v * 90], 40, 38, 80, GOLD, normal=o)
    for j, (h, L) in enumerate(((-60, 190), (120, 150), (270, 104))):
        w.rod([m + UP * h - v * (L - 80), m + UP * h + v * (L + 80)], 22, 20, 60, GOLD, normal=o)
    for e in (-1, 1):
        w.rod([m + UP * 380 + v * 90, m + UP * 40 + v * (80 + 90 * e), m - UP * 280 + v * (80 + 150 * e)], 9, 9, 62, JADE, normal=o)
    w.part = "sail maker"
    for i, (a, y, r) in enumerate(((2.62, -560, 700), (3.36, -590, 690), (3.92, -560, 720), (5.20, -580, 700), (6.06, -570, 700))):
        f = W.unit(-on_(a, 0, 1) + on_(a + math.pi / 2, 0, 0.7 * (-1) ** i))
        person(w, on_(a, y, r), UP, f, (JADE, RUBY, GOLD, JADE, RUBY)[i], legs=W.BLUE, k=1.45, arms=((1.2 + 0.4 * (i % 2), 0.3), (0.9, 0.3)))
    w.part = "rope"
    for (x, y, z, k) in ((620, -620, 420, 1.0), (-690, -600, 330, 0.8)):
        c = np.array([x, y, z], float)
        for q in range(4):
            w.ring(c + UP * 34 * q * k, UP, (112 - 4 * (q % 2)) * k, 32 * k, 33 * k, 17, GOLD if q % 2 else W.BLUE)
        w.rod([c + UP * 136 * k + X * 100 * k, c + UP * 170 * k + X * 40 * k - Z * 60 * k, c + UP * 150 * k - X * 80 * k], 30 * k, 30 * k, 36, GOLD, normal=UP)
    w.part = "gull"
    for i, (x, y, z) in enumerate(((330, 560, 700), (-420, 640, 540), (560, 470, 560))):
        c = np.array([x, y, z], float); f = W.unit(np.array([math.cos(i * 2.1), 0, math.sin(i * 2.1)])); s = np.cross(UP, f)
        w.rod([c - f * 50, c, c + f * 44], 28, 26, 32, W.BLUE, normal=UP); w.plate(c + f * 72, UP, f, (12, 11, 28), GOLD)
        for e in (-1, 1):
            w.rod([c + s * 14 * e, c + s * 70 * e + UP * 40, c + s * 150 * e + UP * 26 - f * 22], 34, 9, 44, W.BLUE if i % 2 else JADE, normal=UP, taper=lambda t: 1.15 - 0.6 * t)
    w.part = "floorboard"
    for k in range(-13, 14):
        for z in range(-6, 7):
            x, zz = 60 * k, 132 * z + 60 * (k % 2)
            if math.hypot(x, zz) > 800 or z > 4 and abs(k) < 5:
                continue
            w.plate(np.array([x, -735.0, zz]), UP, Z, (54, 16, 124), W.BLUE if (k * 5 + z) % 11 else JADE)


def build(w):
    penhaligon(w)
    needle(w)
    loft(w)
    canvas(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "mr penhaligon", "eye", "eyebrow", "nose", "tongue", "woolly hat", "needle", "thread", "sail", "stitches", "brass ring", "beam", "window", "mast", "sail maker", "rope", "gull", "floorboard")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Lightship", "membrane": "Galleon", "cytoplasm": ("Regattaday", "streams"), "sky": "Seamstress"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Swallow", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Harvestman", "element": "Space", "count": 4},
]
HIVES = []
