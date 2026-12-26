"""A football match, a mile and a half under a potato field."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "itisbehindthedrill"
SEED = 4549
NAME = "It Went Behind the Drill"
DESCRIPTION = "It is dinner time, and nobody is hungry. The floor down here is salt and it is as flat as a table, and somebody got some white paint. It is a proper pitch. It is thirty-eight degrees. There are eleven on one side and nine on the other, because two of them are holding up the lights, and the goals are pit props, and the net is a net. You have to play with your hat on. If you kick it high it comes back down with salt on it, off the roof. The day shift have not beaten the night shift since they opened the new seam, and it is two all, and there is a minute to go. And now it has gone behind the drill. The core is the ball. It knows exactly where it is. It is having a lie down. It has been kicked by twenty people since twelve o'clock and it would like everybody to look for it a little bit longer."
ORIGIN = {
    "maker": "salt, sweat and one good pair of boots",
    "today": "if you have lost it then look behind the big thing",
    "needs": "a wide salt cave striped in waves, a green football pitch bending round the bottom of the world with white lines and a circle, two goals with nets, twenty players in two colours with lamps on their hats all looking in different places, one of them up a ladder, a great digging machine with a spiked drum, a crowd on benches with scarves waving, a man with a whistle, a score board that says two two, floodlights on poles, and an enormous football in the middle with patches and stitches",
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


def ball_(w):
    """It is having a lie down."""
    P = []
    g = (1 + 5 ** 0.5) / 2
    for a in (-1, 1):
        for b in (-g, g):
            P += [(0, a, b), (a, b, 0), (b, 0, a)]
    P = np.array([W.unit(np.array(p, float)) for p in P])            # the twelve dark patches
    turn = W.unit(np.array([0.12, 0.05, 1.0]))
    q = P[int((P @ FACE).argmax())]
    ax = np.cross(q, FACE + 1e-6 * X)
    an = math.acos(min(1, q @ FACE)) - 0.10
    ax = W.unit(ax)
    rot = lambda v: v * math.cos(an) + np.cross(ax, v) * math.sin(an) + ax * (ax @ v) * (1 - math.cos(an))
    P = np.array([rot(p) for p in P])
    F = np.array([W.unit(P[i] + P[j] + P[k]) for i in range(12) for j in range(i) for k in range(j) if P[i] @ P[j] > 0.3 and P[j] @ P[k] > 0.3 and P[i] @ P[k] > 0.3])
    for i in range(1750):
        y = 1 - 2 * (i + 0.5) / 1750
        a = 2.39996 * i
        d = np.array([math.sqrt(1 - y * y) * math.cos(a), y, math.sqrt(1 - y * y) * math.sin(a)])
        s5, s6 = P @ d + 0.0, F @ d
        all_ = np.concatenate([s5 + 0.0165, s6])
        o = np.sort(all_)[::-1]
        k = int(all_.argmax())
        seam = o[0] - o[1]
        w.part = "patch" if k < 12 else "panel"
        if seam < 0.018:
            continue
        w.plate(d * (497 + 12 * min(1, seam / 0.05)), d, W.tangent_pair(d)[0], (34, 14, 38), RUBY if k < 12 else GOLD)
    w.part = "stitch"
    C = np.concatenate([P, F])
    n = 0
    for i in range(1100):
        y = 1 - 2 * (i + 0.5) / 1100
        a = 2.39996 * i + 0.7
        d = np.array([math.sqrt(1 - y * y) * math.cos(a), y, math.sqrt(1 - y * y) * math.sin(a)])
        v = C @ d + np.where(np.arange(len(C)) < 12, 0.0165, 0)
        o = np.argsort(v)[::-1]
        if v[o[0]] - v[o[1]] < 0.013:
            across = C[o[0]] - C[o[1]]
            w.plate(d * 500, d, W.unit(across - d * (across @ d)), (10, 10, 34), JADE)


BOT = -640


def ground(x, z):
    return np.array([x, -math.sqrt(max(0, 985 ** 2 - x * x - z * z)), z])


def pitch(w):
    """It is a proper pitch."""
    for i in range(-11, 12):
        for j in range(-9, 10):
            x, z = 74 * i, 74 * j
            if x * x + z * z > 880 ** 2:
                continue
            c = ground(x, z)
            n = -W.unit(c)
            w.part = "grass"
            line = abs(abs(i) - 9) < 0.5 and abs(j) < 7 or i == 0 and abs(j) < 7 or abs(abs(j) - 6) < 0.5 and abs(i) < 10
            w.plate(c, n, W.unit(X - n * (X @ n)), (68, 16, 68), JADE if (i // 2) % 2 else W.BLUE)
            if line:
                w.part = "line"
                along = X if abs(j) == 6 and abs(i) != 9 else Z
                w.plate(c + n * 14, n, W.unit(along - n * (along @ n)), (13, 8, 70), GOLD)
    w.part = "line"
    for k in range(30):
        g = math.tau * k / 30
        c = ground(190 * math.cos(g), 190 * math.sin(g))
        n = -W.unit(c)
        w.plate(c + n * 16, n, np.cross(n, W.unit(np.array([math.cos(g), 0, math.sin(g)]))), (12, 8, 38), GOLD)
    for e in (-1, 1):                                                # the net is a net
        w.part = "goal"
        a, b = ground(700 * e, -130), ground(700 * e, 130)
        n = -W.unit(a + b)
        out = W.unit(X * e - n * (X * e @ n))
        for q in (a, b):
            w.rod([q, q + n * 190], 21, 21, 48, GOLD, normal=Z)
        w.rod([a + n * 190, b + n * 190], 21, 21, 52, GOLD, normal=n)
        w.part = "net"
        for k in range(9):
            t = (k + 0.5) / 9
            p = a + (b - a) * t
            w.plate(p + n * 96 + out * 58, W.unit(out + n * 0.4), W.unit(n - out * 0.55), (5, 6, 210), W.BLUE)
        for k in range(6):
            t = (k + 0.5) / 6
            w.plate((a + b) / 2 + n * 190 * (1 - t) + out * (12 + 98 * t), W.unit(out + n * 0.4), Z, (5, 6, 250), W.BLUE)


def player(w, x, z, look, t, arms, k=1.55, up=0):
    c = ground(x, z)
    n = -W.unit(c)
    f = W.unit(look - n * (look @ n))
    c = c + n * (14 + up)
    person(w, c, n, f, t, k=k, arms=arms)
    w.part = "lamp"
    w.plate(c + n * 100 * k + f * 4 * k, n, f, (24 * k, 8 * k, 26 * k), t)
    w.plate(c + n * 96 * k + f * 20 * k, f, n, (10 * k, 10, 10 * k), GOLD if t != GOLD else JADE)
    return c, n, f


def teams(w):
    r = np.random.default_rng(11)
    S = [(-600, 60), (-470, 300), (-500, -300), (-330, 470), (-260, -420), (-120, 560), (330, 560), (470, 380), (620, 120), (560, -260), (380, -420), (120, -600), (-60, 660), (-690, 250), (700, 330), (230, 690), (-420, 600), (30, 420), (-250, 260), (260, 250)]
    for i, (x, z) in enumerate(S):
        g = 2.39996 * i
        player(w, x, z, on_(g, 0.4 * math.sin(i), 1), (RUBY, GOLD)[i % 2], ((0.2, 1.1), (0.8, -0.3)) if i % 3 == 0 else ((1.0, 0.9), (0.4, -0.6)) if i % 3 == 1 else ((0.5, -0.8), (0.5, -0.8)))
    w.part = "whistle"
    c, n, f = player(w, 480, 640, X * -1 + Z * 0.2, JADE, ((1.2, 1.0), (0.3, 1.5)), 1.75)
    w.plate(c + n * 143 + f * 40, n, f, (12, 14, 26), GOLD)


def drill(w):
    """Look behind the big thing."""
    c = np.array([-690.0, -250.0, -180.0])
    p, f, u, s = loose(c, W.unit(UP + X * 0.35), W.unit(np.array([0.42, 0, 0.9])))
    w.part = "drill"
    for x in range(-2, 3):
        for e in (-1, 1):
            for y in (0, 1):
                w.plate(p(74 * x - 60, 50 * y, 78 * e), s, f, (46, 17, 70), JADE)
        w.plate(p(74 * x - 60, 84), u, f, (150, 16, 70), JADE if x % 2 else GOLD)
    w.rod([p(110, 40), p(190, 70), p(240, 60)], 54, 46, 46, RUBY, normal=s)
    w.part = "tooth"
    for q in range(-3, 4):
        w.ring(p(300, 50, 40 * q), s, 72, 36, 16, 11, GOLD)
        for k in range(7):
            g = math.tau * k / 7 + 0.4 * q
            o = f * math.cos(g) + u * math.sin(g)
            w.rod([p(300, 50, 40 * q) + o * 82, p(300, 50, 40 * q) + o * 122], 17, 17, 38, RUBY, normal=s, taper=lambda t: 1.2 - 0.8 * t)
    w.part = "track"
    for e in (-1, 1):
        for k in range(18):
            g = math.tau * k / 18
            w.plate(p(-60 + 190 * math.cos(g), -56 + 46 * math.sin(g), 78 * e), W.unit(f * math.cos(g) * 0.4 + u * math.sin(g)), s, (52, 14, 58), W.BLUE if k % 2 else RUBY)


def crowd(w):
    r = np.random.default_rng(9)
    for i in range(54):
        a = math.tau * (i + 0.5) / 54
        if math.sin(a) > 0.80 or (math.cos(a) < -0.45 and abs(math.sin(a) + 0.25) < 0.34):
            continue
        o, tan = on_(a, 0, 1), np.cross(UP, on_(a, 0, 1))
        for j in range(2):
            c = on_(a, -90 + 96 * j, 930 + 62 * j)
            t = (RUBY, GOLD)[(i // 3 + j) % 2]
            w.part = "bench"
            w.plate(c - UP * 40, UP, tan, (54, 16, math.tau * (930 + 62 * j) / 54 * 0.93), W.BLUE)
            if (i + 2 * j) % 5 == 4:
                continue
            w.part = "fan"
            w.plate(c, o, UP, (42, 27, 52), t)
            w.plate(c + UP * 42, o, UP, (22, 20, 24), GOLD if t != GOLD else JADE)
            if (i + j) % 2:                                          # scarves waving
                w.rod([c + UP * 20 + tan * 26, c + UP * 74 + tan * 48, c + UP * 96 + tan * 10, c + UP * 118 + tan * 52], 15, 9, 34, t, normal=o)
    w.part = "stripe"                                                # striped in waves
    for j in range(5):
        for k in range(76):
            a = math.tau * k / 76
            la = 0.34 + 0.165 * j + 0.07 * math.sin(4 * a + 0.9 * j)
            d = at(la, a)
            if d @ Z > 0.88:
                continue
            w.plate(d * 1100, d, W.unit(np.cross(UP, d) + UP * 0.28 * math.cos(4 * a + 0.9 * j)), (36, 18, math.tau * math.cos(la) * 1100 / 76 * 0.93), (RUBY, GOLD, JADE, GOLD, RUBY)[j])
    for i, a in enumerate((0.55, 2.6, 4.0, 5.4)):                    # floodlights
        o = on_(a, 0, 1)
        b = on_(a, 60, 900)
        w.part = "pole"
        w.rod([b - UP * 60, b + UP * 290], 20, 20, 70, W.BLUE, normal=o)
        w.part = "light"
        for x in range(-1, 2):
            for y in range(2):
                w.plate(b + UP * (310 + 46 * y) + np.cross(UP, o) * 52 * x - o * 14, W.unit(-o - UP * 0.5), UP, (46, 18, 38), GOLD)
    c = np.array([430.0, 500.0, 560.0])                              # two two
    n = W.unit(-c * np.array([1, 0, 1]) * 0.0 + Z + X * -0.3)
    s = np.cross(UP, n)
    w.part = "board"
    for x in range(-2, 3):
        for y in (-1, 0, 1):
            w.plate(c + s * 58 * x + UP * 54 * y, n, s, (50, 14, 54), W.BLUE)
    w.part = "two"
    for e in (-1, 1):
        q = c + n * 16 + s * 72 * e
        for a_, b_ in (((-30, 56), (30, 56)), ((30, 56), (30, 4)), ((30, 0), (-30, 0)), ((-30, -4), (-30, -56)), ((-30, -56), (30, -56))):
            A, B = q + s * a_[0] + UP * a_[1], q + s * b_[0] + UP * b_[1]
            w.plate((A + B) / 2, n, B - A, (14, 12, np.linalg.norm(B - A) * 0.86), RUBY if e < 0 else GOLD)


def build(w):
    ball_(w)
    teams(w)
    drill(w)
    crowd(w)
    pitch(w)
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
    Q.first(w, "patch", "panel", "stitch", "grass", "line", "goal", "net", "lamp", "whistle", "drill", "tooth", "track", "fan", "stripe", "light", "two")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Scaffold", "membrane": "Bunting", "cytoplasm": ("Burr", "streams"), "sky": "Beacon"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Fennec", "element": "Mass", "count": 2},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Gecko", "element": "Space", "count": 4},
]
HIVES = []
