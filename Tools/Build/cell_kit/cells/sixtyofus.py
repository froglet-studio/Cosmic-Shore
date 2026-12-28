"""A ball of carbon: sixty atoms holding hands three at a time in twelve fives and twenty sixes, a football too small to kick, with one stray atom shut inside for the core.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "sixtyofus"
SEED = 2632
NAME = "Sixty of Us and Nobody at the End"
DESCRIPTION = "They were looking for something else. They shot at a bit of soot with a light, and what came off kept weighing the same, and it was always sixty. It took a man all night with scissors and sticky tape to see how sixty could sit down so that nobody was left at the end of a row. You need twelve fives. Without the fives it is only a floor. Then somebody shook one, and there was something in it."
ORIGIN = {
    "maker": "soot, hit with a light, when somebody was looking for something else",
    "today": "eleven days in September, and one long night with sticky tape",
    "needs": "sixty of the same thing, and twelve corners",
}
BALL, FLOOR, FIVES = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
SIZE = 790.0


def sixty():
    """Where the sixty sit: the corners of a football."""
    g = (1 + math.sqrt(5)) / 2
    out = []
    for base in ((0, 1, 3 * g), (1, 2 + g, 2 * g), (g, 2, 2 * g + 1)):
        for turn in range(3):
            for s in range(8):
                v = [base[k] * (-1 if s >> k & 1 else 1) for k in range(3)]
                v = tuple(round(v[(k + turn) % 3], 6) for k in range(3))
                if v not in out and tuple(x + 0.0 for x in v) not in out:
                    out.append(tuple(x + 0.0 for x in v))
    p = np.array(sorted(set(out)))
    a = 0.33                                                                 # turned a little, so that a six faces the way in
    m = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
    return np.array([W.unit(q) for q in p @ m.T])


def atom(w, c, r, dom, part, n=26):
    for q in W.fibonacci(n):
        w.part = part
        w.plate(c + q * r, q, W.tangent_pair(q)[0], (r * 3.0 / math.sqrt(n), 14, r * 3.0 / math.sqrt(n)), dom)


def ball(w):
    p = sixty()
    near = [[j for j in np.argsort(((p - q) ** 2).sum(1))[1:4]] for q in p]
    def five(i, j):                                                          # is this bond on the edge of a five
        for a in near[j]:
            if a == i:
                continue
            for b in near[a]:
                if b == j:
                    continue
                for c in near[b]:
                    if c != a and i in near[c]:
                        return True
        return False
    for i, q in enumerate(p):
        atom(w, q * SIZE, 58, BALL if i % 60 else FIVES, "atoms")
        for j in near[i]:
            if j < i:
                continue
            a, b = q * SIZE, p[j] * SIZE
            d = W.unit(b - a)
            mid = W.unit(a + b)
            side = np.cross(d, mid)
            long = np.linalg.norm(b - a) - 150
            if five(i, j):                                                   # one hand
                w.part = "fives"
                for t in (-0.25, 0.25):
                    w.plate((a + b) / 2 + d * long * t, mid, d, (38, 30, long * 0.47), FIVES)
            else:                                                            # both hands
                for e in (-1, 1):
                    w.part = "sixes"
                    w.plate((a + b) / 2 + side * 30 * e, mid, d, (24, 24, long * 0.96), BALL)
    return p


def panes(w, p):
    """The twelve fives, which do all the work: a five-pointed badge standing clear of the middle of each."""
    for d in icosa():
        five = p[np.argsort(-(p @ d))[:5]]
        c = W.unit(five.mean(0))
        for v in five:
            o = W.unit(v - c * (v @ c))
            w.part = "badges"
            w.plate(c * (SIZE - 20) + o * 62, c, o, (30, 13, 70), FIVES)


def icosa():
    g = (1 + math.sqrt(5)) / 2
    a = 0.33
    m = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
    v = [(0, s, t * g) for s in (-1, 1) for t in (-1, 1)]
    v = v + [(b, c, a_) for a_, b, c in v] + [(c, a_, b) for a_, b, c in v]
    return [W.unit(m @ np.array(q, float)) for q in v]


def floor(w):
    """What it is without the fives: only a floor, all sixes, with one corner of it starting to have an idea."""
    s = 118.0
    pts = {}
    for i in range(-9, 10):
        for j in range(-9, 10):
            for k in (0, 1):
                x = s * math.sqrt(3) * (i + j / 2)
                z = s * (1.5 * j + k)
                r = math.hypot(x, z)
                if r > 1010:
                    continue
                y = -985 + 0.00024 * max(0, r - 250) ** 2 * 1.4
                p = np.array([x, y, z])
                if 860 < np.linalg.norm(p) < 1140:
                    pts[(i, j, k)] = p
    for (i, j, k), p in pts.items():
        w.part = "floor"
        w.plate(p, UP - p * [0.0006, 0, 0.0006], [1, 0, 0], (54, 30, 54), FLOOR)
        if k:
            for o in ((i, j + 1, 0), (i - 1, j + 1, 0), (i, j, 0)):
                if o in pts:
                    q = pts[o]
                    w.part = "floor"
                    w.plate((p + q) / 2, UP, q - p, (23, 19, np.linalg.norm(q - p) - 66), FLOOR if (i + j) % 3 else W.BLUE)


def soot(w):
    """Bits that did not manage it: odd curls of three and four, floating off."""
    for i in range(9):
        d = W.fibonacci(9)[i]
        c = W.unit(d + np.array([0, 0.5, 0])) * 1040
        if c[2] < -300 or c[1] > 900:
            continue                                                         # not right in front of the way in
        a, b = W.tangent_pair(W.unit(c))
        for k in range(4 + i % 3):
            f = k * math.pi / 3
            q = c + (a * math.cos(f) + b * math.sin(f)) * 66
            w.part = "soot"
            w.plate(q, W.unit(c), a * -math.sin(f) + b * math.cos(f), (24, 20, 54), FLOOR if k % 2 else W.BLUE)


def build(w):
    p = ball(w)
    panes(w, p)
    floor(w)
    soot(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "badges", "atoms", "fives", "sixes", "soot", "floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 60, -700], [260, -60, 500], 104),
    "ball": eye([-330, 420, -1060], [0, -30, 0], 108),
    "floor": eye([820, -480, -640], [-60, -520, 60], 104),
    "above": eye([300, 1090, -330], [0, 0, 0], 104),
}
PARTS = {"nucleus": "Teslacoil", "membrane": "Planets", "cytoplasm": ("Solution", "layers"), "sky": "Homewiththeshopping"}
FLORA = [
    {"species": "Globigerina", "element": "Charge", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.8},
    {"species": "Banksia", "element": "Mass", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hedgehog", "Mass", 3), ("Firefly", "Charge", 5), ("Moth", "Space", 3), ("Gecko", "Time", 3))]
HIVES = []
