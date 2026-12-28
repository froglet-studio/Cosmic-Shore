"""There are only fifteen places to go, and he has been working it out since breakfast.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "homefortea"
SEED = 2814
NAME = "He Would Like to Be Home for Tea"
DESCRIPTION = "He sells brushes. There are fifteen towns, and he has to go to every one of them once, and come home, and he would like to know the shortest way. That is all he wants to know. You would think that you could tell him. You can't just go to the nearest one every time, because you end up a long way from home with one left over. You could try them all. There are forty-three thousand million ways of doing it, if you do not mind which way round. If he had twenty-five towns then all the computers in the world would still be at it when the sun went out. You can find a good one. You can say that this one here is very good. Nobody can tell you how to be sure of the best without a great deal of trouble, and there is a million dollars for whoever finds out. He has sold one brush."
SUBJECT = "The travelling salesman problem, shortest route visiting every town once and returning home, combinatorial optimisation, NP-hard, P versus NP, tours, cities on a map, delivery round"
ORIGIN = {
    "maker": "a man with a suitcase of brushes, and a map",
    "today": "this one is very good, and he can't be sure",
    "needs": "a million dollars' worth of thinking, or to have started earlier",
}
TOWN, TRIED, BEST = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def man(w, c, u, f, dom, k=1.0, arms=((0.3, 0.2), (0.3, 0.2)), stride=0.0, hat=None, part="man"):
    """Somebody. c is where the feet are, u is up, f is the way they face; k is how big. An arm is (forward, up)."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    w.part = part
    T.limb(w, [h(0, 68), h(2, 102), h(0, 142)], 27 * k, dom, 20 * k)
    for q in W.fibonacci(18):
        w.plate(h(4, 182) + q * 28 * k, q, W.tangent_pair(q)[0], (20 * k, 10 * k, 20 * k), W.BLUE if q @ f > 0.15 else dom)
    for i, e in enumerate((-1, 1)):
        go = stride * e
        T.limb(w, [h(0, 58, 11 * e), h(16 * go + 6 * abs(go), 32, 12 * e), h(34 * go, 5 + 16 * max(0.0, -go), 12 * e)], 12 * k, W.BLUE, 18 * k)
        x, y = arms[i]
        T.limb(w, [h(0, 134, 30 * e), h(26 * x, 134 + 34 * y - 16, 42 * e), h(66 * x, 134 + 66 * y, 44 * e)], 10 * k, dom, 18 * k)
    if hat is not None:
        for m in range(3):
            w.plate(h(-2, 222 + 19 * m), f, u, ((34 - 11 * m) * k, (34 - 11 * m) * k, 17 * k), hat if m != 1 else W.BLUE)
TOWNS = 15
R = 690.0


def towns():
    rng = np.random.default_rng(26)
    p = W.fibonacci(TOWNS) + rng.normal(scale=0.22, size=(TOWNS, 3))
    return p / np.linalg.norm(p, axis=1)[:, None]


def shortest(at):
    """The best way round, and it is the best one: every way is tried, but no bit of it twice."""
    n = len(at)
    d = np.arccos(np.clip(at @ at.T, -1, 1))
    best = {(1 << k, k): (d[0, k], 0) for k in range(1, n)}
    full = [k for k in range(1, n)]
    import itertools
    for size in range(2, n):
        for some in itertools.combinations(full, size):
            bits = sum(1 << k for k in some)
            for k in some:
                best[(bits, k)] = min((best[(bits ^ (1 << k), m)][0] + d[m, k], m) for m in some if m != k)
    bits = sum(1 << k for k in full)
    k = min(full, key=lambda k: best[(bits, k)][0] + d[k, 0])
    way = []
    while k:
        way.append(k)
        bits, k = bits ^ (1 << k), best[(bits, k)][1]
    return [0] + way


def road(w, a, b, r, wide, thick, dom, part, gap=0, lift=0.0):
    g = math.acos(np.clip(a @ b, -1, 1))
    n = max(3, int(g * r / 48))
    for i in range(n):
        if gap and i % gap == 0:
            continue
        t, h = (i + 0.5) / n, 0.5 / n
        at = lambda t: W.unit(a * math.sin((1 - t) * g) + b * math.sin(t * g)) * (r + lift * math.sin(math.pi * t))
        p = at(t)
        if min(np.linalg.norm(p - a * r), np.linalg.norm(p - b * r)) < 112:
            continue
        w.part = part
        w.plate(p, p, at(t + h) - at(t - h), (wide, thick, np.linalg.norm(at(t + h) - at(t - h)) - 3), dom)


def town(w, d, k, home=False):
    """A few houses and a steeple."""
    a, b = W.tangent_pair(d)
    rng = np.random.default_rng(k)
    for r, n in ((0, 1), (84, 6)):
        for j in range(n):
            g = math.tau * j / n + 0.4 * k
            o = a * math.cos(g) + b * math.sin(g)
            s = np.cross(d, o)
            c = d * (R + 6) + o * r
            tall = 3 if r == 0 else 1 + int(rng.integers(0, 2))
            size = 58
            dom = BEST if home else TOWN
            for m in range(tall):
                for q in (o, -o, s, -s):
                    w.part = "town"
                    w.plate(c + d * (22 + 44 * m) + q * size * 0.42, q, d, (size * 0.86, 6.5, 41), W.BLUE if (m + j) % 2 else dom)
            for e in (-1, 1):
                w.part = "roof"
                w.plate(c + d * (44 * tall + 22) + s * e * size * 0.27, d * 0.8 + s * e * 0.75, o, (size * 0.74, 7, size * 1.1), dom)
            if r == 0:
                for m in range(4):
                    w.part = "roof"
                    w.plate(c + d * (44 * tall + 58 + 30 * m), o, d, (26 - 5 * m, 26 - 5 * m, 29), dom if not home else W.BLUE)


def build(w):
    at = towns()
    front = max(range(TOWNS), key=lambda i: at[i] @ W.unit(np.array([-0.45, -0.35, -0.8])))
    at[[0, front]] = at[[front, 0]]
    way = shortest(at)
    for k, d in enumerate(at):
        town(w, d, k, home=k == 0)
    for i, a in enumerate(way):                                              # this one
        b = way[(i + 1) % TOWNS]
        road(w, at[a], at[b], R, 60, 19, BEST, "best")
    rng = np.random.default_rng(7)
    done = {frozenset((a, way[(i + 1) % TOWNS])) for i, a in enumerate(way)}
    for m in range(2):                                                       # and some that he has crossed out
        order = list(rng.permutation(TOWNS))
        for i, a in enumerate(order):
            b = order[(i + 1) % TOWNS]
            g = math.acos(np.clip(at[a] @ at[b], -1, 1))
            if frozenset((a, b)) in done or g > 1.45:
                continue
            done.add(frozenset((a, b)))
            road(w, at[a], at[b], R + 25, 30, 13, TRIED, "tried", 3, 120 * (g / 1.75) + 34 * m)
    a, b = at[way[-1]], at[way[-2]]                                          # him, with one more to go
    u = W.unit(a + b)
    f = W.unit(a - b)
    man(w, u * (R + 14), u, f, TRIED, 1.55, ((0.2, -0.75), (0.8, 0.9)), stride=1.2, hat=None, part="seller")
    s = np.cross(u, f)
    for m in range(-2, 3):                                                   # his case
        for n in range(3):
            w.part = "case"
            w.plate(u * (R + 60 + 32 * n) - s * 72 + f * (31 * m + 14), s, u, (29, 40, 30), TRIED if n == 1 else W.BLUE)
    h = u * (R + 14 + 215 * 1.55)                                            # his hat
    for r, y, n in ((56, 0, 14), (30, 16, 8)):
        for k in range(n):
            g = math.tau * k / n
            o = f * math.cos(g) + s * math.sin(g)
            w.part = "case"
            w.plate(h + o * r + u * y, u if r > 40 else o, np.cross(u, o), (30 if r > 40 else 24, 11, math.tau * r / n * 0.9), TRIED)
    d = at[0]                                                                # and somebody has put the kettle on
    a, b = W.tangent_pair(d)
    for m in range(9):
        p = d * (R + 190 + 32 * m) + a * 26 * math.sin(m * 0.9) + b * 14 * m
        if fits(p, 455, 1160):
            w.part = "roof"
            w.plate(p, a, d, (24 + 4 * m, 13, 27), BEST if m % 2 else W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "seller", "case", "roof", "town", "best", "tried")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1174], [0, 0, 0], 118),
    "home": eye([-760, -160, -880], [-260, -220, -500], 88),
    "side": eye([1140, 160, 160], [0, 0, 0], 112),
    "above": eye([-160, 1130, -240], [0, 0, 0], 112),
}
PARTS = {"nucleus": "Itwentineasilyenough", "membrane": "Withastraw", "cytoplasm": ("Button", "clumps"), "sky": "Winterroom"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
