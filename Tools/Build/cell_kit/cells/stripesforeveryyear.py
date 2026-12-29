"""The place underneath a volcano, when the volcano is only thinking about it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "stripesforeveryyear"
SEED = 4679
NAME = "It Has Kept a Diary"
DESCRIPTION = "It is not a lake and it is not a rock. It is something like porridge. It has been down here for forty thousand years and it goes up a bit and it goes down a bit. Crystals grow in it. They grow the way that you do, a little at a time and all over, and whatever is going on that year goes in. If it got hot then there is a dark stripe. If some new stuff came in from underneath, then there is a pale one, and it was very exciting. Then they get too heavy, and they sink, and there is a floor made of nothing but old ones. Bubbles go the other way. The roof has got some cracks in it. The bubbles have found them. The core is the biggest crystal. It started off as big as a full stop. It has written it all down, one stripe inside another, and not one person has read it. The last three stripes are rather close together. It thinks that it had better write faster."
ORIGIN = {
    "maker": "hot rock with nowhere to go",
    "today": "if there is a crack then go up it",
    "needs": "a huge round chamber full of slow glowing melt with sharp crystals hanging in it, long six sided pillars and flat diamonds each striped inside, a floor heaped with fallen ones, strings of bubbles getting bigger as they go up, branching cracks in the roof filled with fire, broken lumps of roof sinking, a bright new stream coming in at the bottom in a curl, and in the middle one enormous faceted crystal with neat stripes one inside another on every face",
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


G_ = (1 + math.sqrt(5)) / 2
FACES = [W.unit(np.array(v, float)) for v in ((0, 1, G_), (0, -1, G_), (0, 1, -G_), (0, -1, -G_), (1, G_, 0), (-1, G_, 0), (1, -G_, 0), (-1, -G_, 0), (G_, 0, 1), (-G_, 0, 1), (G_, 0, -1), (-G_, 0, -1))]


def diary(w):
    """One stripe inside another."""
    w.part = "diary"
    for n in FACES:                                                  # a flat face each, with five sides
        others = sorted((m for m in FACES if m is not n), key=lambda m: -(m @ n))[:5]
        dirs = [W.unit(m - n * (m @ n)) for m in others]
        one = dirs[0]
        dirs.sort(key=lambda o: math.atan2(np.cross(one, o) @ n, one @ o))
        H = 474
        side = H * math.tan(0.5 * math.acos(others[0] @ n))
        rows = 8
        for j in range(rows):
            r_ = side * (j + 0.55) / rows
            t = (GOLD, W.BLUE, RUBY, W.BLUE, JADE, GOLD, W.BLUE, RUBY)[j]
            for i in range(5):
                o = dirs[i]
                q = np.cross(n, o)
                L = 2 * r_ * math.tan(math.pi / 5)
                m = max(1, int(round(L / 74)))
                for k in range(m):
                    x = L * ((k + 0.5) / m - 0.5)
                    w.plate(n * (H + 8) + o * r_ + q * x, n, q, (side / rows * 0.84, 22, L / m * 0.93), t)


def rod6(w, c, axis, R, L, t, stripe, part):
    """A six sided pillar with a point at each end."""
    a, b = W.tangent_pair(axis)
    w.part = part
    for i in range(6):
        g = math.tau * (i + 0.5) / 6
        o = a * math.cos(g) + b * math.sin(g)
        for q in range(4):
            z = L * ((q + 0.5) / 4 - 0.5)
            w.plate(c + o * R + axis * z, o, axis, (R * 1.02, 13, L / 4 * 0.93), stripe if q in (1, 2) and i % 2 else t)
        for e in (-1, 1):
            w.plate(c + o * R * 0.52 + axis * e * (L / 2 + R * 0.38), W.unit(o + axis * e * 0.8), np.cross(axis, o), (R * 0.92, 12, R * 0.58), stripe)


def melt(w):
    """They grow the way that you do."""
    n = 0
    for i, d in enumerate(W.fibonacci(60)):
        r = 700 + 150 * math.sin(2.3 * i)
        c = d * r
        if (d @ Z > 0.62) or d[1] < -0.62 or d[1] > 0.80:
            continue
        n += 1
        t, s = ((JADE, GOLD), (GOLD, RUBY), (RUBY, JADE), (W.BLUE, GOLD))[n % 4]
        ax = W.unit(np.array([math.sin(3.1 * i), math.cos(1.7 * i), math.sin(2.2 * i + 1)]))
        if n % 3:
            rod6(w, c, ax, 40 + 12 * (n % 4), 190 + 60 * (n % 3), t, s, "pillar")
        else:                                                        # a flat diamond, striped
            w.part = "diamond"
            a, b = W.tangent_pair(W.unit(d + 0.5 * ax))
            nn = np.cross(a, b)
            for j in range(3):
                R = 34 + 34 * j
                for k in range(4):
                    g = math.tau * (k + 0.5) / 4
                    o = a * math.cos(g) * 1.25 + b * math.sin(g) * 0.85
                    q = -a * math.sin(g) * 1.25 + b * math.cos(g) * 0.85
                    w.plate(c + o * R, nn, q, (25, 22, np.linalg.norm(q) * R * 1.75), (t, W.BLUE, s)[j])
    w.part = "fallen"                                                # nothing but old ones
    for i in range(40):
        r_ = 120 + 700 * math.sqrt((i * 0.618) % 1)
        a = 2.39996 * i
        y = -math.sqrt(max(0, 1040 ** 2 - r_ * r_))
        c = on_(a, y + 40, r_)
        ax = W.unit(on_(1.7 * i, 0.12 * math.sin(i), 1))
        up = W.unit(-c)
        ax = W.unit(ax - up * (ax @ up))
        L = 150 + 70 * ((i * 0.37) % 1)
        t = (W.BLUE, JADE, W.BLUE, RUBY, W.BLUE, GOLD)[i % 6]
        for e in (-1, 1):
            w.plate(c + np.cross(up, ax) * 17 * e, W.unit(up + np.cross(up, ax) * e * 0.8), ax, (42, 17, L), t)


def fire(w):
    w.part = "crack"                                                 # the bubbles have found them
    for i in range(9):
        a = math.tau * (i + 0.3) / 9
        la = 0.35
        P = []
        for q in range(9):
            la = 0.38 + 0.125 * q
            P.append(at(la, a + 0.13 * math.sin(2.3 * q + 1.7 * i)) * 1098)
        P = [p for p in P if W.unit(p) @ Z < 0.80]
        if len(P) > 2:
            w.rod(P, 40, 26, 88, GOLD if i % 3 else RUBY, normal=UP, taper=lambda t: 0.45 + 0.75 * t)
            for q in (2, 4):
                if q < len(P) - 1:
                    d = W.unit(P[q])
                    s = np.cross(UP, d)
                    e = 1 if (i + q) % 2 else -1
                    w.rod([P[q] + s * 34 * e, P[q] + s * 104 * e + UP * 40, P[q] + s * 150 * e + UP * 110], 22, 20, 74, GOLD, normal=d, taper=lambda t: 1.0 - 0.6 * t)
    w.part = "bubble"
    for i in range(11):
        a = math.tau * (i + 0.15) / 11
        if math.sin(a) > 0.80:
            continue
        for q in range(7):
            y = -560 + 165 * q
            r_ = 560 + 60 * math.sin(1.3 * q + i)
            c = on_(a + 0.10 * math.sin(1.1 * q), y, r_)
            if not 540 < np.linalg.norm(c) < 1060:
                continue
            R = 11 + 5.5 * q
            w.ring(c, on_(a, 0, 1), R, 12, 8 + q, max(6, int(math.tau * R / 24)), JADE if i % 2 else W.BLUE)
    w.part = "new"                                                   # it was very exciting
    pts = []
    for q in range(30):
        t = q / 29
        g = 1.2 + 6.6 * t
        R = 170 + 500 * t
        y = -math.sqrt(max(0, 990 ** 2 - R * R)) + 190 + 60 * math.sin(3 * t)
        pts.append(on_(g, y, R))
    pts = [p for p in pts if np.linalg.norm(p) > 560]
    w.rod(pts, 74, 20, 82, GOLD, normal=UP, taper=lambda t: 1.15 - 0.75 * t)
    w.part = "wall"
    for j in range(21):                                              # slow, like porridge
        la0 = -0.80 + 0.108 * j
        m = max(8, int(math.tau * math.cos(la0) * 1130 / 128))
        way = lambda a: at(la0 + 0.075 * math.sin(3 * a + 0.33 * j) + 0.03 * math.sin(7 * a - 0.5 * j), a) * (1128 - 26 * math.sin(3 * a + 0.33 * j + 1.2))
        for k in range(m):
            a, b = math.tau * k / m, math.tau * (k + 1) / m
            p, q = way(a), way(b)
            c = (p + q) / 2
            if W.unit(c) @ Z > 0.80:
                continue
            w.plate(c, W.unit(c), q - p, (84, 16, np.linalg.norm(q - p) * 0.95), (RUBY if j % 7 == 2 else GOLD if j % 7 == 5 else W.BLUE) if (k + 2 * j) % 9 < 6 else W.BLUE)


def build(w):
    diary(w)
    melt(w)
    fire(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "diary", "pillar", "diamond", "fallen", "crack", "bubble", "new", "wall")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Volcano", "membrane": "Dragonsiege", "cytoplasm": ("Cretaceous", "braid"), "sky": "Firebreathers"}
FLORA = [
    {"species": "VeilLantern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.2},
    {"species": "GhostBells", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Firefly", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Harvestman", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
