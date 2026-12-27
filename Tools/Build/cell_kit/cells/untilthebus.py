"""What is under Number Eleven, which is mostly Mr. Pocket's fault."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "untilthebus"
SEED = 4937
NAME = "It Was Fine Until the Bus Fell In"
DESCRIPTION = "He was only going to put in a cellar. That was in the spring of 1962. When he had finished the cellar he had a look at it, and he was still holding the spade. He has never said what it is for. People have asked. He says that he found he had a taste for it. There are nineteen rooms now, one under another, and the ceilings are held up with whatever there was, so there are doors, and a bed end, and the front of a piano. The earth goes in the spare bedroom. There is a boat down here, and that did not come down the stairs. Next door have written him a letter about the crack. They wrote him another one when it was their shed. Then on Tuesday at ten past nine the number seventy six stopped to let somebody off, and it went on stopping. Nobody was hurt. It has got its front half in room twelve. He has put the kettle on for them. The core is Mr. Pocket. He is eighty one. He has got his lamp on, and he is looking at the wall behind you."
ORIGIN = {
    "maker": "one spade and nobody to say when",
    "today": "if it creaks then prop it with a door",
    "needs": "earth walls full of round tunnel mouths going off everywhere with light in some of them, rooms on ledges one under another propped up with old doors and a bed end and a piano front, a double decker bus nose down through the roof with its lights on and people looking out of the windows, a small rowing boat, heaps of earth in buckets, a ladder on a ladder, letters under stones, a kettle, worms, roots, a gas pipe, and in the middle an old man's face with a miner's lamp on his head, very pleased, looking just past you",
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


def pocket(w):
    """He is looking at the wall behind you."""
    w.part = "skin"
    def skin_(x, y, d):
        if d[1] > 0.52:
            return JADE                                              # his hat
        if d @ FACE > 0:
            for e in (-1, 1):
                if math.hypot(x - 0.32 * e, y - 0.12) < 0.16:
                    return None
            if y < -0.30 and abs(x) < 0.80 and (x / 0.62) ** 2 + ((y + 0.42) / 0.10) ** 2 > 1:
                return GOLD if (int((x + 3) * 9) + int((y + 3) * 9)) % 2 else W.BLUE     # not shaved since the spring
        return W.BLUE
    coat(w, skin_, 1350, 490)
    w.part = "brim"
    for k in range(40):
        a = math.tau * k / 40
        c = on_(a, 262, 498)
        w.plate(c, W.unit(UP + on_(a, 0, 0.25)), on_(a, 0, 1), (74, 20, 80), JADE)
    w.part = "lamp"
    p, n = spot(FACE, 0, 0.74, 530)
    for R, t in ((74, GOLD), (50, RUBY), (26, GOLD)):
        w.ring(p + n * (94 - R) * 0.3, n, R, 22, 21, int(math.tau * R / 26), t)
    for k in range(14):
        g = math.tau * k / 14
        a, b = W.tangent_pair(n)
        o = a * math.cos(g) + b * math.sin(g)
        w.rod([p + n * 20 + o * 104, p + n * 40 + o * (138 if k % 2 else 160)], 14, 10, 28, GOLD, normal=n)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.32 * e, 0.12, [(84, 20, RUBY), (58, 18, W.BLUE)], 508)
        p, n = spot(FACE, 0.32 * e + 0.07, 0.15, 516)                # just past you
        ball(w, p, 26, UP, JADE, 17, 13)
        for q in range(5):
            a, n = spot(FACE, (0.20 + 0.07 * q) * e, 0.36 + 0.02 * math.sin(3 * q), 512)
            w.rod([a, a + n * 34 + UP * 20], 30, 18, 34, GOLD, normal=X)
    w.part = "nose"
    p, n = spot(FACE, 0, -0.06, 540)
    ball(w, p, 66, UP, RUBY, 25, 12, tall=1.1)
    w.part = "smile"
    P = [spot(FACE, 0.62 * x, -0.50 + 0.20 * x * x, 514)[0] for x in np.linspace(-1, 1, 15)]
    w.rod(P, 40, 26, 42, RUBY, normal=FACE)


BUS = np.array([-610.0, 350.0, 350.0])


def bus(w):
    """It went on stopping."""
    f = W.unit(np.array([0.42, -0.86, 0.06]))                        # nose down
    v = W.unit(np.cross(f, Z))
    v = v if v @ UP > 0 else -v
    s = W.unit(np.cross(f, v))
    p = lambda x, y, z: BUS + f * x + v * y + s * z
    w.part = "bus"
    L, H, B = 470, 290, 150
    for e in (-1, 1):
        for i in range(10):
            for j in range(5):
                x, y = -L / 2 + L * (i + 0.5) / 10, -H / 2 + H * (j + 0.5) / 5
                if j in (1, 3) and i < 9:
                    continue
                w.plate(p(x, y, B / 2 * e), s, f, (55, 15, 43), GOLD if j == 2 else RUBY)
    for i in range(10):
        for e, t in ((1, W.BLUE), (-1, RUBY)):
            w.plate(p(-L / 2 + L * (i + 0.5) / 10, (H / 2 + 4) * e, 0), v, f, (B - 20, 14, 43), t)
    for j in range(5):
        if j not in (1, 3):
            w.plate(p(L / 2 + 6, -H / 2 + H * (j + 0.5) / 5, 0), f, s, (54, 14, B - 20), RUBY if j != 4 else GOLD)
    w.part = "light"
    for e in (-1, 1):
        w.ring(p(L / 2 + 10, -108, 50 * e), f, 24, 15, 15, 8, GOLD)
        w.rod([p(L / 2 + 34, -108, 52 * e), p(L / 2 + 150, -120, 84 * e)], 26, 10, 44, GOLD, normal=v, taper=lambda t: 0.6 + 0.9 * t)
        for x in (-160, 150):
            w.ring(p(x, -H / 2 - 16, 98 * e), s, 46, 24, 20, 13, JADE)
    w.part = "rider"
    for j in (1, 3):
        for i in range(9):
            x, y = -L / 2 + L * (i + 0.5) / 10, -H / 2 + H * (j + 0.5) / 5
            for e in (-1, 1):
                if (i + j) % 3:
                    w.plate(p(x, y - 6, 70 * e), s, f, (34, 14, 27), (GOLD, JADE, W.BLUE)[(i + j) % 3])


ROOMS = [(0.10, -380, 850), (0.45, 60, 870), (2.62, -330, 850), (3.04, -20, 860), (3.62, -420, 820), (3.70, 190, 850), (4.35, -170, 850), (4.60, 260, 820), (5.05, -440, 800), (5.40, 40, 860), (5.92, 330, 800), (5.95, -170, 850)]


def rooms(w):
    for i, (a, y, r) in enumerate(ROOMS):
        c = on_(a, y, r)
        o, s = on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
        w.part = "floor board"
        for q in range(6):
            w.plate(c + s * (-150 + 60 * q), UP, o, (54, 18, 190), JADE if i % 2 else W.BLUE)
        w.part = "prop"
        for e in (-1, 1):
            b = c + s * 150 * e - o * 56
            m = (i + (e > 0)) % 4
            if m == 0:                                               # a door
                for j in range(4):
                    for h in (-1, 1):
                        w.plate(b + UP * (34 + 48 * j) + s * 24 * h, o, UP, (43, 15, 44), RUBY if (j + (h > 0)) % 2 else GOLD)
                w.plate(b + UP * 100 - o * 18 - s * 34, o, UP, (15, 15, 15), GOLD)
            elif m == 1:                                             # a bed end
                for h in range(5):
                    w.rod([b + s * (h - 2) * 22 + UP * 14, b + s * (h - 2) * 22 + UP * (170 - 6 * (h - 2) ** 2)], 11, 11, 40, GOLD, normal=o)
                w.rod([b - s * 54 + UP * 196, b + s * 54 + UP * 196], 18, 18, 36, GOLD, normal=o)
            elif m == 2:                                             # the front of a piano
                for h in range(8):
                    w.plate(b + s * (h - 3.5) * 14 + UP * 40, o, UP, (11, 30, 62), W.BLUE if h % 2 else RUBY)
                for j in range(2):
                    w.plate(b + UP * (104 + 54 * j), o, UP, (108, 30, 48), RUBY)
            else:
                w.rod([b + UP * 12, b + UP * 210], 34, 34, 50, JADE, normal=o)
        w.part = "room"
        if i % 3 == 0:
            for q in range(4):                                       # buckets of earth
                b = c + s * (-80 + 54 * q) - o * 20
                w.ring(b + UP * 34, UP, 20, 40, 9, 9, GOLD if q % 2 else JADE)
        elif i % 3 == 1:
            w.plate(c + UP * 60, UP, s, (90, 14, 130), GOLD)
            w.rod([c + UP * 14, c + UP * 50], 20, 20, 30, GOLD, normal=o)
            ball(w, c + UP * 92, 26, UP, RUBY, 17, 9)
        else:
            person(w, c + UP * 10, UP, W.unit(-o + s * 0.5), (GOLD, RUBY)[i % 2], legs=JADE, k=1.4, arms=((1.2, 0.4), (0.3, 0.2)))


def earth(w):
    w.part = "tunnel"
    for i in range(34):
        z = 0.84 - 1.55 * (i + 0.5) / 34
        a = 2.399963 * i + 0.8
        d = np.array([math.sqrt(1 - z * z) * math.cos(a), z, math.sqrt(1 - z * z) * math.sin(a)])
        if d @ Z > 0.72 or d @ W.unit(BUS) > 0.84:
            continue
        R = 92 + 24 * math.sin(3 * i)
        for q in range(3):
            w.ring(d * (985 + 34 * q), d, R - 13 * q, 28, 24, int(math.tau * (R - 13 * q) / 40), (RUBY, W.BLUE, JADE)[q] if i % 2 else (GOLD, W.BLUE, RUBY)[q])
        TUN.append((d, R))
    w.part = "ladder"
    for a, y0, y1, r in ((0.27, -380, 60, 800), (3.32, -420, -20, 800), (4.14, -170, 260, 800), (5.62, -170, 330, 790), (5.22, -440, 40, 790)):
        s = on_(a + math.pi / 2, 0, 1)
        for e in (-1, 1):
            w.rod([on_(a, y0 + 14, r) + s * 27 * e, on_(a, y1 + 40, r) + s * 27 * e], 11, 11, 48, GOLD, normal=on_(a, 0, 1))
        for q in range(int((y1 - y0) / 44)):
            w.plate(on_(a, y0 + 34 + 44 * q, r - 12), on_(a, 0, 1), s, (11, 9, 52), GOLD)
    w.part = "boat"
    p, f, u, s = loose(np.array([430.0, -720.0, 600.0]), W.unit(np.array([0.1, 1, 0.1])), W.unit(np.array([0.9, 0, -0.35])))
    for q in range(4):
        for e in (-1, 1):
            w.rod([p(-150, 20 * q, 8 * e), p(-70, 20 * q, (40 + 10 * q) * e), p(50, 20 * q, (42 + 10 * q) * e), p(156, 26 * q + 10, 8 * e)], 19, 11, 52, GOLD if q == 3 else JADE, normal=s)
    for q in range(2):
        w.plate(p(-50 + 90 * q, 48), u, s, (28, 11, 104), RUBY)
    w.part = "letter"
    for i in range(12):
        c = np.array([-560.0 + 46 * i, -740.0 + 14 * math.sin(3 * i), 610.0 + 50 * math.sin(1.7 * i)])
        w.plate(c, W.unit(np.array([0.3 * math.sin(i), 1, 0.7])), W.unit(X + Z * 0.4 * math.sin(2 * i)), (44, 9, 64), W.BLUE if i % 3 else RUBY)
    w.part = "earth"
    def hole(d):
        return d @ W.unit(BUS + np.array([-110.0, 230, -16])) > 0.955 - 0.02 * math.sin(9 * d[0]) * math.sin(8 * d[2]) or any(math.acos(min(1, d @ t)) * 1146 < R - 14 for t, R in TUN)
    courses(w, lambda d, i, k: W.BLUE, lo=-1.40, hi=1.40, base=1144, tall=88, wide=92, hole=hole, bump=lambda d: 24 * math.sin(8 * d[0] + 4 * d[1]) * math.sin(7 * d[2] + 2))


TUN = []


def build(w):
    TUN.clear()
    pocket(w)
    bus(w)
    rooms(w)
    earth(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "skin", "brim", "lamp", "eye", "nose", "smile", "bus", "light", "rider", "floor board", "prop", "room", "tunnel", "ladder", "boat", "letter", "earth")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Scaffold", "membrane": "Roots", "cytoplasm": ("Umbrella", "whorl"), "sky": "Hearth"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Sundew", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "GhostBells", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.2},
]
FAUNA = [
    {"species": "Centipede", "element": "Mass", "count": 2},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Earwig", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
