"""A long cave with a wall as soft as butter, and a very small girl who has been told that she can."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "sheisonhisshoulders"
SEED = 4603
NAME = "Hold Still, She Is Not Finished"
DESCRIPTION = "If you push your hand along this wall then it leaves four lines. That is all that anybody ever did here. The bears did it first, when they got up in the spring and were stiff. Then some people came with a lamp. There was a girl, and she was five, and she could only reach the low bits, so she said up. And up she went. You can see where he walked, in the floor, with his feet turning out a bit more than they should with the weight. You can see where he stopped. She did four lines all the way along, and then she did them going up and down, and then she did the ceiling. He must have gone round eleven times. The lines are thirteen thousand years old and you can still see that she had a small cut on the second finger. The core is the bit in the middle, where she did a round one, and said that it was him."
ORIGIN = {
    "maker": "soft limestone, bears, and people who came with a lamp",
    "today": "if somebody small says up then you say all right",
    "needs": "a cave whose walls and ceiling are covered all over in long wavy sets of four lines running side by side, looping and crossing, deep straight bear scratches in fives, a mammoth and a horse and a fish drawn with one finger, a man with a small girl on his shoulders reaching up with one hand at the end of a new set of lines, a stone lamp with a flame, a line of footprints, two people waiting with their arms folded, a sleeping bear, and in the middle a round face drawn all in fours with a beard",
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


def him(w):
    """She said that it was him."""
    w.part = "wax"
    side = np.cross(UP, FACE)
    def dent(x, y, d):
        return None if d @ FACE > 0.05 and math.hypot(x, y) < 0.98 else W.BLUE
    coat(w, dent, 900, 488)
    w.part = "face"
    def track(pts, t, n=4, gap=0.052):
        """Four fingers at once: pts in radians on the face."""
        pts = [np.array(p, float) for p in pts]
        for q in range(n):
            o = (q - (n - 1) / 2) * gap
            out = []
            for i, p in enumerate(pts):
                v = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
                v = v / (np.hypot(*v) + 1e-9)
                out.append(spot(FACE, p[0] - v[1] * o, p[1] + v[0] * o, 512)[0])
            for a, b in zip(out, out[1:]):
                w.plate((a + b) / 2, W.unit(a + b), W.unit(b - a), (17, 15, np.linalg.norm(b - a) * 0.96), t)
    ring_ = lambda cx, cy, r, m, wob=0.0: [(cx + r * math.cos(math.tau * i / m), cy + (r + wob * math.sin(3 * math.tau * i / m)) * math.sin(math.tau * i / m)) for i in range(m + 1)]
    track(ring_(0, 0.02, 0.84, 44, 0.05), GOLD)
    for e in (-1, 1):
        track(ring_(0.35 * e, 0.27, 0.155, 18), JADE, 4, 0.052)
        track([(0.13 * e + 0.09 * e * i, 0.56 + 0.03 * math.sin(i)) for i in range(5)], RUBY, 4)
    track([(0.02 + 0.03 * math.sin(2 * i), 0.27 - 0.075 * i) for i in range(5)], GOLD, 3)
    track([(-0.30 + 0.06 * i, -0.24 + 0.02 * math.cos(1.05 * (i - 5))  - 0.09 * (1 - ((i - 5) / 5) ** 2)) for i in range(11)], RUBY, 4)
    for q in range(-3, 4):                                           # a beard
        track([(0.17 * q + 0.03 * math.sin(1.4 * i), -0.50 - 0.075 * i) for i in range(5 - abs(q) // 2)], GOLD if q % 2 else RUBY, 3, 0.044)


def flute(w, path, t, n=4, gap=40, wide=21, lift=1092):
    """Fingers along the wall: path is points (latitude, turn)."""
    P = [at(la, a) for la, a in path]
    for q in range(n):
        o = (q - (n - 1) / 2) * gap
        out = []
        for i, d in enumerate(P):
            v = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]
            s = W.unit(np.cross(d, v))
            out.append(W.unit(d * lift + s * o) * lift)
        for a, b in zip(out, out[1:]):
            c = (a + b) / 2
            if W.unit(c) @ Z > 0.82:
                continue
            w.plate(c, W.unit(c), W.unit(b - a), (wide, 24, np.linalg.norm(b - a) * 0.95), t)


def lines(w):
    """That is all that anybody ever did here."""
    w.part = "flute"
    turns = (JADE, GOLD, W.BLUE, RUBY)
    for j, la in enumerate((-0.72, -0.47, -0.20, 0.08, 0.36, 0.64)):  # all the way along
        a0 = 0.9 * j
        m = int(66 * math.cos(la)) + 8
        flute(w, [(la + 0.072 * math.sin(5 * math.tau * i / m + j) + 0.03 * math.sin(11 * math.tau * i / m), a0 + math.tau * i / m) for i in range(m + 1)], turns[j % 4])
    for j in range(5):                                               # and then she did the ceiling
        cx, cy = 0.25 * math.cos(2.5 * j), 0.25 * math.sin(2.5 * j)
        pts = []
        for i in range(27):
            g = 0.44 * i
            r_ = 0.09 + 0.021 * i
            v = W.unit(UP + X * (cx + r_ * math.cos(g)) * 1.1 + Z * (cy + r_ * math.sin(g)) * 1.1)
            pts.append((math.asin(v[1]), math.atan2(v[2], v[0])))
        if j < 2:
            flute(w, pts, (GOLD, JADE)[j], 3, 36, 19, 1092 - 34 * j)
    w.part = "claw"                                                  # the bears did it first
    for i in range(12):
        a = math.tau * (i + 0.35) / 12
        la = (-0.33, 0.22, -0.06)[i % 3]
        if math.sin(a) > 0.74:
            continue
        flute(w, [(la + 0.075 * (q - 1.5), a + 0.028 * q) for q in range(4)], RUBY, 5, 27, 12, 1046)
    w.part = "beast"                                                 # with one finger
    def draw(c, k, runs, t):
        d = W.unit(c)
        s = np.cross(UP, d)
        s = W.unit(s)
        v = np.cross(d, s)
        for run in runs:
            pts = [d * 1000 + s * x * k + v * y * k for x, y in run]
            w.rod(pts, 20, 15, 36, t, normal=d)
    mam = [[(-150, -90), (-160, 0), (-130, 70), (-70, 92), (-20, 66), (20, 110), (70, 118), (108, 76), (118, 10), (124, -60), (150, -92), (172, -70)], [(-150, -90), (-112, -90), (-104, -30), (-20, -40), (28, -34), (34, -90), (70, -90), (78, -14)], [(100, 0), (150, 6), (178, 44)], [(66, 74), (74, 74)]]
    hor = [[(-140, 20), (-120, 54), (-40, 44), (40, 60), (92, 122), (140, 108), (168, 66), (140, 58), (104, 62), (70, -4), (74, -100)], [(-140, 20), (-126, -96)], [(-100, -96), (-88, -14), (20, -26), (42, -100)], [(-140, 34), (-176, -10), (-170, -60)]]
    fis = [[(-120, 0), (-60, 46), (30, 50), (100, 0), (30, -46), (-60, -40), (-120, 0), (-168, 46), (-160, -46), (-120, 0)], [(56, 14), (64, 14)]]
    draw(at(0.10, 3.32), 1.5, mam, GOLD)
    draw(at(0.02, 5.93), 1.45, hor, JADE)
    draw(at(-0.12, 4.55), 1.5, fis, GOLD)


def folk(w):
    c = np.array([-560.0, -330.0, 560.0])                            # and up she went
    p, f, u, s = loose(c, UP, W.unit(np.array([-0.85, 0, -0.25])))
    w.part = "father"
    k = 2.1
    for e in (-1, 1):
        limb(w, [p(-6 + 16 * e, 0, 20 * e), p(4 + 6 * e, 78, 18 * e)], 17, W.BLUE, 32)
    limb(w, [p(0, 80), p(0, 158)], 32, GOLD, 30, taper=lambda t: 1.0 + 0.15 * t)
    ball(w, p(8, 200), 27, u, GOLD, 22, 9)
    w.part = "girl"
    limb(w, [p(-6, 214), p(-4, 290)], 22, RUBY, 28)
    ball(w, p(2, 326), 25, u, JADE, 20, 9)
    for e in (-1, 1):
        w.rod([p(-2, 222, 22 * e), p(34, 206, 34 * e), p(40, 158, 32 * e)], 14, 14, 32, JADE, normal=s)
        w.plate(p(-16, 330, 34 * e), s, UP, (13, 9, 44), RUBY)
        w.rod([p(6, 146, 34 * e), p(46, 160, 44 * e), p(44, 190, 34 * e)], 14, 14, 30, GOLD, normal=s)
    w.rod([p(0, 282, 18), p(52, 330, 20), p(112, 372, 14)], 12, 12, 34, RUBY, normal=s)
    for q in range(4):                                               # not finished
        w.rod([p(126, 356 + 17 * q, 8), p(150, 360 + 17 * q, -90), p(150, 350 + 17 * q, -190), p(138, 372 + 17 * q, -300)], 10, 9, 38, JADE, normal=f)
    w.part = "print"                                                 # his feet turning out
    for i in range(22):
        a = -0.35 - 0.21 * i
        R = 640
        y = -505
        e = 1 if i % 2 else -1
        o = on_(a, 0, 1)
        g = np.array([math.sin(a), 0, -math.cos(a)])
        q = W.unit(g + o * 0.42 * e)
        c2 = on_(a, y, R + 34 * e)
        w.plate(c2, UP, q, (27, 10, 52), RUBY)
        for z in range(3):
            w.plate(c2 + q * 38 + np.cross(UP, q) * 11 * (z - 1), UP, q, (8, 9, 12), GOLD)
    w.part = "lamp"
    p, f, u, s = loose(np.array([330.0, -520.0, 640.0]), UP, X)
    for r_, y in ((34, 0), (52, 20), (60, 42)):
        w.ring(p(0, y), u, r_, 20, 13, 12, W.BLUE)
    for q in range(5):
        g = math.tau * q / 5
        w.plate(p(13 * math.cos(g), 78, 13 * math.sin(g)), W.unit(f * math.cos(g) + s * math.sin(g)), u, (18, 8, 62), GOLD)
    w.plate(p(0, 124), f, u, (12, 12, 34), RUBY)
    w.part = "waiting"
    for j, (x, z) in enumerate(((470, 520), (590, 400))):
        person(w, np.array([x, -500.0, z]), UP, W.unit(np.array([-0.9, 0, 0.3])), (JADE, RUBY)[j], k=1.9, arms=((0.8, 0.0), (0.8, 0.1)))
    w.part = "bear"                                                  # asleep
    p, f, u, s = loose(np.array([330.0, -640.0, -560.0]), UP, W.unit(np.array([0.9, 0, 0.35])))
    ball(w, p(0, 60), 118, f, GOLD, 40, 14, tall=1.35)
    ball(w, p(176, 24), 62, u, GOLD, 32, 13)
    limb(w, [p(214, 8), p(256, -4)], 27, W.BLUE, 24)
    for e in (-1, 1):
        w.ring(p(168, 92, 42 * e), f, 18, 14, 14, 7, RUBY)
        w.plate(p(222, 40, 28 * e), W.unit(f + s * e), s, (6, 9, 26), RUBY)
        limb(w, [p(90, -40, 70 * e), p(190, -52, 66 * e)], 30, GOLD, 30)


def rock(w):
    w.part = "stone"
    skin(w, lambda d: W.BLUE, bump=lambda d: 16 * math.sin(4 * d[0] + 2) * math.sin(5 * d[1]), count=1100, size=(108, 14, 122), rough=0.05, seed=5, base=1140)


def build(w):
    him(w)
    folk(w)
    lines(w)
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
    Q.first(w, "wax", "face", "flute", "claw", "beast", "father", "girl", "print", "lamp", "waiting", "bear", "stone")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Ribcage", "membrane": "Stitches", "cytoplasm": ("Burr", "layers"), "sky": "Hearth"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Flittermouse", "element": "Mass", "count": 4},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Harvestman", "element": "Space", "count": 4},
]
HIVES = []
