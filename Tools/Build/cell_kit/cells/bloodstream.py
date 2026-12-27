"""The inside of a blood vessel, and the outside too. One artery runs right round the core and joins itself: a lane wide enough to race in, with
round red cells tumbling along it and three valves on the way. Fine vessels leave it, arch over the core with cells in single file, and come back.
One place has been torn: threads cross the hole and have caught the cells there. White cells roll along the wall, and one is climbing out.
"""
import math

import numpy as np

import detail as D
import ground as G
import room
import world as W

KEY = "bloodstream"
SEED = 1628
NAME = "The Bloodstream"
DESCRIPTION = "Race round the artery among tumbling red cells and through three valves that open one way. Leave by a fine vessel where the cells go in single file, or by the tear in the wall, where threads have caught a crowd of them."
PARTS = {"nucleus": "Anatomy", "membrane": "Bloodstream", "cytoplasm": ("Bloodstream", "streams"), "sky": "Gullet"}
ORIGIN = {
    "maker": "a giant's own body, alive: the core is its heart and this is the great vessel round it",
    "today": "the world lays the vessels and the cells in them stand still",
    "needs": "a current in a cell: loose prisms carried round a closed path, and healed walls where the path is broken",
}
WALL, RED, WHITE = W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]       # the vessels; red cells and muscle; fine vessels, valves, white cells and threads
AX = W.unit([-0.35, 0.80, 0.48])
_U, _V = W.tangent_pair(AX)
R = 158.0
TEAR = 4.05                                                  # where round the artery the wall is torn
VALVES = (0.55, 2.55, 5.25)


def lane(a):
    """The middle of the artery at the angle `a`: it winds a little out, in and to either side, and it closes."""
    lat = 0.085 * math.sin(2 * a + 0.6)
    d = (_U * math.cos(a) + _V * math.sin(a)) * math.cos(lat) + AX * math.sin(lat)
    return d * (815 + 24 * math.sin(3 * a))


def along(a):
    return W.unit(lane(a + 0.01) - lane(a - 0.01))


def cross(a):
    """Two directions across the artery: outward, and to the side."""
    z = along(a)
    side = W.unit(np.cross(z, lane(a)))
    return np.cross(side, z), side


BRANCHES = [(a0 + (0.55 if pole < 0 else 0.0), spread, peak, pole) for pole in (1, -1) for a0 in (0.95, 0.95 + math.pi)
            for spread, peak in ((0.30, 0.66), (0.66, 0.98), (1.04, 1.24))]


def fine(a0, spread, peak, pole, n=60):
    """A fine vessel: out of the artery's side, up over the core, and back in further along."""
    out = []
    for t in np.linspace(0, 1, n):
        a, lat = a0 + spread * (2 * t - 1), 0.17 + (peak - 0.17) * math.sin(math.pi * t) ** 0.8
        d = (_U * math.cos(a) + _V * math.sin(a)) * math.cos(lat) + AX * pole * math.sin(lat)
        out.append(W.unit(d) * (800 - 150 * math.sin(math.pi * t) + 26 * math.sin(9 * t + a0)))
    return np.array(out)


def red_cell(w, c, n, r):
    """A round cell, dished on both faces."""
    x, y = W.tangent_pair(n)
    w.part = "red cell"
    for k in range(10):
        a = k * math.tau / 10
        o = x * math.cos(a) + y * math.sin(a)
        w.plate(c + o * r * 0.80, n, o, (r * 0.47, r * 0.44, r * 0.42), RED)
    for k in range(6):
        a = (k + 0.5) * math.tau / 6
        o = x * math.cos(a) + y * math.sin(a)
        w.plate(c + o * r * 0.33, n, o, (r * 0.33, r * 0.16, r * 0.42), W.BLUE)


def artery(w, mouths):
    w.part = "wall"
    rings = 118
    for i in range(rings):
        a = (i + 0.5) * math.tau / rings
        c, z = lane(a), along(a)
        o1, o2 = cross(a)
        n = 24
        torn = abs(a - TEAR)
        for k in range(n):
            b = (k + 0.5 * (i % 2)) * math.tau / n
            o = o1 * math.cos(b) + o2 * math.sin(b)
            p = c + o * R
            if min(np.linalg.norm(mouths - p, axis=1)) < 62:
                continue
            if torn < 0.17 and math.cos(b - 0.5) > 0.15 + 4.5 * torn + 0.10 * math.sin(7 * b + i):
                continue
            if (i // 3) % 3 == 1 and i % 3 != 2 and k % 6 in (1, 2):                 # windows between the wall's own cells
                continue
            w.plate(p, o, z, (math.tau * R / n * 0.86, 4.5, 36), W.BLUE if i % 6 == 0 else WALL)
        if i % 9 == 4:
            for b in (0.4, 2.2, 4.1):
                o = o1 * math.cos(b) + o2 * math.sin(b)
                w.sow(c + o * (R + 12), o, W.LEDGE)
            w.sow(c - o1 * (R - 16), o1, W.WATER)
    w.part = "hoop"                                          # muscle wound round the outside
    for i in range(0, 24):
        a = (i + 0.25) * math.tau / 24
        if abs(a - TEAR) < 0.2:
            continue
        o1, o2 = cross(a)
        w.rod([lane(a) + along(a) * 26 * t / math.tau + (o1 * math.cos(t) + o2 * math.sin(t)) * (R + 15) for t in np.linspace(0.3, math.tau - 0.2, 40)], 17, 12, 48, RED, normal=along(a))


def valve(w, a):
    """Three pockets hung from the wall, bellied by the flow, with a three cornered gap between their lips."""
    c, z = lane(a), along(a)
    o1, o2 = cross(a)
    w.part = "valve"
    for m in range(3):
        for i in range(6):
            s = (i + 0.5) / 6
            n = 9 - i
            for k in range(n):
                b = (m + (k + 0.5) / n) * math.tau / 3
                mid = (m + 0.5) * math.tau / 3
                o = o1 * math.cos(b) + o2 * math.sin(b)
                q = o1 * math.cos(mid) + o2 * math.sin(mid)
                r = (R - 14) * (1 - 0.48 * s ** 1.4 * (0.55 + 0.45 * math.cos(b - mid)))
                p = c + o * r + z * (78 * s - 30) - z * 34 * math.sin(math.pi * k / max(1, n - 1)) * s
                w.plate(p, W.unit(o - z * 0.25 + q * 0.3), z, (math.tau * r / 3 / n * 0.84, 6, 15), W.BLUE if i == 5 else WHITE)


def white_cell(w, c, up, size, seed):
    """A ruffled ball with a lobed core showing through the gaps between its folds."""
    field = D.wander(seed, 2.6)
    w.part = "white cell"
    for line in D.streams(field, 0.42, step=0.16, longest=26, shortest=4, seed=seed):
        pts = [c + d * size * (1 + 0.10 * math.sin(3 * d[0] + 5 * d[1])) for d in line]
        w.rod(pts, 9, size * 0.24, 21, WHITE, normal=lambda p: p - c)
    w.part = "lobes"
    x, y = W.tangent_pair(up)
    for m in range(3):
        a = m * math.tau / 3
        q = c + (x * math.cos(a) + y * math.sin(a)) * size * 0.34
        for d in W.fibonacci(12):
            w.plate(q + d * size * 0.21, d, W.tangent_pair(d)[0], (size * 0.19, 7, size * 0.19), W.BLUE)
    w.sow(c + up * size * 1.18, up, W.LEDGE)


def clot(w, rng):
    """Threads across the tear, and the red cells they have caught."""
    c, z = lane(TEAR), along(TEAR)
    o1, o2 = cross(TEAR)
    face = W.unit(o1 * math.cos(0.5) + o2 * math.sin(0.5))
    side = np.cross(z, face)
    held = []
    for i in range(17):
        q = c + face * rng.uniform(R - 30, R + 88) + z * rng.uniform(-92, 92) + side * rng.uniform(-90, 90)
        if all(np.linalg.norm(q - h) > 60 for h in held) and np.linalg.norm(q) < 1090:
            held.append(q)
            red_cell(w, q, W.unit(rng.normal(size=3) + face), 33)
    w.part = "threads"
    for i in range(34):
        s, t = rng.uniform(0, math.tau, 2)
        p = c + face * (R - 6 + 24 * rng.random()) + (z * math.cos(s) * 1.12 + side * math.sin(s)) * 132
        q = c + face * (R + rng.uniform(10, 70)) + (z * math.cos(t) * 1.12 + side * math.sin(t)) * 126
        if np.linalg.norm(p - q) > 120:
            w.rod([p + (q - p) * v + face * 26 * math.sin(math.pi * v) for v in np.linspace(0, 1, 9)], 6, 6, 27, WHITE, normal=face)


def build(w):
    rng = np.random.default_rng(SEED)
    tubes = [fine(*b) for b in BRANCHES]
    mouths = np.array([p for t in tubes for p in np.vstack([t[:8], t[-8:]])])
    for a in VALVES:
        valve(w, a)
    clot(w, rng)
    # white cells: two rolling along the wall inside, one climbing out through it
    for a, b, out, size in ((1.75, 2.6, 0.62, 54), (3.25, 5.0, 0.62, 58), (0.02, 0.8, 1.12, 66)):
        o1, o2 = cross(a)
        o = o1 * math.cos(b) + o2 * math.sin(b)
        white_cell(w, lane(a) + o * R * out, o, size, SEED + int(a * 10))
    air = D.Room(w)
    n = 0
    for _ in range(5000):                                    # red cells, stacked into short rolls here and there and alone elsewhere
        a = rng.uniform(0, math.tau)
        o1, o2 = cross(a)
        b, r = rng.uniform(0, math.tau), (R - 52) * math.sqrt(rng.uniform(0.10, 1))
        c = lane(a) + (o1 * math.cos(b) + o2 * math.sin(b)) * r
        size = rng.uniform(33, 41)
        if min(abs(a - v) for v in VALVES) < 0.10 or not air.free(c, size + 9):
            continue
        red_cell(w, c, W.unit(along(a) * 0.7 + rng.normal(size=3) * 0.8), size)
        air.see()
        n += 1
        if n >= 84:
            break
    artery(w, mouths)
    for t in tubes:
        s = np.linspace(0, 1, len(t))
        w.part = "fine vessel"
        G.loft(w, t, [43 + 20 * abs(2 * v - 1) ** 8 for v in s], lambda i, k, m, q: W.BLUE if i % 5 == 0 else WHITE, step=33, thick=4.5, count=8, ref=AX, twist=0.5,
               skip=lambda i, k, m, q: i % 5 != 0 and (k + 2 * (i // 5)) % 4 == 0)
        length = np.linalg.norm(np.diff(t, axis=0), axis=1).sum()
        for j in range(int(length / 118)):
            i = min(len(t) - 2, int((j + 0.6) * 118 / length * (len(t) - 1)))
            if 5 < i < len(t) - 7:
                go = W.unit(t[i + 1] - t[i])
                red_cell(w, t[i], W.unit(go + W.tangent_pair(go)[0] * 0.5), 27)
        for i in (18, 40):
            u = W.unit(t[i])
            w.sow(t[i] + u * 54, u, W.LEDGE)
            w.sow(t[i] - u * 54, -u, W.WATER)
    ground(w)
    room.open_starts(w)


def ground(w):
    """The heart's own muscle: fibres that lie side by side and cross in layers, banded."""
    w.part = "muscle"
    grain = lambda d: W.unit(np.cross(d, AX) + 0.8 * (AX - d * float(d @ AX)) + 1e-6 * _U)
    for i, line in enumerate(D.streams(grain, 0.150, step=0.05, longest=34, shortest=5, seed=SEED)):
        for j in range(len(line) - 1):
            t = j / max(1, len(line) - 2)
            w.plate(W.unit(line[j]) * 438, line[j], line[j + 1] - line[j], (34 * math.sin(math.pi * (0.12 + 0.76 * t)), 6, 19), W.BLUE if j % 4 == 3 else RED)
    for k, d in enumerate(W.fibonacci(66)):
        w.sow(d * 424, d, (W.BED, W.CLIMB, W.BASKET)[k % 3])


_n = lambda v: [int(round(x)) for x in v]
_at = lambda a, out=0.0, side=0.0: lane(a) + cross(a)[0] * out + cross(a)[1] * side
SHOTS = {
    "whole": {"azimuth": 20, "elevation": 40, "radius": 1010, "distance": 0.95, "centreOrigin": True, "fov": 86},
    "lane": {"pos": _n(_at(1.0, 20, 10)), "target": _n(_at(1.42)), "fov": 96},
    "valve": {"pos": _n(_at(2.25, -10, 0)), "target": _n(_at(2.62)), "fov": 92},
    "tear": {"pos": _n(_at(TEAR - 0.16, 325, 130)), "target": _n(_at(TEAR, 60, 40)), "fov": 84},
}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 7, "cap": 10, "sites": W.BED, "scale": 1.0},
    {"species": "Tendril", "element": "Space", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Radiolarian", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.6},
    {"species": "Frogspawn", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.8},
    {"species": "Anemone", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Phage", "Time"), ("Phage", "Charge"), ("Spore", "Space"), ("Wisp", "Space"), ("Salp", "Time"))]
HIVES = []
