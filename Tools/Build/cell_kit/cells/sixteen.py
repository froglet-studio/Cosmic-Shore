"""A pediastrum: a green cogwheel one cell thick, floating in a pond, with the core for its middle.

They begin as a bagful of swimmers going round and round one another. Then all of them stop at once, each in its place, and hold on, and that is the
wheel. It never gets another cell. It makes more wheels: somebody's wall splits and out comes a bag with a crowd in it.
"""
import math

import numpy as np

import land
import room
import setting
import world as W
from limbs import ball

KEY = "sixteen"
SEED = 1303
NAME = "Sixteen, Please"
DESCRIPTION = "A very small green cogwheel, out of a pond. It is sixteen cells round the edge and nobody designed it. They started as a crowd in a bag, all swimming round each other, and then without any signal they all stopped, and everybody was in the right place. Nobody has ever been able to do this with people. Go in at a window, through from room to room round the ring, and out between two horns to where the next lot have not quite settled."
ORIGIN = {
    "maker": "sixteen swimmers that all stop at the same moment",
    "today": "a shoal holds together by each following its neighbours, and never becomes a thing",
    "needs": "a shoal that locks into a body: fauna that swim as a crowd, stop, and stand from then on as one structure",
}
INNER, INSIDE, OUTER = W.TEAMS
UP = W.unit([0.05, 1.0, 0.12])
FRONT = W.unit([0.25, 0.10, 1.0])
N = W.unit(FRONT * 0.80 + UP * 0.62)                                        # which way the wheel faces
X = W.unit(np.cross(UP, N))
Y = np.cross(N, X)


def way(a):
    return X * math.cos(a) + Y * math.sin(a)


def edge(ring, u):
    """How far in and out a cell reaches at u, -1 to 1 across it. The outer ones have two horns and a notch between."""
    v = abs(u)
    if ring == 0:
        return 462 + 26 * v ** 3, 742 - 46 * v ** 4 - 34 * max(0, 1 - (v / 0.25) ** 2)
    horn = max(0.0, 1 - abs(v - 0.55) / 0.42) ** 1.25
    return 772 + 36 * v ** 4, 868 + 262 * horn


def cell(w, ring, j, many, empty=False):
    """One cell of the wheel: a pillow with a round window through it, doors to its neighbours, and its green inside."""
    mid = math.tau * (j + 0.5 * ring) / many
    half = math.pi / many * (0.93 if ring == 0 else 0.90)
    dom = OUTER if ring else INNER
    c_r = 602 if ring == 0 else 842
    step = 45
    m = max(4, int(2 * half * (c_r + 40) / step))
    for i in range(m):
        u = (i + 0.5) / m * 2 - 1
        lo, hi = edge(ring, u)
        n = max(1, int(round((hi - lo) / step)))
        for q in range(n):
            r = lo + (hi - lo) * (q + 0.5) / n
            a = mid + u * half
            t = (q + 0.5) / n
            fat = (1 - abs(u) ** 4) ** 0.5 * (1 - abs(2 * t - 1) ** 5) ** 0.5
            narrow = 1.0 if ring == 0 or r < 880 else max(0.30, 1 - (r - 880) / 300)
            high = (24 + 78 * fat) * narrow
            wx, wy = (a - mid) * r, r - c_r
            hole = math.hypot(wx, wy) / (74 if ring == 0 else 50)
            if hole < 1 or (empty and wx > -30):
                continue
            wide = min(2 * half * r / m, 60) * 0.90 * (1 if ring == 0 or r < 900 else narrow ** 0.4)
            for s in (-1, 1):
                w.part = "wall"
                rim = hole < 1.62 or (ring == 0 and q == n - 1)
                w.plate(way(a) * r + N * s * high, W.unit(N * s + way(a) * (0.55 * (2 * t - 1) ** 3) + np.cross(N, way(a)) * 0.5 * u ** 3), way(a), (wide, 11, (hi - lo) / n * 0.90), W.BLUE if rim else dom)
    for s in (-1, 1):                                                        # the walls between neighbours, each with a door
        a = mid + s * half * 0.985
        lo, hi = edge(ring, 0.97)
        for q in range(4 if ring == 0 else 2):
            if ring == 0 and q in (1, 2):
                continue
            r = lo + (hi - lo) * (q + 0.5) / (4 if ring == 0 else 2)
            w.part = "side"
            w.plate(way(a) * r, np.cross(N, way(a)) * s, way(a), (54, 10, (hi - lo) / (4 if ring == 0 else 2) * 0.86), dom)
    if not empty:                                                            # the green, and the round store of starch in it
        c = way(mid) * (c_r + (4 if ring == 0 else -8))
        ball(w, c, ((way(mid), 1.0), (N, 0.9), (np.cross(N, way(mid)), 1.0)), 58 if ring == 0 else 38, 34 if ring == 0 else 24, "green", INSIDE, lambda q: abs(q[1]) < 0.12, 22 if ring == 0 else 15)


def little(w, c, n, size, k, loose=0.0, part="wheel"):
    """Another wheel seen whole: one, five and ten. loose 0 is settled; toward 1 they are still a crowd."""
    n = W.unit(n)
    x, y = W.tangent_pair(n)
    rng = np.random.default_rng(k)
    for ring, many in ((0, 1), (1, 5), (2, 10)):
        for j in range(many):
            a = math.tau * (j + 0.5 * (ring == 2) + 0.1 * k) / many
            o = x * math.cos(a) + y * math.sin(a)
            r = size * (0, 0.36, 0.70)[ring]
            p = c + o * r
            m, g = n, o if ring else x
            if loose:
                q = W.unit(rng.normal(size=3))
                p = p * (1 - loose) + (c + q * size * 0.66 * rng.random() ** 0.33) * loose
                m, g = W.unit(n + 1.6 * loose * rng.normal(size=3)), W.unit(g + loose * rng.normal(size=3))
            e = size * 0.33
            w.part = part
            w.plate(p, m, g, (e * (1.0 if ring < 2 else 1.05), size * 0.13, e * 0.92), OUTER if ring == 2 else INNER)
            for s in (-1, 1):
                w.part = part + " green"
                w.plate(p + W.unit(m) * s * size * 0.12, m, g, (e * 0.46, size * 0.08, e * 0.46), INSIDE)
            if ring == 2:
                f = W.unit(np.cross(m, g))
                w.part = part
                for s in (-1, 1):
                    w.rod([p + g * e * 0.52 + f * s * e * 0.28, p + g * e * 1.10 + f * s * e * 0.40], e * 0.24, size * 0.09, e * 0.34, OUTER, normal=m, taper=lambda t: 1.2 - 0.7 * t)


def bag(w, c, R, look, k, dom=INSIDE):
    """The bag a new wheel is made in: hoops of thin skin, one side left open."""
    look = W.unit(look)
    x, y = W.tangent_pair(look)
    for i in range(9):
        b = 0.42 + (math.pi - 0.62) * i / 8
        w.part = "bag"
        w.ring(c + look * R * math.cos(b), look, R * math.sin(b), 13, 8, max(7, int(math.tau * R * math.sin(b) / 34)), W.BLUE if i % 3 == 0 else dom)
    for j in range(6):
        a = math.tau * j / 6 + 0.3 * k
        o = x * math.cos(a) + y * math.sin(a)
        w.part = "bag"
        w.rod([c + (look * math.cos(b) + o * math.sin(b)) * (R + 13) for b in np.linspace(0.42, math.pi - 0.3, 24)], 11, 8, 33, dom)


def build(w):
    for j in range(8):
        cell(w, 0, j, 8)
    for j in range(16):
        cell(w, 1, j, 16, empty=j == 9)
    rng = np.random.default_rng(SEED)
    at = W.unit(way(math.tau * 9.5 / 16) * 0.86 + N * 0.62)                   # the bag that has just come out of the empty one
    bag(w, at * 880, 178, FRONT - at, 1)
    little(w, at * 880, N, 118, 5, loose=0.75, part="new")
    for k, (v, loose) in enumerate((((-0.95, -0.15, -0.35), 1.0), ((0.70, -0.60, 0.55), 0.35), ((0.40, 0.85, -0.75), 0.0))):
        c = W.unit(v) * 850
        if abs(c @ N) < 210:
            c = c + N * math.copysign(260, c @ N + 1e-3)
        c = c * min(1, 900 / np.linalg.norm(c))
        bag(w, c, 170, FRONT * 1100 - c, k)
        little(w, c, W.unit(c + 500 * N), 116, 20 + k, loose=loose, part="new")
    e = setting.Empty(w, N, 520)
    for k, p in enumerate(e.places(15, 165, 340, low=600, high=960)):
        little(w, p, W.unit(np.array([math.sin(2.1 * k), math.cos(1.3 * k), math.sin(0.9 * k + 1)]) + 0.8 * FRONT), 130 + 40 * ((k * 0.618) % 1), 40 + k)
    e = setting.Empty(w, FRONT, 300)
    for k, p in enumerate(e.places(22, 58, 150)):                             # swimmers, late
        d = W.unit(np.array([math.sin(3 * k), math.cos(2 * k), math.sin(5 * k)]))
        ball(w, p, ((d, 1.5), (W.tangent_pair(d)[0], 1.0), (W.tangent_pair(d)[1], 1.0)), 22, 18, "swimmer", INSIDE, lambda q: q[0] > 0.6, 11)
        x, y = W.tangent_pair(d)
        w.part = "whip"
        for m in (-1, 1):
            w.rod([p + d * (36 + 70 * t) + x * m * (8 + 34 * t) + y * 14 * math.sin(6 * t + k) for t in np.linspace(0, 1, 10)], 7, 6, 20, W.BLUE)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 930), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "wall", "green", "side", "new", "new green", "bag", "wheel", "wheel green", "swimmer")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(N * 1130, N * 0, 112),
    "along": eye(-X * 1040 + N * 400 - Y * 160, -X * 200, 104, N),
    "bag": eye(W.unit(way(math.tau * 9.5 / 16) * 0.35 + N) * 1120, W.unit(way(math.tau * 9.5 / 16) * 0.86 + N * 0.62) * 860, 96),
    "under": eye(-N * 860 - X * 560, -X * 120, 108),
}
PARTS = {"nucleus": "Radiolarian", "membrane": "Lace", "cytoplasm": ("Culture", "even"), "sky": "Lanterns"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
    {"species": "Edelweiss", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.45},
    {"species": "Diatom", "element": "Charge", "count": 3, "cap": 5, "sites": W.WATER, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Rotifer", "Time"), ("Daphne", "Charge"), ("Minnow", "Mass"), ("Vorticella", "Space"))]
HIVES = []
