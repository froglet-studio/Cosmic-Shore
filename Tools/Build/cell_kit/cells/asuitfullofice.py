"""A cave of crystals as long as buses, a thousand feet under a silver mine, and it is hot."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, angle, line

KEY = "asuitfullofice"
SEED = 5079
NAME = "You Have Got Ten Minutes and a Suit Full of Ice"
DESCRIPTION = "Two brothers were digging for silver, and they broke through a wall, and one of them put his lamp in. He did not say anything for a while. Then he said, you had better come and look at this. They are as clear as gin and as thick as trees. They go from the floor to the roof and from this wall to that one, straight through each other, and it took them half a million years, one hair at a time, and nobody was in a hurry. It is so hot and so wet that your breath turns to water inside you. So you put on a waistcoat with ice in the pockets, and a mask that blows, and they start a clock. You have got ten minutes. At four minutes your pencil goes soft. At seven you can not do sums. At nine everybody finds that they have started telling the biggest one about their mother. There is a very small crystal down by the door, as long as your thumb, and it would like to know if it is big yet. The core is a professor. She has got one minute left and she has only just thought of the question."
ORIGIN = {
    "maker": "hot water that kept perfectly still for half a million years",
    "today": "if your pencil goes soft then go up",
    "needs": "a rough hot cave crossed from side to side by huge straight beams of clear crystal with six flat sides and pointed ends, some as wide as a road, lying across each other at every angle, bunches of small sharp ones on the floor, people in orange suits with hoses and lamps climbing along the beams, a fan and a big clock with one hand, a tent of pipes with cold air in it, a pencil bent like a banana, two miners looking in at a hole, one very small crystal by the door with a flag, and in the middle a head in a round mask, all steamed up, with an ice bag on top",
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


def professor(w):
    """She has only just thought of the question."""
    w.part = "suit"
    def skin_(x, y, d):
        if d @ FACE > 0:
            r = math.hypot(x, y / 0.86)
            if r < 0.70:
                if any(math.hypot(x - 0.27 * e, y - 0.12) < 0.15 for e in (-1, 1)) or math.hypot(x / 0.16, (y + 0.32) / 0.11) < 1:
                    return None
                return W.BLUE
        return RUBY if abs(d[0]) < 0.13 or abs(d[1] + 0.25) < 0.07 else GOLD
    coat(w, skin_, 1300, 490)
    w.part = "mask"
    for R, t, wd in ((0.76, JADE, 50), (0.88, W.BLUE, 40)):
        n = 40
        for k in range(n):
            g = math.tau * k / n
            p, m = spot(FACE, R * math.cos(g), 0.86 * R * math.sin(g), 526 if R < 0.8 else 516)
            w.plate(p, m, X * -math.sin(g) + UP * math.cos(g), (wd, 34, 60), t)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.27 * e, 0.12, [(74, 22, RUBY), (48, 24, W.BLUE), (22, 24, JADE)], 512)
        P = [spot(FACE, 0.27 * e + 0.15 * (t - 0.5) * 2, 0.36 + 0.05 * math.sin(math.pi * t) + 0.05 * e * (t - 0.5), 518)[0] for t in np.linspace(0, 1, 5)]
        w.rod(P, 26, 24, 34, RUBY, normal=FACE)
    w.part = "mouth"
    for q in range(14):
        g = math.tau * q / 14
        p, m = spot(FACE, 0.145 * math.cos(g), -0.32 + 0.095 * math.sin(g), 512)
        w.plate(p, m, X * -math.sin(g) + UP * math.cos(g) * 0.7, (26, 26, 32), RUBY)
    w.part = "drop"
    for i in range(9):
        x, y = -0.50 + 0.125 * i, -0.02 + 0.42 * math.sin(2.4 * i)
        if abs(x) < 0.2 and -0.45 < y < 0.3:
            continue
        p, m = spot(FACE, x, y, 530)
        w.rod([p + UP * 26, p, p - UP * 24], 19, 18, 26, JADE, normal=FACE, taper=lambda t: 0.6 + 0.8 * t)
    w.part = "ice bag"
    for q in range(5):
        R = (250, 280, 250, 170, 80)[q]
        m = max(7, int(math.tau * R / 74))
        for k in range(m):
            g = math.tau * (k + 0.5 * (q % 2)) / m
            c = UP * (505 + 46 * q) + on_(g, 0, R)
            if np.linalg.norm(c) < 520:
                c = c * 520 / np.linalg.norm(c)
            w.plate(c, W.unit(on_(g, 0.2 + 0.45 * q, 1)), on_(g + math.pi / 2, 0, 1), (48, 22, 66), JADE if (k + q) % 3 else W.BLUE)
    w.ring(UP * 742, UP, 34, 40, 50, 8, GOLD)
    w.part = "hose"
    for e in (-1, 1):
        w.rod([spot(FACE, 0.62 * e, -0.58, 520)[0], X * 420 * e - UP * 470 + Z * 260, X * 560 * e - UP * 420 - Z * 60, X * 470 * e - UP * 260 - Z * 330], 64, 54, 42, JADE, normal=lambda v: W.unit(v))


def beam(w, a, b, R, t, tip=True):
    """Six flat sides, and a point on the end."""
    f = W.unit(b - a)
    L = np.linalg.norm(b - a)
    u = W.unit(np.cross(f, UP if abs(f[1]) < 0.9 else X)); v = np.cross(f, u)
    n = max(1, int(L / 190))
    for j in range(6):
        g = math.tau * (j + 0.5) / 6
        d = u * math.cos(g) + v * math.sin(g)
        s = np.cross(f, d)
        for q in range(n):
            c = a + f * L * (q + 0.5) / n + d * R * 0.866
            if 520 < np.linalg.norm(c) < 1100:
                w.plate(c, d, f, (R * 0.90, 13, L / n * 0.94), t if j % 3 else W.BLUE)
        if tip:
            c = b + f * R * 0.62 + d * R * 0.46
            if 520 < np.linalg.norm(c) < 1100:
                w.plate(c, W.unit(d + f * 0.72), W.unit(f - d * 0.72), (R * 0.55, 13, R * 1.35), t if j % 3 else W.BLUE)


def crystals(w):
    w.part = "beam"                                                  # from this wall to that one
    B = [((-1000, -330, -250), (-250, 700, 560), 92, JADE), ((980, -420, -330), (230, 560, 700), 84, JADE), ((-900, 420, -330), (640, 660, -560), 78, W.BLUE), ((-640, -720, -400), (-760, 640, -90), 96, W.BLUE), ((760, -600, -420), (620, 760, -80), 88, JADE),
         ((-880, -480, 330), (300, -640, 760), 70, RUBY), ((960, -160, 230), (500, -720, -500), 66, W.BLUE), ((-200, -940, -420), (560, 130, -860), 82, JADE), ((-560, -560, -760), (-100, 620, -760), 74, RUBY), ((1000, 330, -90), (330, 860, 300), 60, RUBY),
         ((-1010, 170, 60), (-560, -720, 420), 62, JADE), ((-460, 900, -300), (-820, 260, 420), 56, RUBY), ((240, -900, 400), (930, -230, 460), 60, JADE)]
    for a, b, R, t in B:
        beam(w, np.array(a, float), np.array(b, float), R, t)
    w.part = "small crystal"
    for i in range(46):
        g = 2.399 * i
        r = 420 + 560 * ((i * 0.618) % 1)
        y = -math.sqrt(max(0, 1010 ** 2 - r * r)) * (0.93 if i % 5 else -0.93)
        if abs(y) < 300:
            continue
        c = on_(g, y, r)
        d = W.unit(-c / np.linalg.norm(c) + 0.7 * on_(g * 3.1, 0.2 * math.sin(i), 1))
        beam(w, c, c + d * (130 + 70 * (i % 3)), 24 + 7 * (i % 3), (JADE, W.BLUE, RUBY, JADE)[i % 4])


def cave(w):
    w.part = "rock"
    n = 760
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n
        g = 2.39996 * i
        d = np.array([math.sqrt(1 - y * y) * math.cos(g), y, math.sqrt(1 - y * y) * math.sin(g)])
        if d[2] > 0.62 and abs(d[1]) < 0.62 or (d @ W.unit(np.array([-0.8, 0.30, -0.10]))) > 0.988:
            continue
        r = 1062 + 34 * math.sin(5 * d[0] + 3 * d[1]) + 16 * math.sin(11 * d[2])
        t = W.unit(np.cross(d, np.array([0.3, 1.0, 0.2])))
        w.plate(d * r, W.unit(d + 0.30 * t * math.sin(7 * i)), t, (112, 22, 124), GOLD if i % 41 == 0 else W.BLUE)


def visitors(w):
    w.part = "explorer"
    P = [((-640, -90, 470), (0.7, 0, 0.3)), ((-880, -300, 300), (0.6, 0, 0.6)), ((700, -330, 330), (-0.7, 0, 0.4)), ((350, 520, 660), (-0.4, 0, -0.7)), ((-330, -560, 700), (0.3, 0, -0.8)), ((800, 60, -330), (-0.5, 0, 0.8)), ((-150, 760, -400), (0.2, 0, 0.9))]
    for i, (c, f) in enumerate(P):
        c = np.array(c, float); f = W.unit(np.array(f, float))
        person(w, c, UP, f, GOLD, legs=GOLD, k=1.5, arms=((1.3, 0.2 * i % 1), (0.3, 0.9)))
        w.ring(c + UP * 160 + f * 30, f, 26, 16, 14, 8, JADE)
        w.rod([c + UP * 120 - f * 34, c + UP * 60 - f * 84, c + UP * 90 - f * 160], 17, 16, 36, RUBY, normal=UP)
    w.part = "clock"                                                 # one hand is enough
    c = np.array([-800.0, 130.0, -470.0]) * 0.98
    o = W.unit(-c); u = W.unit(np.cross(UP, o)); v = np.cross(o, u)
    w.ring(c, o, 150, 34, 26, 22, GOLD)
    for k in range(10):
        g = math.tau * k / 10
        w.plate(c + (u * math.cos(g) + v * math.sin(g)) * 112 + o * 8, o, u * math.cos(g) + v * math.sin(g), (17, 12, 40), RUBY)
    w.rod([c + o * 12, c + o * 12 + W.unit(u * 0.35 + v) * 104], 22, 15, 36, W.BLUE, normal=o)
    w.part = "pencil"                                                # at four minutes
    c = np.array([460.0, -480.0, 680.0])
    w.rod([c + X * (170 * math.cos(g)) + UP * (120 * math.sin(g)) for g in np.linspace(0.2, 2.6, 9)], 40, 38, 44, GOLD, normal=Z, taper=lambda t: 1.0 if t < 0.85 else 1.0 - 4.5 * (t - 0.85))
    ball(w, c + X * 176 + UP * 10, 21, UP, RUBY, 17, 11)


def build(w):
    professor(w)
    visitors(w)
    crystals(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "suit", "mask", "eye", "mouth", "drop", "ice bag", "hose", "beam", "small crystal", "rock", "explorer", "clock", "pencil")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Minehead", "membrane": "Fangs", "cytoplasm": ("Procession", "braid"), "sky": "Notthefishone"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Harvestman", "element": "Mass", "count": 4},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "CaveFish", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
