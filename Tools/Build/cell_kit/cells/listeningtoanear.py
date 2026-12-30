"""A shell shop on a sea front, at the end of the season."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, line

KEY = "listeningtoanear"
SEED = 5130
NAME = "You Can Hear a Person if You Hold It Up"
DESCRIPTION = "Everything in here is made of shells. There is a box made of shells for putting shells in. There is a lamp, and a clock, and a frame with nobody in it, and a ship with cockles for sails that would go down like a cockle. There are the pink ones from the hot sea and there are the ones from the beach outside, which are free on the beach outside. The lady has gone to have her tea. It is quiet. There is a hermit crab in the third drawer down who is trying them on. It has tried on eleven. It goes and has a look in the glass, and it turns round and tries to see the back, and it says that it will think about it. The strings knock together when the door has a draught in it. The core is the big one, from the top shelf. You hold it to your ear, and you hear the sea. Everybody does it. They come in out of the rain, and they pick it up and they go all quiet, and it has had a great many ears. It listens back. It has heard a man deciding, and somebody who had forgotten something, and a boy who was only pretending that he could hear it. At night it holds them all up, one at a time, and it plays them to the others."
ORIGIN = {
    "maker": "the sea, for the shells, and the lady, for the glue",
    "today": "if you pick it up then it will hear what you are thinking about",
    "needs": "a round shop with curved shelves of shells to the ceiling, fans and cones and long twisted spires and coiled ones and cowries with teeth, curtains of shells on strings, a lamp made of a scallop, a ship with shell sails, a clock with shells for numbers, a hermit crab standing in front of a mirror in a shell too big for it with six others on the floor round it, starfish on the wall, a net with glass floats, sponges in a basket, sand between the boards, and in the middle a gigantic sea snail shell wound round and round to a point, with knobs along the ridge and a great shining pink mouth, listening",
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


AX = W.unit(np.array([0.62, 0.62, 0.48]))                            # the point of it is up here


def about(ax):
    u = W.unit(np.cross(ax, Z)); return u, np.cross(ax, u)


def big_one(w):
    """It listens back."""
    u, v = about(AX); lip = W.unit(np.array([-0.78, -0.42, 0.44]))
    def wind(d):
        th = math.acos(max(-1, min(1, d @ AX))); g = math.atan2(d @ v, d @ u) / math.tau
        return (th / 0.62 - g) % 1.0                                 # how far across the turn of the shell
    w.part = "big shell"
    def skin_(x, y, d):
        if d @ lip > 0.90 or (d @ lip > 0.80 and abs((d - lip * (d @ lip)) @ X) < 0.30 and (d - lip) @ UP < 0):
            return None
        q = wind(d)
        return RUBY if q < 0.13 else (GOLD if 0.42 < q < 0.60 else W.BLUE)
    coat(w, skin_, 1500, 490)
    w.part = "ridge"
    P = []
    for k in range(200):
        th = 0.30 + 2.35 * k / 199; g = math.tau * th / 0.62
        d = AX * math.cos(th) + (u * math.cos(g) + v * math.sin(g)) * math.sin(th)
        P.append(d)
    run = []
    for d in P + [None]:
        if d is None or d @ lip > 0.78:
            if len(run) > 2:
                w.rod(run, 58, 46, 50, RUBY, normal=lambda p: W.unit(p))
            run = []
        else:
            run.append(d * 520)
    w.part = "knob"
    for k in range(6, 200, 6):
        d = P[k]
        if d @ lip < 0.72:
            L = 60 + 80 * math.sin(math.pi * k / 200); w.rod([d * 548, d * (548 + L)], 44, 40, 36, GOLD, normal=AX, taper=lambda t: 1.2 - 0.75 * t)
    w.part = "point of the shell"
    for q in range(8):
        r = 176 - 21 * q; w.ring(AX * (500 + 50 * q), AX, r, 46, 26, max(7, int(math.tau * r / 50)), (W.BLUE, RUBY, GOLD)[q % 3])
    w.rod([AX * 905, AX * 990], 26, 26, 42, GOLD, normal=Z, taper=lambda t: 1.2 - 0.8 * t)
    w.part = "shining mouth"
    a, b = about(lip); m = 34
    for j in range(3):
        for k in range(m):
            g = math.tau * k / m; rx, ry = 226 + 48 * j, 280 + 52 * j; d = a * math.cos(g) * rx + b * math.sin(g) * ry
            p = lip * (468 + 46 * j) + d; n = W.unit(lip * (0.5 + 0.35 * j) - W.unit(d)); w.plate(p, n, W.unit(-a * math.sin(g) * rx + b * math.cos(g) * ry), (46, 15, 46 + 8 * j), RUBY if j != 1 else W.BLUE)


def shell(w, c, o, k, kind, t, t2):
    """One shell, k about half its height, standing at c."""
    s = np.cross(UP, o)
    if kind == 0:                                                    # a fan
        for j in range(7):
            g = (j - 3) * 0.36; d = UP * math.cos(g) + s * math.sin(g); w.plate(c + d * k * 1.05, W.unit(o + d * 0.25), d, (k * 0.33, k * 0.20, k * 1.45), t if j % 2 == 0 else t2)
        w.plate(c + UP * k * 0.12, o, s, (k * 0.36, k * 0.24, k * 0.9), t)
    elif kind == 1:                                                  # a long spire
        ax = W.unit(UP + s * 0.25)
        for j in range(6):
            r = k * (0.56 - 0.085 * j); w.ring(c + ax * k * (0.28 + 0.36 * j), ax, r, k * 0.32, k * 0.22, max(5, 9 - j), t if j % 2 == 0 else t2)
    elif kind == 2:                                                  # a coil
        Q = []
        for q in np.linspace(0, 1, 17):
            r = k * (1.0 - 0.82 * q); g = 0.4 + 2.05 * math.tau * q; Q.append(c + UP * k * 1.0 + (s * math.cos(g) + UP * math.sin(g)) * r)
        w.rod(Q, k * 0.44, k * 0.44, k * 0.34, lambda i, n: t if i % 2 else t2, normal=o, taper=lambda q: 1.25 - 0.85 * q)
    elif kind == 3:                                                  # a cowrie, with teeth
        ball(w, c + UP * k * 0.75, k * 0.70, UP, t, k * 0.48, k * 0.26, skip=lambda d: d @ o > 0.86)
        for j in range(4):
            w.plate(c + UP * k * (0.35 + 0.26 * j) + o * k * 0.72, o, s, (k * 0.13, k * 0.12, k * 0.44), t2)
    else:                                                            # a cone
        for j in range(4):
            w.ring(c + UP * k * (0.2 + 0.36 * j), UP, k * (0.22 + 0.17 * j), k * 0.32, k * 0.2, 6 + j, t if j != 2 else t2)


def shop(w):
    A0, A1 = math.pi / 2 + 0.62, math.pi / 2 + math.tau - 0.62; m = 0
    for q in range(6):
        y = -520 + 200 * q; R = min(870, math.sqrt(1045 ** 2 - (abs(y) + (170 if y > 0 else 0)) ** 2))
        w.part = "shelf"; n = 40
        for k in range(n):
            a = A0 + (A1 - A0) * (k + 0.5) / n; w.plate(on_(a, y, R), UP, on_(a + math.pi / 2, 0, 1), (124, 18, (A1 - A0) * R / n * 0.93), W.BLUE)
        N = int((A1 - A0) * R / 142)
        for k in range(N):
            h = math.sin(12.9898 * m + 4) * 43758.5453; h -= math.floor(h); m += 1
            a = A0 + (A1 - A0) * (k + 0.5) / N; kind = (0, 1, 2, 3, 4, 0, 2)[int(h * 97) % 7]; t = (RUBY, GOLD, JADE)[(m + q) % 3]
            w.part = ("fan shell", "long spire", "coiled shell", "cowrie", "cone shell")[kind]
            shell(w, on_(a, y + 12, R - 6), -on_(a, 0, 1), 58 + 12 * h, kind, t, W.BLUE)
    w.part = "string of shells"
    for i in range(26):
        a = math.pi / 2 + (0.50 + 0.033 * (i // 2)) * (-1) ** i; r = 900 - 9 * (i // 2)
        for j in range(12 - (i // 2) % 5):
            c = on_(a, 500 - 70 * j, r)
            if np.linalg.norm(c) < 1120:
                w.plate(c, -on_(a, 0, 1), UP, (26, 10, 32), (JADE, W.BLUE, GOLD, W.BLUE)[(i + j) % 4]); w.plate(c - UP * 35, -on_(a, 0, 1), UP, (5, 5, 28), W.BLUE)
    w.part = "boards with sand between"
    for i in range(-8, 9):
        z0 = 700 * math.sqrt(max(0, 1 - (i / 8.6) ** 2))
        w.rod([np.array([92.0 * i, -700.0, -z0]), np.array([92.0 * i, -700.0, z0])], 78, 16, 150, W.BLUE if i % 3 else JADE, normal=UP)


def crab(w):
    """It says that it will think about it."""
    c = np.array([-340.0, -640.0, 640.0]); f = W.unit(np.array([0.35, 0, 0.7])); s = np.cross(UP, f)
    w.part = "hermit crab"
    ball(w, c + UP * 46, 52, UP, RUBY, 30, 16)
    for e in (-1, 1):
        w.rod([c + UP * 84 + s * 18 * e + f * 20, c + UP * 138 + s * 28 * e + f * 30], 11, 11, 28, RUBY, normal=f); ball(w, c + UP * 150 + s * 29 * e + f * 30, 17, UP, W.BLUE, 13, 9)
        for j in range(3):
            w.rod([c + s * 44 * e + f * (30 - 34 * j) + UP * 40, c + s * 104 * e + f * (40 - 44 * j) + UP * 60, c + s * 130 * e + f * (44 - 50 * j) - UP * 26], 15, 14, 42, RUBY, normal=f)
        w.rod([c + s * 40 * e + f * 40 + UP * 50, c + s * 70 * e + f * 100 + UP * 80], 26, 24, 40, RUBY, normal=UP); w.rod([c + s * 70 * e + f * 104 + UP * 86, c + s * 52 * e + f * 160 + UP * 112], 34, 28, 34, RUBY, normal=UP)
    w.part = "shell that is too big"
    ax = W.unit(-f * 0.75 + UP * 0.8)
    for q in range(6):
        w.ring(c + UP * 60 - f * 34 + ax * 42 * q, ax, 88 - 14 * q, 38, 20, 14 - q, GOLD if q % 2 else W.BLUE)
    w.part = "looking glass"
    g = c + f * 60 + X * 300 + UP * 120 - Z * 20; n = W.unit(c + UP * 100 - g); r = W.unit(np.cross(UP, n)); u = np.cross(n, r)
    for i in range(-1, 2):
        for j in range(-2, 3):
            w.plate(g + r * 52 * i + u * 52 * j, n, u, (49, 9, 49), W.BLUE)
    for k in range(22):
        t = math.tau * k / 22; w.plate(g + r * 98 * math.cos(t) + u * 156 * math.sin(t), n, W.unit(-r * 98 * math.sin(t) + u * 156 * math.cos(t)), (30, 22, 36), GOLD if k % 2 else JADE)
    w.part = "tried it on already"
    for i in range(6):
        p = np.array([-190.0 + 92 * i, -688.0, 560.0 + 46 * math.sin(2.1 * i) + 0.2 * abs(-190 + 92 * i)]); shell(w, p, Z, 40, (1, 2, 4, 0, 3, 2)[i], (JADE, GOLD, RUBY)[i % 3], W.BLUE)


def made(w):
    w.part = "ship made of shells"
    c = np.array([470.0, 420.0, 470.0]); s = W.unit(np.array([0.8, 0, -0.6])); o = np.cross(s, UP)
    for q in range(3):
        for e in (-1, 1):
            w.rod([c + s * x * (0.75 + 0.14 * q) + o * e * 40 * math.cos(x / 100) * (0.6 + 0.2 * q) + UP * (-36 + 28 * q + 0.0022 * x * x) for x in np.linspace(-124, 124, 7)], 26, 13, 38, (GOLD, W.BLUE, RUBY)[q], normal=o)
    for x, h in ((-58, 150), (48, 184)):
        w.rod([c + s * x + UP * 30, c + s * x + UP * h * 1.25], 9, 9, 44, GOLD, normal=o)
        for q in range(2):
            shell(w, c + s * x + UP * (52 + h * 0.52 * q) + o * 14, o, h * 0.24, 0, W.BLUE, JADE)
    w.part = "lamp made of a scallop"
    c = np.array([-500.0, 470.0, 430.0]); w.rod([c + UP * 240, c + UP * 70], 8, 8, 50, W.BLUE, normal=Z)
    for j in range(12):
        g = math.tau * j / 12; d = on_(g, 0, 1); w.plate(c + d * 74 + UP * 30, W.unit(d + UP * 0.8), W.unit(d * 0.8 - UP), (36, 11, 100), RUBY if j % 2 else GOLD)
    ball(w, c - UP * 16, 36, UP, W.BLUE, 22, 13)
    w.part = "starfish"
    for i in range(7):
        a = math.pi / 2 + 1.0 + 0.71 * i; c = on_(a, 640, 640); n = -W.unit(c); r = W.unit(np.cross(UP, n)); u = np.cross(n, r)
        for j in range(5):
            g = math.tau * j / 5 + 0.3 * i; d = r * math.cos(g) + u * math.sin(g); w.rod([c + d * 24, c + d * 104], 38, 20, 38, (JADE, GOLD, RUBY)[i % 3], normal=n, taper=lambda t: 1.25 - 0.8 * t)
    w.part = "net"
    for q in range(7):
        r = 330 + 62 * q; y = math.sqrt(1010 ** 2 - r * r) - 60 * abs(math.sin(q)); 
        w.ring(UP * y, UP, r, 7, 7, 30, W.BLUE)
    for k in range(30):
        a = math.tau * k / 30; w.rod([on_(a + 0.10 * math.cos(math.pi * q), math.sqrt(1010 ** 2 - (330 + 62 * q) ** 2) - 60 * abs(math.sin(q)), 330 + 62 * q) for q in range(7)], 7, 7, 66, W.BLUE, normal=UP)
    w.part = "glass float"
    for i in range(8):
        a = math.tau * (i + 0.5) / 8; ball(w, on_(a, 770, 470), 52, UP, (JADE, GOLD, JADE, RUBY)[i % 4], 30, 13)


def build(w):
    big_one(w)
    crab(w)
    made(w)
    shop(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "big shell", "ridge", "knob", "point of the shell", "shining mouth", "shelf", "fan shell", "long spire", "coiled shell", "cowrie", "cone shell", "string of shells", "boards with sand between", "hermit crab", "shell that is too big", "looking glass", "tried it on already", "ship made of shells", "lamp made of a scallop", "starfish", "net", "glass float")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Pearldive", "membrane": "Lighthouse", "cytoplasm": ("Wonkywheel", "whorl"), "sky": "Mermaids"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Isopod", "element": "Mass", "count": 2},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
