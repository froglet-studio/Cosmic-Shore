"""A very deep round hole in the frozen north, which was not there on Thursday."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "holdingthatin"
SEED = 5011
NAME = "It Has Been Holding That In"
DESCRIPTION = "There was a small round hill, and the reindeer used to stand on it. It had been getting bigger, but slowly, and nobody had liked to mention it. The ground there has been frozen for forty thousand years, and it had something in it that it had been meaning to let go of. It had been holding it since the mammoths. Well, it was a warm summer. You cannot hold a thing like that for ever. At ten to five on Friday morning it went, and a lump of field as big as a post office went up in the air and came down in the next valley, and people heard it sixty miles off and said, was that you? Now there is a hole. It is as round as a cup and it goes down and down, and the sides are ice in stripes, like a sweet. Dr. Petrova has gone down on a rope to have a sniff. The reindeer have come to look. They are standing all the way round the edge with their necks out, and not one of them is going to say anything. The core is what came out. It feels very much better. It has gone a bit pink."
ORIGIN = {
    "maker": "a warm summer and some old grass",
    "today": "if it is round and new then stand back",
    "needs": "a deep smooth round shaft with walls of ice in stripes going round and down, a high rim of thrown earth and grass all round the top, thirty reindeer in a ring looking over the edge with great branching antlers, big lumps of field turning over in the air with the grass still on, a woman on a rope with a glass jar and a clip on her nose, water running down in ribbons, a mammoth's tusk sticking out of the side, a small tent and a helicopter up at the edge, icicles, and in the middle a round cloud of a face with puffed cheeks, very relieved, and a hand over its mouth",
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


def pardon(w):
    """It has gone a bit pink."""
    w.part = "puff"
    lumps = [(W.unit(np.array(v)), r) for v, r in (((0.0, 1, 0.25), 0.62), ((0.8, 0.55, 0.1), 0.56), ((-0.8, 0.55, 0.1), 0.56), ((0.95, -0.25, 0.2), 0.58), ((-0.95, -0.25, 0.2), 0.58), ((0.4, -0.95, 0.1), 0.60), ((-0.4, -0.95, 0.1), 0.60), ((0.3, 0.3, -1), 0.75), ((-0.5, -0.3, -1), 0.72), ((0.0, 0.05, 1), 0.86))]
    m = 34
    for i in range(m):
        la = -math.pi / 2 + math.pi * (i + 0.5) / m
        n = max(5, int(math.tau * math.cos(la) * 505 / 50))
        for k in range(n):
            d = at(la, math.tau * (k + 0.5 * (i % 2)) / n)
            g, c = min(((math.acos(max(-1, min(1, d @ c))) / r, c) for c, r in lumps), key=lambda q: q[0])
            x, y = d @ X, d[1]
            t = W.BLUE
            if d @ FACE > 0 and any(math.hypot((x - 0.54 * e) / 0.20, (y + 0.14) / 0.17) < 1 for e in (-1, 1)):
                t = RUBY
            elif g > 0.93:
                t = JADE
            w.plate(d * (488 + 40 * math.sqrt(max(0, 1 - min(1, g) ** 2))), W.unit(d + (d - c) * 0.6), UP - d * d[1], (43, 20, 43), t)
    w.part = "eye"                                                   # shut, with relief
    for e in (-1, 1):
        P = [spot(FACE, (0.33 + 0.18 * x) * e, 0.16 + 0.12 * (1 - x * x), 566)[0] for x in np.linspace(-1, 1, 9)]
        w.rod(P, 40, 30, 32, GOLD, normal=FACE)
        P = [spot(FACE, (0.16 + 0.34 * t) * e, 0.50 + 0.10 * math.sin(math.pi * t), 566)[0] for t in np.linspace(0, 1, 6)]
        w.rod(P, 36, 28, 36, GOLD, normal=FACE)
    w.part = "mouth"
    p, n = spot(FACE, 0.02, -0.26, 562)
    w.ring(p, n, 74, 32, 28, 15, GOLD)
    w.part = "hand"
    p, n = spot(FACE, 0.24, -0.52, 590)
    a = W.unit(np.cross(UP, n))
    v = np.cross(n, a)
    ball(w, p, 60, v, JADE, 26, 13, tall=0.8)
    for q in range(4):
        g = -0.15 - 0.30 * q
        o = -a * math.cos(g) + v * math.sin(-g)
        w.rod([p + o * 58 + n * 16, p + o * 104 + n * 24, p + o * 144 + n * 10], 25, 23, 32, JADE, normal=n)
    w.rod([p + a * 40 - v * 40, p + a * 110 - v * 110, p + a * 190 - v * 150 - n * 70], 52, 46, 46, JADE, normal=n)


def shaft(w):
    w.part = "ice"                                                   # in stripes, like a sweet
    rows = 25
    for q in range(rows):
        y = -930 + 1500 * (q + 0.5) / rows
        r = math.sqrt(1132 ** 2 - y * y)
        n = int(math.tau * r / 98)
        t = W.BLUE if q % 4 in (0, 1, 2) else (JADE, RUBY, GOLD)[(q // 4) % 3]
        for k in range(n):
            a = math.tau * (k + 0.5 * (q % 2)) / n
            yy = y + 34 * math.sin(2 * a + 0.8) + 13 * math.sin(5 * a)
            c = on_(a, yy, math.sqrt(max(1, 1132 ** 2 - yy * yy)))
            if c[2] > 0.80 * 1132:
                continue
            w.plate(c, W.unit(c), on_(a + math.pi / 2, (34 * 2 * math.cos(2 * a + 0.8) + 65 * math.cos(5 * a)) / r, 1), (53, 22 if t == W.BLUE else 36, math.tau * r / n * 0.93), t)
    w.part = "rim"
    for q in range(3):
        for k in range(54):
            a = math.tau * (k + 0.5 * (q % 2)) / 54
            y = 610 + 34 * q + 30 * abs(math.sin(4.3 * k + q))
            r = 800 + 50 * q
            c = on_(a, y, r)
            if np.linalg.norm(c) > 1125:
                continue
            w.plate(c, W.unit(UP * 0.8 + on_(a, 0, 0.5 * math.sin(3.1 * k))), W.unit(on_(a + math.pi / 2, 0.4 * math.sin(2 * k), 1)), (58, 52, 78), GOLD if k % 2 else W.BLUE)
    w.part = "grass"
    for k in range(110):
        a = 2.399 * k
        c = on_(a, 652, 780 + 34 * math.sin(3 * k))
        w.rod([c, c + UP * 40 + on_(a, 0, -16)], 12, 8, 38, JADE, normal=on_(a, 0, 1), taper=lambda t: 1.2 - 0.8 * t)


def reindeer(w, c, f, k, t):
    s = W.unit(np.cross(UP, f))
    p = lambda x, y, z=0.0: c + f * x * k + UP * y * k + s * z * k
    w.rod([p(-84, 104), p(-20, 100), p(44, 108)], 54 * k, 50 * k, 44 * k, t, normal=UP)
    for e in (-1, 1):
        for x in (-74, 34):
            w.rod([p(x, 72, 19 * e), p(x + 4, 0, 19 * e)], 15 * k, 15 * k, 36 * k, t, normal=f)
    w.rod([p(48, 116), p(92, 124), p(130, 108)], 34 * k, 32 * k, 34 * k, W.BLUE, normal=s)       # necks out
    w.rod([p(134, 108), p(160, 74), p(172, 44)], 29 * k, 27 * k, 30 * k, t, normal=s, taper=lambda x: 1.15 - 0.4 * x)
    w.plate(p(178, 26), f, s, (12 * k, 13 * k, 19 * k), RUBY if t != RUBY else JADE)
    for e in (-1, 1):
        P = [p(126, 128, 12 * e), p(104, 178, 40 * e), p(122, 236, 62 * e), p(166, 272, 58 * e)]
        w.rod(P, 11 * k, 11 * k, 34 * k, GOLD, normal=f)
        for q, (x, y, z) in enumerate(((112, 200, 48), (128, 244, 62))):
            w.rod([p(x, y, z * e), p(x + 34, y + 12 - 26 * (q == 0), (z + 12) * e)], 10 * k, 10 * k, 26 * k, GOLD, normal=UP)


def herd(w):
    w.part = "reindeer"                                              # not one of them is going to say anything
    n = 25
    for i in range(n):
        a = 2.36 + 4.70 * i / (n - 1)
        c = on_(a, 668, 800 + 14 * math.sin(3 * i))
        reindeer(w, c, W.unit(-on_(a, 0, 1) + on_(a + math.pi / 2, 0, 0.35 * math.sin(2.7 * i))), 0.94, (RUBY, W.BLUE, GOLD, W.BLUE)[i % 4])


def air(w):
    w.part = "lump"                                                  # with the grass still on
    for i, (a, y, r, R) in enumerate(((0.40, 330, 760, 92), (2.72, 400, 740, 104), (3.70, 260, 700, 82), (4.60, 420, 640, 96), (5.60, 300, 720, 86), (0.05, -40, 800, 70), (3.10, 0, 800, 78), (4.95, 20, 720, 66), (3.95, -240, 740, 60), (5.95, -300, 740, 64))):
        c = on_(a, y, r)
        up = W.unit(UP + on_(2.4 * i, 0, 0.9))
        ball(w, c, R, up, W.BLUE, 30, 26, tall=0.7)
        s, v = W.tangent_pair(up)
        for k in range(12):
            g = 2.399 * k
            q = R * 0.72 * math.sqrt((k + 0.5) / 12)
            b = c + up * (R * 0.70 * math.sqrt(max(0.1, 1 - (q / R) ** 2)) + 18) + (s * math.cos(g) + v * math.sin(g)) * q
            w.rod([b, b + up * 34], 13, 9, 32, JADE if i % 2 else GOLD, normal=s, taper=lambda t: 1.2 - 0.7 * t)
    w.part = "petrova"
    c = np.array([-520.0, -230.0, 560.0])
    g = W.unit(np.array([0.7, 0, 0.7]))
    person(w, c, UP, g, RUBY, legs=GOLD, k=2.4, arms=((1.5, 0.1), (2.5, 0.2)))
    w.ring(c + UP * 205, UP, 36, 34, 14, 10, GOLD)
    w.plate(c + UP * 178 + g * 42, W.unit(np.cross(UP, g)), UP, (17, 14, 34), JADE)
    b = c + UP * 128 + g * 110
    for q in range(2):
        w.ring(b + UP * 27 * q, UP, 24, 24, 9, 9, W.BLUE)
    w.plate(b + UP * 46, UP, g, (38, 12, 38), JADE)
    w.rod([c + UP * 150, c + np.array([-20.0, 420, -30.0]), c + np.array([-60.0, 830, -90.0])], 11, 11, 50, GOLD, normal=Z)
    w.part = "tusk"
    c = on_(0.16, -330, 1060)
    P = [c, c + np.array([-130.0, 20, 60]), c + np.array([-250.0, 100, 90]), c + np.array([-310.0, 220, 60]), c + np.array([-280.0, 330, 20])]
    w.rod(P, 56, 54, 52, GOLD, normal=Z, taper=lambda t: 1.2 - 0.85 * t)
    w.part = "ribbon"
    for i in range(15):
        a = 0.1 + math.tau * i / 15
        if math.sin(a) > 0.74:
            continue
        P = [on_(a + 0.03 * math.sin(1.7 * q + i), 520 - 100 * q, math.sqrt(1080 ** 2 - (520 - 100 * q) ** 2)) for q in range(6 + i % 5)]
        w.rod(P, 30, 10, 56, W.BLUE if i % 3 else JADE, normal=on_(a, 0, 1))
    w.part = "helicopter"
    p, f, u, s = loose(np.array([310.0, 800.0, 360.0]), W.unit(UP + X * 0.2), W.unit(np.array([-0.8, 0, 0.5])))
    ball(w, p(0, 0), 62, u, RUBY, 26, 16, tall=0.85)
    w.rod([p(-54, 12), p(-130, 26), p(-200, 40)], 28, 26, 46, RUBY, normal=u, taper=lambda t: 1.1 - 0.5 * t)
    w.ring(p(-206, 48, 14), s, 26, 10, 10, 9, GOLD)
    w.rod([p(0, 58), p(0, 84)], 16, 16, 26, GOLD, normal=f)
    for q in range(4):
        o = f * math.cos(math.pi * q / 2 + 0.4) + s * math.sin(math.pi * q / 2 + 0.4)
        w.rod([p(0, 92) + o * 16, p(0, 92) + o * 176], 24, 8, 54, GOLD, normal=u)
    for e in (-1, 1):
        w.rod([p(-60, -66, 40 * e), p(66, -66, 40 * e)], 11, 11, 42, JADE, normal=u)


def build(w):
    pardon(w)
    air(w)
    herd(w)
    shaft(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "puff", "eye", "mouth", "hand", "ice", "rim", "grass", "reindeer", "lump", "petrova", "tusk", "ribbon", "helicopter")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Suds", "membrane": "Bigjelly", "cytoplasm": ("Underice", "rays"), "sky": "Warmerbynow"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "FrostFlower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.35},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Lacewing", "element": "Time", "count": 4},
    {"species": "Swallow", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
