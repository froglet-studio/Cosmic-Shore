"""It has a hundred and twenty rooms and all of them are the same size.

Yes, even that one. It only looks bigger from here.
"""
import itertools
import math

import numpy as np

import land
import world as W

KEY = "fourth"
SEED = 1699
NAME = "Every Room Is the Middle One"
DESCRIPTION = "A shape with one more direction than there is room for, laid flat into this one. It is made of a hundred and twenty rooms, each with twelve doors of five sides, and here you can see the ones that are neither hidden in the core nor out past the wall. They all have the same walls, though the far ones look larger. Every coloured row of rooms bends round until it meets itself, so follow one."
ORIGIN = {
    "maker": "the regular solid of four dimensions that has a dodecahedron for every face, seen as light would throw its shadow",
    "today": "solids here have three dimensions (Thirteen and No More)",
    "needs": "a way to look at a fourth",
}
H = W.frame([0.36, 0.80, 0.48], [0.91, -0.12, -0.40])
G0 = 452.0
FAR = 640.0                                                      # how large the half-way sphere is thrown


def _solid():
    """The corners and edges of the 120-cell, and the middles of its rooms, as unit quaternions (x, y, z, w)."""
    g = (1 + 5 ** 0.5) / 2
    M = [np.array(p) for i in range(4) for s in (1, -1) for p in [[s if j == i else 0.0 for j in range(4)]]]
    M += [np.array(p) for p in itertools.product((0.5, -0.5), repeat=4)]
    even = [p for p in itertools.permutations(range(4)) if sum(p[i] > p[j] for i in range(4) for j in range(i + 1, 4)) % 2 == 0]
    for p in even:
        for a, b, c in itertools.product((1, -1), repeat=3):
            v = (a * g / 2, b / 2, c / (2 * g), 0.0)
            M.append(np.array([v[p[i]] for i in range(4)]))
    M = np.array(M)
    D = M @ M.T
    near = D > math.cos(math.pi / 5) - 1e-6
    V = []
    for i in range(len(M)):                                      # a corner is where four rooms meet, each next to each
        N = [j for j in np.nonzero(near[i])[0] if j > i]
        for a, b, c in itertools.combinations(N, 3):
            if near[a, b] and near[b, c] and near[a, c]:
                V.append(W.unit(M[i] + M[a] + M[b] + M[c]))
    V = np.array(V)
    E = V @ V.T
    np.fill_diagonal(E, -1)
    top = E.max()
    I, J = np.nonzero(np.triu(E > top - 1e-6))
    return M, V, list(zip(I, J))


ROOMS, CORNERS, EDGES = _solid()


def thrown(q):
    """From the four-dimensional sphere into the space here. A room sits with its middle at the core."""
    return H @ (q[:3] / max(1 - q[3], 1e-6)) * FAR


def _rows():
    """The rooms fall into twelve rows of ten, each row a ring, and no two rows cross. Which row each room is in."""
    def spin(q):                                                 # where the row through q points, one direction for each row
        x, y, z, w = q
        return np.array([2 * (x * z + w * y), 2 * (y * z - w * x), 1 - 2 * (x * x + y * y)])
    g = (1 + 5 ** 0.5) / 2
    T = W.unit(np.array([0.0, 1.0, g]))
    a, b = W.tangent_pair(T)
    # turn the solid so that its five-sided axis is the axis the rows wind about
    R = np.stack([a, b, T])
    out = []
    keys = []
    for m in ROOMS:
        q = np.concatenate([R @ m[:3], [m[3]]])
        s = spin(q)
        for i, k in enumerate(keys):
            if s @ k > 0.99:
                out.append(i)
                break
        else:
            keys.append(s)
            out.append(len(keys) - 1)
    return np.array(out), len(keys)


ROW, ROWS = _rows()
HUES = {0: 0, 3: 1, 5: 2, 8: 0, 10: 1, 11: 2}


def shell(p):
    r = np.linalg.norm(p)
    return G0 + 30 < r < 1128


def bent(a, b, n):
    """The edge from a to b is an arc of a great circle there and an arc of a circle here."""
    e = math.acos(np.clip(a @ b, -1, 1))
    return [thrown((a * math.sin((1 - t) * e) + b * math.sin(t * e)) / math.sin(e)) for t in np.linspace(0, 1, n + 1)]


def frame(w):
    w.part = "beam"
    laid = {0: 0.0, 1: 0.0, 2: 0.0}                              # an edge between two coloured rows goes to the colour that has least
    for i, j in EDGES:
        a, b = CORNERS[i], CORNERS[j]
        near = np.argsort(-(ROOMS @ W.unit(a + b)))[:3]          # an edge has three rooms round it
        hues = [HUES[ROW[m]] for m in near if ROW[m] in HUES]
        hue = min(hues, key=laid.get) if hues else None
        team = W.TEAMS[hue] if hues else W.BLUE
        P = bent(a, b, 24)
        L = sum(np.linalg.norm(P[q + 1] - P[q]) for q in range(24))
        n = max(1, round(L / 38))
        P = bent(a, b, n)
        for q in range(n):
            c, v = (P[q] + P[q + 1]) / 2, P[q + 1] - P[q]
            r = np.linalg.norm(c)
            if not shell(c):
                continue
            wide = 6 + 9 * (r - G0) / 700
            if hues:
                laid[hue] += wide * wide * np.linalg.norm(v)
            o = W.unit(np.cross(v, np.cross(c, v)))
            w.plate(c, o, v, (wide, wide, np.linalg.norm(v) * 0.93), team)


def doors(w):
    """A smaller frame hung in each door between two rooms of one row."""
    w.part = "door"
    for m in range(len(ROOMS)):
        if ROW[m] not in HUES:
            continue
        for k in range(m):
            if ROW[k] != ROW[m] or ROOMS[m] @ ROOMS[k] < math.cos(math.pi / 5) - 1e-6:
                continue
            mid = W.unit(ROOMS[m] + ROOMS[k])
            five = [v for v in CORNERS if v @ ROOMS[m] > 0.92 and v @ ROOMS[k] > 0.92]
            five = sorted(five, key=lambda v: -(v @ mid))[:5]
            x, y = [W.unit(q) for q in _plane(mid, ROOMS[m], five[0])]
            five.sort(key=lambda v: math.atan2(v @ y, v @ x))
            for scale, blue in ((0.70, False), (0.46, True)):
                S = [W.unit(mid * (v @ mid) + (v - mid * (v @ mid)) * scale) for v in five]
                for q in range(5):
                    a, b = thrown(S[q]), thrown(S[(q + 1) % 5])
                    c, v = (a + b) / 2, b - a
                    if not shell(c):
                        continue
                    L = np.linalg.norm(v)
                    face = W.unit(np.cross(v, thrown(mid) - c))
                    n = max(1, round(L / 45))
                    t = 5 + 7 * (np.linalg.norm(c) - G0) / 700
                    for z in range(n):
                        w.plate(a + v * (z + 0.5) / n, face, v, (t * (2.2 if not blue else 1.2), t, L / n * 0.88), W.BLUE if blue else W.TEAMS[HUES[ROW[m]]])


def _plane(mid, room, first):
    """Two directions that span the door: square to its middle and to the way through."""
    through = W.unit(room - mid * (room @ mid))
    x = first - mid * (first @ mid) - through * (first @ through)
    x = W.unit(x)
    rest = np.linalg.svd(np.stack([mid, through, x]))[2][3]
    return x, rest


def ground(w):
    """The core stands in the rooms that nobody can see into, and wears their doors."""
    A = H[:, 1]
    m = 45
    hid = np.array([W.unit(thrown(r)) for r in ROOMS if r[3] < 0.95 and np.linalg.norm(r[:3]) > 0.1 and np.linalg.norm(thrown(r)) < 700])
    row = [ROW[i] for i, r in enumerate(ROOMS) if r[3] < 0.95 and np.linalg.norm(r[:3]) > 0.1 and np.linalg.norm(thrown(r)) < 700]
    for j in range(m):
        q = math.pi * (j + 0.5) / m
        r = G0 * math.sin(q)
        n = max(4, round(math.tau * r / 39))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            o = H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
            d = A * math.cos(q) + o * math.sin(q)
            s = hid @ d
            k = int(np.argmax(s))
            edge = s[k] - np.partition(s, -2)[-2] < 0.035
            w.part = "floor"
            team = W.TEAMS[HUES[row[k]]] if row[k] in HUES and not edge and s[k] > 0.955 else W.BLUE
            w.plate(d * (G0 - (12 if edge else 20)), d, np.cross(A, o), (29, 6, math.tau * r / n * 0.95), team)
            if not edge and (i + 5 * j) % 9 == 0:
                w.sow(d * (G0 - 12), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    frame(w)
    doors(w)
    ground(w)
    land.first(w, "beam", "door", "floor")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else up).tolist()}


_SEEN = [i for i in range(len(ROOMS)) if ROW[i] in HUES and 640 < np.linalg.norm(thrown(ROOMS[i])) < 960]


def through(n, back, fov=92):
    """Stand in one room of a coloured row and look into the next."""
    i = _SEEN[n % len(_SEEN)]
    j = max((k for k in range(len(ROOMS)) if ROW[k] == ROW[i] and k != i), key=lambda k: (ROOMS[i] @ ROOMS[k] > 0.8, -np.linalg.norm(thrown(ROOMS[k]))))
    a, b = thrown(ROOMS[i]), thrown(ROOMS[j])
    return look(a + (a - b) * back, b, fov)


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "row": through(0, 0.1),
    "door": through(4, 0.2),
    "far": through(9, 0.0),
    "in": look(H @ np.array([0.2, 1.05, 0.3]) * 900, H @ np.array([0.5, 0.2, -0.3]) * 500, 92),
    "along": look(H @ np.array([0.8, 0.3, 0.5]) * 780, H @ np.array([-0.2, 0.9, 0.5]) * 800, 96),
}
PARTS = {"nucleus": "Knot", "membrane": "Clockwork", "cytoplasm": ("Tomb", "streams"), "sky": "Blackboard"}
FLORA = [
    {"species": "Allium", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Blowball", "element": "Charge", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "AirPlant", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Space", 5), ("Firefly", "Charge", 6), ("Dragonfly", "Time", 5), ("Beetle", "Mass", 4))]
HIVES = []
