"""A cave that a rock fell in front of, and nobody came in for twenty thousand years."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "theywentroundtheskull"
SEED = 4759
NAME = "They Both Went Round It"
DESCRIPTION = "The mud is still soft. It has not had anybody to walk on it. There are two lots of feet in there, side by side, and they go in a long way. One is a child, about eight. You can tell that from the size, and because the child slid once, and put a hand out. The other one is a wolf. That is what the first man said. The next man got down with a ruler and said that the middle toe was wrong for a wolf, and he went very quiet. A wolf that was after somebody would have been behind. These two are next to each other. When the child stops to rub the end of the torch on the wall, to make it burn better, the wolf stops as well, and sits down. You can see where it sat. There are lions on the walls, and rhinos, and somebody's hands. The core is the skull of a bear. It was old when they got to it. The child went round one side of it and the dog went round the other, and then they went on, next to each other, into the dark."
ORIGIN = {
    "maker": "a child, a torch and somebody with four feet",
    "today": "if one of them stops then the other one stops",
    "needs": "a wide old cave with soft folds of stone hanging down all round and glittering at the edges, painted lions running in a row, two rhinos with their horns together, a red bear, a patch of red hand prints and an owl scratched by a finger, long rows of scratches that bears made, black dabs where a torch was rubbed, and two lines of footprints all the way round the floor, small bare feet and paws side by side, with a hand print where somebody slipped, and in the middle the huge skull of a cave bear with two dark eyes and its long teeth",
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


def skull(w):
    """It was old when they got to it."""
    w.part = "bone"
    def bone(x, y, d):
        if d @ FACE > 0:
            for e in (-1, 1):
                if math.hypot((x - 0.40 * e) / 0.24, (y - 0.24 - 0.06 * abs(x)) / 0.24) < 1:
                    return None
            if math.hypot(x / 0.15, (y + 0.24) / 0.17) < 1:
                return None
            if -0.78 < y < -0.55 and abs(x) < 0.62:
                return None
        return W.BLUE if abs(math.sin(4.2 * x + 2.0 * math.sin(3 * y))) > 0.10 or d @ FACE > 0.4 else JADE
    coat(w, bone, 1150, 494)
    w.part = "socket"
    for e in (-1, 1):
        round_eye(w, 0.40 * e, 0.24, [(134, 26, GOLD), (100, 22, RUBY)], 512)
    for k in range(14):
        g = math.tau * k / 14
        p, n = spot(FACE, 0.17 * math.cos(g), -0.24 + 0.19 * math.sin(g), 512)
        p2, _ = spot(FACE, 0.17 * math.cos(g + 0.1), -0.24 + 0.19 * math.sin(g + 0.1), 512)
        w.plate(p, n, p2 - p, (24, 26, 38), GOLD)
    w.part = "tooth"
    for e in (-1, 1):                                                # its long teeth
        P = [spot(FACE, 0.34 * e + 0.05 * e * t, -0.52 - 0.36 * t, 520 + 26 * math.sin(math.pi * t))[0] for t in np.linspace(0, 1, 5)]
        w.rod(P, 64, 42, 42, GOLD, normal=FACE, taper=lambda t: 1.1 - 0.85 * t)
        for q in range(3):
            P = [spot(FACE, (0.47 + 0.09 * q) * e, -0.54 - 0.12 * t, 510)[0] for t in (0, 1)]
            w.rod(P, 38, 32, 60, W.BLUE, normal=FACE)
    for q in range(5):
        x = -0.20 + 0.10 * q
        P = [spot(FACE, x, -0.54 - 0.11 * t, 512)[0] for t in (0, 1)]
        w.rod(P, 40, 26, 56, W.BLUE, normal=FACE)
    w.part = "brow"
    for e in (-1, 1):
        P = [spot(FACE, x * e, 0.60 + 0.10 * math.sin(3.2 * (x - 0.1)), 526)[0] for x in np.linspace(0.10, 0.72, 7)]
        w.rod(P, 54, 34, 44, W.BLUE, normal=FACE)


def mark(w, d0, r, up=UP, lean=0.0):
    """A place to paint on the wall: q(x, y) -> (point, normal), in units; and which way its lines go."""
    s = W.unit(np.cross(up, d0))
    v = np.cross(d0, s)
    s, v = s * math.cos(lean) + v * math.sin(lean), v * math.cos(lean) - s * math.sin(lean)
    def q(x, y):
        d = W.unit(d0 * r + s * x + v * y)
        return d * r, d
    def stroke(pts, b, t, step=46, taper=None):
        w.rod([q(*p)[0] for p in pts], b, 15, step, t, normal=d0, taper=taper)
    return q, stroke


def lion(w, d0, k, t, e):
    _, st = mark(w, d0, 1018)
    S = lambda P: [(x * k * e, y * k) for x, y in P]
    st(S([(-150, 14), (-90, 46), (-20, 34), (50, 40), (96, 66)]), 34 * k, t, 40 * k)
    st(S([(96, 66), (132, 84), (166, 62), (190, 34)]), 30 * k, t, 34 * k)
    st(S([(190, 34), (164, 14), (120, 10), (86, -20)]), 24 * k, t, 34 * k)
    st(S([(-140, -30), (-60, -40), (30, -34), (86, -24)]), 22 * k, t, 40 * k)
    st(S([(122, 90), (116, 116)]), 24 * k, t, 30 * k)
    for x, dx in ((-140, -34), (-108, 20), (58, -10), (84, 44)):
        st(S([(x, -26), (x + dx * 0.4, -80), (x + dx, -128)]), 24 * k, t, 40 * k)
    st(S([(-150, 14), (-196, -6), (-214, 40), (-246, 60)]), 14 * k, t, 36 * k)
    st(S([(150, 52), (160, 50)]), 16 * k, W.BLUE, 16 * k)


def rhino(w, d0, k, t, e):
    _, st = mark(w, d0, 1012)
    S = lambda P: [(x * k * e, y * k) for x, y in P]
    st(S([(-170, 0), (-120, 70), (-30, 80), (40, 104), (96, 70), (150, 14)]), 38 * k, t, 44 * k)
    st(S([(-160, -40), (-60, -56), (50, -50), (120, -30), (150, 10)]), 26 * k, t, 44 * k)
    st(S([(146, 14), (182, 60), (232, 130)]), 30 * k, GOLD, 38 * k, lambda u: 1.2 - 0.8 * u)
    st(S([(112, 60), (124, 104)]), 22 * k, GOLD, 40 * k)
    st(S([(-50, 60), (-60, 0), (-46, -40)]), 26 * k, t, 40 * k)
    for x in (-136, -92, 30, 74):
        st(S([(x, -52), (x, -116)]), 34 * k, t, 40 * k)


def hand(w, d0, k, t, lean):
    _, st = mark(w, d0, 1030, lean=lean)
    st([(-22 * k, 0), (22 * k, 0)], 48 * k, t, 50 * k)
    for i, (x, L) in enumerate(((-20, 40), (-7, 50), (7, 47), (20, 36))):
        st([(x * k, 27 * k), (x * 1.35 * k, (30 + L) * k)], 10.5 * k, t, 60 * k)
    st([(26 * k, -6 * k), (54 * k, 22 * k)], 12 * k, t, 60 * k)


def paintings(w):
    w.part = "lion"
    for i, (la, a) in enumerate(((0.22, 0.86), (0.36, 0.52), (0.20, 0.16), (0.36, -0.20))):
        lion(w, at(la, a), 0.98, GOLD if i % 2 else RUBY, 1)
    w.part = "rhino"
    rhino(w, at(0.26, 2.48), 1.12, RUBY, -1)
    rhino(w, at(0.26, 3.02), 1.12, JADE, 1)
    w.part = "bear"
    _, st = mark(w, at(0.16, 3.95), 1020)
    st([(-150, -20), (-130, 60), (-60, 90), (20, 70), (70, 110), (130, 96), (176, 50), (196, 20)], 40, RUBY)
    st([(196, 20), (140, 10), (90, 0), (80, -60)], 28, RUBY)
    for x in (-130, -90, 40, 76):
        st([(x, -20), (x, -120)], 36, RUBY)
    st([(96, 118), (104, 140)], 26, RUBY)
    w.part = "hand"
    r = np.random.default_rng(3)
    for i in range(15):
        hand(w, at(0.02 + 0.155 * (i % 3) + r.uniform(-0.03, 0.03), 4.62 + 0.175 * (i // 3) + 0.06 * (i % 3)), 0.92, RUBY if i % 4 else GOLD, r.uniform(-0.5, 0.5))
    w.part = "owl"                                                   # done with one finger
    _, st = mark(w, at(0.55, 4.40), 1010)
    st([(-46, 40), (-56, -20), (-36, -90), (0, -112), (36, -90), (56, -20), (46, 40), (0, 62), (-46, 40)], 15, W.BLUE)
    for x in (-40, 40):
        st([(x * 0.9, 52), (x * 1.2, 94)], 13, W.BLUE)
        st([(x * 0.55 - 12, 18), (x * 0.55 + 12, 18)], 22, JADE, 30)
    for x in (-24, 0, 24):
        st([(x, -14), (x, -84)], 11, W.BLUE)
    w.part = "scratch"                                               # bears did this
    for la, a, L in ((-0.14, 1.00, 0.3), (-0.14, 0.02, -0.3), (-0.13, 2.22, -0.3), (-0.20, 3.42, 0.3)):
        _, st = mark(w, at(la, a), 1026, lean=L)
        for q in range(5):
            st([(24 * (q - 2), 96 - 8 * abs(q - 2)), (24 * (q - 2) + 9, 0), (24 * (q - 2), -90)], 8, W.BLUE, 60, lambda u: 1.2 - 0.6 * u)
    w.part = "torch"                                                 # rubbed on the wall
    for i in range(11):
        a = 0.95 - 0.52 * i
        _, st = mark(w, at(-0.33 + 0.03 * math.sin(3 * i), a), 1034, lean=0.6)
        for q in range(3):
            st([(17 * (q - 1), 24), (17 * (q - 1), -26)], 12, JADE, 60)


def feet(w):
    """Side by side, and they go in a long way."""
    def frame(a, off):
        la = -0.64
        d = at(la + off / 1040.0, a)
        n = d
        go = on_(a - math.pi / 2, 0, 1)
        side = np.cross(n, go)
        return d * 1064, n, W.unit(go), W.unit(side)
    N = 46
    for i in range(N):
        a = 1.08 - 5.05 * i / N
        e = 1 if i % 2 else -1
        w.part = "foot"                                              # a child of about eight
        c, n, g, s = frame(a, 62 + 17 * e)
        w.plate(c - g * 21, n, g, (25, 13, 32), GOLD)
        w.plate(c + g * 12 + s * 3 * e, n, g, (33, 13, 29), GOLD)
        for q in range(4):
            w.plate(c + g * (37 - 3.5 * q) + s * (-e) * (12 - 8.6 * q), n, g, (7, 12, 11), GOLD)
        w.part = "paw"                                               # and somebody with four feet
        c, n, g, s = frame(a + 0.03, -62 + 21 * e)
        w.plate(c - g * 9, n, g, (29, 13, 24), JADE)
        for q, (x, y) in enumerate(((-18, 10), (-7, 25), (7, 25), (18, 10))):
            w.plate(c + g * y + s * x, n, g, (10, 12, 15), JADE)
    w.part = "slip"                                                  # and put a hand out
    d = at(-0.46, 0.60)
    hand(w, d, 0.8, GOLD, 0.7)


def rock(w):
    def fold(d):
        a = math.atan2(d[2], d[0])
        return 26 * (1 + math.sin(13 * a + 2.2 * math.sin(2.1 * a) + 1.4 * d[1])) * max(0, min(1, (d[1] + 0.15) * 3))
    w.part = "rock"
    def stone(d, i, k):
        a = math.atan2(d[2], d[0])
        c = math.sin(13 * a + 2.2 * math.sin(2.1 * a) + 1.4 * d[1])
        return JADE if c > 0.94 and d[1] > 0.42 else W.BLUE
    courses(w, stone, base=1150, tall=88, wide=74, bump=fold)
    w.part = "curtain"                                               # soft folds, and glittering at the edges
    for i in range(26):
        a = math.tau * (i + 0.5) / 26
        la = 0.80 + 0.16 * math.sin(2.7 * i)
        if math.sin(a) > 0.7 and la < 0.86:
            la = 0.98
        d = at(la, a)
        L = 130 + 90 * abs(math.sin(1.9 * i))
        g = on_(a + math.pi / 2, 0, 1)
        P = [d * 1080 - UP * L * t + g * 22 * math.sin(4 * t + i) for t in (0, 0.33, 0.66, 1.0)]
        w.rod(P, 96, 17, 74, W.BLUE, normal=on_(a, 0, 1), taper=lambda t: 1.1 - 0.5 * t)
        w.plate(P[-1] - UP * 17, UP, g, (18, 22, 50), GOLD if i % 2 else RUBY)


def build(w):
    skull(w)
    feet(w)
    paintings(w)
    rock(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "bone", "socket", "tooth", "brow", "lion", "rhino", "bear", "hand", "owl", "scratch", "torch", "foot", "paw", "slip", "rock", "curtain")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Meander", "membrane": "Fangs", "cytoplasm": ("Haunting", "streams"), "sky": "Nave"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "CaveFish", "element": "Mass", "count": 4},
    {"species": "Harvestman", "element": "Time", "count": 4},
    {"species": "Isopod", "element": "Charge", "count": 2},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
