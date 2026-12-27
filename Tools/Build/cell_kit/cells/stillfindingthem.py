"""The bottom of the Seine, in the dark, in January 1871, with the post rolling along it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "stillfindingthem"
SEED = 5302
NAME = "They Are Still Finding Them in the River"
DESCRIPTION = "There was an army all the way round Paris and nobody could get a letter in. Out was easy, you went up in a balloon and hoped. So three men had an idea. They made a ball out of zinc, hollow, with little fins round it, and it held six hundred letters, and they soldered it shut. You dropped it in the river a long way upstream, at night, and the water caught the fins, and it rolled along the bottom under the noses of the whole army. There was a net waiting in Paris. People had paid a franc for it. They dropped fifty-five balls. The men with the net went and looked every morning, and there was ice in the river, and there was mud, and there was one night when the net broke. Not one of them came. Then the war was over, and they started to turn up. A fisherman got one that spring. Somebody got one in 1910. A man who was digging gravel out of the river in 1968 heard something go clang, and it was full of letters, and they were all quite dry. The post office went and found the families. There are still about two dozen down there. The core is one of them. It is getting there."
ORIGIN = {
    "maker": "three men who had thought of everything but mud",
    "today": "if you cannot go over them or round them then roll",
    "needs": "a huge hollow zinc ball with curved fins standing out all round it, a seam with solder on it and rows of rivets, a little door that has come open with hundreds of folded letters packed inside, smaller balls just like it that have got stuck in the mud with a long track behind each, a net across the river on posts with a hole in it and a ball going under it, the bottoms of two boats up on top with ice round them and men who are looking over the side, long weed that all leans the same way, the foot of a stone bridge, an eel, a catfish who has got a letter, a boot, bottles, a soldier's helmet with a crab in it, a chain, and the bucket of a digger that is coming down through the water nearly a hundred years later",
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

def man(w, c, fwd, coat_, k=1.0, face=W.BLUE, hands=((0.9, 0.2), (0.9, 0.2)), legs=W.BLUE, bare=False):
    """Three hundred tall, and stout."""
    p, f, u, s = loose(c, UP, fwd)
    for e in (-1, 1):
        w.rod([p(0, 6 * k, 30 * e * k), p(0, 116 * k, 26 * e * k)], 48 * k, 48 * k, 40 * k, legs, normal=f); w.plate(p(18 * k, 9 * k, 32 * e * k), u, f, (44 * k, 18 * k, 78 * k), RUBY if not bare else legs)
    for j in range(4):
        for e in (-1, 1):
            w.plate(p(24 * k, (138 + 32 * j) * k, 27 * e * k), f, u, (50 * k, 40 * k, 29 * k), coat_); w.plate(p(-22 * k, (138 + 32 * j) * k, 27 * e * k), f, u, (50 * k, 40 * k, 29 * k), coat_)
    ball(w, p(4 * k, 296 * k), 42 * k, u, face, 22 * k, 12 * k)
    for e in (-1, 1):
        w.plate(p(46 * k, 304 * k, 15 * e * k), f, u, (11 * k, 9 * k, 14 * k), GOLD if face == RUBY else RUBY)
    w.plate(p(50 * k, 290 * k), f, u, (13 * k, 14 * k, 14 * k), coat_)
    for e, (a, b) in zip((-1, 1), hands):
        w.rod([p(0, 240 * k, 66 * e * k), p(52 * a * k, (240 + 52 * b) * k, 74 * e * k), p(120 * a * k, (240 + 120 * b) * k, 46 * e * k)], 30 * k, 30 * k, 34 * k, coat_, normal=u + 0.3 * f)
    return p, f, u, s



def pan(w, c, n, a, la, lb, team, s=74, thick=16):
    """A flat side of something, in panels: la along a, lb across."""
    n = W.unit(n); a = W.unit(a); b = np.cross(n, a); i = max(1, round(la / s)); j = max(1, round(lb / s))
    for x in range(i):
        for y in range(j):
            w.plate(np.asarray(c, float) + a * la * ((x + 0.5) / i - 0.5) + b * lb * ((y + 0.5) / j - 0.5), n, a, (lb / j * 0.93, thick, la / i * 0.93), team(x, y) if callable(team) else team)



FL = -590.0


def mud(x, z):
    return FL + 17 * math.sin(0.016 * x + 0.5 * math.sin(0.008 * z)) + 9 * math.sin(0.02 * z + 0.007 * x)


def zinc(w):
    door = lambda d: d[2] > 0.70 and abs(d[0]) < 0.40 and abs(d[1]) < 0.30
    r = np.random.default_rng(1871); w.part = "zinc ball"
    n = 1300
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n; q = math.sqrt(1 - y * y); a = 2.399963 * i; d = np.array([q * math.cos(a), y, q * math.sin(a)])
        if door(d):
            continue
        w.plate(d * 484, d, W.unit(np.cross(UP, d)), (38, 20, 46), W.BLUE)
    w.part = "seam with solder on it"
    for y in (0.50, -0.50):
        q = math.sqrt(1 - y * y); w.ring(UP * 512 * y, UP, 512 * q, 26, 22, 64, JADE)
    w.part = "rivet"
    for y in (0.59, 0.41, -0.41, -0.59):
        q = math.sqrt(1 - y * y); m = int(math.tau * q * 508 / 62)
        for i in range(m):
            d = on_(math.tau * i / m, y, q)
            if not door(d):
                w.plate(d * 505, d, UP, (14, 14, 14), GOLD)
    w.part = "curved fin"; m = 14
    for i in range(m):
        a0 = math.tau * (i + 0.5) / m + math.pi / 2
        for v in range(3):
            for u in range(6):
                la = -0.42 + 0.84 * (u + 0.5) / 6; out = 516 + 42 * v + 20; a = a0 + 0.055 * v * v + 0.10 * math.sin(2 * la); d = on_(a, math.sin(la), math.cos(la)); t = on_(a + 1.5708, 0, 1); nn = W.unit(t + d * -0.22 * v); L = (1 - 0.14 * v)
                if v == 2 and u in (0, 5):
                    continue
                w.plate(d * out, nn, W.unit(np.cross(nn, d)), (39, 13, 72 * L), RUBY if v < 2 else GOLD)
    w.part = "folded letter packed inside"
    for i in range(11):
        for j in range(9):
            x, y = -0.36 + 0.072 * i, -0.265 + 0.066 * j; d = W.unit(np.array([x, y, math.sqrt(1 - x * x - y * y)])); k = int(r.integers(9)); T = GOLD if k < 5 else JADE if k < 7 else W.BLUE; c = d * (474 + r.uniform(-8, 26)); s = W.unit(np.cross(UP, d) + 0.16 * r.normal() * UP); w.plate(c, W.unit(d + 0.10 * r.normal(size=3)), s, (25, 12, 34), T)
            if (i + j) % 3 == 0:
                w.plate(c + d * 11 + s * 9 + UP * 5, d, s, (8, 5, 8), RUBY)
    w.part = "little door that has come open"; base = W.unit(np.array([-0.43, 0, 0.90])) * 520; o = W.unit(np.array([-0.62, 0, 0.78])); u = W.unit(np.array([0.95, 0, 0.32]))
    for i in range(3):
        for j in range(4):
            w.plate(base + o * (34 + 62 * i) + UP * (-112 + 75 * j), u, o, (71, 15, 59), W.BLUE if i < 2 else JADE)


def small(w, c, k, ax, T):
    """a ball of the same kind, k across: plates, a ring of fins, two seams"""
    ax = W.unit(ax); e1 = W.unit(np.cross(ax, Z + 0.1 * X)); e2 = np.cross(ax, e1); w.part = "ball stuck in the mud"; n = 60
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n; q = math.sqrt(1 - y * y); a = 2.399963 * i; d = ax * y + (e1 * math.cos(a) + e2 * math.sin(a)) * q; w.plate(c + d * k, d, W.unit(np.cross(ax, d)), (k * 0.36, 9, k * 0.40), W.BLUE if i % 9 else T)
    for i in range(9):
        a = math.tau * i / 9; d = e1 * math.cos(a) + e2 * math.sin(a); t = np.cross(ax, d); w.plate(c + d * k * 1.32, W.unit(t - 0.2 * d), ax, (k * 0.50, 7, k * 0.72), RUBY)


def bed(w):
    r = np.random.default_rng(55); w.part = "mud of the river"
    for i in range(-10, 11):
        for j in range(-10, 11):
            x, z = 88.0 * i, 88.0 * j + 44 * (i % 2)
            if x * x + z * z < 880 ** 2:
                g = np.array([-0.27 * math.cos(0.016 * x + 0.5 * math.sin(0.008 * z)), 1, -0.18 * math.cos(0.02 * z + 0.007 * x)]); w.plate(np.array([x, mud(x, z) - 16, z]), W.unit(g), Z, (87, 16, 87), W.BLUE if (3 * i + 5 * j) % 9 else GOLD)
    w.part = "track in the mud"
    for x, z, k, a in ((-330.0, 620.0, 58, 0.35), (300.0, 700.0, 50, -0.5), (-600.0, 250.0, 62, 0.9), (520.0, -330.0, 60, 2.2), (-280.0, -640.0, 62, 2.9)):
        c = np.array([x, mud(x, z) + k * 0.8, z]); g = on_(a, 0, 1); small(w, c, k, np.cross(UP, g) + 0.3 * UP, JADE); w.part = "track in the mud"
        for q in range(9):
            p = c - g * (k * 1.3 + 34 * q) + np.cross(UP, g) * 9 * math.sin(q)
            if p[0] ** 2 + p[2] ** 2 > 870 ** 2 or np.linalg.norm(p) < 540:
                break
            for e in (-1, 1):
                w.plate(np.array([p[0], mud(p[0], p[2]) + 3, p[2]]) + np.cross(UP, g) * k * 0.42 * e, UP, g, (10, 8, 26), RUBY)
    w.part = "long weed"
    for i in range(64):
        a = 2.399963 * i; R = 560 + 300 * ((i * 0.618) % 1); b = on_(a, 0, R); b[1] = mud(b[0], b[2])
        if b[2] > 480 and abs(b[0]) < 420:
            continue
        h = r.uniform(130, 330); P = [b + UP * h * t + X * 150 * t * t + Z * 26 * math.sin(4 * t + i) for t in np.linspace(0, 1, 5)]; w.rod(P, 17, 6, h / 5.2, JADE if i % 4 else GOLD, normal=Z)


def net(w):
    w.part = "net across the river"
    for i in range(21):
        a = math.pi + 0.10 + (math.pi - 0.20) * i / 20
        for j in range(10):
            y = FL + 60 + 62 * j; hole = abs(i - 13) < 2.4 and j < 4
            if hole:
                continue
            p = on_(a, y, 800 + 24 * math.sin(0.5 * j)); w.plate(p, on_(a, 0, 1), W.unit(UP + 0.9 * on_(a + 1.5708, 0, 1)), (6, 6, 84), JADE); w.plate(p + on_(a, 0, 8), on_(a, 0, 1), W.unit(UP - 0.9 * on_(a + 1.5708, 0, 1)), (6, 6, 84), JADE)
    w.part = "post that holds the net"
    for i in range(6):
        a = math.pi + 0.06 + (math.pi - 0.12) * i / 5
        for q in range(7):
            w.plate(on_(a, FL + 46 + 96 * q, 846), on_(a, 0, 1), UP, (30, 30, 92), RUBY)
    a = math.pi + 0.10 + (math.pi - 0.20) * 13 / 20; small(w, on_(a, FL + 100, 700), 62, on_(a + 1.57, 0.2, 1), GOLD)


def top(w):
    r = np.random.default_rng(31); w.part = "boat seen from below"
    for x, z, a, T in ((-330.0, 470.0, 0.5, RUBY), (420.0, 330.0, -0.4, GOLD)):
        c = np.array([x, 560.0, z]); g = on_(a, 0, 1); s = np.cross(UP, g); w.part = "boat seen from below"
        for q in range(9):
            t = -1 + 2 * (q + 0.5) / 9; wd = 96 * math.sqrt(1 - 0.86 * t * t)
            for v in (-1, 0, 1):
                w.plate(c + g * 210 * t + s * wd * 0.62 * v + UP * (16 * abs(v) + 16 * t * t), W.unit(UP + s * 0.45 * v), g, (wd * 0.62, 13, 44), T if v or q % 2 else W.BLUE)
        w.part = "man looking over the side"
        for q in (-1, 1):
            p = c + g * 62 * q + s * 92 + UP * 26; w.plate(p + UP * 22, W.unit(UP + s), g, (30, 28, 34), JADE); w.plate(p + s * 26 + UP * 10, UP, g, (24, 23, 24), GOLD if T != GOLD else W.BLUE); w.rod([p + s * 8 + UP * 8, p + s * 22 - UP * 34], 9, 9, 40, JADE, normal=g)
        w.part = "rope down from the boat"; P = [c + g * 180 + UP * 10, c + g * 230 - UP * 160, c + g * 214 - UP * 330]; w.rod(P, 7, 7, 52, W.BLUE, normal=s); w.plate(P[-1] - UP * 20, s, UP, (34, 14, 36), RUBY)
    w.part = "ice on the river"
    for i in range(80):
        a = 2.399963 * i; R = 150 + 82 * math.sqrt(i); p = on_(a, 620 + 8 * r.normal(), R)
        if np.linalg.norm(p) > 1090 or any((p[0] - x) ** 2 + (p[2] - z) ** 2 < 235 ** 2 for x, z in ((-330, 470), (420, 330))) or (abs(p[0]) < 250 and p[2] < -250):
            continue
        k = r.uniform(52, 88); w.plate(p, W.unit(UP + 0.09 * r.normal(size=3)), on_(r.uniform(0, 3), 0, 1), (k, 17, k * r.uniform(0.8, 1.3)), W.BLUE if i % 5 else JADE)
    w.part = "bucket of a digger"; c = np.array([40.0, 380.0, -690.0]); w.rod([c + UP * 360, c + UP * 90], 12, 12, 60, GOLD, normal=Z)
    for q in range(4):
        w.rod([c + UP * 90, c + on_(math.tau * q / 4 + 0.78, 30, 84)], 9, 9, 56, GOLD, normal=on_(math.tau * q / 4 + 2.35, 0, 1))
    for q in range(8):
        a = math.tau * (q + 0.5) / 8; w.plate(c + on_(a, -26, 96), on_(a, -0.2, 1), UP, (72, 16, 104), GOLD if q % 2 else RUBY); w.plate(c + on_(a, -106, 88), on_(a, -0.5, 1), W.unit(UP - on_(a, 0, -0.4)), (18, 14, 46), W.BLUE)


def things(w):
    r = np.random.default_rng(1968); w.part = "foot of a stone bridge"
    for e in (-1, 1):
        c = np.array([770.0 * e, 0, -120.0])
        for j in range(10):
            y = FL + 42 + 86 * j; k = 1.0 if j < 8 else 1.25
            for q in range(6):
                a = math.tau * q / 6; w.plate(c + UP * y + on_(a, 0, 84 * k), on_(a, 0, 1), on_(a + 1.5708, 0, 1), (81, 34, 92 * k), W.BLUE if (j + q) % 7 else JADE)
    w.part = "eel"; P = [np.array([-150.0 + 46 * t, mud(-150 + 46 * t, 770) + 26 + 8 * math.sin(t), 770.0 + 24 * math.sin(1.1 * t)]) for t in range(8)]; w.rod(P, 22, 20, 26, JADE, normal=UP); w.plate(P[-1] + X * 22, UP, X, (22, 20, 30), JADE); w.plate(P[-1] + np.array([26.0, 6, 13]), Z, X, (6, 5, 6), GOLD)
    w.part = "catfish who has got a letter"; c = np.array([420.0, FL + 130, 560.0]); g = W.unit(np.array([-0.8, 0, 0.6])); s = np.cross(UP, g)
    for q in range(6):
        k = (0.8, 1.0, 0.95, 0.75, 0.5, 0.3)[q]; w.plate(c + g * (50 - 34 * q), g, UP, (84 * k, 32, 74 * k), RUBY)
    w.plate(c - g * 156, s, UP, (52, 9, 80), RUBY)
    for e in (-1, 1):
        w.plate(c + g * 60 + s * 36 * e + UP * 12, s, UP, (13, 7, 13), GOLD); w.rod([c + g * 66 + s * 26 * e - UP * 16, c + g * 104 + s * 46 * e - UP * 30, c + g * 120 + s * 60 * e - UP * 66], 6, 6, 36, RUBY, normal=UP); w.plate(c + s * 50 * e - UP * 22, W.unit(UP + s * 0.5 * e), s, (36, 7, 46), RUBY)
    w.plate(c + g * 92 - UP * 6, W.unit(UP + g * 0.5), s, (36, 6, 58), GOLD); w.plate(c + g * 100 + s * 16, W.unit(UP + g * 0.5), s, (11, 13, 11), JADE)
    w.part = "boot"; c = np.array([170.0, mud(170, 790) + 4, 800.0]); w.plate(c + UP * 34, X, UP, (34, 34, 60), RUBY); w.plate(c + UP * 12 - X * 32, UP, X, (32, 24, 44), RUBY); w.plate(c + UP * 66, UP, X, (40, 8, 40), W.BLUE)
    w.part = "bottle"
    for x, z, a in ((-60.0, 830.0, 0.4), (240.0, 640.0, 1.4), (-430.0, 720.0, 2.4)):
        c = np.array([x, mud(x, z) + 14, z]); g = on_(a, 0.2, 1); w.ring(c, g, 14, 54, 7, 8, JADE); w.ring(c + g * 40, g, 7, 28, 5, 6, JADE)
    w.part = "helmet with a crab in it"; c = np.array([60.0, mud(60, 700) + 6, 700.0]); w.ring(c + UP * 14, UP, 34, 28, 9, 12, GOLD); w.ring(c + UP * 40, UP, 22, 22, 9, 9, GOLD); w.plate(c + UP * 56, UP, X, (24, 9, 24), GOLD); w.plate(c + UP * 78, X, UP, (9, 9, 34), RUBY); w.plate(c + Z * 48 + UP * 6, UP, X, (17, 11, 26), RUBY)
    for e in (-1, 1):
        w.plate(c + Z * 60 + X * 20 * e + UP * 8, UP, Z, (10, 7, 15), RUBY)
    w.part = "chain"
    for q in range(15):
        x, z = -250.0 + 24 * q, 560.0 + 34 * math.sin(0.5 * q); w.ring(np.array([x, mud(x, z) + 13, z]), Z if q % 2 else UP, 13, 6, 6, 7, W.BLUE)


def build(w):
    zinc(w)
    bed(w)
    things(w)
    net(w)
    top(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "zinc ball", "seam with solder on it", "rivet", "curved fin", "folded letter packed inside", "little door that has come open", "ball stuck in the mud", "mud of the river", "track in the mud", "long weed", "net across the river", "post that holds the net", "boat seen from below", "man looking over the side", "rope down from the boat", "ice on the river", "bucket of a digger", "foot of a stone bridge", "eel", "catfish who has got a letter", "boot", "bottle", "helmet with a crab in it", "chain")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Pillarbox", "membrane": "Nightmail", "cytoplasm": ("Barb", "streams"), "sky": "Murk"}
FLORA = [
    {"species": "Reed", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "WaterHyacinth", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "LanternCap", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Willow", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Triturus", "element": "Mass", "count": 2},
    {"species": "Anhinga", "element": "Time", "count": 2},
    {"species": "Gerris", "element": "Charge", "count": 3},
    {"species": "Argyroneta", "element": "Space", "count": 3},
]
HIVES = []
