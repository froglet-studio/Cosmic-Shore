"""A world taken apart in layers, every piece held just off the piece it came from, the way a drawing explains an engine.

The shell is twelve pieces that would close if they were let go, and the layer under it twenty, set where three pieces of the shell meet. The
layers keep their order wherever they are cut, which is how anybody ever knew what was inside.
"""
import math

import numpy as np
from scipy.spatial import SphericalVoronoi

import land
import room
import world as W

KEY = "cutopen"
SEED = 1031
NAME = "Some Assembly Required"
DESCRIPTION = "A whole world pulled apart to show how it works. Nine slabs of land with their mountains and towns still on top, the slow rock beneath, and the core in the middle. Fly in along a crack between two countries and read the layers as they pass."
ORIGIN = {
    "maker": "a shelled giant in the moment it moults, before the new shell sets",
    "today": "a cell's wall and core are whole from the start (Docs/CELL_PARTS.md)",
    "needs": "a shell that can come away in pieces and close again",
}
H = W.frame([0.52, 0.26, 0.81], [0.7, -0.6, 0.3])
G0, SHELL, UNDER = 456.0, 905.0, 655.0
g = (1 + 5 ** 0.5) / 2
PLATES = [W.unit(H @ np.array(v, float)) for v in ((0, 1, g), (0, 1, -g), (0, -1, g), (0, -1, -g), (1, g, 0), (1, -g, 0), (-1, g, 0), (-1, -g, 0), (g, 0, 1), (g, 0, -1), (-g, 0, 1), (-g, 0, -1))]
_sv = SphericalVoronoi(np.array(PLATES), 1.0, np.zeros(3))
_sv.sort_vertices_of_regions()
JOINTS = W.unit(_sv.vertices)
EDGE = [JOINTS[r] for r in _sv.regions]
LIFT = [SHELL + 46 * math.sin(2.3 * k + 0.5) for k in range(12)]
CUT = JOINTS[4]                                                  # three pieces have been lifted off here and put aside, and the rock behind them
LEFT = [k for k in range(12) if PLATES[k] @ CUT < 0.6]
SOIL, ROCK, HOT = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def outline(k, small, r, step):
    """The edge of piece k at the height r, drawn in toward its middle by `small`, as points and ways out."""
    d = PLATES[k]
    ring = np.array([W.unit(d * (1 - small) + v * small) for v in EDGE[k]])
    out = []
    for i in range(len(ring)):
        p, q = ring[i], ring[(i + 1) % len(ring)]
        n = max(1, round(np.linalg.norm(q - p) * r / step))
        for j in range(n):
            m = W.unit(p + (q - p) * (j + 0.5) / n)
            t = W.unit(q - p)
            o = np.cross(t, m)
            o = o if o @ (m - d) > 0 else -o
            out.append((m * r, o, t, np.linalg.norm(q - p) * r / n))
    return out


def shell(w, k):
    d = PLATES[k]
    a, b = W.tangent_pair(d)
    r = LIFT[k]
    small = 0.78
    # the cut edge: soil, rock, a pale seam, and the hot rock it floats on, each a little further in than the last
    for h, tall, colour, inset, part in ((-9, 17, SOIL, 0.0, "soil"), (-32, 25, ROCK, 0.012, "rock"), (-52, 11, W.BLUE, 0.03, "seam"), (-74, 28, HOT, 0.05, "hot")):
        for p, o, t, long in outline(k, small - inset, r + h, 43):
            w.part = part
            bump = 5 * math.sin(p[0] * 0.05 + p[1] * 0.07) if part != "seam" else 0
            w.plate(p + o * bump, W.unit(o - 0.16 * d), t, (tall, 9, long * 0.92), colour)
    # the top
    inside = np.array([np.cross(EDGE[k][i], EDGE[k][(i + 1) % len(EDGE[k])]) for i in range(len(EDGE[k]))])
    inside *= np.sign(inside @ d)[:, None]
    n = 9
    cut = (np.linalg.norm(inside, axis=1) * 0).tolist()
    step = 52.0
    f = land.noise(SEED + k, 7.0)
    kind = LEFT.index(k) % 6
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            x, y = (i + 0.5 * (j % 2)) * step, j * step * 0.90
            m = W.unit(d * r + a * x + b * y)
            back = W.unit(d + (m - d) / (small - 0.045))         # where this would be if the piece were its full size
            if (inside @ back).min() < 0:
                continue
            h = float(f(m[None])[0])
            wet = kind in (1, 4) and h > 0.25
            high = kind in (0, 4) and (i + (j // 3) % 2) % 3 == 0 and j % 3 == 0 and max(abs(i), abs(j)) < (6 if kind == 0 else 2)
            w.part = "top"
            if not high:
                w.plate(m * (r + (1 if wet else 4)), m, a, (step * 0.81, 6, step * 0.92), W.TEAMS[2] if wet and kind == 1 else W.BLUE)
            if wet:
                continue
            what = (i * 7 + j * 3 + k) % 5
            if high:                            # mountains
                peak(w, m, a, r, 105 + 45 * h, W.BLUE, SOIL)
            elif kind == 1 and what < 2:                         # a coast with trees
                tree(w, m, a, r + 8, 34 + 12 * what, SOIL)
            elif kind == 2 and h > -1.1 and (i + 2 * j) % 5:                                      # a town
                tall = 24 + 78 * max(0, h + 0.2)
                for z in range(max(1, round(tall / 34))):
                    w.part = "town"
                    s = 27 - 4 * z
                    w.plate(m * (r + 24 + 32 * z), m, a, (s, 28, s), ROCK if z == 0 and what % 2 else W.BLUE)
                w.plate(m * (r + 14 + 32 * max(1, round(tall / 34))), m, a, (11, 9, 11), HOT)
            elif kind == 3 and what in (1, 2, 4) and h > -0.5:                        # forest
                tree(w, m, a, r + 8, 42 + 14 * math.sin(i + 2 * j), SOIL if what % 2 else ROCK)
            elif kind == 5:                                      # ploughed fields and a fire hill in the middle
                if abs(i) + abs(j) > 3:
                    w.part = "field"
                    for z in (-1, 0, 1):
                        w.plate(m * (r + 13) + b * 14 * z, m, a, (7, 7, 40), (SOIL, ROCK)[(i // 3 + j // 3) % 2])
            if (i + 3 * j) % 11 == 0:
                w.sow(m * (r + 8) + a * 20 + b * 18, m, (W.BED, W.CLIMB, W.WATER)[(i + j) % 3])
    if kind == 5:
        c = d * (r + 4)
        for h, R, m in ((14, 88, 16), (44, 66, 13), (74, 46, 10)):
            for i in range(m):
                e = math.tau * i / m
                o = a * math.cos(e) + b * math.sin(e)
                w.part = "fire"
                w.plate(c + o * R + d * h, W.unit(o + 0.7 * d), W.unit(d - 0.7 * o), (math.tau * R / m * 0.86, 7, 34), HOT if i % 4 == 0 else W.BLUE)
        for i in range(8):
            q = 0.7 * i
            w.plate(c + d * (92 + 13 * i) + (a * math.cos(q) + b * math.sin(q)) * (6 + 3 * i), a, d + 0.3 * b, (12, 9, 13), HOT)
    for z in range(5):                                           # roots of rock underneath, reaching for the layer below
        e = math.tau * z / 5 + k
        o = a * math.cos(e) + b * math.sin(e)
        w.part = "root"
        w.rod([d * (r - 96) + o * 88, d * (r - 160 - 12 * (z % 2)) + o * 58], 25, 20, 30, HOT if z % 2 else ROCK, normal=o, fill=0.92, taper=lambda t: 1.1 - 0.75 * t)


def peak(w, m, a, r, tall, side, cap):
    """A mountain in four courses, its faces a little uneven, the snow line half way up."""
    b = np.cross(m, a)
    foot = 34 + 0.30 * tall
    lean = foot / tall
    for t, n in enumerate((11, 9, 6, 4)):
        off = foot * (1 - (t + 0.42) / 4.1)
        for i in range(n):
            e = math.tau * (i + 0.5 * (t % 2)) / n
            o = a * math.cos(e) + b * math.sin(e)
            q = off * (1 + 0.07 * math.sin(5 * e + t))
            w.part = "cap" if t > 1 else "peak"
            w.plate(m * (r + 2 + tall * (t + 0.5) / 4) + o * q, W.unit(o + lean * m), W.unit(m - lean * o), (math.tau * off / n * (0.84 if t < 3 else 0.6), 5, tall / 4 * 1.02 * math.hypot(1, lean) * 0.9), cap if t > 1 else side)


def tree(w, m, a, r, tall, team):
    w.part = "tree"
    w.plate(m * (r + tall * 0.2), a, m, (5, 5, tall * 0.36), W.BLUE)
    for i, (h, s) in enumerate(((0.45, 23), (0.66, 17), (0.86, 10))):
        w.plate(m * (r + tall * h), m, W.unit(a + 0.6 * i * np.cross(m, a)), (s, tall * 0.15, s), team)


def under(w):
    """The slow layer: twenty pieces, each one loop of rock going round, up in its middle and down at its rim."""
    for k, d in enumerate(JOINTS):
        if d @ CUT > 0.7:
            continue
        near = sorted(range(12), key=lambda i: -(PLATES[i] @ d))[:3]
        P = [PLATES[i] for i in near]
        r = UNDER + 26 * math.sin(1.7 * k)
        a, b = W.tangent_pair(d)
        for s, h, wide, colour in ((0.72, 0, 21, HOT), (0.46, 15, 17, W.BLUE), (0.22, 27, 15, HOT)):
            ring = []
            for e in np.linspace(0, math.tau, 91):
                o = a * math.cos(e) + b * math.sin(e)
                reach = min(0.652 / max(0.35, math.cos(((e - math.atan2((P[i] - d) @ b, (P[i] - d) @ a) + math.pi / 3) % (math.tau / 3)) - math.pi / 3)) for i in (0,))
                q = s * reach * (0.80 if s > 0.5 else 0.76)
                ring.append((d * math.cos(q) + o * math.sin(q)) * (r + h))
            w.part = "flow"
            w.rod(np.array(ring), wide, 9, 31, colour, normal=lambda c: c, fill=0.90)
        if k % 2 == 0:                                           # a plume rising under the middle
            w.part = "plume"
            pts = [d * h + (a * math.cos(h * 0.03) + b * math.sin(h * 0.03)) * 17 for h in np.linspace(G0 + 20, r - 12, 40)]
            w.rod(pts, 19, 15, 31, HOT, normal=lambda c: a, fill=0.9)


def core(w):
    """The middle: grains of hot metal, brighter where they are rising."""
    P = W.fibonacci(230) @ H.T
    f = land.noise(SEED + 90, 2.6)
    for k, d in enumerate(P):
        a, b = W.tangent_pair(d)
        h = float(f(d[None])[0])
        w.part = "grain"
        for i in range(6):
            e = math.tau * i / 6
            o = a * math.cos(e) + b * math.sin(e)
            w.plate(d * (G0 + 1) + o * 22, W.unit(d + 0.4 * o), np.cross(d, o), (13, 7, 21), W.BLUE)
        if h > 0.35:
            w.plate(d * (G0 + 9), d, a, (19, 9, 19), HOT)


def build(w):
    for k in LEFT:
        shell(w, k)
    under(w)
    core(w)
    land.first(w, "soil", "rock", "hot", "seam", "cap", "peak", "town", "fire", "tree", "field", "top", "root", "flow", "plume")
    room.open_starts(w)


def by(d, x, y, r, tr, fov=88):
    d = W.unit(d)
    a, b = W.tangent_pair(d)
    return {"pos": (d * r + a * x + b * y).tolist(), "target": (d * tr).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"pos": (CUT * 1330 + W.tangent_pair(CUT)[0] * 420).tolist(), "target": [0, 0, 0], "fov": 78, "up": W.tangent_pair(CUT)[1].tolist()},
    "edge": by(CUT, 330, 120, 930, 640, 92),
    "land": by(PLATES[LEFT[0]], 300, 170, LIFT[LEFT[0]] + 175, LIFT[LEFT[0]] + 30),
    "town": by(PLATES[LEFT[2]], 210, -190, LIFT[LEFT[2]] + 200, LIFT[LEFT[2]] - 30),
    "within": {"pos": (CUT * 560 + W.tangent_pair(CUT)[1] * 90).tolist(), "target": (W.unit(CUT + 1.7 * W.tangent_pair(CUT)[0]) * 780).tolist(), "fov": 96, "up": CUT.tolist()},
}
PARTS = {"nucleus": "Thereisonepieceover", "membrane": "Nestingdolls", "cytoplasm": ("Spaceflight", "streams"), "sky": "Sideways"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Allium", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Cattail", "element": "Space", "count": 4, "cap": 7, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Time", 7), ("Beetle", "Mass", 6), ("Firefly", "Charge", 6), ("Dragonfly", "Space", 4))]
HIVES = []
