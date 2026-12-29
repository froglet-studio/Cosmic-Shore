"""One banyan that has walked round the core: a single roof held up on a hundred and forty pillars.

A banyan lets down roots from its boughs, and each one that reaches the ground thickens into another trunk, so the tree
goes on for ever and has no middle. The boughs run in a net overhead; where two meet stands a pillar. The roots that have
not landed yet hang in the halls.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "banyan"
SEED = 347
NAME = "Banyan Court"
DESCRIPTION = "One tree roofs the whole core and stands on more than a hundred pillars. Weave the halls at speed, dodge the hanging roots, and pop up through a gap in the leaves."
ORIGIN = {
    "maker": "one living tree that lets roots down from its boughs and turns every one that lands into a trunk",
    "today": "a flora dies when its one heart is taken, however large it is",
    "needs": "a plant that seats a new heart wherever a hanging root touches ground, so it must be uprooted pillar by pillar",
}
N = 74
POSTS = T.spread(N, 5, jitter=0.55)
ROOF = 770.0


def links():
    """The net of boughs: neighbours joined, but never across another bough."""
    from scipy.spatial import ConvexHull
    pairs = sorted({tuple(sorted((int(t[i]), int(t[i - 1])))) for t in ConvexHull(POSTS).simplices for i in range(3)}, key=lambda e: np.linalg.norm(POSTS[e[0]] - POSTS[e[1]]))
    count, out = np.zeros(N, int), []
    for a, b in pairs:
        if count[a] < 4 and count[b] < 4:
            count[a] += 1
            count[b] += 1
            out.append((a, b))
    return out


LINKS = links()


def pillar(w, d, k, dom):
    """Many roots grown together, splaying at the foot and at the head."""
    o = T.round_about(d, k * 2.4)
    n = 5 if k % 3 else 8
    R = 13 if k % 3 else 25
    H = ROOF - T.FLOOR - 16
    w.part = "pillar"
    for i in range(n):
        a = i * math.tau / n
        def p(t):
            u = T.round_about(d, a + 1.5 * t * (1 if k % 2 else -1) + k)
            r = R * (0.86 + 1.5 * math.exp(-t * 9) + 1.9 * math.exp(-(1 - t) * 8)) + 4 * math.sin(7 * t + i)
            return d * (T.FLOOR + 6 + H * t) + u * r + o * 24 * math.sin(math.pi * t)
        path = W.resample([p(t) for t in np.linspace(0, 1, 26)], 41)
        for j in range(len(path) - 1):
            c = (path[j] + path[j + 1]) / 2
            w.add(c, W.frame(path[j + 1] - path[j], c - d * np.dot(c, d)), (R * 0.92 if n == 5 else 17, 8, np.linalg.norm(path[j + 1] - path[j]) * 0.91), W.BLUE if (i * 5 + j * 3 + k) % 23 == 0 else dom)
    if k % 2:
        b = T.ground(d, o, R * 3 + 40, 2)
        w.sow(b, b, W.BED)
    else:
        w.sow(d * (T.FLOOR + H * 0.45) + o * (R + 40), o, W.CLIMB)


def build(w):
    weigh = np.array([1.0 if k % 3 else 2.3 for k in range(N)])      # a great pillar counts for more than two thin ones
    for a, b in LINKS:
        weigh[[a, b]] += 1.1
    held, team = dict.fromkeys(W.TEAMS, 0.0), []
    for k in range(N):
        team.append(min(W.TEAMS, key=lambda t: (held[t], (t * 5 + k) % 3)))
        held[team[-1]] += weigh[k]
    for k, d in enumerate(POSTS):
        pillar(w, d, k, team[k])
    for e, (a, b) in enumerate(LINKS):                          # a bough from each pillar's head to the next
        A, B = POSTS[a], POSTS[b]
        side = W.unit(np.cross(A, B))
        p = lambda t: W.unit(A + (B - A) * t) * (ROOF + 12 + 46 * math.sin(math.pi * t)) + side * 16 * math.sin(math.tau * t + e)
        path = W.resample([p(t) for t in np.linspace(0.06, 0.94, 30)], 36)
        n = len(path) - 1
        w.part = "bough"
        for j in range(n):
            go = path[j + 1] - path[j]
            c = (path[j] + path[j + 1]) / 2
            dom = team[a] if j < n / 2 else team[b]
            f = 1.25 - 0.55 * math.sin(math.pi * (j + 0.5) / n)
            for m in (-1, 1):
                w.add(c + side * m * 7.5 * f, W.frame(go, W.unit(c) + side * m * 0.5), (13 * f, 11 * f, np.linalg.norm(go) * 0.91), dom)
        w.part = "leaf"                                         # rosettes of big plain leaves that stand on the boughs
        for j in range(1, n, 2):
            c = path[j]
            u = W.unit(c)
            dom = team[b] if j < n / 2 else team[a]
            q0 = c + u * 20
            for i in range(6):
                g = W.unit(T.round_about(u, i * math.tau / 6 + j + e) + u * (0.32 + 0.38 * (i % 2)))
                w.plate(q0 + g * 33, W.unit(u - g * np.dot(u, g)), g, (25, 2.6, 50), W.BLUE if (i + j + e) % 11 == 0 else dom)
        if e % 2 == 0:
            m = path[n // 2]
            w.sow(m + W.unit(m) * 24, m, W.LEDGE)
        w.part = "hanging root"
        for i in range(2 + e % 2):
            t = 0.28 + 0.24 * i
            c = p(t)
            u = W.unit(c)
            L = 95 + 95 * ((e * 3 + i * 5) % 7) / 6
            x = T.round_about(u, e + i)
            q = lambda v: c - u * (18 + L * v) + x * 9 * math.sin(4 * v + e)
            w.rod([q(v) for v in np.linspace(0, 1, 8)], 6.5, 6, 32, team[a], normal=x, taper=lambda v: 1.15 - 0.6 * v)
            for r in range(4):                                  # the brush at its tip, feeling for the ground
                g = W.unit(T.round_about(u, r * math.tau / 4 + e) * 0.55 - u)
                w.plate(q(1.0) + g * 13, x, g, (2.8, 2.4, 21), W.BLUE if r == 0 else team[a])
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    detail.paint(w, pillar=W.TEAMS[1], leaf=W.TEAMS[0], bough=W.TEAMS[2], **{"hanging root": W.TEAMS[2]})


D0 = POSTS[20]
D1 = POSTS[np.argsort(-(POSTS @ D0))[3]]
M0 = W.unit(D0 + D1)
G0 = W.unit(np.cross(D0, D1))
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1000, "distance": 0.80, "centreOrigin": True, "fov": 48},
    "hall": {"pos": (W.unit(M0 - G0 * 0.18) * 590).tolist(), "target": (W.unit(M0 + G0 * 0.45) * 600).tolist(), "fov": 96},
    "roof": {"pos": (W.unit(M0 - G0 * 0.40) * 960).tolist(), "target": (W.unit(M0 + G0 * 0.25) * 800).tolist(), "fov": 84},
    "up": {"pos": (W.unit(M0) * 500).tolist(), "target": (W.unit(M0 + G0 * 0.10) * 780).tolist(), "fov": 98},
}
PARTS = {"nucleus": "Donotdisturb", "membrane": "Templesteps", "cytoplasm": ("Upsidedownday", "pillars"), "sky": "Redwoods"}
FLORA = [
    {"species": "Monstera", "element": "Time", "count": 10, "cap": 14, "sites": W.BED, "scale": 0.8},
    {"species": "Fiddlehead", "element": "Time", "count": 14, "cap": 20, "sites": W.BED, "scale": 0.9},
    {"species": "Ivy", "element": "Time", "count": 14, "cap": 20, "sites": W.CLIMB, "scale": 0.7},
    {"species": "AirPlant", "element": "Space", "count": 12, "cap": 16, "sites": W.CLIMB, "scale": 0.7},
    {"species": "BirdOfParadise", "element": "Charge", "count": 14, "cap": 20, "sites": W.LEDGE, "scale": 0.8},
    {"species": "JugVine", "element": "Time", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("WeaverBird", "Time"), ("WeaverBird", "Space"), ("LeafInsect", "Time"), ("LeafInsect", "Mass"), ("Toucan", "Time"), ("Gecko", "Charge"), ("Flittermouse", "Time"))]
HIVES = [("Bee Hive", "Space")]
