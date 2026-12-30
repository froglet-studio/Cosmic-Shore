"""The inside of a windmill, on a windy night, with the top of the house turning round."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "shelikestoface"
SEED = 4831
NAME = "She Likes to Look at It"
DESCRIPTION = "The wind has gone into the north. The mill has felt it. There is a groan, and all of the cups go along the shelf, and then the whole top of the house turns round, very slowly, on its own, with everything in it. She likes to look at it. She cannot be doing with a wind that comes from behind. Then she gets hold, and everything goes. The big wheel turns the little wheel, and the little wheel turns the stone, and the stone is the only one of them that weighs as much as a cow and hums. There is flour in the air like fog. The sacks go up through the trap doors on a chain, bang, bang, bang, and the doors shut again under them. The mice have worked out the times. The cat has worked out the mice. The miller is asleep. He will sleep through all of that. If it stopped he would be out of bed before he knew why. The core is the big wheel. It has got sixty-three teeth, and there were once sixty-four. That one is in the miller's drawer."
ORIGIN = {
    "maker": "a hill with nothing in the way",
    "today": "if the wind changes then turn round",
    "needs": "the inside of a round wooden mill going up to a turning cap, with a huge toothed wheel on a slanting shaft, a tall post with a second wheel lying flat, small lantern wheels on iron rods, two round millstones in their tubs with hoppers, sacks going up on a chain through trap doors, floors with beams and ladders, a miller asleep on a heap of sacks, a cat and a line of mice, shutters, four great sails of slats and cloth turning outside the open top, and in the middle the big wheel with its teeth",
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


AX = W.unit(FACE + UP * 0.10)


def big(w):
    """Sixty-three teeth, and there were once sixty-four."""
    a, b = W.tangent_pair(AX)
    w.part = "hub"
    def wood(x, y, d):
        c = d @ AX
        r = math.acos(max(-1, min(1, c)))
        return None if r < 0.16 else RUBY if r < 0.42 else W.BLUE
    coat(w, wood, 1000, 492, along=lambda d: np.cross(AX, d) + 1e-3 * X)
    w.part = "spoke"                                                 # eight arms, laid over its face
    for k in range(8):
        g = math.tau * k / 8 + 0.2
        o = a * math.cos(g) + b * math.sin(g)
        P = [W.unit(AX * math.cos(r) + o * math.sin(r)) * 524 for r in np.linspace(0.30, 1.42, 9)]
        w.rod(P, 78, 34, 62, GOLD, normal=W.unit(P[4]))
    w.part = "band"
    for r, t in ((0.86, JADE), (0.24, GOLD)):
        n = int(math.tau * math.sin(r) * 526 / 52)
        for k in range(n):
            g = math.tau * k / n
            if r > 0.5 and min(abs(math.remainder(g - math.tau * j / 8 - 0.2, math.tau)) for j in range(8)) < 0.13:
                continue
            o = a * math.cos(g) + b * math.sin(g)
            d = W.unit(AX * math.cos(r) + o * math.sin(r))
            w.plate(d * 522, d, np.cross(AX, o), (40, 28, 48), t)
    w.part = "tooth"
    for k in range(48):
        g = math.tau * k / 48
        o = a * math.cos(g) + b * math.sin(g)
        s = np.cross(AX, o)
        for q, t in enumerate((RUBY, RUBY)):
            w.plate(AX * (20 - 44 * q) + o * 552, o, s, (42, 44, 69), t)
        if k != 11:
            w.plate(AX * -2 + o * 612, o, AX, (30, 66, 70), GOLD)
    w.part = "shaft"
    for q in range(8):
        w.ring(AX * (508 + 44 * q), AX, 74, 40, 40, 11, JADE if q % 3 == 1 else W.BLUE)


def gear(w, c, axis, R, n, t, t2, deep=26):
    """A wheel with teeth, and arms."""
    a, b = W.tangent_pair(axis)
    w.ring(c, axis, R, deep, 26, max(8, int(math.tau * R / 46)), t)
    for k in range(n):
        g = math.tau * k / n
        o = a * math.cos(g) + b * math.sin(g)
        w.plate(c + o * (R + 27), o, axis, (math.tau * R / n * 0.46, 28, deep * 0.9), t2)
    for k in range(4):
        g = math.tau * k / 4 + 0.4
        o = a * math.cos(g) + b * math.sin(g)
        w.rod([c + o * 24, c + o * (R - 18)], 24, 18, 54, t2, normal=axis)


def works(w):
    w.part = "gear"
    gear(w, UP * 700 + Z * 60, UP, 210, 24, JADE, GOLD, 34)
    w.rod([UP * 760 + Z * 60, UP * 1040 + Z * 60], 62, 62, 90, RUBY, normal=X)
    for x, z, y in ((-720, 110, 330), (720, 110, 330), (0, -720, 330)):
        c = np.array([x * 1.0, y, z * 1.0])
        gear(w, c, UP, 92, 13, GOLD, RUBY, 28)
        w.rod([c + UP * 20, c + UP * 330], 22, 22, 74, W.BLUE, normal=X)
        w.rod([c - UP * 20, c - UP * 330], 22, 22, 74, W.BLUE, normal=X)
        w.part = "stone"                                             # weighs as much as a cow, and hums
        s = c - UP * 520
        for h, R, t in ((0, 170, W.BLUE), (52, 170, JADE), (104, 170, W.BLUE)):
            w.ring(s + UP * h, UP, R, 47, 22, 22, t)
        for R, t in ((140, W.BLUE), (92, RUBY), (46, W.BLUE)):
            w.ring(s + UP * 134, UP, R, 15, 42, max(6, int(math.tau * R / 50)), t)
        w.part = "hopper"
        for q in range(4):
            w.ring(s + UP * (176 + 30 * q), UP, 34 + 24 * q, 27, 12, 8 + 2 * q, GOLD if q % 2 else RUBY)
        w.part = "gear"


def house(w):
    w.part = "board"                                                 # the wall, leaning in
    N = 64
    for k in range(N):
        a = math.tau * k / N
        if math.sin(a) > 0.76:
            continue
        for q in range(10):
            y = -420 + 96 * q
            R = min(1090 - 26 * q, math.sqrt(1122 ** 2 - y * y))
            t = W.BLUE if k % 8 else RUBY
            if q in (3, 7) and k % 8 == 4:
                continue
            w.plate(on_(a, y, R), on_(a, 90, 1000), UP, (math.tau * R / N * 0.90, 16 if k % 8 else 34, 90), t)
    w.part = "beam"
    for y, R in ((-150, 1010), (420, 940)):
        for k in range(16):
            a = math.tau * (k + 0.5) / 16
            if math.sin(a) > 0.74:
                continue
            o = on_(a, 0, 1)
            w.rod([o * (R - 250) + UP * y, o * R + UP * y], 34, 40, 80, GOLD, normal=UP)
        for k in range(46):
            a = math.tau * k / 46
            if math.sin(a) > 0.74 or k % 9 == 4:
                continue
            w.plate(on_(a, y + 32, R - 70), UP, on_(a + math.pi / 2, 0, 1), (150, 15, math.tau * (R - 70) / 46 * 0.92), W.BLUE)
    w.part = "cap"                                                   # it runs on rollers
    for k in range(34):
        a = math.tau * k / 34
        if math.sin(a) > 0.86:
            continue
        w.plate(on_(a, 600, 900), UP, on_(a + math.pi / 2, 0, 1), (76, 34, 148), JADE if k % 2 else GOLD)
        ball(w, on_(a, 560, 880), 24, UP, RUBY, 19, 9) if k % 2 else None
    w.part = "sail"                                                  # four of them, going round outside
    c = W.unit(np.array([0.30, 0.93, 0.05])) * 890
    S = W.unit(c)
    a, b = W.tangent_pair(S)
    for k in range(4):
        g = math.tau * k / 4 + 0.35
        o = a * math.cos(g) + b * math.sin(g)
        s = np.cross(S, o)
        L = [70, 160, 250, 340, 430, 510]
        P = [c + o * x for x in L]
        P = [q * min(1, 1090 / np.linalg.norm(q)) for q in P]
        w.rod(P, 26, 26, 84, GOLD, normal=S)
        for i, q in enumerate(P[1:]):
            for j in (0, 1):
                m = q + s * (44 + 62 * j)
                m = m * min(1, 1090 / np.linalg.norm(m))
                w.plate(m, S, o, (56, 11, 76), RUBY if (i + j) % 2 else W.BLUE)


def folk(w):
    w.part = "sack"
    c = np.array([-760.0, 0.0, 250.0])
    def sack(c, k, t):
        ball(w, c, 52 * k, UP, t, 28 * k, 12, tall=1.3)
        w.rod([c + UP * 66 * k, c + UP * 96 * k], 34 * k, 34 * k, 30 * k, GOLD, normal=X, taper=lambda q: 0.8 + 0.4 * q)
    for q, y in enumerate((-330, -20, 280)):
        sack(c + UP * y, 1.0, (JADE, RUBY, JADE)[q])
    for q in range(13):
        w.ring(c + UP * (-200 + 62 * q), X if q % 2 else Z, 24, 12, 10, 8, GOLD) if q not in (2, 3, 7, 8) else None
    for i in range(9):
        sack(on_(0.30 + 0.20 * i if i < 4 else 2.35 + 0.17 * (i - 4), -640 + 30 * (i % 2), 760), 1.15, (W.BLUE, JADE, W.BLUE, RUBY)[i % 4])
    w.part = "miller"                                                # if it stopped he would be out of bed
    p, f, u, s = loose(np.array([540.0, -520.0, 620.0]), W.unit(np.array([-0.3, 0.9, 0.2])), W.unit(np.array([-0.85, -0.1, 0.4])))
    limb(w, [p(-120, 0), p(-40, 24), p(50, 26)], 46, W.BLUE, 30, lambda t: 0.8 + 0.45 * math.sin(math.pi * t))
    ball(w, p(104, 44), 34, u, GOLD, 20, 9)
    w.rod([p(126, 60), p(164, 80), p(206, 60)], 36, 36, 30, RUBY, normal=u, taper=lambda t: 1.3 - 1.0 * t)
    for e in (-1, 1):
        limb(w, [p(-120, 0, 22 * e), p(-190, -6, 30 * e)], 18, JADE, 28)
        w.plate(p(-214, 14, 30 * e), f, u, (30, 18, 56), RUBY)
        limb(w, [p(40, 40, 44 * e), p(0, 70, 40 * e), p(-20, 72, 8 * e)], 13, W.BLUE, 24)
    w.part = "cat"
    p, f, u, s = loose(np.array([-250.0, -720.0, 690.0]), W.unit(np.array([0, 0.93, 0.3])), W.unit(np.array([1.0, 0, 0.1])))
    limb(w, [p(-50, 26), p(-10, 60), p(6, 96)], 32, RUBY, 24, lambda t: 1.15 - 0.35 * t)
    ball(w, p(20, 138), 33, u, RUBY, 20, 9)
    for e in (-1, 1):
        w.plate(p(16, 176, 18 * e), f, u, (18, 9, 26), RUBY)
        ball(w, p(48, 144, 13 * e), 6, u, GOLD, 7, 4)
    w.rod([p(-70, 14), p(-120, 10), p(-150, 34), p(-140, 66)], 14, 14, 28, RUBY, normal=u)
    w.part = "mouse"
    for i in range(7):
        c = on_(1.52 - 0.13 * i, -790 + 10 * (i % 2), 640)
        g = on_(1.52 - 0.13 * i - math.pi / 2, 0, 1)
        ball(w, c, 17, UP, JADE if i % 2 else GOLD, 13, 6)
        ball(w, c + g * 20 + UP * 5, 10, UP, JADE if i % 2 else GOLD, 9, 5)
        w.rod([c - g * 18, c - g * 56 + UP * 10], 5, 5, 40, W.BLUE, normal=UP)


def build(w):
    big(w)
    works(w)
    folk(w)
    house(w)
    w.part = "floor"
    courses(w, lambda d, i, k: W.BLUE, lo=-1.38, hi=-0.44, base=1140, tall=92, wide=96)
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "hub", "spoke", "band", "tooth", "shaft", "gear", "stone", "hopper", "board", "beam", "cap", "sail", "sack", "miller", "cat", "mouse")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Gears", "membrane": "Bicycles", "cytoplasm": ("Seabreeze", "whorl"), "sky": "Threehumps"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Earwig", "element": "Charge", "count": 4},
    {"species": "Swallow", "element": "Space", "count": 4},
]
HIVES = []
