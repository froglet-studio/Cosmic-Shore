"""A lobster pot on the sea bed, and a lobster who could leave whenever she liked."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, eye, floor, limb, loose, mosaic, on_wall, turned

KEY = "comeincomein"
SEED = 1091
NAME = "Come In, Come In"
DESCRIPTION = "A lobster pot, on the bottom, in eleven fathoms. There is a way in at each end, and they are made so that you cannot find the way out again. The core is a lobster, who found it in about a minute, nine years ago. She likes it here. There is a roof, and there is dinner, and somebody comes to the door most evenings and is so pleased to have found the place. She lets them talk. She shows them the way out before Thursday. On Thursdays the rope goes tight, and she holds on to the bottom, and up it all goes into the light, and a man looks in and says, oh, it is you."
ORIGIN = {
    "maker": "hazel sticks, tarred string, and a man called Pender",
    "today": "a cell keeps what comes into it; this one has a hostess",
    "needs": "open all over, so that the sea shows through, and two round doors to fly in by",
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

FACE = W.unit(Z + UP * 0.24)


def pot(w):
    """You can see out. It is not that sort of a trap."""
    w.part = "hoop"
    for la in (-0.98, -0.62, -0.26, 0.10, 0.46, 0.82, 1.12):
        r = 1108 * math.cos(la)
        n = int(round(math.tau * r / 92))
        for k in range(n):
            lo = math.tau * (k + 0.5) / n
            d = at(la, lo)
            if abs(d[0]) > 0.945:
                continue
            w.plate(d * 1108, d, np.cross(UP, d), (36, 30, math.tau * r / n * 0.94), GOLD if abs(la + 0.26) < 0.01 or abs(la - 0.82) < 0.01 else JADE)
    w.part = "net"
    many = 30
    for turn in (-1, 1):
        for k in range(many):
            pts = []
            for t in np.linspace(-1.02, 1.16, 24):
                pts.append(at(t, math.tau * k / many + turn * 1.05 * math.sin(t)) * (1090 + 8 * turn))
            for a, b in zip(pts, pts[1:]):
                m = (a + b) / 2
                if abs(m[0]) / 1090 > 0.93:
                    continue
                w.plate(m, W.unit(m), b - a, (15, 13, float(np.linalg.norm(b - a)) * 0.92), W.BLUE)
    for k in range(many * 2):                                   # knots
        d = at((0.28, -0.44)[k % 2], math.tau * (k + 0.5) / (many * 2))
        if abs(d[0]) < 0.93:
            w.plate(d * 1066, d, UP, (24, 20, 24), JADE)


def doors(w):
    """Easy in."""
    w.part = "door"
    for e in (-1, 1):
        for j in range(8):
            t = j / 7
            r = 322 - 178 * t
            c = X * e * (1108 - 420 * t)
            if j % 2 == 0:
                w.ring(c, X, r, 34, 24, int(r / 8.5), JADE if j else GOLD, fill=0.95)
        for k in range(16):
            g = math.tau * k / 16
            o = UP * math.cos(g) + Z * math.sin(g)
            w.rod([X * e * (1084 - 420 * t) + o * (318 - 178 * t) for t in (0, 0.33, 0.66, 0.97)], 11, 11, 78, W.BLUE, normal=o, fill=0.94)


def rope(w):
    w.part = "rope"
    for e in (0, 2.1, 4.2):
        limb(w, [UP * (1160 - 24 * k) + (X * math.cos(e + 0.75 * k) + Z * math.sin(e + 0.75 * k)) * 27 for k in range(11)], 21, (GOLD, JADE, GOLD)[int(e // 2)], 30)
    for g in np.linspace(0, math.tau, 13)[:-1]:
        o = X * math.cos(g) + Z * math.sin(g)
        w.plate(UP * 1010 + o * 118, UP, o, (54, 34, 150), RUBY)
    w.part = "stone"                                            # to keep it down
    for k in range(3):
        g = math.tau * k / 3 + 0.5
        c = (X * math.cos(g) + Z * math.sin(g)) * 330 - UP * 960
        ball(w, c, 125, UP, W.BLUE, 52, 24, tall=0.62)
    w.part = "bait"                                             # dinner
    c = -Z * 760 + UP * 330
    w.rod([c + UP * 60, c + UP * 560], 9, 9, 54, JADE, normal=X, fill=0.9)
    p, f, u, s = loose(c, X * 0.5 + UP * 0.1, -UP)
    limb(w, [p(-190, 0), p(-100, 0), p(20, 0), p(130, 0)], 62, JADE, 33, lambda t: 0.45 + 0.62 * math.sin(math.pi * min(1, 0.15 + 0.8 * t)))
    ball(w, p(150, 0), 40, f, GOLD, 24, 12)
    for e in (-1, 1):
        for j in range(4):
            w.plate(p(-220 - 34 * j, e * (22 + 26 * j)), s, W.unit(-f + u * e * 0.7), (30, 13, 42), GOLD)


def lobster(w):
    """You will have a sandwich."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        a, n = spot(FACE, -e * 0.24, 0.42, 474)
        b = a + n * 90 + UP * 90 + side * e * 16
        limb(w, [a, b], 22, RUBY, 28)
        ball(w, b + UP * 24, 44, UP, GOLD, 25, 13)
        w.plate(b + UP * 26 + FACE * 48, FACE, UP, (22, 14, 30), JADE)
    w.part = "feeler"
    for e in (-1, 1):
        a, n = spot(FACE, -e * 0.44, 0.34, 480)
        a = W.unit(FACE + side * e * 0.44 + UP * 0.34) * 480
        pts = [a, a + n * 130 + UP * 170, a + n * 120 + UP * 330 + side * e * 130, a + UP * 420 + side * e * 330 - Z * 30, UP * 560 + side * e * 740 - Z * 120]
        limb(w, pts, 16, RUBY, 34, lambda t: 1.5 - 1.1 * t)
    w.part = "mouth"
    for k in range(-3, 4):
        q, m = spot(FACE, 0.095 * k, -0.16 + 0.014 * k * k, 474)
        w.plate(q, m, UP, (42, 24, 26), GOLD)
    w.part = "claw"
    for e, big in ((-1, 0.82), (1, 1.05)):
        a = W.unit(side * e * 0.95 + FACE * 0.45 - UP * 0.15) * 486
        b = side * e * 690 + FACE * 250 - UP * 150
        c = side * e * 580 + FACE * 480 - UP * 20
        limb(w, [a, b, c], 42, RUBY, 40, lambda t: 1.0 - 0.18 * math.sin(math.pi * t))
        up = W.unit(UP + side * e * 0.55 + FACE * 0.25)
        limb(w, [c, c + up * 90 * big, c + up * 200 * big - side * e * 20], 76 * big, RUBY, 36, lambda t: 0.72 + 0.36 * math.sin(math.pi * t))
        t0 = c + up * 200 * big
        limb(w, [t0 + side * e * 34 * big, t0 + up * 100 * big + side * e * 62 * big, t0 + up * 190 * big + side * e * 16 * big], 40 * big, RUBY, 28, lambda t: 1.15 - 0.85 * t)
        limb(w, [t0 - side * e * 38 * big, t0 + up * 74 * big - side * e * 76 * big, t0 + up * 146 * big - side * e * 34 * big], 27 * big, GOLD, 26, lambda t: 1.15 - 0.8 * t)
    w.part = "leg"
    for e in (-1, 1):
        for k in range(4):
            d = W.unit(side * e + FACE * (0.42 - 0.42 * k) - UP * 0.44)
            limb(w, [d * 476, d * 620 + UP * 90, d * 730 - UP * 120, d * 740 - UP * 300], 20, RUBY, 36, lambda t: 1.3 - 0.8 * t)
    w.part = "tail"
    for k in range(6):
        d = W.unit(-FACE * math.cos(0.30 + 0.26 * k) - UP * math.sin(0.30 + 0.26 * k) * (1 if k < 9 else 1))
        c = d * (500 + 26 * k)
        half = 210 - 20 * k
        for j in range(-3, 4):
            q = W.unit(d + side * j * 0.115 * (1 - 0.08 * k)) * (508 + 20 * k)
            w.plate(q, W.unit(q + np.cross(side, d) * 90), side, (118, 20, 55 - 2 * k), GOLD if j in (-3, 3) else RUBY)
    c = W.unit(-FACE * 0.02 - UP) * 640
    for j in range(-2, 3):
        o = W.unit(FACE * 0.8 - UP * 0.35 + side * 0.55 * j)
        w.plate(c + o * 90, W.unit(np.cross(o, side) + side * 0.01), o, (78, 17, 150), JADE if j % 2 else GOLD)


def crab(w, c, look, team, trim, size=1.7):
    """So pleased to have found the place."""
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, size)
    w.part = "crab"
    ball(b, p(0, 0), 46, u, team, 21, 12, tall=0.55)
    for e in (-1, 1):
        b.rod([p(32, 16, e * 16), p(38, 46, e * 18)], 8, 8, 14, team, normal=s, fill=0.93)
        ball(b, p(38, 54, e * 18), 10, u, trim, 9, 7)
        for k in range(3):
            limb(b, [p(12 - 18 * k, -2, e * 42), p(14 - 24 * k, 30, e * 76), p(16 - 30 * k, -34, e * 98)], 6, team, 17)
        limb(b, [p(30, 2, e * 38), p(64, 10, e * 62), p(76, 44, e * 46)], 10, team, 16)
        for z in (-1, 1):
            b.rod([p(78, 56, e * 46 + z * 6), p(80, 74, e * 46 + z * 18), p(80, 92, e * 46 + z * 9)], 13, 11, 19, trim, normal=f, fill=0.94)


def guests(w):
    crab(w, X * 700 - UP * 470 + Z * 260, W.unit(-X * 0.8 + Z * 0.9), GOLD, JADE, 1.8)
    crab(w, -X * 640 - UP * 560 + Z * 360, W.unit(X * 0.7 + Z * 0.6), JADE, GOLD, 1.5)
    w.part = "starfish"
    for d, team, r in ((at(0.30, 1.05), JADE, 1.0), (at(-0.42, 2.25), GOLD, 1.2), (at(0.55, -2.0), GOLD, 1.1), (at(-0.15, -0.95), JADE, 1.2)):
        u, v = W.tangent_pair(d)
        c = d * 1046
        for k in range(5):
            o = u * math.cos(math.tau * k / 5) + v * math.sin(math.tau * k / 5)
            limb(w, [c, c + o * 70 * r - d * 8, c + o * 140 * r + d * 16], 31 * r, team, 28, lambda t: 1.1 - 0.75 * t)
    w.part = "visitor"                                          # a hermit crab in somebody's teacup, at the door
    c = X * 800 + UP * 0
    p, f, u, s = loose(c, UP, -X + Z * 0.3)
    b = Big(w, c, 1.35)
    turned(b, p(-18, 4), W.unit(u * 0.7 - f * 0.7), [(-34, 24), (-20, 40), (30, 48), (42, 50)], lambda t, q: W.BLUE if t < 0.75 else JADE, course=17, pane=17, thick=9)
    b.ring(p(-30, 66), s, 21, 13, 9, 9, JADE, fill=0.93)
    ball(b, p(24, 0), 24, u, RUBY, 15, 10)
    for e in (-1, 1):
        ball(b, p(40, 28, e * 12), 9, u, GOLD, 8, 7)
        for k in range(3):
            limb(b, [p(30 - 12 * k, -10, e * 20), p(46 - 18 * k, 4, e * 42), p(50 - 20 * k, -36, e * 50)], 5, RUBY, 14)


def shell(d):
    f = float(d @ FACE)
    if f > 0.86 and d[1] < 0.35:
        return GOLD if d[1] < -0.12 else RUBY
    a = math.asin(np.clip(float(d[1]), -1, 1))
    return None if abs(math.sin(4.2 * a + 0.4)) < 0.30 or f < -0.25 else RUBY


def build(w):
    lobster(w)
    guests(w)
    rope(w)
    doors(w)
    pot(w)
    w.part = "floor"
    floor(w, UP, FLOOR, shell)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.2 and d[1] > -0.2:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.64, -0.80)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1050, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "claw", "mouth", "tail", "feeler", "leg", "visitor", "crab", "bait", "starfish", "rope", "stone", "door", "hoop", "net")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 930 + X * 260 + UP * 330, UP * 0, UP, 108),
    "hostess": eye(FACE * 1020 + UP * 30, UP * 30, UP, 92),
    "door": eye(Z * 330 + X * 420 + UP * 220, X * 1060 + UP * 0, UP, 104),
    "crab": eye(X * 420 - UP * 230 + Z * 640, X * 710 - UP * 470 + Z * 240, UP, 88),
    "tail": eye(-Z * 830 - UP * 330 + X * 260, -UP * 200, UP, 104),
    "above": eye(UP * 880 + Z * 330, UP * 0, Z, 104),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Buoys", "cytoplasm": ("Lobsterpot", "streams"), "sky": "Currents"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Isopod", "Mass"), ("Olm", "Space"), ("Firefly", "Charge"), ("Harvestman", "Time"))]
HIVES = []
