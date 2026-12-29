"""A round house on the grass in the middle of winter, and it is made of a sheep."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "thelambcomesin"
SEED = 4751
NAME = "The Lamb Comes In When It Is Minus Thirty"
DESCRIPTION = "The nearest other house is a day away, if the horse is in the mood. There is no wood, because there are no trees, so the walls are felt, and the felt is wool, and the wool is most of the sheep. It has got no corners. That is so that the wind has nothing to hold on to. The poles are orange and they all lean on the same ring in the middle of the roof, and there is nothing holding up the ring but the poles. Everybody in this family can put it up in an hour. Tonight it is minus thirty. The door is so cold that it has fur on it. So the lamb comes in, the small one, and it has gone straight into the best bed and will not be moved. The horse has been looking in at the door for some time. The core is the stove. It is burning what the cows left, which does not smell, whatever you have been told. If you put your ear on the floor you can hear the ground creak. If you put your ear on the lamb you can hear the ground creak and also the lamb."
ORIGIN = {
    "maker": "forty sheep and an hour",
    "today": "if it is minus thirty then the lamb comes in",
    "needs": "the inside of a round felt house with a crossed lattice wall and felt behind it, sixty painted roof poles coming together on a wheel with the stars in it, patterned bands, painted chests and beds with a patchwork quilt, a lamb in the best bed, a horse putting its head round the painted door, a kettle, bowls, a fiddle with a horse's head on it, a family with a baby, boots, a saddle, a carpet of patterns on the floor, and in the middle a round iron stove with a fire in its mouth and a pipe going up through the wheel",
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


def stove(w):
    """It is burning what the cows left."""
    w.part = "iron"
    def skin_(x, y, d):
        if abs(x) < 0.60 and -0.42 < y < 0.42 and d @ FACE > 0:
            return None
        return JADE if abs(y - 0.62) < 0.07 or abs(y + 0.62) < 0.07 else W.BLUE
    coat(w, skin_, 1080, 492)
    w.part = "rivet"
    for y in (0.62, -0.62):
        for k in range(22):
            d = at(y, math.tau * k / 22)
            w.plate(d * 520, d, UP, (26, 20, 26), GOLD)
    w.part = "mouth"                                                 # the door of it, and the fire
    for k in range(26):
        g = math.tau * (k + 0.5) / 26
        c, s = math.cos(g), math.sin(g)
        q = 1 / max(abs(c) ** 4 + abs(s) ** 4, 1e-6) ** 0.25
        p, n = spot(FACE, 0.62 * c * q, 0.44 * s * q, 514)
        p2, _ = spot(FACE, 0.62 * math.cos(g + 0.05) * q, 0.44 * math.sin(g + 0.05) * q, 514)
        w.plate(p, n, p2 - p, (40, 32, 62), RUBY)
    w.part = "fire"
    for i in range(11):
        x0 = -0.50 + 0.10 * i
        h = 0.40 + 0.26 * abs(math.sin(2.3 * i + 0.7))
        P = [spot(FACE, x0 + 0.05 * math.sin(3.0 * t + i), -0.36 + h * t, 500)[0] for t in np.linspace(0, 1, 5)]
        w.rod(P, 46, 16, 48, GOLD if i % 3 else RUBY, normal=FACE, taper=lambda t: 1.1 - 0.9 * t)
    w.part = "pipe"
    for i in range(9):
        w.ring(UP * (516 + 62 * i), UP, 66, 54, 15, 12, RUBY if i in (0, 4, 8) else JADE)
    w.part = "kettle"
    p, f, u, s = loose(on_(1.10, 470, 300), W.unit(on_(1.10, 700, 300)), X)
    for y, r in ((0, 58), (30, 70), (62, 62), (92, 38)):
        w.ring(p(0, y), u, r, 29, 13, 13, GOLD)
    ball(w, p(0, 122), 15, u, RUBY, 14, 7)
    w.rod([p(66, 30), p(108, 60), p(132, 98)], 22, 22, 32, GOLD, normal=s, taper=lambda t: 1.1 - 0.4 * t)
    w.rod([p(-52, 70), p(-40, 156), p(40, 156), p(52, 70)], 12, 12, 36, RUBY, normal=s)


def house(w):
    """Nothing is holding up the ring but the poles."""
    TOP, WAL = 940, 330
    w.part = "pole"
    N = 44
    for k in range(N):
        a = math.tau * (k + 0.5) / N
        P = [on_(a, WAL + (TOP - WAL) * t, 1000 - 790 * t) for t in (0, 0.25, 0.5, 0.75, 1.0)]
        P = [p if np.linalg.norm(p) < 1120 else p * 1120 / np.linalg.norm(p) for p in P]
        w.rod(P, 27, 27, 92, GOLD if k % 4 else RUBY, normal=UP)
    w.part = "wheel"
    for R, t in ((222, RUBY), (120, JADE)):
        w.ring(UP * 962, UP, R, 34, 32, int(math.tau * R / 52), t)
    for k in range(8):
        o = on_(math.tau * k / 8, 0, 1)
        w.rod([UP * 966 + o * 134, UP * 962 + o * 200], 24, 18, 60, GOLD, normal=UP)
    w.part = "felt"
    for q in range(8):                                               # the roof
        f_ = (q + 0.5) / 8
        y, R = WAL + (TOP - WAL) * f_ + 60, 1018 - 770 * f_
        m = max(8, int(math.tau * R / 104))
        for k in range(m):
            a = math.tau * (k + 0.5 * (q % 2)) / m
            if math.sin(a) > 0.80 and q < 2:
                continue
            c = on_(a, y, R)
            L = np.linalg.norm(c)
            if L > 1150:
                c = c * 1150 / L
            w.plate(c, W.unit(on_(a, 0, 1) * 0.62 + UP * 0.78), on_(a + math.pi / 2, 0, 1), (90, 12, 97), W.BLUE if q % 4 != 1 else (JADE if k % 2 else W.BLUE))
    w.part = "lattice"
    M = 46
    for k in range(M):
        for e in (-1, 1):
            a0 = math.tau * k / M
            P = []
            for q in range(5):
                y = -430 + 700 * q / 4
                a = a0 + e * 0.42 * (q / 4 - 0.5)
                P.append(on_(a, y, 985 + 9 * e))
            if all(math.sin(math.atan2(p[2], p[0])) < 0.78 for p in P) and not any(abs(W.unit(p - UP * p[1]) @ DOOR_) > 0.955 and p @ DOOR_ > 0 for p in P):
                w.rod(P, 22, 11, 88, RUBY, normal=on_(a0, 0, 1))
    w.part = "band"
    for y, R in ((300, 1040), (-452, 1015)):
        m = int(math.tau * R / 66)
        for k in range(m):
            a = math.tau * k / m
            if math.sin(a) < 0.80:
                w.plate(on_(a, y, R), on_(a, 0, 1), UP, (60, 16, 56), (GOLD, JADE, W.BLUE)[k % 3])
    for q in range(6):                                               # felt behind the lattice
        y = -370 + 118 * q
        m = 58
        for k in range(m):
            a = math.tau * (k + 0.5 * (q % 2)) / m
            if math.sin(a) < 0.80 and on_(a, 0, 1) @ DOOR_ < 0.955:
                w.plate(on_(a, y, 1052), on_(a, 0, 1), UP, (108, 11, 110), W.BLUE)


DOOR_ = W.unit(np.array([1.0, 0, -0.18]))


def horse(w):
    """It has been looking in for some time."""
    o = DOOR_
    g = np.cross(UP, o)
    w.part = "door"
    for e in (-1, 1):
        w.rod([o * 960 + g * 230 * e - UP * 440, o * 960 + g * 230 * e + UP * 210], 48, 42, 72, GOLD, normal=o)
        for q in range(5):                                           # one leaf open each side
            for x in range(2):
                w.plate(o * (925 - 70 * x) + g * (262 + 32 * x) * e + UP * (-372 + 118 * q), W.unit(g - o * 0.4 * e), UP, (72, 14, 110), JADE if (q + x) % 2 else RUBY)
    w.rod([o * 960 + g * -250 + UP * 232, o * 960 + g * 250 + UP * 232], 52, 42, 70, GOLD, normal=o)
    w.part = "horse"
    p, f, u, s = loose(o * 900 - UP * 60, UP, -o)
    limb(w, [p(-60, -170), p(-10, -40), p(50, 70)], 92, RUBY, 50, lambda t: 1.15 - 0.45 * t)
    ball(w, p(82, 110), 72, u, RUBY, 36, 14)
    limb(w, [p(110, 96), p(160, 36), p(196, -14)], 50, RUBY, 36, lambda t: 1.1 - 0.35 * t)
    w.plate(p(222, -40), W.unit(f - u * 0.6), s, (64, 16, 76), W.BLUE)
    for e in (-1, 1):
        w.rod([p(66, 172, 34 * e), p(62, 234, 44 * e)], 28, 13, 40, RUBY, normal=f, taper=lambda t: 1.2 - 0.7 * t)
        ball(w, p(124, 122, 54 * e), 15, u, GOLD, 14, 7)
        ball(w, p(236, -36, 20 * e), 9, u, JADE, 10, 5)
    for q in range(6):
        w.plate(p(66 - 30 * q, 186 - 34 * q), W.unit(u + f * -0.6), s, (52, 15, 30), JADE)
    w.plate(p(128, 150), W.unit(f + u * 0.8), u, (30, 13, 62), W.BLUE)


def bed(w, a, t1, t2, who=None):
    o = on_(a, 0, 1)
    g = on_(a + math.pi / 2, 0, 1)
    w.part = "bed"
    c = o * 830 - UP * 470
    for e in (-1, 1):
        for q in range(3):
            w.plate(c + g * 236 * e + UP * (60 * q - 10), g, o, (55, 26, 190), t1 if q != 1 else GOLD)
    for q in range(7):
        for x in range(3):
            w.plate(c + g * (66 * (q - 3)) + o * (62 * (x - 1)) + UP * (36 + 8 * math.sin(2 * q)), UP, g, (58, 26, 60), (t1, W.BLUE, t2, GOLD)[(q + 3 * x) % 4])
        w.plate(c + g * (66 * (q - 3)) - o * 106 - UP * 14, o, g, (72, 18, 62), t2 if q % 2 else t1)
    if who == "lamb":
        w.part = "lamb"
        p, f, u, s = loose(c + UP * 66 - o * 40, W.unit(UP * 0.9 - o * 0.3), W.unit(g * 0.8 - o * 0.5))
        ball(w, p(-30, 34), 62, u, W.BLUE, 24, 24)
        ball(w, p(46, 74), 30, u, JADE, 20, 9)
        ball(w, p(40, 104), 20, u, W.BLUE, 16, 14)
        for e in (-1, 1):
            w.rod([p(40, 84, 26 * e), p(34, 74, 60 * e)], 20, 9, 34, JADE, normal=u)
            ball(w, p(70, 80, 13 * e), 6, u, GOLD, 7, 5)
            w.rod([p(20, 10, 26 * e), p(76, 2, 26 * e)], 15, 13, 28, JADE, normal=u)


def family(w):
    bed(w, 3.30, RUBY, JADE, "lamb")
    bed(w, 5.05, JADE, RUBY)
    w.part = "chest"
    for a, y, t in ((4.18, -420, GOLD), (4.18, -270, RUBY)):
        o = on_(a, 0, 1)
        g = on_(a + math.pi / 2, 0, 1)
        for i in range(5):
            for q in range(2):
                w.plate(o * 830 + g * 74 * (i - 2) + UP * (y + 68 * (q - 0.5)), o, g, (62, 24, 68), t if (i + q) % 2 else (W.BLUE if i != 2 else JADE))
    w.part = "folk"
    person(w, np.array([480.0, -590.0, 560.0]), UP, W.unit(np.array([-0.8, 0, -0.5])), JADE, k=2.3, arms=((1.1, 0.1), (1.1, 0.0)))
    person(w, np.array([-480.0, -590.0, 560.0]), UP, W.unit(np.array([0.8, 0, -0.5])), RUBY, k=2.2, arms=((0.8, 0.1), (0.8, 0.1)))
    ball(w, np.array([-420.0, -440.0, 520.0]), 30, UP, GOLD, 18, 9, tall=1.4)
    person(w, np.array([-620.0, -560.0, 330.0]), UP, W.unit(np.array([0.8, 0, 0.3])), GOLD, k=1.5, arms=((1.1, 1.0), (0.2, -0.5)))
    w.part = "fiddle"                                                # with a horse's head on it
    p, f, u, s = loose(np.array([330.0, -640.0, 700.0]), W.unit(np.array([0.35, 0.9, -0.1])), Z)
    for q in range(5):
        b = 118 - 10 * q
        w.plate(p(0, 24 + 30 * q), f, s, (27, 34, b), GOLD if q != 2 else W.BLUE)
    w.rod([p(0, 164), p(0, 380)], 20, 20, 46, RUBY, normal=f)
    w.rod([p(0, 384), p(0, 414, 10), p(0, 402, 52)], 32, 24, 32, JADE, normal=f)
    for e in (-1, 1):
        w.rod([p(24, 30, 9 * e), p(24, 372, 9 * e)], 5, 5, 72, W.BLUE, normal=f)
    w.part = "carpet"
    for i, d in enumerate(W.fibonacci(1500)):
        if d[1] < -0.50 and d @ Z < 0.8:
            r = 1040
            x, z = d[0] * r, d[2] * r
            R = math.hypot(x, z)
            g = math.atan2(z, x)
            k = 0.5 + 0.5 * math.cos(8 * g + 0.012 * R)
            t = RUBY if 640 < R < 740 else GOLD if k > 0.80 else JADE if k < 0.18 else W.BLUE
            w.plate(d * r, d, np.cross(d, X), (74, 12, 74), t)


def build(w):
    stove(w)
    horse(w)
    family(w)
    house(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "iron", "rivet", "mouth", "fire", "pipe", "kettle", "pole", "wheel", "felt", "lattice", "band", "door", "horse", "bed", "lamb", "chest", "folk", "fiddle", "carpet")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Armillary", "membrane": "Biggestsnowman", "cytoplasm": ("Haircut", "rings"), "sky": "Rime"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Harvestman", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
