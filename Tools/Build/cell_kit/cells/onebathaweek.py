"""The tank underneath a park, where a city keeps its water, on the one day in ten years that it is empty."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "onebathaweek"
SEED = 4813
NAME = "Everybody's Bath for a Week"
DESCRIPTION = "There are people playing football on the roof. They have no idea. Under the grass there is a room as big as the park, and it is all pillars and arches, thousands of bricks, every one of them laid by hand and very neatly, and then they filled it up with water so that nobody would ever see it. It is where the bath comes from. It is where the tea comes from. Once in ten years they let it all out, and three men go in with brooms and big boots, and one lamp each. It takes them a week. They try not to talk. If you say good morning in there it goes round behind the pillars and comes back at about ten past nine. Sid dropped a spoon in 1987. They all stop and listen, and they are nearly sure that they can still hear it. The core is the plug. It is a very ordinary plug. It is on a chain. Before they go home they all stand and look at it, and then at the other two, and nobody wants to be the one who forgot."
ORIGIN = {
    "maker": "eleven million bricks and no visitors",
    "today": "if it is clean then put the plug back",
    "needs": "a vast low brick hall of round pillars in rows with arches springing from one to the next in every direction and shallow domes between them, a tide mark all the way round, a shining wet floor with one last stream running to a hole, three men with brooms and lamps and tall boots, ladders, a big iron wheel and pipes with water still dripping, a shoal of lost things, a spoon, a duck, a boot, a frog on a step, a square of daylight with a football stuck over it, and in the middle a giant bath plug on a chain",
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


def plug(w):
    """It is a very ordinary plug."""
    w.part = "rubber"                                                # wide at the top, in rings
    def ring(x, y, d):
        if d[1] > 0.80:
            return None
        k = int((y + 1.6) / 0.17)
        return JADE if y > 0.45 else (W.BLUE if k % 2 else RUBY) if y > -0.85 else W.BLUE
    for i in range(38):
        la = math.pi * ((i + 0.5) / 38 - 0.5)
        n = max(4, int(math.tau * math.cos(la) * 494 / 52))
        for k in range(n):
            d = at(la, math.tau * (k + 0.5 * (i % 2)) / n)
            t = ring(0, la, d)
            if t is not None:
                w.plate(d * 494, d, np.cross(UP, d), (37, 14, 48), t)
    w.part = "flange"
    for R, y, t in ((520, 250, GOLD), (548, 292, GOLD), (520, 334, GOLD)):
        r = math.sqrt(R * R - 0) if y == 292 else R
        w.ring(UP * y, UP, r, 38, 30, int(math.tau * r / 66), t)
    w.part = "top"
    for q, R in enumerate((110, 190, 270, 350, 430)):
        w.ring(UP * 400 if False else UP * (478 - 0.00012 * R * R * 3), UP, R, 15, 74, int(math.tau * R / 72), W.BLUE if q % 2 else JADE)
    w.part = "chain"
    P = [UP * 520, UP * 610 + X * 60 + Z * 40, UP * 700 + X * 150 + Z * 110, UP * 760 + X * 270 + Z * 170, UP * 770 + X * 400 + Z * 210, UP * 720 + X * 530 + Z * 230, UP * 640 + X * 650 + Z * 230, UP * 560 + X * 760 + Z * 200]
    w.ring(UP * 516, Z, 44, 22, 17, 11, GOLD)
    L = []
    for a, b in zip(P, P[1:]):
        L += [a + (b - a) * h for h in (0, 0.5)]
    for q, c in enumerate(L[1:]):
        g = W.unit((L[min(q + 2, len(L) - 1)] - L[q]))
        s = W.unit(np.cross(g, Z))
        n = s if q % 2 else np.cross(g, s)
        w.ring(c, n, 34, 16, 14, 9, GOLD)


COLS = []
for _i in range(-4, 5):
    for _j in range(-4, 5):
        _x, _z = 262 * _i, 262 * _j
        _r = math.hypot(_x, _z)
        if 640 < _r < 1000 and not (_z > 400 and abs(_x) < 300):
            COLS.append((_i, _j))


def hall(w):
    """It is all pillars and arches."""
    FL, SP = -470, 250
    w.part = "pillar"
    for i, j in COLS:
        x, z = 262 * i, 262 * j
        r = math.hypot(x, z)
        lo = max(FL, -math.sqrt(max(0, 1100 ** 2 - r * r)))
        hi = min(SP, math.sqrt(max(0, 1100 ** 2 - r * r)))
        n = int((hi - lo) / 58)
        for q in range(n):
            y = lo + (hi - lo) * (q + 0.5) / n
            t = JADE if abs(y - 60) < 30 else GOLD if q in (0, n - 1) else W.BLUE if q % 2 else RUBY
            w.ring(np.array([x, y, z], float), UP, 54 if q in (0, n - 1) else 42, (hi - lo) / n * 0.93, 15, 8, t)
    w.part = "arch"
    S = set(COLS)
    for i, j in COLS:
        for di, dj in ((1, 0), (0, 1)):
            if (i + di, j + dj) not in S:
                continue
            A = np.array([262.0 * i, SP, 262.0 * j])
            B = np.array([262.0 * (i + di), SP, 262.0 * (j + dj)])
            P = [A + (B - A) * (0.5 - 0.5 * math.cos(t)) + UP * 118 * math.sin(t) for t in np.linspace(0.12, math.pi - 0.12, 8)]
            P = [p if np.linalg.norm(p) < 1120 else p * 1120 / np.linalg.norm(p) for p in P]
            w.rod(P, 56, 30, 48, GOLD if (i + j) % 2 else RUBY, normal=W.unit(np.cross(B - A, UP)))
    w.part = "vault"
    for q in range(9):
        y = 470 + 68 * q
        R = math.sqrt(max(0, 1130 ** 2 - y * y))
        m = max(5, int(math.tau * R / 92))
        for k in range(m):
            a = math.tau * (k + 0.5 * (q % 2)) / m
            if math.sin(a) > 0.80 and q < 2:
                continue
            c = on_(a, y, R)
            if W.unit(c) @ HATCH > 0.978:
                continue
            w.plate(c, c, on_(a + math.pi / 2, 0, 1), (68, 16, 87), W.BLUE if (k + 2 * q) % 9 else JADE)
    w.part = "wall"                                                  # and the mark that the water left
    for q in range(11):
        y = -440 + 82 * q
        R = math.sqrt(1140 ** 2 - y * y)
        m = int(math.tau * R / 98)
        for k in range(m):
            a = math.tau * (k + 0.5 * (q % 2)) / m
            if math.sin(a) < 0.80:
                w.plate(on_(a, y, R), on_(a, y, R), on_(a + math.pi / 2, 0, 1), (77, 16, 93), JADE if q == 6 else W.BLUE)
    w.part = "wet"
    for q in range(6):
        y = -520 - 92 * q
        R = math.sqrt(1130 ** 2 - y * y)
        m = max(6, int(math.tau * R / 96))
        for k in range(m):
            a = math.tau * (k + 0.5 * (q % 2)) / m
            w.plate(on_(a, y, R), on_(a, y * 1.2, R), on_(a + math.pi / 2, 0, 1), (90, 13, 91), W.BLUE)
    w.part = "stream"                                                # the last of it
    P = [on_(1.15 + 0.16 * i, -640 - 26 * i + 0, 800 - 34 * i) + on_(1.15 + 0.16 * i, 0, 34 * math.sin(1.3 * i)) for i in range(12)]
    w.rod(P, 62, 11, 54, JADE, normal=UP, taper=lambda t: 1.1 - 0.4 * t)


HATCH = W.unit(np.array([-0.52, 0.76, 0.10]))


def men(w):
    """They try not to talk."""
    w.part = "sweeper"
    for i, (x, z, f, t) in enumerate(((-370, 700, (0.8, 0, -0.5), RUBY), (420, 640, (-0.9, 0, 0.2), JADE), (720, 60, (-0.4, 0, 0.9), GOLD))):
        c = np.array([x * 1.0, -560.0, z * 1.0])
        g = W.unit(np.array(f, float))
        s = np.cross(UP, g)
        person(w, c, UP, g, t, legs=GOLD if t != GOLD else RUBY, k=2.3, arms=((1.2, -0.5), (1.0, 0.1)))
        w.rod([c + g * 60 + UP * 190, c + g * 130 + UP * 90, c + g * 190 + UP * 10], 12, 12, 56, W.BLUE, normal=s)
        for q in range(-3, 4):
            w.plate(c + g * 196 + s * 15 * q - UP * 6, s, UP, (24, 10, 46), GOLD if t != GOLD else JADE)
        b = c - s * 95 + UP * 120                                    # and one lamp each
        w.ring(b, UP, 25, 42, 9, 8, JADE if t != JADE else RUBY)
        ball(w, b, 15, UP, GOLD, 13, 6)
    w.part = "wheel"
    p, f, u, s = loose(np.array([-900.0, -70.0, 330.0]), UP, W.unit(np.array([0.9, 0, 0.1])))
    w.ring(p(0, 0), f, 135, 24, 24, 24, RUBY)
    for k in range(6):
        g = math.tau * k / 6
        o = u * math.cos(g) + s * math.sin(g)
        w.rod([p(0, 0) + o * 34, p(0, 0) + o * 118], 20, 16, 42, GOLD, normal=f)
    ball(w, p(6, 0), 30, u, RUBY, 18, 9)
    w.part = "lost"                                                  # a spoon, a duck, a boot, and a frog
    c = np.array([130.0, -770.0, 660.0])
    w.rod([c, c + X * 130], 13, 10, 40, GOLD, normal=UP)
    w.plate(c - X * 34, UP, X, (48, 11, 70), GOLD)
    p, f, u, s = loose(np.array([-120.0, -760.0, 700.0]), UP, W.unit(np.array([0.7, 0, 0.7])))
    ball(w, p(0, 26), 46, u, GOLD, 23, 10, tall=0.75)
    ball(w, p(36, 82), 29, u, GOLD, 18, 8)
    w.plate(p(72, 78), u, f, (28, 11, 30), RUBY)
    for e in (-1, 1):
        ball(w, p(56, 92, 14 * e), 6, u, JADE, 7, 4)
    p, f, u, s = loose(np.array([300.0, -800.0, 500.0]), UP, W.unit(np.array([0.2, 0, 1.0])))
    limb(w, [p(-20, 20), p(-20, 110)], 34, JADE, 26)
    limb(w, [p(-20, 20), p(62, 16)], 26, JADE, 24)
    w.part = "ball"                                                  # they have no idea
    a, b = W.tangent_pair(HATCH)
    for k in range(4):
        g = math.tau * k / 4
        o = a * math.cos(g) + b * math.sin(g)
        for q in (-1, 0, 1):
            w.plate(HATCH * 1080 + o * 190 + np.cross(HATCH, o) * 124 * q, o, np.cross(HATCH, o), (76, 24, 118), GOLD if q else RUBY)
    ball(w, HATCH * 1010, 110, UP, lambda o: RUBY if abs(math.sin(5.2 * math.atan2(o[2], o[0])) * math.cos(4 * math.asin(max(-1, min(1, o[1]))))) > 0.72 else W.BLUE, 32, 13)


def build(w):
    plug(w)
    men(w)
    hall(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "rubber", "flange", "top", "chain", "pillar", "arch", "vault", "wall", "wet", "stream", "sweeper", "wheel", "lost", "ball")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Suds", "membrane": "Suits", "cytoplasm": ("Bathtime", "funnel"), "sky": "Raindrop"}
FLORA = [
    {"species": "FallFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.75},
    {"species": "LanternCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "Isopod", "element": "Mass", "count": 2},
    {"species": "CaveFish", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Harvestman", "element": "Space", "count": 4},
]
HIVES = []
