"""The dry side of a waterfall, and the people who come home through it without slowing down."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "youjustflythroughit"
SEED = 4359
NAME = "You Just Fly Through It"
DESCRIPTION = "There is a very big waterfall, and behind it there is a cave, and it is the safest place in the world, because nobody in their right mind would come in. You cannot see through it. You cannot hear anything at all. The swifts do it forty times a day. They come along flat out, and shut their wings, and go straight through a wall of falling water, and open them again on the other side, and there they are, a little bit damp, with a mouthful of flies. The core is a nest, made out of moss and spit, and it has got three in it. They have never been outside. They think that the world is round and dark and has a wall that moves, and that every so often it bursts and it is dinner time. In about a week they are going to have to go and find out. Nobody has told them how. Their mother says that you just do not think about it."
ORIGIN = {
    "maker": "a river that fell off something and some very good timing",
    "today": "if you go slowly it will knock you down",
    "needs": "a round cave with a curtain of falling water hung right round it in hundreds of broken strands, swifts bursting in through it with their wings like bent bows and a ring of splash round every hole, small cups of moss stuck to dark pillars with tails sticking out of them, spray coming up from the bottom, wet ferns, and in the middle one enormous nest with three chicks in it who are nothing but mouth",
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


def chicks(w):
    """Nothing but mouth."""
    s = np.cross(UP, FACE)
    w.part = "moss"
    r = np.random.default_rng(8)
    for i in range(1000):
        y0 = 1 - 2 * (i + 0.5) / 1000
        g = 2.39996 * i
        d = np.array([math.sqrt(1 - y0 * y0) * math.cos(g), y0, math.sqrt(1 - y0 * y0) * math.sin(g)])
        rim = 0.30 + 0.05 * math.sin(5 * g)
        if y0 > rim:
            continue
        along = W.unit(np.cross(UP, d) + UP * r.uniform(-0.45, 0.45))
        along = W.unit(along - d * (along @ d))
        w.plate(d * (497 + r.uniform(-4, 16)), W.unit(d + r.normal(0, 0.10, 3)), along, (27, 14, 66), JADE if i % 5 else (GOLD if i % 2 else RUBY))
    w.part = "rim"
    for q in range(4):
        m = 44 + 2 * q
        for k in range(m):
            a = math.tau * (k + 0.5 * (q % 2)) / m
            la = 0.30 + 0.05 * q
            c = at(la, a) * (524 + 16 * (q % 2))
            w.plate(c, W.unit(at(la, a) + UP * 0.4), W.unit(np.cross(UP, c) + UP * (0.18 if k % 2 else -0.18)), (23, 21, 64), (JADE, GOLD, JADE, RUBY)[q])
    for e, (x, h, t) in enumerate(((-0.62, 0.80, RUBY), (0.62, 0.80, RUBY), (0.0, 1.0, RUBY))):
        o = W.unit(UP * h + s * x * 0.86 + FACE * (0.42 if x == 0 else 0.30))
        c = o * 565
        go = W.unit(UP * 0.62 + FACE * 0.86 + s * x * 0.35)
        w.part = "chick"
        ball(w, c, 112, UP, t, 38, 15, skip=lambda q: q @ go > 0.62)
        w.part = "gape"                                              # who are
        p, f, u, v = loose(c + go * 58, UP, go)
        a, b = s, W.unit(np.cross(go, s))
        if b @ UP < 0:
            b = -b
        for i in range(3):
            w.ring(c + go * (92 - 22 * i), go, 84 - 21 * i, 25, 24, 15 - 3 * i, GOLD if i == 0 else RUBY if i == 1 else JADE)
        for q in (-1, 1):
            tip = c + go * (170 if q > 0 else 150) + b * q * 104
            for k in range(5):
                x = (k - 2) / 2.4
                w.rod([c + go * 98 + b * q * 84 * math.sqrt(1 - x * x) + a * 84 * x, tip * 0.55 + (c + go * 98 + b * q * 90 + a * 84 * x) * 0.45, tip + a * 12 * (k - 2)], 25, 10, 38, GOLD, normal=b, taper=lambda t: 1.15 - 0.65 * t)
        w.part = "chickeye"
        for q in (-1, 1):
            d = W.unit(go * 0.45 + b * 0.55 + a * 0.80 * q)
            w.ring(c + d * 122, d, 19, 14, 12, 8, W.BLUE)


def swift(w, c, f, u, k, t, shut=0.0):
    """Wings like a bent bow."""
    p, f, u, s = loose(c, u, f)
    w.part = "swift"
    limb(w, [p(-66 * k, 0), p(-20 * k, 0), p(30 * k, 2 * k), p(66 * k, 0)], 21 * k, t, 24 * k, taper=lambda x: 0.45 + 0.85 * math.sin(math.pi * min(0.88, x + 0.12)))
    w.plate(p(76 * k, 0), u, f, (13 * k, 9 * k, 18 * k), GOLD)
    for e in (-1, 1):
        span = 1 - 0.72 * shut
        w.rod([p(28 * k, 6 * k, 16 * k * e), p(44 * k, 14 * k, 74 * k * e * span), p(12 * k, 17 * k, 142 * k * e * span), p(-52 * k, 8 * k, 196 * k * e * span)], 37 * k, 8, 36 * k, t, normal=u, taper=lambda x: 1.25 - 1.0 * x)
        w.rod([p(-62 * k, 0, 6 * k * e), p(-124 * k, 0, 30 * k * e)], 17 * k, 7, 32 * k, t, normal=u, taper=lambda x: 1.1 - 0.6 * x)


FLY = [(0.62, 170, 0.0), (2.42, 330, 0.0), (0.05, -120, 0.6), (3.05, -60, 0.7), (3.75, 250, 0.1), (4.45, -170, 0.0), (5.05, 300, 0.8), (5.72, -20, 0.1), (0.30, 520, 0.5), (4.1, 560, 0.3), (2.75, -430, 0.2), (5.4, -440, 0.1)]


def curtain(w):
    """A wall that moves."""
    r = np.random.default_rng(10)
    n = 118
    for i in range(n):
        a = math.tau * i / n
        R = 955 + 22 * math.sin(5 * a) + 13 * (i % 2)
        if math.sin(a) > 0.945:                                      # the way in
            continue
        top = math.sqrt(1088 ** 2 - R * R)
        top = min(top + 0, 640)
        y = min(math.sqrt(1092 ** 2 - R * R), 620)
        lo = -y
        while y > lo:
            L = r.uniform(58, 150)
            c = on_(a, y - L / 2, R)
            gone = any(math.hypot(((a - a0 + math.pi) % math.tau - math.pi) * R, (c[1] - y0) * 0.95) < 132 for a0, y0, _ in FLY)
            if not gone:
                w.part = "fall"
                w.plate(c, on_(a, 0, 1), UP, (31, 9, L * 0.86), (W.BLUE, JADE, W.BLUE, JADE, RUBY, W.BLUE, JADE)[(i + int(r.integers(0, 3))) % 7])
            y -= L
    for a0, y0, shut in FLY:
        c, o = on_(a0, y0, 960), on_(a0, 0, 1)
        s = np.cross(UP, o)
        w.part = "splash"
        for k in range(13):
            g = math.tau * k / 13
            v = s * math.cos(g) + UP * math.sin(g)
            w.rod([c + v * 132, c + v * 158 - o * 34, c + v * 196 - o * 60 - UP * 10], 17, 11, 34, (GOLD, W.BLUE, JADE)[k % 3], normal=np.cross(v, o), taper=lambda t: 1.2 - 0.7 * t)
        f = W.unit(-o + s * 0.35 * math.sin(7 * a0) + UP * 0.12 * math.cos(5 * a0))
        swift(w, c - o * (55 if shut > 0.4 else 165), f, W.unit(UP + s * 0.6 * math.sin(3 * a0)), 1.25, RUBY if shut < 0.4 else (GOLD, RUBY)[int(y0) % 2], shut)


def cups(w):
    """Small cups of moss, with tails sticking out."""
    for i in range(16):
        a = math.tau * i / 16 + 0.2
        if math.sin(a) > 0.86:
            continue
        y = (-560, 560)[i % 2]
        R = 800
        w.part = "pillar"
        s = -1 if y > 0 else 1
        base = s * -math.sqrt(1092 ** 2 - R * R)
        w.rod([on_(a, base, R), on_(a, base + s * 150, R - 14), on_(a, base + s * 280, R - 40)], 84, 60, 48, W.BLUE, normal=on_(a, 0, 1), taper=lambda t: 1.15 - 0.75 * t)
        c = on_(a, base + s * 250 + (30 if s > 0 else -60), R - 96)
        w.part = "cup"
        for q in range(4):
            w.ring(c + UP * (18 * q - 34), UP, 26 + 13 * q, 16, 14, 8 + 3 * q, JADE if q % 2 else GOLD)
        w.part = "tail"
        o = -on_(a, 0, 1)
        for e in (-1, 1):
            w.rod([c + UP * 30 + o * 10, c + UP * 66 + o * 76 + np.cross(UP, o) * 26 * e], 17, 7, 36, RUBY, normal=UP, taper=lambda t: 1.1 - 0.6 * t)


def spray(w):
    w.part = "spray"
    r = np.random.default_rng(30)
    for i in range(330):
        a = r.uniform(0, math.tau)
        R = r.uniform(560, 900)
        h = r.exponential(70)
        c = on_(a, -math.sqrt(1085 ** 2 - R * R) + 20 + h, R)
        if np.linalg.norm(c) > 560:
            w.plate(c, W.unit(r.normal(0, 1, 3)), W.unit(UP + r.normal(0, 0.5, 3)), (12, 8, 25), W.BLUE if i % 3 else JADE)
    w.part = "fern"
    for i in range(22):
        a = math.tau * i / 22 + 0.1
        top = on_(a, 860, math.sqrt(1080 ** 2 - 860 ** 2))
        o = -on_(a, 0, 1)
        pts = [top, top + o * 60 - UP * 20, top + o * 110 - UP * 90, top + o * 120 - UP * 190]
        q = W.resample(pts, 26)
        for j in range(len(q) - 1):
            f = W.unit(q[j + 1] - q[j])
            b = np.cross(f, np.cross(UP, o))
            v = np.cross(UP, o)
            L = 62 * (1 - j / len(q)) + 14
            for e in (-1, 1):
                w.plate((q[j] + q[j + 1]) / 2 + v * L * 0.56 * e, b, W.unit(v * e + f * 0.4), (17, 6, L), GOLD if i % 3 == 0 else JADE)


def build(w):
    chicks(w)
    curtain(w)
    cups(w)
    spray(w)
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, base=1156, tall=112, wide=150)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "moss", "rim", "chick", "gape", "chickeye", "swift", "splash", "fall", "cup", "tail", "spray", "fern")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Meander", "membrane": "Neurons", "cytoplasm": ("Backflip", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.05},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Swift", "element": "Mass", "count": 4},
    {"species": "Swallow", "element": "Time", "count": 4},
    {"species": "Mayfly", "element": "Charge", "count": 4},
    {"species": "TreeFrog", "element": "Space", "count": 4},
]
HIVES = []
