"""A tunnel under a prison camp in Poland, in March 1944."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, line

KEY = "sandintrousers"
SEED = 5279
NAME = "They Took the Sand Out in Their Trousers"
DESCRIPTION = "The sand on the top was grey and the sand underneath was bright yellow, so you could not just leave it lying about. There was a hundred tons of it. So they made long thin bags out of long underwear, and hung them down inside their trousers with a pin at the bottom, and two hundred men went for a walk in the garden, and looked at the vegetables, and pulled the string. They walked like penguins. They were called penguins. Below them the tunnel was thirty feet down, so that nobody could hear it. It was two feet wide. It was held up with the boards out of the beds, four thousand of them, and people kept falling through on to whoever was underneath. There was a railway with trolleys. There was electric light, off the camp's own wires. There was a pump for the air that was made out of a kitbag, and a pipe that was made out of milk tins. The way in was under a stove and the stove was lit. It went for three hundred and thirty feet and it was going to come up in the wood. It came up ten feet short of the wood. They had to go anyway, one at a time, with a man in the trees pulling on a rope when the guard was looking the other way. The core is the sand. They still had all of that to go."
ORIGIN = {
    "maker": "six hundred men with nothing to do",
    "today": "if you cannot put it anywhere then take it for a walk",
    "needs": "a cut through the ground, with grey on the top and yellow sand below, and a square tunnel made of bed boards that goes right round inside it, a small railway in it with men lying flat on trolleys, lamps on a wire, a pipe made of tins along the floor, a man working a pump, a ladder in a shaft that goes up under a stove, wooden huts on short legs, men in the garden with yellow sand coming out of their trousers, a watch tower with a lamp, fence posts with wire, a wood, and a hole with a head coming out of it that is not in the wood, a rope from the hole to a man behind a tree, and in the middle an enormous ball of yellow sand with buckets and trousers stuck in it",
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



GR, TN = -90.0, -420.0


def sand(w):
    r = np.random.default_rng(44); w.part = "ball of yellow sand"; coat(w, lambda x, y, d: GOLD if math.sin(7 * y + 1.6 * math.sin(3 * x)) > -0.30 else W.BLUE, 1050, 487, size=(44, 9, 62)); w.part = "trousers full of sand"
    for d in ((0.45, 0.25, 0.86), (-0.55, 0.42, 0.72), (-0.35, -0.42, 0.84), (0.95, 0.1, 0.3), (-0.95, -0.05, 0.3), (0.3, 0.8, 0.5), (0.0, 0.1, -1.0)):
        d = W.unit(np.array(d)); s = W.unit(np.cross(UP, d)); u = np.cross(d, s); c = d * 522; T = JADE if r.random() < 0.5 else RUBY; s = W.unit(s + u * r.uniform(-0.4, 0.4)); u = np.cross(d, s); w.plate(c + u * 48, d, s, (24, 24, 74), T)
        for e in (-1, 1):
            for q in range(3):
                w.plate(c + s * e * (20 + 5 * q) + u * (18 - 38 * q), d, W.unit(u - s * e * 0.13), (34, 25, 35), T)
            w.plate(c + s * e * 33 - u * 88, d, u, (26, 20, 24), W.BLUE)
    w.part = "bucket"
    for d in ((0.05, 0.62, 0.78), (0.62, -0.30, 0.72), (-0.75, -0.2, 0.62), (0.7, 0.5, -0.5)):
        d = W.unit(np.array(d)); w.ring(d * 530, W.unit(d + 0.3 * UP), 26, 44, 9, 9, W.BLUE); w.ring(d * 556, W.unit(d + 0.3 * UP), 31, 8, 9, 9, JADE)


def ground(w):
    """the cut: strips of ground going round, the surface on top; the tunnel's own level is left open"""
    r = np.random.default_rng(1944); n = 40
    for y, T, th in ((GR, W.BLUE, 24), (GR - 62, W.BLUE, 0), (GR - 160, GOLD, 0), (GR - 262, GOLD, 0), (-452, W.BLUE, 0), (-552, GOLD, 0), (-650, W.BLUE, 0)):
        for i in range(n):
            a = math.tau * (i + 0.5 * (int(y) % 2)) / n
            if th:
                if math.sin(a) > 0.86:
                    continue
                w.part = "ground"
                for R in (760, 868, 976):
                    w.plate(on_(a, y, R), UP, on_(a + 1.5708, 0, 1), (100, 22, math.tau * R / n * 0.96), T if r.random() < 0.9 else JADE)
            else:
                if math.sin(a) > 0.74:
                    continue
                w.part = "sand below the ground"; R = min(960, math.sqrt(1120 ** 2 - (abs(y) + 50) ** 2)); w.plate(on_(a, y, R + r.uniform(-12, 12)), on_(a, 0, 1), on_(a + 1.5708, 0, 1), (90, 11 if T == GOLD else 26, math.tau * R / n * 0.96), T)


def tunnel(w):
    """square frames of bed board going round the core, the side towards the core left open"""
    r = np.random.default_rng(330); n = 66; R = 800.0; h = 66.0
    for i in range(n):
        a = math.tau * i / n
        if 0.74 < math.sin(a):
            continue
        t = on_(a + 1.5708, 0, 1); o = on_(a, 0, 1); c = on_(a, TN, R); w.part = "tunnel made of bed boards"; wd = math.tau * R / n
        w.plate(c + UP * h, UP, o, (31, 12, 126), RUBY if i % 2 == 0 else JADE); w.plate(c - UP * h, UP, o, (31, 12, 126), JADE); w.plate(c + o * 62, o, UP, (31, 12, 116), JADE)
        if i % 2 == 0:
            w.plate(c - o * 62, o, UP, (20, 12, 116), JADE)
        w.part = "small railway"
        for e in (-1, 1):
            w.plate(c - UP * 48 + o * e * 24, UP, t, (8, 10, wd * 0.98), W.BLUE)
        w.part = "pipe made of tins"; w.ring(c - UP * 47 + o * 46, t, 8, wd * 0.88, 6, 6, W.BLUE if i % 2 else GOLD)
        if i % 3 == 1:
            w.part = "lamp on a wire"; w.plate(c + UP * 46 + o * 10, UP, t, (14, 20, 14), GOLD)
    for q, a in enumerate((-0.05, 0.42, 0.70, math.pi + 0.05, math.pi - 0.42, math.pi - 0.66, -1.7)):
        t = on_(a + 1.5708, 0, 1) * (1 if q % 2 else -1); o = on_(a, 0, 1); c = on_(a, TN - 26, R - 4); w.part = "trolley"; w.plate(c, UP, t, (54, 9, 96), GOLD)
        for x in (-34, 34):
            for e in (-1, 1):
                w.ring(c + t * x + o * 35 * e - UP * 6, o, 10, 9, 7, 6, RUBY)
        if q % 3 == 2:
            w.part = "box of sand"; w.plate(c + UP * 24, UP, t, (44, 20, 78), GOLD); w.plate(c + UP * 25 - o * 26, o, t, (42, 6, 84), RUBY)
        else:
            w.part = "man lying flat"; w.plate(c + UP * 20 + t * 12, UP, t, (36, 25, 58), W.BLUE); w.plate(c + UP * 30 + t * 58, t, UP, (26, 25, 27), GOLD); w.rod([c + UP * 18 - t * 20, c + UP * 14 - t * 74], 26, 16, 30, RUBY, normal=UP); w.rod([c + UP * 20 + t * 34 - o * 20, c + UP * 14 + t * 84 - o * 16], 10, 10, 28, W.BLUE, normal=UP)


def hut(w, a, T, stove=False):
    o, t = on_(a, 0, 1), on_(a + 1.5708, 0, 1); c = on_(a, GR + 12, 880); w.part = "wooden hut on short legs"; L = 300.0
    for x in (-1, 0, 1):
        for e in (-1, 1):
            w.plate(c + t * x * 120 + o * e * 52 + UP * 14, o, UP, (14, 14, 28), GOLD)
    w.plate(c + UP * 34, UP, t, (124, 10, L), W.BLUE)
    for q in range(3):
        for e in ((1,) if stove else (-1, 1)):
            w.plate(c + UP * (56 + 34 * q) + o * e * 62, o, t, (31, 11, L if q != 1 else 88), T)
            if q == 1:
                for x in (-1, 1):
                    w.plate(c + UP * 90 + o * e * 62 + t * x * 125, o, t, (31, 11, 50), T)
    for e in (-1, 1):
        w.plate(c + t * e * (L / 2 - 4) + UP * 90, t, UP, (108, 11, 112), T); w.plate(c + UP * 160 + o * e * 36, W.unit(UP + o * e * 0.55), t, (88, 11, L + 24), RUBY if T != RUBY else JADE)


def camp(w):
    hut(w, 0.22, GOLD); hut(w, math.pi - 0.25, W.BLUE, True); hut(w, -0.45, W.BLUE); hut(w, math.pi + 0.45, GOLD); a = math.pi - 0.25; o, t = on_(a, 0, 1), on_(a + 1.5708, 0, 1); c = on_(a, GR + 52, 850)
    w.part = "stove"; w.ring(c + UP * 34, UP, 26, 58, 12, 10, RUBY); w.plate(c + UP * 68, UP, o, (60, 9, 60), RUBY); w.plate(c + UP * 30 - o * 34, o, UP, (22, 7, 24), GOLD)
    for q in range(3):
        w.ring(c + UP * (88 + 34 * q), UP, 9, 31, 7, 7, W.BLUE)
    w.part = "ladder in a shaft"; b = on_(a, 0, 726)
    for e in (-1, 1):
        w.rod([b + t * e * 24 + UP * (GR + 30), b + t * e * 24 + UP * (TN + 80)], 9, 9, 50, JADE, normal=o)
    for q in range(11):
        w.plate(b + UP * (GR + 14 - 36 * q), UP, t, (9, 8, 38), GOLD)
    w.part = "man on the ladder"; k = b - o * 30 - UP * 50; w.plate(k + UP * 40, o, UP, (36, 22, 46), W.BLUE); w.plate(k + UP * 78, o, UP, (24, 24, 26), GOLD)
    for e in (-1, 1):
        w.rod([k + t * 10 * e + UP * 16, k + t * 13 * e - UP * 34], 13, 13, 26, RUBY, normal=o)
    w.part = "watch tower with a lamp"; a = 0.62; c = on_(a, GR + 12, 850); o = on_(a, 0, 1); t = on_(a + 1.5708, 0, 1)
    for x in (-1, 1):
        for z in (-1, 1):
            w.rod([c + o * x * 40 + t * z * 40, c + o * x * 26 + t * z * 26 + UP * 190], 11, 11, 48, W.BLUE, normal=o)
    w.plate(c + UP * 196, UP, o, (88, 11, 88), RUBY); w.plate(c + UP * 270, UP, o, (96, 11, 96), RUBY); w.plate(c + UP * 222 - o * 40, o, t, (31, 9, 84), RUBY); w.plate(c + UP * 238, o, UP, (22, 24, 28), GOLD); w.ring(c + UP * 226 - o * 58, o, 14, 24, 8, 8, GOLD)
    w.part = "fence with wire"
    for i in range(17):
        a = -2.55 + 0.122 * i; p = on_(a, GR + 12, 1000); w.plate(p + UP * 50, on_(a, 0, 1), UP, (10, 10, 100), W.BLUE)
        for y in (30, 58, 86):
            w.plate(on_(a + 0.061, GR + 12 + y, 1000), on_(a, 0, 1), on_(a + 0.061 + 1.5708, 0, 1), (5, 5, 106), JADE)
    w.part = "tree in the wood"; r = np.random.default_rng(10)
    for i in range(15):
        a = 2.06 + 0.052 * (i % 10); p = on_(a, GR + 12, (770, 950)[i % 2] + r.uniform(-20, 20))
        if a > math.pi - 0.60:
            continue
        w.plate(p + UP * 34, on_(a, 0, 1), UP, (16, 16, 68), GOLD)
        for q in range(4):
            w.ring(p + UP * (72 + 40 * q), UP, 38 - 8 * q, 32, 13, 8, JADE)


def gardeners(w):
    r = np.random.default_rng(200)
    for q, a in enumerate((0.88, 0.02, -0.18, math.pi + 0.10, -1.0, -1.35, -2.2)):
        o = on_(a, 0, 1); f = on_(a + 1.5708, 0, 1); f = W.unit(f * (1 if q % 2 else -1) - 0.5 * o); s = np.cross(UP, f); c = on_(a, GR + 14, 742); w.part = "man with sand in his trousers"; man(w, c, f, (W.BLUE, RUBY, JADE)[q % 3], 0.62, GOLD, ((0.2, -0.6), (0.2, -0.6)), RUBY if q % 3 != 1 else W.BLUE); w.part = "yellow sand coming out"
        for z in range(9):
            w.plate(c - f * (14 + 13 * z) + s * (13 if z % 2 else -13) + UP * 4, UP, W.unit(r.normal(size=3) * np.array([1, 0, 1])), (15, 9, 19), GOLD)
    w.part = "vegetables"
    for i in range(16):
        a = -0.75 + 0.036 * i; p = on_(a, GR + 22, 722); w.plate(p, UP, on_(a, 0, 1), (15, 15, 18), RUBY); w.plate(p + UP * 15, on_(a, 0, 1), UP, (18, 6, 17), JADE)
    a = 0.80 + 1.0; w.part = "hole that is not in the wood"; c = np.array([-270.0, GR + 14, 770.0]); w.ring(c, UP, 36, 12, 15, 12, W.BLUE)
    for i in range(3):
        w.plate(c - UP * 10 + X * (76 * (i - 1)) - Z * 62, UP, X, (70, 20, 72), W.BLUE); w.plate(c - UP * 10 + X * (76 * (i - 1)) + Z * 62, UP, X, (70, 20, 72), W.BLUE)
    w.part = "head coming out"; w.plate(c + UP * 26, UP, X, (32, 34, 32), GOLD); w.plate(c + UP * 47, UP, X, (38, 10, 38), JADE)
    for e in (-1, 1):
        w.plate(c + UP * 30 + X * 8 * e + Z * 18, Z, UP, (6, 5, 8), RUBY); w.plate(c + UP * 12 + X * 30 * e + Z * 4, UP, Z, (14, 10, 20), GOLD)
    w.part = "rope to a man behind a tree"; b = on_(2.20, GR + 60, 700); w.rod([c + UP * 12 - X * 40, (c + b) / 2 + UP * 4, b], 6, 6, 40, W.BLUE, normal=UP); man(w, on_(2.20, GR + 14, 716), W.unit(c - b), RUBY, 0.6, GOLD, ((0.7, 0.1), (0.7, 0.0)), W.BLUE)
    w.part = "man working a pump"; a = 0.72; o = on_(a, 0, 1); c = on_(a, TN - 40, 700); f = on_(a + 1.5708, 0, -1); man(w, c - UP * 20, f, JADE, 0.62, GOLD, ((0.8, 0.1), (0.8, 0.1)), RUBY)
    for q in range(5):
        w.ring(c + f * (72 + 17 * q) + UP * 34, f, 28 if q % 2 else 21, 15, 8, 9, W.BLUE if q % 2 else GOLD)


def build(w):
    sand(w)
    tunnel(w)
    camp(w)
    gardeners(w)
    ground(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "ball of yellow sand", "trousers full of sand", "bucket", "ground", "sand below the ground", "tunnel made of bed boards", "small railway", "pipe made of tins", "lamp on a wire", "trolley", "box of sand", "man lying flat", "wooden hut on short legs", "stove", "ladder in a shaft", "man on the ladder", "watch tower with a lamp", "fence with wire", "tree in the wood", "man with sand in his trousers", "yellow sand coming out", "vegetables", "hole that is not in the wood", "head coming out", "rope to a man behind a tree", "man working a pump")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Boots", "membrane": "Antnest", "cytoplasm": ("Kindling", "layers"), "sky": "Burrow"}
FLORA = [
    {"species": "Cabbage", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.55},
    {"species": "Pumpkin", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Tendril", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Earthstar", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "StarMole", "element": "Mass", "count": 3},
    {"species": "Isopod", "element": "Time", "count": 2},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "BoneSnake", "element": "Space", "count": 3},
]
HIVES = []
