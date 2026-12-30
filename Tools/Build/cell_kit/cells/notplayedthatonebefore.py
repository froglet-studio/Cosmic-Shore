"""The inside of a stone stair at the edge of the sea, with the tide coming in."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "notplayedthatonebefore"
SEED = 5136
NAME = "It Has Not Played That One Before"
DESCRIPTION = "You sit on the steps with your shoes off. That is all that anybody told you. There are slots in the front of the steps, and somebody has cut thirty-five pipes into the stone behind them, long and short, and they go down under the water, and the end is open. A wave comes in at the bottom and it pushes the air up in front of it. That is a note. It does not know that it is one. A small wave does a small one, and when a ship goes by a long way out then about ten minutes later there is a chord, and people look up from their sandwiches. Nobody is playing it. People do come and ask when it starts. There was a man who came every evening for a year to write it down, and he said that it had never once repeated itself, and he said that it had been very close on the fourth of May. Down here you can see it coming. The core is the big hollow stone that all of the pipes run through on the way. It is round and it has holes in it, and the wind goes in at one and comes out at another. It hums before the note. If you put your hand on it then you can feel which one is next. It is going to be a low one."
ORIGIN = {
    "maker": "a man with a chisel, and the sea after that",
    "today": "if a ship goes by then wait ten minutes",
    "needs": "a round sea cave of cut white stone with a great stair curving round it all the way up, dark slots in the front of every step with rings of sound coming out, stone pipes in a row from short to tall like an organ going down into green water, waves rolling in at the bottom with curling tops, bubbles going up the pipes, people on the steps with their shoes beside them, a small dog with its head on one side, a man writing in a book, gulls, a ship a long way off, mussels and weed along the tide line, crabs, and in the middle an enormous round hollow stone with ringed holes in it like an ocarina and air curling out of them",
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


HOLES = ((0.0, 0.34, 0.20), (-0.44, 0.12, 0.15), (0.44, 0.10, 0.15), (-0.24, -0.30, 0.12), (0.26, -0.32, 0.12), (0.0, -0.62, 0.09), (0.62, -0.42, 0.08), (-0.62, -0.42, 0.08))


def hollow(w):
    """It hums before the note."""
    w.part = "hollow stone"
    back = [W.unit(np.array(p, float)) for p in ((0.9, 0.3, -0.4), (-0.9, 0.2, -0.5), (0.3, -0.2, -0.95), (-0.4, 0.6, -0.7), (0.1, 0.97, -0.1))]
    def skin_(x, y, d):
        if d @ FACE > 0 and any(math.hypot(x - a, y - b) < r for a, b, r in HOLES) or any(d @ b > 0.975 for b in back):
            return None
        return GOLD if math.sin(14 * d[1] + 1.5 * math.sin(4 * math.atan2(d[2], d[0]))) > -0.15 else W.BLUE
    coat(w, skin_, 1300, 490)
    w.part = "rim of a hole"
    M = [spot(FACE, a, b, 512) + (r * 512,) for a, b, r in HOLES] + [(b * 512, b, 116.0) for b in back]
    for i, (p, m, r) in enumerate(M):
        w.ring(p, m, r * 1.14, 30, 36, max(9, int(math.tau * r / 38)), RUBY)
        w.part = "note coming out"
        for j in range(3):
            q = p + m * (74 + 62 * j)
            if np.linalg.norm(q) < 800 and i in (6, 7, 8, 9):
                w.ring(q, m, r * (1.0 + 0.34 * j), 9, 13, max(9, int(math.tau * r / 40)), JADE)
        w.part = "rim of a hole"


def stair(w):
    w.part = "stair"
    turns = 1.72; n = 92
    for k in range(n):
        t = k / (n - 1); a = math.pi / 2 + 0.55 + (math.tau * turns) * t * 0.93; y = -560 + 1130 * t; R = min(880, math.sqrt(1040 ** 2 - (abs(y) + 60) ** 2)); da = math.tau * turns * 0.93 / n
        if math.sin(a) > 0.86 and -480 < y < 480:
            continue
        o = -on_(a, 0, 1); s = on_(a + math.pi / 2, 0, 1); c = on_(a, y, R)
        w.plate(c, UP, s, (230, 24, R * da * 0.96), W.BLUE); w.plate(c + o * 104 - UP * 38, o, s, (46, 16, R * da * 0.96), W.BLUE if k % 3 else JADE)
        if k % 3 == 1:
            w.part = "slot"; w.plate(c + o * 122 - UP * 36, o, s, (22, 12, R * da * 0.62), RUBY); w.part = "stair"
        if k % 9 == 4:
            w.part = "note out of a step"
            for j in range(3):
                q = c + o * (150 + 34 * j) - UP * (32 - 8 * j)
                if np.linalg.norm(q) > 640:
                    w.ring(q, o, 24 + 15 * j, 8, 9, 9 + 2 * j, (GOLD, RUBY, JADE)[(k // 9) % 3])
            w.part = "stair"


def pipes(w):
    N = 27
    for i in range(N):
        a = math.pi / 2 + 0.60 + (math.tau - 1.2) * i / (N - 1); top = -180 + 560 * abs(math.sin(1.5 * math.pi * i / (N - 1) + 0.35)); R = 1012; r = 38 + 10 * (i % 2)
        w.part = "stone pipe"
        y = -470.0
        while y < min(top, 330):
            w.ring(on_(a, y, min(R, math.sqrt(1110 ** 2 - y * y) - r - 12)), UP, r, 78, 13, 8, (W.BLUE, JADE, W.BLUE, W.BLUE)[i % 4]); y += 84
        w.part = "mouth of a pipe"
        w.ring(on_(a, y - 22, min(R, math.sqrt(1110 ** 2 - y * y) - r - 12)), UP, r + 12, 22, 20, 10, RUBY)
        w.part = "bubble"
        for j in range(3):
            w.plate(on_(a + 0.02 * (j - 1), -560 - 40 * j, 850 - 30 * j), W.unit(on_(a, 0.4, -1)), UP, (18, 15, 18), W.BLUE)


def sea(w):
    w.part = "sea"
    for i in range(-12, 13):
        for j in range(-12, 13):
            x, z = 74.0 * i + 37 * (j % 2), 64.0 * j; r = math.hypot(x, z)
            if r > 800:
                continue
            g = math.atan2(z, x); h = 34 * math.sin(r / 62 - 1.5 * math.sin(2 * g)); y = -690 + h; s = 34 / 62 * math.cos(r / 62 - 1.5 * math.sin(2 * g))
            w.plate(np.array([x, y, z]), W.unit(UP - on_(g, 0, 1) * s), on_(g, 0, 1), (66, 13, 68), W.BLUE if h > 22 else JADE)
    w.part = "curling wave"
    for i in range(5):
        a = math.pi / 2 + 0.85 + (math.tau - 1.7) * i / 4; o = on_(a, 0, 1); s = on_(a + math.pi / 2, 0, 1); c = on_(a, -640, 620)
        for k in range(-4, 5):
            H = 1 - 0.05 * k * k
            Q = [c + s * 46 * k + o * (120 - 96 * math.sin(t) * H) * 1.0 + UP * (150 * (1 - math.cos(t)) / 2) * H for t in np.linspace(0.2, 3.7, 7)]; w.rod(Q, 43, 14, 44, lambda q, n: W.BLUE if q > n - 3 else JADE, normal=o)
    w.part = "mussel"
    for i in range(46):
        a = math.pi / 2 + 0.62 + (math.tau - 1.24) * i / 45; y = -520 + 26 * math.sin(2.4 * i); w.plate(on_(a, y, 930), W.unit(-on_(a, 0, 1) + UP * 0.4), W.unit(UP + on_(a + 1.57, 0, math.sin(5 * i))), (20, 18, 42), RUBY if i % 3 else GOLD)
    w.part = "weed"
    for i in range(20):
        a = math.pi / 2 + 0.66 + (math.tau - 1.32) * i / 19; w.rod([on_(a + 0.04 * math.sin(6 * t + i), -545 - 120 * t, 900 - 60 * t) for t in np.linspace(0, 1, 5)], 17, 7, 32, GOLD if i % 2 else JADE, normal=on_(a, 0, 1))


def listeners(w):
    spots = ((0.16, RUBY, 0), (0.235, GOLD, 1), (0.40, JADE, 0), (0.62, RUBY, 2), (0.66, GOLD, 0), (0.80, JADE, 1), (0.90, RUBY, 0))
    for (t, tt, kind) in spots:
        turns = 1.72; a = math.pi / 2 + 0.55 + (math.tau * turns) * t * 0.93; y = -560 + 1130 * t; R = min(880, math.sqrt(1040 ** 2 - (abs(y) + 60) ** 2)); o = -on_(a, 0, 1); s = np.cross(UP, o); c = on_(a, y + 20, R - 10)
        w.part = "somebody with their shoes off"
        w.rod([c + UP * 12, c + UP * 100], 66, 50, 42, tt, normal=o); ball(w, c + UP * 142, 34, UP, W.BLUE, 22, 13)
        for e in (-1, 1):
            w.rod([c + s * 20 * e + o * 30 + UP * 14, c + s * 24 * e + o * 104 + UP * 18, c + s * 24 * e + o * 116 - UP * 56], 24, 22, 38, W.BLUE, normal=s); w.rod([c + s * 38 * e + UP * 86, c + s * 48 * e + o * 34 + UP * 40], 18, 17, 34, tt, normal=o)
            w.part = "shoe"; w.plate(c + s * (80 + 13 * e) + o * 40 + UP * 6, UP, o, (22, 16, 54), RUBY if tt != RUBY else JADE); w.part = "somebody with their shoes off"
        if kind == 1:
            w.part = "book to write it down in"; w.plate(c + o * 76 + UP * 50, W.unit(UP + o * 0.4), s, (52, 9, 84), W.BLUE); w.rod([c + o * 74 + UP * 62 + s * 20, c + o * 84 + UP * 110 + s * 40], 8, 8, 40, GOLD, normal=o)
        elif kind == 2:
            w.part = "small dog"; d = c + s * 100 + o * 30; w.rod([d + UP * 10, d + UP * 58], 34, 32, 30, GOLD, normal=o); ball(w, d + UP * 86 + o * 8 + s * 8, 22, W.unit(UP + s * 0.5), GOLD, 15, 9)
            for e in (-1, 1):
                w.plate(d + UP * 100 + s * (18 * e + 14), o, W.unit(UP + s * 0.5), (13, 8, 26), RUBY)
    w.part = "gull"
    for i in range(8):
        a = math.tau * i / 8 + 0.3; c = on_(a, 720 + 40 * math.sin(3 * i), 460); f = on_(a + math.pi / 2, 0.1, 1); s = W.unit(np.cross(UP, f)); w.rod([c - f * 34, c + f * 34], 24, 22, 30, W.BLUE, normal=UP); w.plate(c + f * 46, f, UP, (10, 18, 10), GOLD)
        for e in (-1, 1):
            w.plate(c + s * 42 * e + UP * 16, W.unit(UP - s * e * 0.5), s, (32, 7, 62), W.BLUE); w.plate(c + s * 96 * e + UP * 22, W.unit(UP + s * e * 0.25), s, (24, 7, 48), JADE)
    w.part = "ship a long way off"
    c = np.array([-560.0, 300.0, -780.0]); w.rod([c - X * 80, c + X * 80], 44, 32, 52, RUBY, normal=UP); w.rod([c - X * 40 + UP * 36, c + X * 30 + UP * 36], 30, 26, 34, W.BLUE, normal=UP); w.ring(c + UP * 74, UP, 15, 40, 9, 7, GOLD)
    w.part = "roof of the cave"
    for q in range(6):
        th = 0.86 + 0.125 * q; n = max(5, int(42 * math.cos(th)))
        for k in range(n):
            a = math.tau * (k + 0.5 * (q % 2)) / n; d = np.array([math.cos(th) * math.cos(a), math.sin(th), math.cos(th) * math.sin(a)]); w.plate(d * 1090, d, UP if q < 5 else X, (math.tau * 1090 * math.cos(th) / n * 0.90, 18, 124), W.BLUE)


def build(w):
    hollow(w)
    listeners(w)
    stair(w)
    pipes(w)
    sea(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "hollow stone", "rim of a hole", "note coming out", "stair", "slot", "note out of a step", "stone pipe", "mouth of a pipe", "bubble", "sea", "curling wave", "mussel", "weed", "somebody with their shoes off", "shoe", "book to write it down in", "small dog", "gull", "ship a long way off", "roof of the cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Radiolarian", "membrane": "Lighthouse", "cytoplasm": ("Minnow", "streams"), "sky": "Shallows"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Isopod", "element": "Mass", "count": 2},
    {"species": "CaveFish", "element": "Time", "count": 4},
    {"species": "Swallow", "element": "Charge", "count": 4},
    {"species": "Lacewing", "element": "Space", "count": 4},
]
HIVES = []
