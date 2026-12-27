"""A cave where the winds are kept in sacks, and somebody has been in and had a look."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "whountiedthat"
SEED = 4409
NAME = "Who Untied That One"
DESCRIPTION = "All of the winds live here when they are not wanted. They have got a sack each. The old man ties them up with string at the end of the day and hangs them on a hook, and they grumble a bit, and then they go to sleep. There is the one off the sea, which is always damp. There is the one that slams doors. There is a very small one that only goes down people's necks. You are not to touch them. There is a notice. A sailor was in here last week, and he was told not to touch them, and he had a good look at the notice, and he said that he quite understood. And then he went off to have his dinner, and that sack over there is flat. The core is the big one. It does not come out very often. It has got two ropes on it, and eleven patches, and it has heard the little one go, and it has just taken a deep breath."
ORIGIN = {
    "maker": "some string, a notice and a nosy sailor",
    "today": "if there is a notice saying do not touch then somebody will",
    "needs": "a windy round cave hung with fat tied sacks on hooks and more of them standing about in heaps, patched and stitched and bulging, one flat empty sack with its string undone and a great ribbon of wind pouring out of it and going round and round the whole cave, carrying off hats and papers and an umbrella and a chair and a very surprised hen, an old man holding on to his beard and a hook with both hands, and the biggest sack of all in the middle with two ropes round it",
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


def big(w):
    """It has just taken a deep breath."""
    s = np.cross(UP, FACE)
    w.part = "sacking"
    PATCH = [(spot(FACE, x, y, 1)[1], k, t) for x, y, k, t in ((-0.36, 0.20, 0.17, JADE), (0.30, -0.10, 0.20, RUBY), (-0.10, -0.42, 0.16, JADE), (0.52, 0.42, 0.13, JADE), (-0.75, -0.25, 0.18, RUBY), (0.95, -0.35, 0.18, JADE))]
    PATCH += [(at(la, a), 0.2, t) for la, a, t in ((0.2, 3.9, RUBY), (-0.3, 4.9, JADE), (0.35, 5.6, RUBY), (-0.5, 0.1, JADE), (0.1, 3.0, JADE))]
    rows = 27
    for i in range(rows):
        la = -math.pi / 2 + math.pi * (i + 0.5) / rows
        n = max(3, int(math.tau * math.cos(la) * 497 / 60))
        for k in range(n):
            a = math.tau * (k + 0.5 * (i % 2)) / n
            d = at(la, a)
            if any(abs((d - p) @ np.cross(UP, p)) < kk and abs((d - p) @ UP) < kk and d @ p > 0.5 for p, kk, t in PATCH):
                continue
            if 0.34 < la < 0.46 or -0.30 < la + 0.04 * math.sin(3 * a) < -0.20:
                continue
            fold = 0.4 * math.sin(14 * a) * max(0, la)
            w.plate(d * (496 + 14 * math.sin(14 * a) * max(0, la)), W.unit(d + np.cross(UP, d) * fold), W.unit(np.cross(UP, d)), (55, 14, 54), GOLD)
    for p, kk, t in PATCH:
        x = W.unit(np.cross(UP, p))
        y = np.cross(p, x)
        w.part = "patch"
        m = max(2, round(kk * 500 * 2 / 58))
        for i in range(m):
            for j in range(m):
                d = W.unit(p + x * kk * 0.93 * (2 * (i + 0.5) / m - 1) + y * kk * 0.93 * (2 * (j + 0.5) / m - 1))
                w.plate(d * 506, d, x, (54, 15, 54), t)
        w.part = "stitch"
        for i in range(m * 2):
            for e in (-1, 1):
                q = kk * (2 * (i + 0.5) / (2 * m) - 1)
                for u, v in ((x, y), (y, x)):
                    d = W.unit(p + u * q + v * kk * e)
                    w.plate(d * 522, d, v, (9, 12, 34), W.BLUE)
    w.part = "cord"                                                  # two ropes
    for q, (la, amp) in enumerate(((0.40, 0.0), (-0.25, 0.04))):
        pts = [at(la - amp * math.sin(3 * a), a) * 524 for a in np.linspace(0, math.tau, 80)]
        for j in range(2):
            o = [p + UP * (13 * (2 * j - 1)) for p in pts]
            w.rod(o, 24, 24, 46, RUBY if j == q else JADE, normal=lambda c: W.unit(c))
    w.part = "neck"
    for q in range(5):
        w.ring(UP * (520 + 34 * q), UP, (120, 88, 108, 150, 196)[q], 32, 17, 20, GOLD if q != 1 else RUBY)
    for e in (-1, 1):                                                # and a bow
        c = UP * 556 + FACE * 100
        w.rod([c, c + s * 70 * e + UP * 60 + FACE * 30, c + s * 150 * e + UP * 40 + FACE * 20, c + s * 120 * e - UP * 20 + FACE * 40, c + FACE * 30], 26, 15, 44, RUBY, normal=FACE)
        w.rod([c + FACE * 20, c + s * 60 * e - UP * 80 + FACE * 50, c + s * 90 * e - UP * 170 + FACE * 40], 24, 14, 46, RUBY, normal=FACE)


def sack(w, c, k, t, t2, lean=0.0, hung=True):
    up = W.unit(UP + X * lean)
    w.part = "sack"
    ball(w, c, 74 * k, up, lambda o: t2 if abs(o @ X - 0.3) < 0.34 and abs(o @ up) < 0.36 and o @ Z > 0 else t, 38 * k, 12, tall=1.12)
    w.part = "tie"
    w.ring(c + up * 88 * k, up, 25 * k, 15 * k, 11, 9, t2)
    w.ring(c + up * 110 * k, up, 42 * k, 24 * k, 10, 12, t)
    if hung:
        w.part = "hook"
        w.rod([c + up * 120 * k, c + up * 190 * k, c + up * 214 * k + X * 20, c + up * 196 * k + X * 38], 11, 11, 36, W.BLUE, normal=Z)


def winds(w):
    r = np.random.default_rng(5)
    i = 0
    for y, m, R in ((560, 9, 700), (300, 11, 830), (-560, 10, 720), (-330, 12, 830), (20, 11, 880)):
        for q in range(m):
            a = math.tau * (q + 0.5 * (i % 2)) / m + 0.13 * y / 300
            if math.sin(a) > 0.84 and abs(y) < 480:
                continue
            i += 1
            t, t2 = ((RUBY, GOLD), (JADE, GOLD), (GOLD, RUBY), (JADE, RUBY))[i % 4]
            sack(w, on_(a, y + r.normal(0, 18), R), r.uniform(0.85, 1.25), t, t2, r.normal(0, 0.10), hung=y > -200)


def gust(t):
    a = 0.50 + 2.35 * math.tau * t
    y = -330 + 560 * t + 70 * math.sin(5 * a)
    near = (a - math.pi / 2 + math.pi) % math.tau - math.pi
    g = math.exp(-(near / 0.55) ** 2)                            # over or under the way in
    y = y * (1 - g) + (500 if t > 0.3 else -470) * g
    return on_(a, y, 690 + 45 * math.sin(3 * a))


def gone(w):
    """That sack over there is flat."""
    n = 170
    for q in range(5):
        for i in range(n):
            t = i / n
            if (i * 5 + q * 7) % 11 < 3:
                continue
            a, b = gust(t), gust(min(1, t + 1 / n))
            f = W.unit(b - a) if i < n - 1 else X
            u = W.unit(UP - f * (UP @ f))
            o = np.cross(f, u)
            wide = 13 + 26 * min(1, 3 * t)
            c = a + u * (q - 2) * wide + o * 20 * math.sin(0.25 * i + 1.1 * q)
            w.part = "wind"
            w.plate(c, W.unit(o + u * 0.4 * math.sin(0.25 * i + q)), f, (17, 7, np.linalg.norm(b - a) * 0.9), (W.BLUE, JADE, W.BLUE, JADE, W.BLUE)[q])
    c = gust(0) - UP * 30
    w.part = "flat"
    for x in range(-2, 3):
        for z in range(-2, 3):
            if x * x + z * z < 7:
                w.plate(c + X * 46 * x + Z * 46 * z - UP * (40 + 6 * (x * x + z * z)), W.unit(UP + X * 0.12 * x), X, (43, 11, 43), RUBY)
    w.ring(c - UP * 6, UP, 44, 26, 11, 12, RUBY)
    w.rod([c - UP * 34 + X * 110, c - UP * 50 + X * 160 + Z * 40, c - UP * 52 + X * 220 - Z * 10, c - UP * 50 + X * 260 + Z * 40], 10, 10, 34, GOLD, normal=UP)


def carried(w):
    r = np.random.default_rng(12)
    for i in range(34):
        t = 0.06 + 0.027 * i
        c = gust(t) + r.normal(0, 34, 3)
        n = W.unit(r.normal(0, 1, 3))
        if np.linalg.norm(c) < 600:
            continue
        a, b = W.tangent_pair(n)
        k = i % 5
        if k in (0, 3):
            w.part = "hat"
            t2 = (RUBY, GOLD)[i % 2]
            w.ring(c, n, 44, 9, 22, 14, t2)
            w.ring(c + n * 22, n, 25, 36, 9, 10, t2)
        elif k in (1, 2):
            w.part = "paper"
            for q in range(3):
                w.plate(c + a * 50 * (q - 1) + n * 22 * math.sin(q), W.unit(n + a * 0.4 * (q - 1)), b, (38, 5, 52), W.BLUE if q % 2 else GOLD)
        elif i % 3 == 0:
            w.part = "brolly"                                        # inside out
            for q in range(8):
                g = math.tau * q / 8
                o = a * math.cos(g) + b * math.sin(g)
                w.rod([c + n * 20, c + o * 50 + n * 40, c + o * 82 + n * 90], 34, 7, 42, RUBY if q % 2 else JADE, normal=W.unit(n - o * 0.6), taper=lambda x: 0.5 + 0.7 * x)
            w.rod([c + n * 20, c - n * 90, c - n * 112 + a * 20, c - n * 96 + a * 38], 9, 9, 36, GOLD, normal=b)
        else:
            w.part = "chair"
            w.plate(c, n, a, (56, 11, 56), GOLD)
            for x in (-1, 1):
                for z in (-1, 1):
                    w.plate(c + a * 24 * x + b * 24 * z - n * 34, a, n, (10, 10, 54), GOLD)
                w.plate(c - a * 26 + b * 24 * x + n * 40, a, n, (10, 10, 66), GOLD)
            w.plate(c - a * 26 + n * 62, a, b, (24, 9, 56), RUBY)
    c = gust(0.30) + UP * 95                                         # a very surprised hen
    p, f, u, s = loose(c, UP, X + Z * 0.4)
    k = 1.5
    w.part = "hen"
    limb(w, [p(-50 * k, 34 * k), p(-24 * k, 8 * k), p(10 * k, 4 * k), p(34 * k, 26 * k), p(40 * k, 60 * k)], 30 * k, GOLD, 24, taper=lambda t: 0.6 + 0.9 * math.sin(math.pi * min(0.9, t + 0.1)) - 0.25 * t)
    w.plate(p(58 * k, 64 * k), u, f, (13 * k, 9 * k, 22 * k), JADE)
    for q in range(3):
        w.plate(p((30 + 11 * q) * k, 88 * k), f, u, (12 * k, 9, 20 * k), RUBY)
    for e in (-1, 1):
        w.rod([p(6 * k, 14 * k, 26 * k * e), p(-6 * k, 50 * k, 62 * k * e), p(-22 * k, 80 * k, 74 * k * e)], 44 * k, 8, 34, RUBY, normal=f)
        w.rod([p(0, -24 * k, 12 * k * e), p(20 * k, -56 * k, 18 * k * e)], 8, 8, 30, JADE, normal=f)


def old_man(w):
    c = on_(2.62, -110, 800)
    f = W.unit(-c * np.array([1, 0, 1]) + Z * 300)
    s = np.cross(UP, f)
    w.part = "ledge"
    for i in range(-2, 3):
        for j in range(-2, 3):
            w.plate(c + f * 58 * i + s * 58 * j - UP * 14, UP, f, (54, 22, 54), W.BLUE)
    person(w, c, W.unit(UP + s * 0.25), f, RUBY, k=2.3, arms=((0.6, 1.6), (0.9, 0.3)))
    w.part = "beard"
    h = c + W.unit(UP + s * 0.25) * 176 + f * 28
    for q in range(5):
        w.rod([h + UP * (5 * q - 14), h + s * 60 + UP * (9 * q - 16) + f * 20, h + s * (130 + 12 * q) + UP * (16 * q - 10) + f * 10], 13, 9, 38, W.BLUE, normal=f, taper=lambda t: 1.2 - 0.6 * t)


def build(w):
    big(w)
    gone(w)
    old_man(w)
    carried(w)
    winds(w)
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, base=1156, tall=102, wide=138)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "sacking", "patch", "stitch", "cord", "neck", "sack", "tie", "wind", "flat", "hat", "paper", "brolly", "chair", "hen")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Knot", "membrane": "Kites", "cytoplasm": ("Threewishes", "whorl"), "sky": "Kiteflyers"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Swallow", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Samara", "element": "Charge", "count": 2},
    {"species": "Kestrel", "element": "Space", "count": 4},
]
HIVES = []
