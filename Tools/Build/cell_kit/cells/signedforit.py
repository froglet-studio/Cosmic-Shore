"""A long way down a salt mine, where they have put all of the paintings."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, line

KEY = "signedforit"
SEED = 5134
NAME = "Nobody Has Looked to See What Is in It"
DESCRIPTION = "They came on the milk lorry. There was a war on, and somebody said that you could not leave all that up on the walls with the windows shaking, and so they took it down in one night, and they left the frames where they had to, and they drove without any lights. It is very dry in a salt mine. It is always the same. There are eleven thousand paintings, in racks, a mile of them, and there is a man with a torch who says good night to the ones that he likes. There is a lady in a blue hat who follows him about with her eyes. There is a horse who does not. There is a very small one of an egg, and he thinks that it is the best thing that anybody has ever done. They play cards on a crate that has got the most famous person in the world in it. They have had a mouse. The core came last. It took nineteen men and a gun carriage. It is wrapped up in all the blankets from a hotel, with four hundred yards of rope round, and the label has got wet, and all it says now is, This Way Up. They have never liked to look. There is one toe sticking out. It is the size of a sheep. On Sundays somebody dusts it."
ORIGIN = {
    "maker": "a museum, in a hurry, in the dark",
    "today": "if you cannot read the label then keep it dry and be polite to it",
    "needs": "a tall round salt cavern with smooth white walls in wavy stripes, wooden racks of paintings in gold frames all the way round, on edge and facing out, ladies and gentlemen with big collars, ships, a horse, a bowl of fruit, a cow under a tree, one egg, crates with arrows on them and straw coming out, a marble hand and a marble head sitting on the floor, rolled up carpets, a harp in a sheet, a small railway truck with a clock on it, two men playing cards on a box with a lamp, a mouse, one man on a ladder with a torch, and in the middle a colossal round parcel in sacking tied with rope both ways, with a knot, a big label, and one enormous marble toe sticking out at the bottom",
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


AX = W.unit(np.array([0.16, 0.95, 0.26]))


def parcel(w):
    """They have never liked to look."""
    u = W.unit(np.cross(AX, Z)); v = np.cross(AX, u)
    w.part = "sacking"
    def skin_(x, y, d):
        p, q = d @ u, d @ v
        return JADE if (int((d @ AX + 1) * 9) + int((math.atan2(q, p) + 7) * 4.2)) % 5 == 0 else W.BLUE
    coat(w, skin_, 1300, 490)
    w.part = "rope"
    for k in range(4):
        g = math.pi * k / 4 + 0.30; e = u * math.cos(g) + v * math.sin(g)
        w.rod([(AX * math.cos(t) + e * math.sin(t)) * 522 for t in np.linspace(0, math.tau, 74)], 44, 30, 44, RUBY, normal=lambda p: W.unit(p))
    for h in (-0.45, 0.05, 0.52):
        r = math.sqrt(1 - h * h); w.rod([(AX * h + (u * math.cos(t) + v * math.sin(t)) * r) * 548 for t in np.linspace(0, math.tau, 76)], 40, 24, 44, RUBY, normal=lambda p: W.unit(p))
    w.part = "knot"
    w.ring(AX * 560, AX, 66, 44, 40, 14, RUBY)
    for e in (-1, 1):
        w.rod([AX * 590 + u * e * (50 + 110 * math.sin(t)) * 1.0 + v * 70 * math.sin(2 * t) + AX * 60 * math.sin(t) for t in np.linspace(0.1, 3.0, 12)], 32, 28, 40, GOLD, normal=AX); w.rod([AX * 580 + v * 40 * e, AX * 566 + v * 150 * e + u * 40, AX * 500 + v * 270 * e + u * 60], 30, 26, 42, GOLD, normal=AX)
    w.part = "label"
    c, m = spot(FACE, 0.20, 0.10, 600); t = W.unit(UP + X * 0.18 - m * ((UP + X * 0.18) @ m)); s = np.cross(t, m)
    for i in range(-2, 3):
        for j in range(-1, 2):
            w.plate(c + s * 56 * i + t * 56 * j, m, t, (53, 12, 53), GOLD)
    for i in (-1, 0, 1):                                             # this way up
        w.rod([c + m * 16 + s * 78 * i - t * 54, c + m * 16 + s * 78 * i + t * 24], 15, 11, 36, RUBY, normal=m)
        for e in (-1, 1):
            w.rod([c + m * 16 + s * (78 * i + 30 * e) + t * 24, c + m * 16 + s * (78 * i + 7 * e) + t * 58], 14, 11, 34, RUBY, normal=m)
    w.rod([c + s * 150 + t * 20, c + s * 210 + t * 70 - m * 30], 9, 9, 40, GOLD, normal=m)
    w.part = "toe"
    b, _ = spot(FACE, -0.20, -0.62, 500); d = W.unit(b * 0.6 / 500 + Z * 0.8 - UP * 0.1)
    w.rod([b + d * 30, b + d * 110, b + d * 170], 150, 128, 54, W.BLUE, normal=UP, taper=lambda q: 0.95 + 0.25 * math.sin(math.pi * q)); ball(w, b + d * 214, 80, UP, W.BLUE, 34, 20, skip=lambda q: q @ d < 0.1)
    w.plate(b + d * 236 + UP * 76, W.unit(UP + d * 0.5), d, (92, 14, 80), JADE)


def picture_(w, c, o, W_, H, kind, t):
    """A painting that stands at c and looks along o."""
    s = np.cross(UP, o); t2 = {JADE: RUBY, RUBY: GOLD, GOLD: JADE}[t]
    w.part = "gold frame"
    for e in (-1, 1):
        w.rod([c + s * W_ / 2 * e, c + s * W_ / 2 * e + UP * H], 20, 22, 70, GOLD, normal=o); w.rod([c - s * (W_ / 2 - 14) + UP * (0 if e < 0 else H), c + s * (W_ / 2 - 14) + UP * (0 if e < 0 else H)], 20, 22, 70, GOLD, normal=o)
    w.part = "painting"
    m = c + UP * H / 2 + o * 6; bk = -o * 12
    w.plate(m + bk + UP * H * 0.22, o, s, (H * 0.40, 9, W_ - 34), W.BLUE if kind != 1 else JADE); w.plate(m + bk - UP * H * 0.21, o, s, (H * 0.40, 9, W_ - 34), JADE if kind in (1, 3, 5) else W.BLUE)
    if kind in (0, 4):                                               # somebody, with a collar
        ball(w, m + UP * H * 0.12, H * 0.13, UP, W.BLUE, 17, 9, skip=lambda d: d @ o < 0); w.ring(m - UP * H * 0.05, UP, H * 0.12, 13, 13, 9, W.BLUE); w.plate(m - UP * H * 0.23, o, UP, (H * 0.36, 15, H * 0.28), t)
        for e in (-1, 1):
            w.plate(m + UP * H * 0.13 + o * H * 0.14 + s * 9 * e, o, UP, (8, 7, 9), t)
        w.ring(m + UP * H * 0.24, UP, H * 0.17, 9, 14, 11, t)
    elif kind == 1:                                                  # a ship
        w.rod([m - s * 40 - UP * H * 0.10, m - UP * H * 0.13, m + s * 40 - UP * H * 0.10], 22, 14, 34, RUBY, normal=o)
        for j in (-1, 0, 1):
            w.plate(m + s * 25 * j + UP * H * 0.08, o, UP, (21, 10, H * 0.25), W.BLUE)
    elif kind == 2:                                                  # a horse
        q = m - UP * H * 0.02; w.rod([q - s * 36, q + s * 30], 34, 16, 34, t, normal=o); w.rod([q + s * 32 + UP * 8, q + s * 48 + UP * 42], 20, 14, 28, t, normal=o); w.rod([q + s * 46 + UP * 46, q + s * 74 + UP * 34], 15, 14, 26, t, normal=o)
        for x in (-32, -18, 14, 27):
            w.rod([q + s * x - UP * 18, q + s * (x + 4) - UP * 58], 9, 10, 36, t, normal=o)
    elif kind == 3:                                                  # a bowl of fruit
        w.rod([m - s * 36 - UP * 14, m - UP * 34, m + s * 36 - UP * 14], 20, 15, 34, t2, normal=o)
        for j in range(4):
            ball(w, m + s * (-24 + 16 * j) + UP * (6 + 10 * (j % 2)), 12, UP, (RUBY, GOLD, t)[j % 3], 10, 6)
    else:                                                            # one egg
        ball(w, m - UP * 6, 21, UP, W.BLUE, 15, 9, tall=1.3)


def racks(w):
    A0, A1 = math.pi / 2 + 0.60, math.pi / 2 + math.tau - 0.60; m = 0
    for q in range(4):
        y = -560 + 252 * q; R = 860
        w.part = "rack"
        for k in range(38):
            a = A0 + (A1 - A0) * (k + 0.5) / 38; w.plate(on_(a, y, R), UP, on_(a + math.pi / 2, 0, 1), (120, 18, (A1 - A0) * R / 38 * 0.93), W.BLUE)
        N = 25
        for k in range(N):
            h = math.sin(12.9898 * m + 6) * 43758.5453; h -= math.floor(h); a = A0 + (A1 - A0) * (k + 0.5) / N; kind = (0, 1, 2, 3, 4, 0, 1)[m % 7] if m != 31 else 5; m += 1
            c = on_(a, y + 22, R - 8); o = W.unit(-on_(a, 0, 1) + UP * 0.0)
            picture_(w, c, o, 118 + 36 * h, 150 + 38 * h, kind, (JADE, RUBY, GOLD)[m % 3])
    w.part = "rack"
    for k in range(13):
        a = A0 + (A1 - A0) * k / 12; w.rod([on_(a, -620, R + 74), on_(a, 440, R + 74)], 30, 30, 104, JADE if k % 2 else RUBY, normal=on_(a, 0, 1))
    w.part = "salt wall"
    for q in range(11):
        th = 0.44 + 0.105 * q; n = max(6, int(44 * math.cos(th)))
        for k in range(n):
            a = math.tau * (k + 0.5 * (q % 2)) / n; d = np.array([math.cos(th) * math.cos(a), math.sin(th), math.cos(th) * math.sin(a)])
            if d @ FACE < 0.82:
                w.plate(d * 1095, d, UP, (math.tau * 1095 * math.cos(th) / n * 0.92, 17, 108), JADE if math.sin(5 * th * 3 + 0.9 * math.sin(3 * a)) > 0.55 else W.BLUE)


def down_here(w):
    w.part = "salt floor"
    for i in range(-8, 9):
        for j in range(-8, 9):
            x, z = 104.0 * i + 52 * (j % 2), 92.0 * j
            if 190 < math.hypot(x, z) < 790:
                w.plate(np.array([x, -716.0, z]), UP, X, (98, 15, 86), W.BLUE)
    def crate(c, f, L, t):
        s = np.cross(UP, f); w.part = "crate"
        for e in (-1, 1):
            for j in range(3):
                w.plate(c + s * L / 2 * e + UP * (20 + 40 * j), s * e, f, (36, 13, L), W.BLUE); w.plate(c + f * L / 2 * e + UP * (20 + 40 * j), f * e, s, (36, 13, L * 0.9), W.BLUE)
            for g in (-1, 1):
                w.plate(c + s * L / 2 * e + f * L / 2 * g + UP * 60, W.unit(s * e + f * g), UP, (24, 14, 130), t)
        for j in range(3):
            w.plate(c + UP * 132 + f * (j - 1) * L / 3, UP, s, (L / 3 * 0.92, 13, L), W.BLUE)
    c = np.array([-330.0, -700.0, 590.0]); f = W.unit(np.array([0.3, 0, 1.0])); crate(c, f, 150, GOLD)
    w.part = "two men playing cards"
    for e, t in ((-1, RUBY), (1, JADE)):
        s = np.cross(UP, f); b = c + s * 150 * e; w.rod([b + UP * 60, b + UP * 150], 70, 54, 46, t, normal=f); ball(w, b + UP * 192, 34, UP, W.BLUE, 22, 13); w.ring(b + UP * 214, UP, 36, 20, 14, 11, t)
        for g in (-1, 1):
            w.rod([b + UP * 140 + f * 36 * g, b - s * 40 * e + UP * 120 + f * 34 * g, b - s * 76 * e + UP * 156 + f * 10 * g], 18, 18, 36, t, normal=UP); w.rod([b + f * 18 * g + UP * 48, b - s * 60 * e + f * 24 * g + UP * 44, b - s * 60 * e + f * 24 * g - UP * 4], 24, 22, 38, W.BLUE, normal=f)
        for j in range(4):
            w.plate(b - s * 86 * e + UP * 176 + f * (-24 + 16 * j), s * e, W.unit(UP + f * (j - 1.5) * 0.25), (14, 5, 27), GOLD if j % 2 else W.BLUE)
    w.part = "lamp"
    q = c + UP * 146; w.ring(q + UP * 22, UP, 20, 40, 8, 8, GOLD); w.ring(q + UP * 54, UP, 30, 16, 13, 9, RUBY)
    crate(np.array([420.0, -700.0, 560.0]), W.unit(np.array([-0.5, 0, 1.0])), 170, RUBY); crate(np.array([560.0, -700.0, 330.0]), W.unit(np.array([0.2, 0, 1.0])), 140, JADE)
    w.part = "straw"
    for j in range(22):
        g = 2.4 * j; w.rod([np.array([420.0, -560.0, 560.0]) + on_(g, 0, 40), np.array([420.0, -530.0 + 20 * math.sin(j), 560.0]) + on_(g, 0, 96)], 6, 6, 34, GOLD, normal=UP)
    w.part = "marble hand"
    c = np.array([110.0, -700.0, 660.0]); w.ring(c + UP * 20, UP, 48, 36, 20, 11, JADE); w.rod([c + UP * 40, c + UP * 116], 84, 40, 36, W.BLUE, normal=Z)
    for j in range(4):
        w.rod([c + X * (-33 + 22 * j) + UP * 124, c + X * (-38 + 25 * j) + UP * (186 + 16 * math.sin(math.pi * (j + 1) / 5))], 18, 18, 30, W.BLUE, normal=Z)
    w.rod([c + X * 46 + UP * 74, c + X * 92 + UP * 118], 21, 20, 30, W.BLUE, normal=Z)
    w.part = "man on a ladder with a torch"
    a, b = np.array([-560.0, -700.0, 420.0]), np.array([-640.0, 180.0, 460.0]); s = W.unit(np.cross(b - a, np.array([1.0, 0, 1.0])))
    for e in (-1, 1):
        w.rod([a + s * 42 * e, b + s * 42 * e], 14, 14, 84, GOLD, normal=X)
    for q in range(12):
        w.plate(a + (b - a) * (q + 0.5) / 12, W.unit(np.cross(s, b - a)), s, (12, 13, 74), GOLD)
    p = a + (b - a) * 0.62 + X * 56 + Z * 10; w.rod([p - UP * 80, p - UP * 6], 44, 36, 36, JADE, normal=X); w.rod([p, p + UP * 80], 62, 46, 40, RUBY, normal=X); ball(w, p + UP * 118, 31, UP, W.BLUE, 20, 13); w.rod([p + UP * 66 + Z * 20, p + UP * 90 + Z * 70], 17, 17, 32, RUBY, normal=X); w.ring(p + UP * 96 + Z * 88, Z, 15, 30, 9, 7, GOLD)
    w.part = "light of a torch"
    for j in range(7):
        g = math.tau * j / 7; o = X * math.cos(g) + UP * math.sin(g); w.rod([p + UP * 96 + Z * 116 + o * 20, p + UP * 120 + Z * 210 + o * 70], 9, 6, 46, GOLD, normal=o)
    w.part = "rolled carpet"
    for j in range(3):
        c = np.array([-130.0 + 30 * j, -668.0 + 56 * (j == 1), 720.0 - 52 * j]); w.rod([c - X * 110, c + X * 110], 52, 48, 40, lambda k, n: (RUBY, GOLD)[k % 2], normal=UP)
    w.part = "mouse"
    c = np.array([240.0, -694.0, 700.0]); w.rod([c, c + X * 34], 24, 22, 20, JADE, normal=UP); w.plate(c + X * 48, X, UP, (13, 18, 13), JADE); w.rod([c - X * 14, c - X * 60 + UP * 14], 6, 6, 24, RUBY, normal=UP)


def build(w):
    parcel(w)
    down_here(w)
    racks(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "sacking", "rope", "knot", "label", "toe", "gold frame", "painting", "rack", "salt wall", "salt floor", "crate", "two men playing cards", "lamp", "straw", "marble hand", "man on a ladder with a torch", "light of a torch", "rolled carpet", "mouse")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Minehead", "membrane": "Goldmine", "cytoplasm": ("Procession", "even"), "sky": "Lanterns"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Harvestman", "element": "Space", "count": 4},
]
HIVES = []
