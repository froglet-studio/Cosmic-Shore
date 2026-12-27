"""Twelve redwoods, so old that fire has burnt a room through the foot of each, and three that fell.

The trunks are furrowed bark round nothing: the heart burnt or rotted and the tree lived on in its skin. A door on each
side makes the foot a gate; the hollow runs all the way up. The fallen ones lie from foot to foot as tunnels, with a
row of young trees standing on their backs, because that is where a seedling finds light.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "redwoods"
SEED = 41
NAME = "Hollow Redwoods"
DESCRIPTION = "Twelve giant trunks, each with a room burnt through its foot. Fly in one door and out the other, run the hollow logs that fell between them, or climb a trunk from inside."
ORIGIN = {
    "maker": "living plants that outlived everything that ate their hearts, and three bodies left lying where they fell",
    "today": "a flora's inner prisms may be grazed while its tips grow on; a withered plant's mass stays where it stood (ECOSYSTEM.md 26.2)",
    "needs": "a tall plant whose foot is eaten through falls whole, in one piece, and new seeds prefer the back of fallen mass",
}
TREES = T.spread(12, 5, jitter=0.35)
TALL = 700.0
ROWS = 19


def girth(t):
    return 80 * (1 - t) ** 0.72 + 7


def trunk(w, d, dom, k, rng):
    side = T.round_about(d, k * 2.1)
    path = [d * (T.FLOOR + 6 + TALL * t) + side * 26 * math.sin(2.2 * t + k) * t for t in np.linspace(0, 1, 24)]
    door = DOOR[k]

    def hole(t, a, _k, _i):
        g = min(abs((a - door + math.pi) % math.tau - math.pi), abs((a - door) % math.tau - math.pi))
        return t < 0.27 and g < 0.80 * (1 - (t / 0.27) ** 2.2)              # two pointed arches, one opposite the other

    def scorched(row, i):
        t, a = (row + 0.5) / ROWS, i * math.tau / 18 + 0.35 * row / ROWS
        g = min(abs((a - door + math.pi) % math.tau - math.pi), abs((a - door) % math.tau - math.pi))
        return W.BLUE if t < 0.36 and g < 0.80 * (1 - min(1, t / 0.33) ** 2.2) + 0.30 else dom
    w.part = "bark"
    T.stem(w, path, lambda t: girth(t) + 58 * math.exp(-t / 0.10), 18, TALL / ROWS, scorched, thick=9, twist=0.35, furrow=0.10,
           skip=hole, fill=0.88, long=0.93, flute=lambda t, a: 1 + 0.16 * math.exp(-t / 0.12) * math.cos(6 * a))
    w.part = "bough"
    for j in range(34):                                                   # short boughs that droop, longest in the middle
        t = 0.36 + 0.62 * j / 33
        o = T.round_about(d, j * W.GOLDEN + k)
        c = np.array(path)[int(t * 23)]
        r = girth(t) + 7
        L = 34 + 118 * (1 - ((t - 0.36) / 0.64)) ** 0.8 * (0.8 + 0.35 * math.sin(2.3 * j))
        s = np.cross(d, o)
        p = lambda x: c + o * (r + L * x) + d * (14 * x - 46 * x * x) + s * 9 * math.sin(3 * x + j)
        w.rod([p(x) for x in np.linspace(0, 1, 7)], 10, 8, 30, dom, normal=d, taper=lambda x: 1.15 - 0.7 * x)
        for x in (0.40, 0.72)[:1 + (L > 70)]:
            for m in (-1, 1):
                g = W.unit(s * m + o * 0.75 - d * 0.22)
                w.plate(p(x) + g * (24 - 5 * x), d + s * m * 0.25, g, (15 - 5 * x, 2.4, 38 - 9 * x), dom if (j + m) % 5 else W.BLUE)
        w.plate(p(1) + (o - d * 0.5) * 16, d + o * 0.5, o - d * 0.5, (11, 2.4, 26), dom)
        if j % 5 == 2:
            w.sow(p(0.5) + d * 9, d, W.LEDGE)
    for j, t in enumerate((0.33, 0.5)):
        o = T.round_about(d, door + math.pi / 2 + math.pi * j)
        w.sow(np.array(path)[int(t * 23)] + o * (girth(t) + 14), W.unit(o + d * 0.4), W.CLIMB)
    w.sow(d * (T.FLOOR + 4), d, W.BASKET)
    w.part = "root"
    for j in range(9):
        a = j * math.tau / 9 + k
        wave = rng.uniform(0, 6)
        w.rod([T.ground(d, T.round_about(d, a + 0.14 * math.sin(4 * x + wave)), 146 + 170 * x, 4 + 22 * (1 - x) ** 3) for x in np.linspace(0, 1, 7)],
              18, 10, 22, dom, normal=W.unit, taper=lambda x: 1.2 - 0.85 * x)
        if j % 3 == 0:
            q = T.ground(d, T.round_about(d, a + 0.35), 215, 2)
            w.sow(q, q, W.BED)


def fallen(w, a, b, dom, k):
    """A log lying from near one foot to near another, hollow, its bark split open along the top here and there."""
    n = W.unit(np.cross(a, b))
    span = math.acos(float(np.dot(a, b)))
    R = 74.0

    def at(t):
        g = span * (0.27 + 0.50 * t)
        d = a * math.cos(g) + np.cross(n, a) * math.sin(g)
        return d * (T.FLOOR + R + 22) + n * (165 + 40 * math.sin(2 * t + k))
    path = [at(t) for t in np.linspace(0, 1, 24)]
    w.part = "log"
    up0 = W.unit(path[0])
    f = T.frames(W.resample(path, 46))
    base = math.atan2(float(np.dot(up0, f[3][0])), float(np.dot(up0, f[2][0])))

    def rot(t, q, row, _i):
        g = abs((q - base + math.pi) % math.tau - math.pi)
        return g < 0.62 * max(0.0, math.sin(7.5 * t + k)) or (g > 2.6 and row % 5 == 2)
    T.stem(w, path, lambda t: R * (1.0 - 0.12 * t + 0.16 * math.exp(-t / 0.07)), 16, 46, lambda row, i: W.BLUE if i % 8 == 3 else dom, thick=8, furrow=0.10, skip=rot, fill=0.88, long=0.93)
    for row, i in ((0, -1), (len(f[0]) - 1, 0)):                            # splinters at the broken end, the torn root plate at the other
        c, t_, x, y = (q[row] for q in f)
        out = t_ * (1 if row else -1)
        w.part = "break"
        for j in range(16):
            o = x * math.cos(j * math.tau / 16) + y * math.sin(j * math.tau / 16)
            L = 26 + 30 * (0.5 + 0.5 * math.sin(3 * j + k))
            g = W.unit(out + o * (0.1 if row else 1.7))
            w.plate(c + o * (R * (0.86 if row else 1.24)) + g * (L / 2 + 8), o - out * (0 if row else 0.6), g, (13, 6, L), dom if j % 4 else W.BLUE)
    for t in np.linspace(0.10, 0.92, 9):                                    # the nursery
        c = at(t)
        w.sow(c + W.unit(c) * (R + 8) if abs(math.sin(7.5 * t + k)) < 0.35 or math.sin(7.5 * t + k) < 0 else c + W.unit(W.unit(c) + n * 0.9) * (R + 9), W.unit(c), W.WATER)


def logs():
    """Three pairs of neighbours, no tree used twice, that lie far from each other."""
    pairs = sorted(((float(np.dot(TREES[i], TREES[j])), i, j) for i in range(12) for j in range(i)), reverse=True)[:20]
    out, used = [], set()
    for _c, i, j in pairs:
        m = W.unit(TREES[i] + TREES[j])
        if used & {i, j} or any(np.dot(m, W.unit(TREES[p] + TREES[q])) > 0.35 for p, q in out):
            continue
        out.append((i, j))
        used |= {i, j}
    return out[:3]


LOGS = logs()


def doors():
    """Each tree's door looks at its nearest neighbour, unless a log lies there, so gates line up from tree to tree."""
    out = []
    for i, d in enumerate(TREES):
        j = next(j for j in np.argsort(-(TREES @ d))[1:] if (i, j) not in LOGS and (j, i) not in LOGS)
        path = np.array([d * (T.FLOOR + 6 + TALL * t) + T.round_about(d, i * 2.1) * 26 * math.sin(2.2 * t + i) * t for t in np.linspace(0, 1, 24)])
        _p, _t, x, y = T.frames(W.resample(path, TALL / ROWS))
        out.append(math.atan2(float(np.dot(TREES[j], y[0])), float(np.dot(TREES[j], x[0]))))
    return out


DOOR = doors()


def sprouts(w, d, k):
    """A felled or burnt redwood sends up a ring of its own shoots; the ones that find light become the next giants."""
    w.part = "sprout"
    for j in range(5):
        o = T.round_about(d, j * math.tau / 5 + k * 0.9)
        foot = T.ground(d, o, 250 + 26 * math.sin(3 * j + k), 4)
        if any(np.dot(W.unit(foot), W.unit(TREES[p] * (1 - t) + TREES[q] * t)) > 0.955 for p, q in LOGS for t in (0.3, 0.5, 0.7)):
            continue
        h = 190 + 90 * math.sin(j * 2.2 + k)
        up = W.unit(foot)
        w.rod([foot + up * h * t for t in np.linspace(0, 1, 7)], 8, 8, 30, W.TEAMS[(k + 1) % 3], taper=lambda t: 1.25 - 0.8 * t)
        for q in range(12):
            t = 0.20 + 0.76 * q / 11
            L = 54 * (1.08 - t)
            g = W.unit(T.round_about(up, q * W.GOLDEN) - up * 0.18)
            w.plate(foot + up * h * t + g * (L / 2 + 6), up + g * 0.18, g, (8 - 3 * t, 2.4, L), W.BLUE if q % 5 == 4 else W.TEAMS[(k + 1) % 3])


def build(w):
    for k, d in enumerate(TREES):
        trunk(w, d, W.TEAMS[k % 3], k, w.rng)
    for k, (i, j) in enumerate(LOGS):
        fallen(w, TREES[i], TREES[j], W.TEAMS[k], k)
    for k, d in enumerate(TREES):
        sprouts(w, d, k)
    # one team to a kind of thing, not to a plant: bark, leaf and fruit tell themselves apart from across the cell
    detail.paint(w, bark=W.TEAMS[1], bough=W.TEAMS[0], sprout=W.TEAMS[0], root=W.TEAMS[2], log=W.TEAMS[2], **{"break": W.TEAMS[2]})


A, B = TREES[LOGS[0][0]], TREES[LOGS[0][1]]
M = W.unit(A + B)
N0 = W.unit(np.cross(A, B))
E = TREES[5]
F = TREES[next(j for j in np.argsort(-(TREES @ E))[1:] if (5, j) not in LOGS and (j, 5) not in LOGS)]
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1130, "distance": 0.80, "centreOrigin": True, "fov": 48},
    "door": {"pos": (E * 545 + W.unit(F - E * np.dot(E, F)) * 330).tolist(), "target": (E * 555).tolist(), "fov": 84},
    "log": {"pos": (W.unit(M - A * .35 + N0 * .9) * 690).tolist(), "target": (W.unit(M + N0 * .25) * 520).tolist(), "fov": 84},
    "climb": {"pos": (E * 480).tolist(), "target": (E * 900).tolist(), "fov": 100},
}
PARTS = {"nucleus": "Fireengine", "membrane": "Firestation", "cytoplasm": ("Splinter", "even"), "sky": "Redwoods"}
FLORA = [
    {"species": "Fiddlehead", "element": "Time", "count": 24, "cap": 36, "sites": W.BED, "scale": 1.7},
    {"species": "Frond", "element": "Time", "count": 16, "cap": 24, "sites": W.BED, "scale": 0.6},
    {"species": "Quill", "element": "Time", "count": 20, "cap": 24, "sites": W.WATER, "scale": 1.6},
    {"species": "ShelfStair", "element": "Space", "count": 8, "cap": 12, "sites": W.CLIMB, "scale": 0.7},
    {"species": "ReindeerLichen", "element": "Time", "count": 26, "cap": 38, "sites": W.LEDGE, "scale": 2.0},
    {"species": "Conifer", "element": "Mass", "count": 10, "cap": 14, "sites": W.LEDGE, "scale": 0.8},
    {"species": "GhostBells", "element": "Time", "count": 12, "cap": 12, "sites": W.BASKET, "scale": 1.3},
    {"species": "Saxifrage", "element": "Charge", "count": 10, "cap": 16, "sites": W.CLIMB, "scale": 1.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("BarnOwl", "Time"), ("Stag", "Mass"), ("Beetle", "Charge"), ("Silkmoth", "Space"), ("Swift", "Time"), ("Rootvole", "Time"), ("Weaver", "Space"))]
HIVES = [("Bee Hive", "Mass")]
