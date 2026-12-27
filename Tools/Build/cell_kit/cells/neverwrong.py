"""Under the roots of an oak tree, where the truffles are, with a nose coming in at the top."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, stare, angle, hull, line

KEY = "neverwrong"
SEED = 3457
NAME = "She Has Never Been Wrong Yet"
DESCRIPTION = "There is nothing to see. That is what everybody says who comes out with them. It is a wood, in the rain, with a man in it, and a dog. The man does not know anything at all. He would tell you so himself. But she has stopped by the fourth oak, and she has put her nose down, and her tail has gone round in a circle. It is coming up between the leaves in a line, like string. She can see it as clear as you see a road. It says old cheese, and it says rain, and it says something nice in a drawer. Down here in the dark they are all sitting very still among the roots, black and knobbly, and they would like to be found. That is the entire plan. The core is the biggest there has been since the war. Oh dear, it says. It has just been breathed on. She has never been wrong yet, and she gets a biscuit."
ORIGIN = {
    "maker": "an oak, a lump that cannot walk anywhere, and a very good nose",
    "today": "if you cannot go and find somebody then you can try smelling interesting",
    "needs": "an enormous nose and two front paws coming down through the roof, thick roots that fork and fork again, black knobbly lumps held in the ends of them, and wavy lines of smell going up from each",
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

LUMPS = [(np.array(p, float), r) for p, r in (((-640, 60, 330), 92), ((660, -150, 260), 104), ((-440, -560, 300), 84), ((420, -620, 120), 96), ((-820, -200, -220), 98), ((800, 160, -330), 92), ((-240, -780, -300), 100), ((300, 60, -880), 104), ((-420, 200, -800), 92), ((640, -500, -520), 88))]


def truffle(w, c, r, seed, coat=RUBY):
    """Black and knobbly, and they would like to be found."""
    w.part = "truffle"
    for i, d in enumerate(W.fibonacci(int(5.2 * (r / 24) ** 2))):
        u, v = W.tangent_pair(d)
        bump = 7 * math.sin(i * 2.3 + seed)
        w.plate(c + d * (r + bump), d, u, (27, 20, 27), coat if (i + seed) % 5 else W.BLUE)


def smell(w, c, r, seed):
    """It is coming up between the leaves in a line, like string."""
    w.part = "smell"
    for e in (-1, 0, 1):
        pts = []
        for k in range(14):
            t = k / 13
            y = c[1] + r + 26 + t * (640 - c[1] * 0.8)
            q = np.array([c[0] * (1 - 0.35 * t) + e * 40 + 30 * math.sin(t * 13 + e + seed), y, c[2] * (1 - 0.3 * t)])
            if 520 < np.linalg.norm(q) < 1090 and W.unit(q) @ Z < 0.84:
                pts.append(q)
        if len(pts) > 3:
            w.rod(pts, 11, 11, 46, JADE, normal=Z)


def roots(w):
    w.part = "root"
    r = np.random.default_rng(21)

    def fork(a, go, long, thick, deep):
        pts = [a]
        for k in range(4):
            go = W.unit(go + r.normal(0, 0.22, 3))
            q = pts[-1] + go * long / 4
            n = np.linalg.norm(q)
            if n < 580:
                go = W.unit(go + W.unit(q) * 0.9)
                q = pts[-1] + go * long / 4
            if n > 1080:
                go = W.unit(go - W.unit(q) * 0.9)
                q = pts[-1] + go * long / 4
            if W.unit(q) @ Z > 0.78:
                break
            pts.append(q)
        if len(pts) < 2:
            return
        (limb(w, pts, thick, GOLD if deep < 2 else W.BLUE, 44) if thick > 17 else w.rod(pts, thick * 1.5, thick * 1.3, 56, GOLD if deep % 2 else W.BLUE, normal=np.cross(go, UP + X * 0.1)))
        if deep < 4:
            for e in (-1, 1):
                fork(pts[-1], W.unit(go + np.cross(go, W.unit(r.normal(0, 1, 3))) * 0.75 - UP * 0.15), long * 0.80, thick * 0.66, deep + 1)
    for k in range(9):
        f = math.tau * k / 9 + 0.35
        o = X * math.cos(f) + Z * math.sin(f)
        if o @ Z < 0.72:
            fork(o * 560 + UP * 800, W.unit(o * 0.8 - UP * 0.8), 330, 44, 0)


def dog(w):
    """She gets a biscuit."""
    c = np.array([0.0, 700, 420])
    p, f, u, s = loose(c, W.unit(Z + UP * 0.35), W.unit(-UP + Z * 0.35))
    w.part = "nose"
    hull(w, p(60, 0), f, u, [(-300, 170, 190, 0), (-160, 150, 160, 0), (0, 112, 116, 0), (60, 80, 88, 0), (84, 30, 40, 0)], GOLD, 46, 14)
    w.part = "tip"
    ball(w, p(146, 66), 62, f, RUBY, 28, 12, tall=0.8)
    for e in (-1, 1):
        w.ring(p(196, 74, 30 * e), W.unit(f + s * e * 0.5), 18, 12, 13, 8, JADE, face="axis")
    w.part = "whisker"
    for e in (-1, 1):
        for k in range(3):
            w.rod([p(40 + 26 * k, 20, 112 * e), p(70 + 34 * k, 30, 230 * e)], 8, 8, 44, W.BLUE, normal=u)
    for e in (-1, 1):
        w.part = "paw"
        q = np.array([330.0 * e, 690, 400])
        limb(w, [q + UP * 210 - Z * 40, q + UP * 90, q], 62, GOLD, 42)
        ball(w, q - UP * 50 + Z * 20, 80, UP, GOLD, 36, 13, tall=0.7)
        for k in (-1, 0, 1):
            limb(w, [q - UP * 80 + X * 44 * k + Z * 50, q - UP * 134 + X * 50 * k + Z * 60], 13, RUBY, 22)


def earth(w):
    w.part = "earth"
    rows = 40
    for i in range(rows):
        la = -math.pi / 2 + 2.62 * (i + 0.5) / rows
        n = max(4, int(math.tau * math.cos(la) * 1120 / 88))
        for k in range(n):
            d = at(la, math.tau * (k + 0.5 * (i % 2)) / n)
            if d @ Z < 0.80:
                stone = (i * 31 + k * 17) % 23 == 0
                w.plate(d * (1126 - (22 if stone else 0)), d, np.cross(UP, d), (66, 16, 82), JADE if stone else W.BLUE)


def build(w):
    dog(w)
    for i, (c, r) in enumerate(LUMPS):
        truffle(w, c, r, i)
        smell(w, c, r, i)
    roots(w)
    earth(w)
    w.part = "wart"
    for i, d in enumerate(W.fibonacci(90)):
        if min(angle(d, spot(FACE, 0.30 * e, 0.12, 1)[1]) for e in (-1, 1)) > 0.34 and d @ FACE > -0.9:
            w.plate(d * 462, d, line(d, 0.3), (58, 34, 58), RUBY if i % 3 else W.BLUE)
    w.part = "eyes"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.30 * e, 0.12, ((24, RUBY, 46), (64, W.BLUE, 34), (92, JADE, 24)))
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: RUBY if math.sin(9 * d[0] + 3) * math.sin(9 * d[1]) * math.cos(7 * d[2]) > 0.0 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "tip", "nose", "paw", "eyes", "truffle", "smell")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Rootball", "membrane": "Cutlery", "cytoplasm": ("Oakfall", "layers"), "sky": "Treehouses"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.05},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Beetle", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Salamander", "element": "Charge", "count": 4},
    {"species": "Rootvole", "element": "Space", "count": 4},
    {"species": "Centipede", "element": "Mass", "count": 2},
]
HIVES = []
