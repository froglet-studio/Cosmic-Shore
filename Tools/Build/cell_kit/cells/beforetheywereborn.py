"""The crypt of a small stone church, with a tree coming in."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "beforetheywereborn"
SEED = 5133
NAME = "It Was Here Before Any of Them"
DESCRIPTION = "They built the church next to the tree. That is the wrong way round from how people think. The tree had been there for two thousand years, and it was already a bit fed up. It is a yew. They put a lord under it in armour, with his legs crossed and his little dog at his feet, and then they put his lady, and then his son, who did not get on with him, and they are all lying down here in a row looking at the ceiling. There is a bishop with no nose. There is a knight with somebody else's name on. The sexton comes down on a Friday with a lamp, and he does the drips, and he says good evening to the dogs. And every year there is a bit more of the tree. It came in at a corner, no thicker than a hair, in the year of the big snow. It has been round the font. It has had the lid off a cousin. It is not cross. It is only looking for something to drink. The core is the bottom of it. It has got the whole of the middle of the church in its hand, and it is holding it up. If you took it out then the tower would come down, and if you took the church away then it would not notice for about a hundred years. One of the small roots has gone round one of the stone dogs, twice, very gently. It has always wanted one."
ORIGIN = {
    "maker": "a yew tree, and forty people with nothing else on",
    "today": "if you hear it creak then it has had a drink",
    "needs": "a low round vault with fat pillars and pointed ribs, stone people lying in a ring on their tombs with their hands together and crossed feet, a small dog at the end of each one, a bishop with a tall hat, a lady in a square headdress, shields on the sides of the tombs, coffins on shelves in the wall, a stone font with a crack in it, a sexton with a lamp and a mop and a bucket, a bell rope through the roof, a mole, and great tree roots breaking in between the ribs and winding round pillars and tombs, and in the middle an enormous knot of roots as big as a house, all wound over and under itself",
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


def knot(w):
    """It is only looking for something to drink."""
    w.part = "root ball"
    coat(w, lambda x, y, d: W.BLUE if math.sin(6 * d[0] + 9 * d[1] + 3 * math.sin(5 * d[2])) < 0.5 else GOLD, 900, 476)
    w.part = "root round the knot"
    for i in range(15):
        ax = W.unit(np.array([math.sin(2.1 * i + 1), math.cos(1.3 * i), math.sin(3.7 * i + 2)])); u = W.unit(np.cross(ax, X + UP * 0.2)); v = np.cross(ax, u); lean = 0.55 * math.sin(1.9 * i); r = 512 + 44 * (i % 4); wd = 92 - 12 * (i % 4)
        P = []
        for t in np.linspace(0, 1, 34):
            g = 5.2 * t + i; d = W.unit(u * math.cos(g) + v * math.sin(g) + ax * (lean + 0.22 * math.sin(3 * g))); P.append(d * (r + 14 * math.sin(4 * g)))
        w.rod(P, wd, 40, 66, GOLD if i % 3 else RUBY, normal=lambda p: W.unit(p), taper=lambda t: 1.15 - 0.7 * t)


def lying(w, c, head, kind, t):
    """Somebody in stone with nothing else on. head is the way the head is."""
    f = -head; s = np.cross(UP, f)
    w.part = "tomb"
    for i in range(5):
        for e in (-1, 1):
            w.plate(c + f * (-160 + 80 * i) + s * 74 * e - UP * 66, s * e, UP, (76, 18, 116), W.BLUE)
    for e in (-1, 1):
        w.plate(c + f * 206 * e - UP * 66, f * e, UP, (136, 18, 116), W.BLUE)
    for i in range(6):
        w.plate(c + f * (-175 + 70 * i), UP, f, (174, 18, 66), W.BLUE)
    w.part = "shield"
    for i in (-1, 1):
        for e in (-1, 1):
            p = c + f * 80 * i + s * 90 * e - UP * 62; w.plate(p + UP * 12, s * e, UP, (52, 10, 40), t); w.plate(p - UP * 22, s * e, W.unit(UP + f), (30, 10, 30), t)
    w.part = "stone person"
    b = c + UP * 30
    w.rod([b - f * 72, b, b + f * 40], 88, 52, 46, t, normal=UP, taper=lambda q: 1.1 - 0.25 * q)
    for e in (-1, 1):                                                # crossed, because he went a long way
        w.rod([b + f * 46 + s * 20 * e, b + f * 100 + s * 6 * e + UP * 5 * e, b + f * 150 - s * 18 * e + UP * 8 * e], 32, 28, 44, t, normal=UP)
    for e in (-1, 1):
        w.rod([b - f * 60 + s * 46 * e, b - f * 24 + s * 34 * e + UP * 36, b - f * 50 + s * 5 * e + UP * 62], 20, 20, 38, W.BLUE, normal=s)
    q = b - f * 112 + UP * 12; ball(w, q, 36, UP, W.BLUE, 23, 14)
    w.plate(b - f * 146 - UP * 6, UP, f, (110, 26, 56), RUBY if t != RUBY else JADE)
    if kind == 1:
        for j in range(3):
            w.plate(q - f * (38 + 22 * j), W.unit(UP + f * 0.2), s, (20, 52 - 12 * j, 64 - 18 * j), GOLD)
    elif kind == 2:
        w.ring(q - f * 10, f, 48, 26, 13, 10, t)
    else:
        w.ring(q - f * 6, f, 43, 40, 10, 11, GOLD if t != GOLD else JADE)
    w.part = "small dog"
    d = b + f * 188 + UP * 6; w.rod([d - s * 30, d + s * 26], 38, 34, 30, JADE if t != JADE else GOLD, normal=UP); ball(w, d + s * 44 + UP * 20, 22, UP, JADE if t != JADE else GOLD, 15, 9)
    for e in (-1, 1):
        w.plate(d + s * 44 + UP * 44 + f * 12 * e, s, UP, (9, 7, 18), JADE if t != JADE else GOLD)


def crypt(w):
    N = 8; Rp = 930
    w.part = "fat pillar"
    for i in range(N):
        a = math.pi / 2 + math.tau * (i + 0.5) / N
        for q in range(8 if 0 < i < N - 1 else 0):
            w.ring(on_(a, -540 + 92 * q, Rp - 40), UP, 66 if q not in (0, 7) else 86, 84, 26, 10, W.BLUE if q not in (0, 7) else JADE)
        w.part = "rib"
        for da in (0, 1, -1):                                        # up, and over to its neighbours
            Q = []
            for t in np.linspace(0, 1, 13):
                th = 0.22 + 1.22 * t; aa = a + da * (math.tau / N) * t * 0.5; Q.append(np.array([math.cos(th) * math.cos(aa), math.sin(th), math.cos(th) * math.sin(aa)]) * 1010)
            Q = [p for p in Q if not (W.unit(p) @ FACE > 0.83)]
            w.rod(Q, 44, 52, 74, JADE if da == 0 else W.BLUE, normal=on_(a + math.pi / 2, 0, 1))
        w.part = "fat pillar"
    w.part = "vault"
    for q in range(9):
        th = 0.34 + 0.125 * q; n = max(6, int(46 * math.cos(th)))
        for k in range(n):
            a = math.tau * (k + 0.5 * (q % 2)) / n; d = np.array([math.cos(th) * math.cos(a), math.sin(th), math.cos(th) * math.sin(a)])
            if d @ FACE < 0.82 and (k * 7 + q * 3) % 13:
                w.plate(d * 1100, d, UP, (math.tau * 1100 * math.cos(th) / n * 0.90, 16, 124), W.BLUE)
    w.part = "coffin on a shelf"
    for i in range(N):
        am = math.pi / 2 + math.tau * i / N
        if i == 0:
            continue
        for q in range(4):
            c = on_(am, -330 + 160 * q, 985); o, s = -on_(am, 0, 1), on_(am + math.pi / 2, 0, 1)
            for j in range(-2, 3):
                w.plate(c - UP * 62 + s * 104 * j, UP, s, (110, 16, 98), W.BLUE)
            w.rod([c - s * 170, c - s * 90, c + s * 170], 84, 84, 62, (RUBY, GOLD, JADE, W.BLUE)[(i + q) % 4], normal=UP, taper=lambda t: 1.0 - 0.28 * abs(t - 0.28)); w.plate(c + o * 50, o, s, (13, 9, 80), W.BLUE); w.plate(c + o * 50 - s * 14, o, UP, (13, 10, 48), W.BLUE)
    for i in range(N):
        a = math.pi / 2 + math.tau * (i + 0.5) / N + 0.0
        lying(w, on_(a, -560, 680), on_(a, 0, 1), i % 3, (RUBY, JADE, GOLD)[i % 3])
    w.part = "stone floor"
    for i in range(-8, 9):
        for j in range(-8, 9):
            x, z = 106.0 * i + 53 * (j % 2), 92.0 * j
            if 150 < math.hypot(x, z) < 780:
                w.plate(np.array([x, -706.0, z]), UP, X, (100, 15, 86), W.BLUE if (i * 5 + j * 3) % 11 else JADE)


def coming_in(w):
    """No thicker than a hair, in the year of the big snow."""
    w.part = "root coming in"
    for i in range(13):
        a = math.pi / 2 + 0.46 + (math.tau - 0.92) * i / 12; b = min(max(a + 0.5 * math.sin(2.7 * i), math.pi / 2 + 0.72), math.pi / 2 + math.tau - 0.92); y1 = -640 + 60 * math.sin(3 * i)
        P0 = [W.unit(on_(a, 380 + 90 * math.sin(i), 420)) * 560, on_(a, 660, 560), on_(a + 0.1, 740, 640), on_(b, 420, 800), on_(b + 0.16, 60, 780), on_(b - 0.05, -300, 800), on_(b + 0.10, y1, 640), on_(b + 0.3, -660, 540)]
        P = []
        for k in range(len(P0) - 1):
            p0, p1, p2, p3 = P0[max(k - 1, 0)], P0[k], P0[k + 1], P0[min(k + 2, len(P0) - 1)]
            for t in np.linspace(0, 1, 7)[:-1]:
                P.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
        P = [p for p in P if 545 < np.linalg.norm(p) < 1075]
        w.rod(P, 62, 50, 54, GOLD if i % 3 else RUBY, normal=on_(a + math.pi / 2, 0, 1), taper=lambda t: 1.2 - 0.95 * t)
        for k in range(8, len(P) - 4, 7):                            # and the small ones
            d = W.unit(np.array([math.sin(5 * k + i), -0.5, math.cos(4 * k + i)])); Q = [P[k] + d * L + UP * 14 * math.sin(L / 20) for L in (20, 60, 100, 140)]; w.rod([q for q in Q if 580 < np.linalg.norm(q) < 1075], 15, 13, 40, GOLD, normal=Z)


def sexton(w):
    w.part = "sexton"
    c = np.array([-150.0, -690.0, 640.0]); o = W.unit(np.array([0.3, 0, 1.0])); w.rod([c, c + UP * 84], 54, 44, 42, JADE, normal=Z); w.rod([c + UP * 90, c + UP * 176], 76, 54, 44, RUBY, normal=Z); ball(w, c + UP * 220, 36, UP, W.BLUE, 23, 14); w.ring(c + UP * 238, UP, 54, 10, 22, 14, JADE)
    w.rod([c + UP * 164 + X * 38, c + UP * 170 + X * 84 + Z * 20], 20, 20, 36, RUBY, normal=UP); w.rod([c + UP * 160 - X * 38, c + UP * 110 - X * 74 + Z * 20], 20, 20, 36, RUBY, normal=Z)
    w.part = "lamp"
    b = c + UP * 128 + X * 98 + Z * 20; w.ring(b, UP, 24, 48, 9, 8, GOLD); w.ring(b + UP * 34, UP, 18, 12, 14, 7, W.BLUE); w.ring(b - UP * 32, UP, 22, 12, 16, 7, W.BLUE)
    w.part = "mop and bucket"
    w.rod([c + UP * 190 - X * 84 + Z * 24, c - X * 90 + Z * 50 + UP * 20], 12, 12, 52, GOLD, normal=Z)
    for j in range(6):
        g = math.tau * j / 6; w.rod([c - X * 90 + Z * 50 + UP * 14, c - X * 90 + Z * 50 - UP * 6 + on_(g, 0, 36)], 11, 9, 26, W.BLUE, normal=UP)
    q = c - X * 190 + UP * 28; w.ring(q, UP, 42, 66, 12, 11, RUBY); w.ring(q + UP * 26, UP, 20, 9, 24, 7, W.BLUE)
    w.part = "drip"
    for i in range(14):
        g = 2.4 * i; w.plate(np.array([330 * math.cos(g), 660.0 + 24 * (i % 4), 330 * math.sin(g)]) if i % 2 else q + UP * (70 + 58 * i), Z, UP, (10, 10, 27), W.BLUE)
    w.part = "bell rope"
    P = [np.array([300.0 + 12 * math.sin(y / 60), float(y), 600.0]) for y in range(-540, 720, 40)]; w.rod(P, 15, 15, 44, lambda k, n: RUBY if k < 5 else W.BLUE, normal=Z)
    w.part = "font"
    c = np.array([300.0, -690.0, 600.0])
    for q in range(4):
        w.ring(c + UP * (18 + 38 * q), UP, (74, 42, 42, 92)[q], 34, 24, (14, 9, 9, 17)[q], JADE if q in (0, 3) else W.BLUE)
    w.part = "mole"
    m = np.array([90.0, -676.0, 700.0]); w.rod([m - X * 30, m + X * 34], 44, 38, 30, RUBY, normal=UP); w.plate(m + X * 52, X, UP, (16, 22, 16), GOLD)
    for k in range(14):
        g = math.tau * k / 14; w.plate(m - X * 60 - UP * 6 + on_(g, 0, 40 + 12 * (k % 2)), UP, on_(g, 0, 1), (18, 16, 18), GOLD)


def build(w):
    knot(w)
    sexton(w)
    crypt(w)
    coming_in(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "root ball", "root round the knot", "tomb", "shield", "stone person", "small dog", "fat pillar", "rib", "vault", "coffin on a shelf", "stone floor", "root coming in", "sexton", "lamp", "mop and bucket", "drip", "bell rope", "font", "mole")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Rootball", "membrane": "Skulls", "cytoplasm": ("Tomb", "clumps"), "sky": "Undercroft"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.05},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Earwig", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Isopod", "element": "Space", "count": 2},
]
HIVES = []
