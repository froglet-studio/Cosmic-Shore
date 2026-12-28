"""A nest box on a tree, with a hole in it the size of a coin.

The hole keeps out everything that is bigger than the hole. Nobody can say how the core got in.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "roundhole"
SEED = 1531
NAME = "The Round Hole"
DESCRIPTION = "Five boards, a roof that lifts, and a hole just wide enough, and there has been somebody in it every spring since. This year it is the core, sitting in the moss as if it had been laid there. Go in at the front door like everybody else, round the back of the core, and out by the board that has come off its nails."
ORIGIN = {
    "maker": "a class of seven year olds, with plasters on their thumbs",
    "today": "fauna finds a place or does without",
    "needs": "a dead flora that is all door, sized for one kind of creature, and is lived in by whoever fits",
}
U = W.unit(np.array([0.05, 0.99, 0.06]))
G = W.unit(np.array([0.74, 0.0, 0.67]) - U * (np.array([0.74, 0.0, 0.67]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())


HALF, DEEP, FLOOR_ = 505.0, 480.0, -570.0
HOLE = (0.0, 130.0, 236.0)


def top(g):
    """The height of the walls: the roof falls toward the front."""
    return 640 - 150 * (g + DEEP) / (2 * DEEP)


def build(w):
    leafy, wood, bright = W.TEAMS
    rng = np.random.default_rng(SEED)
    # boards, each a run of planks up the wall, a little apart
    w.part = "box"

    def board(at, along, out, width, n, hi, keep, dom):
        m = int((hi - FLOOR_) / 62)
        for i in range(n):
            for j in range(m):
                x = -width + 2 * width * (i + 0.5) / n
                v = FLOOR_ + (hi - FLOOR_) * (j + 0.5) / m
                if keep(x, v, i, j):
                    w.plate(at + along * x + U * v + out * (4 * math.sin(i * 2.7)), out, U, (2 * width / n * (0.95 if i % 3 != 2 else 0.86), 13, (hi - FLOOR_) / m * 0.95), dom(i, j, x, v))
    knot = lambda i, j, x, v: bright if (i * 7 + j * 5) % 23 == 0 else wood
    board(G * DEEP, S, G, HALF, 15, top(DEEP), lambda x, v, i, j: math.hypot(x - HOLE[0], v - HOLE[1]) > HOLE[2] + 24, knot)
    board(-G * DEEP, S, -G, HALF, 15, top(-DEEP), lambda x, v, i, j: not (4 <= i <= 6 and 3 <= j <= 6), knot)
    board(-S * HALF, G, -S, DEEP - 26, 12, top(0), lambda x, v, i, j: v < top(x) - 20 and not (i in (8, 9) and 10 <= j <= 12), knot)
    # the other side has come away at the bottom and hangs from its top nails
    w.part = "loose"
    n, m = 12, 18
    for i in range(n):
        for j in range(m):
            g = -(DEEP - 26) + 2 * (DEEP - 26) * (i + 0.5) / n
            d = 1180 * (j + 0.5) / m
            p = P(HALF + 8 + d * math.sin(0.30), top(0) - d * math.cos(0.30), g)
            if np.linalg.norm(p) < 1130 and p @ U < top(g) - 20:
                w.plate(p, W.unit(S * math.cos(0.30) + U * math.sin(0.30)), W.unit(S * math.sin(0.30) - U * math.cos(0.30)), (74, 13, 62), bright if (i * 7 + j * 5) % 23 == 0 else wood)
    T.sheet(w, lambda s, g: P(s, FLOOR_ - 16, g), np.linspace(-HALF, HALF, 15), np.linspace(-DEEP, DEEP, 14), bright, thick=13, skip=lambda i, j: (i, j) in {(3, 3), (10, 3), (3, 9), (10, 9)})
    # the front door, with its worn edge, and the perch
    w.part = "door"
    c = P(HOLE[0], HOLE[1], DEEP + 24)
    w.ring(c, G, HOLE[2] + 18, 44, 44, 28, bright, face="axis")
    w.ring(c + G * 14, G, HOLE[2] + 66, 26, 22, 30, leafy, face="axis")
    w.rod([P(0, -210, DEEP + 24 + x) for x in (30, 80, 130, 180, 230)], 46, 46, 48, bright)
    # the roof, felted with moss and fallen leaves, and the hinge it lifts on
    w.part = "roof"
    f = lambda s, g: P(s, top(g) + 40 + 5 * math.sin(s / 60), g)
    T.sheet(w, f, np.linspace(-HALF - 110, HALF + 110, 21), np.linspace(-DEEP - 20, DEEP + 190, 19), lambda i, j: leafy if math.sin(i * 0.7 + 1) + math.cos(j * 0.6 + i * 0.2) > 0.25 else bright if j == 17 else wood, thick=19, fill=0.95)
    w.part = "moss"
    for k in range(46):
        s, g = rng.uniform(-560, 560), rng.uniform(-420, 520)
        p = f(s, g) + U * 34
        if np.linalg.norm(p) < 1120:
            w.plate(p + U * 10, W.unit(U + T.round_about(U, k) * 0.4), T.round_about(U, k), (36, 30, 40), leafy)
    # what is inside: moss, hair and twigs, in a bowl
    w.part = "nest"
    for j in range(6):
        r, v = 455 + 12 * math.sin(j), FLOOR_ + 40 + 44 * j
        for i in range(34):
            a = math.tau * (i + 0.5 * j) / 34
            o = P(math.cos(a), 0, math.sin(a))
            q = min(r + 6 * math.sin(i * 3.1), 0.95 * min(HALF / max(1e-6, abs(math.cos(a))), DEEP / max(1e-6, abs(math.sin(a)))) - 30)
            p = o * q + U * v
            if np.linalg.norm(p) > 440:
                w.plate(p, W.unit(o + U * 0.5 * math.sin(i * 2 + j)), W.unit(np.cross(U, o) + U * 0.35 * math.sin(i * 1.7 + j * 2)), (22, 14, 92), (leafy, bright, wood)[(i * 5 + j * 2) % 3 if j % 2 else 0])
    # the tree it is nailed to
    w.part = "trunk"
    line = [P(20 * math.sin(v / 200), v, -870 + 40 * math.cos(v / 260)) for v in np.linspace(-660, 660, 25)]
    T.stem(w, line, lambda t: 225 - 40 * t, 17, 55, lambda k, i: leafy if (k * 3 + i * 5) % 17 == 0 else wood, thick=14, fill=0.93)
    w.rod([P(0, v, -DEEP - 60) for v in np.linspace(-740, 800, 26)], 130, 52, 58, bright, normal=lambda p: G)
    w.part = "bough"
    goals = []
    for d in T.spread(560, 47, jitter=0.35):
        p = d * (900 + 210 * rng.random())
        s, v, g = p @ S, p @ U, p @ G
        if clear(p, 380) and (v > 250 or abs(s) > 780) and g < 620 and not (abs(s) < 720 and v < 0):
            goals.append(p)
    start = W.resample([P(0, 640, -870), P(0, 760, -780), P(-30, 860, -620)], 54)
    tree = T.reach(rng, start, goals, 54, kill=1.0, hold=0.35, turns=80, shy=0.8)
    T.limbs(w, tree, lambda q: min(120, 13 * q ** 0.44), wood, flat=0.85, fill=0.92, least=10)
    w.part = "leaf"
    for k, (p, d) in enumerate(T.ends(tree)):
        if not clear(p, 300):
            continue
        for m in range(5):
            h = W.unit(d * 0.5 + T.round_about(d, m * W.GOLDEN + k))
            T.leaf(w, p + h * 14 - d * 9 * m, h, W.unit(np.cross(W.unit(np.cross(h, d)), h)), 78, 50, leafy, fold=0.3, thick=11)
    w.part = "bird"                                             # one coming home with something, one waiting, one that has just left
    a = P(500, 40, DEEP + 300)
    bird(w, a, W.unit(P(-400, 70, -230)), U, 190, bright, leafy, 0.7)
    bird(w, P(0, -210 + 86, DEEP + 190), W.unit(S * 0.4 + G), U, 112, bright, leafy, -0.7)
    bird(w, P(-520, -330, DEEP + 280), W.unit(-S + G * 0.5 - U * 0.2), U, 170, bright, leafy, 0.3)
    w.rod(W.resample([a + W.unit(P(-400, 70, -230)) * 150 + U * 30 + S * 40 * math.sin(q) - U * 26 * q for q in np.linspace(0, 3, 12)], 26), 13, 13, 26, wood)
    w.part = "undergrowth"
    for k in range(60):
        a = k * W.GOLDEN
        r = 420 + 420 * math.sqrt((k + 0.5) / 60)
        foot = P(r * math.cos(a), -math.sqrt(1125 ** 2 - r * r), r * math.sin(a))
        for q in range(5):
            h = W.unit(T.round_about(U, q * math.tau / 5 + k) * 0.75 + U)
            L = 230 + 60 * math.sin(k)
            pts = [foot + h * L * t - U * L * 0.45 * t * t for t in np.linspace(0, 1, 5)]
            if clear(pts[2], 200) and pts[2] @ U < FLOOR_ - 60:
                w.rod(pts, 40, 10, L / 4.4, leafy, normal=lambda p: U, taper=lambda t: 1.2 - 0.85 * t)
        if k % 9 == 0:
            w.sow(foot, U, W.BED)
    for d in T.spread(14, 167, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(-190, 250, 1070).tolist(), "target": P(0, 20, 0).tolist(), "fov": 112},
    "side": {"pos": P(960, -330, 480).tolist(), "target": P(0, -30, 0).tolist(), "fov": 108},
    "within": {"pos": P(-400, 330, -330).tolist(), "target": P(80, -60, 260).tolist(), "fov": 110},
    "roof": {"pos": P(-560, 880, 420).tolist(), "target": P(0, 90, 0).tolist(), "fov": 108},
}
PARTS = {"nucleus": "Nest", "membrane": "Prisonbreak", "cytoplasm": ("Firstouting", "layers"), "sky": "Lunchbreak"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "FallFern", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hummingbird", "Charge"), ("Hummingbird", "Time"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Beetle", "Time"), ("LeafInsect", "Mass"))]
HIVES = []
