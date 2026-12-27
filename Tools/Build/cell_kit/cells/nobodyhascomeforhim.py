"""A hat maker's workshop at night, with a lot of heads in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "nobodyhascomeforhim"
SEED = 5124
NAME = "It Has Got to Go Over the Ears"
DESCRIPTION = "You send your head in once. After that he has got you. There is a lump of wood on the shelf with your name on the bottom, and it is exactly your head, with the flat bit at the back, and he can make you a hat until you die. There are three hundred and eleven of them. There is a duke, and there are two bishops, and there is a jockey next to a lady who weighs as much as his horse. In the day they have hats on, and they do not say anything. At night the steam goes down, and somebody clears his throat, and they start. They know everything. They know who has got thinner on top. They know about the judge. He has got a very small head, for a judge, and he has them made with paper in. The core is a block that nobody has ever come for. It is very big, and it is very round, and it has got no name on the bottom. They made it by mistake, on a Monday. All of the others have got somebody. Every night they put the best one on him, the tall one, with the silk on it, and they all say, that is you, sir. That is you to a T."
ORIGIN = {
    "maker": "three hundred and eleven people who only had to come in once",
    "today": "if there is steam coming out of it then it is not ready",
    "needs": "a round workshop with shelves of wooden heads all the way up, no faces on them but every one a different shape, long ones and flat ones and one like an egg, with bowlers and boaters and top hats and bonnets with flowers and a crown and a cocked hat, reels of ribbon, jars of buttons, trays of feathers, a big copper kettle with steam curling out of it, irons, a pair of long scissors, three hats flying across the room, a cat asleep in a bowler, a tall mirror, and in the middle a huge plain wooden ball of a head with two knots in the wood for eyes and a silk top hat much too small for it",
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


def block(w):
    """That is you to a T."""
    w.part = "head that nobody has come for"
    def skin_(x, y, d):
        if d @ FACE > 0 and any(math.hypot(x - 0.32 * e, y - 0.02) < 0.11 for e in (-1, 1)):
            return None
        # the grain of the wood, which goes round the two knots
        v = d[1] * 9 + 1.1 * math.sin(2 * math.atan2(d[2], d[0]))
        for e in (-1, 1):
            q = math.hypot(x - 0.32 * e, y - 0.02) if d @ FACE > 0 else 9
            v += 2.2 * math.exp(-(q / 0.24) ** 2)
        return GOLD if int(v + 40) % 3 else W.BLUE
    coat(w, skin_, 1500, 490)
    w.part = "knot in the wood"
    for e in (-1, 1):
        round_eye(w, 0.32 * e, 0.02, [(86, 22, RUBY), (58, 22, W.BLUE), (30, 26, JADE)], 512)
    w.part = "smile"
    w.rod([spot(FACE, 0.50 * (t - 0.5), -0.40 - 0.07 * math.sin(math.pi * t), 518)[0] for t in np.linspace(0, 1, 11)], 26, 24, 30, RUBY, normal=FACE)
    w.part = "tall silk hat"
    ax = W.unit(UP + X * 0.14); u = W.unit(np.cross(ax, Z)); v = np.cross(ax, u); b = ax * 505
    def rng(r, y, t, wd, lg, n, lie=False):
        for k in range(n):
            g = math.tau * k / n; d = u * math.cos(g) + v * math.sin(g); w.plate(b + ax * y + d * r, ax if lie else d, d if lie else ax, (math.tau * r / n * 0.93, wd, lg), t if k % 7 else W.BLUE)
    rng(260, 14, JADE, 20, 90, 28, True); rng(315, 32, JADE, 22, 40, 34)
    for q in range(5):
        rng(196 + 3 * abs(q - 2), 46 + 62 * q, RUBY if q == 0 else JADE, 24, 57, 22)
    rng(150, 344, JADE, 16, 84, 16, True); rng(66, 344, JADE, 16, 78, 8, True)


def hat(w, p, k, kind, t, o, u=UP):
    """p is the crown of the head."""
    s = W.unit(np.cross(u, o))
    def rg(r, y, h, th, n, tt):
        w.ring(p + u * y * k, u, r * k, h * k, th * k, n, tt)
    if kind == 0:                                                    # bowler
        rg(46, 0, 9, 22, 8, t); ball(w, p + u * 6 * k, 35 * k, u, t, 27 * k, 12 * k, skip=lambda d: d @ u < 0)
    elif kind == 1:                                                  # top hat
        rg(46, 0, 8, 20, 11, t); rg(33, 24, 40, 12, 9, t); rg(35, 60, 30, 12, 9, t)
    elif kind == 2:                                                  # boater
        rg(54, 0, 9, 32, 12, GOLD); rg(33, 16, 24, 13, 9, RUBY); w.plate(p + u * 30 * k, u, s, (50 * k, 8, 50 * k), GOLD)
    elif kind == 3:                                                  # bonnet with flowers
        rg(48, 0, 10, 28, 11, t); ball(w, p + u * 8 * k, 36 * k, u, W.BLUE, 28 * k, 12 * k, skip=lambda d: d @ u < 0)
        for j in range(5):
            g = math.pi * j / 4; w.plate(p + (s * math.cos(g) + o * math.sin(g)) * 42 * k + u * 18 * k, W.unit(o + u * 0.4), u, (19 * k, 12, 19 * k), (RUBY, GOLD, JADE)[j % 3])
    elif kind == 4:                                                  # crown
        rg(38, 6, 26, 11, 11, GOLD)
        for j in range(5):
            g = math.tau * j / 5; w.plate(p + (s * math.cos(g) + o * math.sin(g)) * 40 * k + u * 36 * k, s * math.cos(g) + o * math.sin(g), u, (14 * k, 9, 34 * k), GOLD if j % 2 else RUBY)
    else:                                                            # cocked hat
        for e in (-1, 1):
            w.rod([p + s * 6 * e * k + u * 44 * k, p + s * 44 * e * k + u * 26 * k, p + s * 78 * e * k + u * 4 * k], 30 * k, 40 * k, 38 * k, t, normal=u)
        w.plate(p + u * 40 * k + o * 26 * k, o, u, (24 * k, 9, 24 * k), RUBY if t != RUBY else GOLD)


def shelves(w):
    A0, A1 = math.pi / 2 + 0.62, math.pi / 2 + math.tau - 0.62; m = 0
    for q in range(6):
        y = -600 + 212 * q; R = min(870, math.sqrt(1050 ** 2 - (abs(y) + (170 if y > 0 else 0)) ** 2))
        n = 40
        w.part = "shelf"
        for k in range(n):
            a = A0 + (A1 - A0) * (k + 0.5) / n; w.plate(on_(a, y, R), UP, on_(a + math.pi / 2, 0, 1), (120, 18, (A1 - A0) * R / n * 0.93), W.BLUE)
        N = int((A1 - A0) * R / 158)
        for k in range(N):
            h = math.sin(12.9898 * m + 2) * 43758.5453; h -= math.floor(h); v = math.sin(78.233 * m) * 43758.5453; v -= math.floor(v); m += 1
            a = A0 + (A1 - A0) * (k + 0.5) / N; c = on_(a, y + 12, R - 6); o = -on_(a, 0, 1)
            r = 34 + 16 * h; tall = 0.9 + 0.45 * v; t = (GOLD, W.BLUE, GOLD, W.BLUE, W.BLUE)[m % 5]
            w.part = "neck"
            w.plate(c + UP * 14, o, UP, (30, 30, 26), t)
            w.part = "wooden head"
            ball(w, c + UP * (28 + r * tall), r, UP, t, 36, 13, tall=tall)
            if m % 7 == 3:
                continue
            w.part = "hat"
            hat(w, c + UP * (28 + 2 * r * tall - 12), 0.62 + 0.012 * r, int(v * 37) % 6, (RUBY, JADE, RUBY, JADE, GOLD)[int(h * 91) % 5], o)


def shop(w):
    w.part = "hat in the air"
    for (p, kind, t, u) in ((np.array([-430.0, 560.0, 560.0]), 2, GOLD, np.array([0.4, 1, 0.2])), (np.array([400.0, 640.0, 520.0]), 0, JADE, np.array([-0.5, 1, 0.1])), (np.array([-560.0, -250.0, 640.0]), 5, RUBY, np.array([0.3, 1, 0.3]))):
        hat(w, p, 1.7, kind, t, Z, W.unit(u))
    w.part = "copper kettle"
    c = np.array([460.0, -690.0, 540.0])
    for q in range(4):
        w.ring(c + UP * 44 * q, UP, (96, 104, 88, 54)[q], 42, 18, 18, GOLD if q % 2 else RUBY)
    w.rod([c + X * 90 + UP * 40, c + X * 150 + UP * 90, c + X * 176 + UP * 140], 34, 30, 48, GOLD, normal=Z); w.rod([c - X * 60 + UP * 160, c + UP * 230, c + X * 60 + UP * 160], 17, 17, 44, GOLD, normal=Z)
    w.part = "steam"
    for j in range(2):
        P = [c + X * (180 + 30 * j + 50 * math.sin(3.2 * t + j)) + UP * (180 + 660 * t) + Z * (60 + 50 * math.cos(3 * t)) for t in np.linspace(0, 1, 16)]
        w.rod([p for p in P if 585 < np.linalg.norm(p) < 1050], 34, 11, 44, W.BLUE, normal=Z, taper=lambda t: 0.6 + 1.0 * t)
    w.part = "reel of ribbon"
    for i in range(6):
        x = -400 + 130 * i; c = np.array([x, -860.0 + 0.0006 * x * x, 470.0]); t = (RUBY, JADE, GOLD)[i % 3]
        w.ring(c, Z, 44, 40, 22, 11, t); w.ring(c + Z * 26, Z, 54, 9, 14, 14, W.BLUE)
        P = [c + UP * (-40) + Z * (40 + 160 * s) + X * 26 * math.sin(7 * s) + UP * 20 * math.sin(9 * s) for s in np.linspace(0, 1, 7)]; w.rod([p for p in P if np.linalg.norm(p) < 1060], 26, 7, 34, t, normal=UP)
    w.part = "cat in a bowler"
    c = np.array([-450.0, -700.0, 590.0]); w.ring(c, UP, 112, 13, 42, 18, JADE); ball(w, c - UP * 6, 84, UP, JADE, 34, 13, skip=lambda d: d[1] > 0); ball(w, c + UP * 34, 60, UP, RUBY, 28, 15, skip=lambda d: d[1] < -0.1)
    ball(w, c + UP * 62 + Z * 54 + X * 20, 36, UP, RUBY, 19, 12)
    for e in (-1, 1):
        w.plate(c + UP * 98 + Z * 54 + X * (20 + 20 * e), Z, UP, (18, 9, 26), RUBY)
    w.rod([c + X * 66 + UP * 40 + Z * 30, c + X * 100 + Z * 60 + UP * 10, c + X * 110 + Z * 70 - UP * 50], 17, 17, 40, RUBY, normal=Z)


def build(w):
    block(w)
    shop(w)
    shelves(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "head that nobody has come for", "knot in the wood", "smile", "tall silk hat", "shelf", "neck", "wooden head", "hat", "hat in the air", "copper kettle", "steam", "reel of ribbon", "cat in a bowler")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Bud", "membrane": "Nightwood", "cytoplasm": ("Broomcupboard", "clumps"), "sky": "Lanterns"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Ladybird", "element": "Charge", "count": 2},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
