"""One great hall of dripstone round the core: fluted columns that flare into floor and roof, curtains, spikes over their
own drip-mounds, and terraced pools between them. The roof has fallen in over the pools, so light and pilots get in.
"""
import math

import numpy as np

import ground as G
import quilt as Q
import world as W

KEY = "dripstone"
SEED = 37
NAME = "Dripstone"
DESCRIPTION = "Stone that grew a drop at a time. Weave between columns that join floor and roof, slip behind a hanging curtain, and come up for light where the roof has fallen in."
ORIGIN = {
    "maker": "living plants that hang and stand: each column is a pair, one growing down and one up, that met and closed",
    "today": "Reed and BeardLichen grow down from a WATER site; Spire grows up from a BED; no two plants join. The stone is laid by the world",
    "needs": "a plant whose growing tip closes with the tip of its own kind when they meet, so that a pair becomes one column",
}
FLOOR, ROOF = 455.0, 1010.0
N = 17
FEET = [W.frame([0.5, 0.3, 0.8], [0.1, 0.95, -0.3]) @ d for d in W.fibonacci(N)]
GIRTH = [46 + 34 * abs(math.sin(2.3 * i + 0.5)) for i in range(N)]


def axis(i):
    d = FEET[i]
    u, v = W.tangent_pair(d)
    return np.array([d * r + (u * math.sin(r / 170 + i) + v * math.cos(r / 210 + 2 * i)) * 24 for r in np.linspace(400, 1200, 17)])


LINES = [axis(i) for i in range(N)]
_d = W.fibonacci(4000)
_d = _d[np.argsort((_d @ np.array(FEET).T).max(1))]
PITS = [_d[i] for i in Q.spaced(_d, 0.72, 7)]                 # the middles of the most open ground between columns


def bumps(P):
    return 13 * np.sin(P @ np.array([0.017, 0.009, -0.013])) * np.cos(P @ np.array([-0.008, 0.019, 0.011]))


def stone(P):
    """Negative in the open air of the hall."""
    P = np.asarray(P, float)
    r = np.linalg.norm(P, axis=1)
    open_ = np.minimum(r - FLOOR + bumps(P), ROOF - r + 1.6 * bumps(P * 0.8))
    for line, g in zip(LINES, GIRTH):
        half = np.interp(np.linspace(400, 1200, 17), (400, 560, 760, 930, 1200), (g * 1.7, g * 1.1, g * 0.9, g * 1.25, g * 2.2))
        open_ = Q.smin(open_, Q.tube(P, line, half), 170)
    return -open_


def drip(P, N):
    """The way water runs: along a column, and over floor and roof straight away from the nearest one."""
    feet, d = np.array(FEET), W.unit(P)
    f = feet[np.argmax(d @ feet.T, 1)]
    away = d - f * (d * f).sum(1, keepdims=True)
    steep = 1 - np.abs((N * d).sum(1, keepdims=True))
    return W.unit(away) * (1 - steep) + d * steep * np.sign((N * d).sum(1, keepdims=True)) * -1.0


def rooms(P, slack, column):
    """The two parts of the stone: the shafts of the columns, which get narrow panes, and everything else."""
    r = np.linalg.norm(P, axis=1)
    if column:
        return (r > 548 - slack) & (r < 868 + slack)
    return (r > 416 - slack) & (r < 1176 + slack) & ((r < 548 + slack) | (r > 868 - slack))


def spike(w, d, r, length, girth, up, dom, k):
    """One hanging or standing cone of drip: rings of three staves, thinning, and a pale tip."""
    out = d if up else -d
    u, v = W.tangent_pair(d)
    n = max(4, int(round(length / 38)))
    for c in range(n):
        t = (c + 0.5) / n
        g = girth * (1 - t) ** 0.8 + 2.5
        at = d * r + out * length * t
        if g > 9:
            for m in range(3):
                a = m * math.tau / 3 + k + 0.25 * c
                o = u * math.cos(a) + v * math.sin(a)
                w.plate(at + o * g * 0.5, o, out, (g * 1.45, 4, length / n * 0.9), dom)
        else:
            w.plate(at, u, out, (g, g, length / n * 0.88), W.BLUE if c == n - 1 else dom)


def curtain(w, a, b, k, dom):
    """A sheet of stone hanging in folds from the roof between two columns, banded, with a scalloped hem."""
    side = W.unit(np.cross(a, b))
    span = math.acos(float(a @ b))
    cols = int(span * ROOF * 0.66 / 24)
    place = lambda t: W.unit(G.arc(a, b, 0.17 + 0.66 * t) + side * 0.045 * math.sin(t * 15 + k))
    for c in range(cols):
        t = (c + 0.5) / cols
        d, d2 = place(t), place(t + 0.4 / cols)
        go = W.unit(d2 - d)
        deep = (150 + 90 * math.sin(math.pi * t) + 26 * math.sin(t * 40 + k)) * (0.55 + 0.45 * math.sin(math.pi * t))
        rows = max(2, int(round(deep / 34)))
        for j in range(rows):
            w.plate(d * (ROOF - 20 - deep * (j + 0.5) / rows), np.cross(go, d), d, (20, 4, deep / rows * 0.88), W.BLUE if j == rows - 1 else W.TEAMS[(W.TEAMS.index(dom) + (j % 4 == 2)) % 3])


def pool(w, d, k):
    """Terraced pools: rims that step down to the middle, each a wandering ring."""
    u, v = W.tangent_pair(d)
    for step in range(5):
        rad = 0.085 + 0.058 * step
        pts = []
        for a in np.linspace(0, math.tau, 72, endpoint=False):
            s = rad * (1 + 0.16 * abs(math.sin(2.5 * a + step + k)) + 0.05 * math.sin(7 * a + 2 * step))
            pts.append(W.unit(d + (u * math.cos(a) + v * math.sin(a)) * math.tan(s)) * (FLOOR - 21 + 9.5 * step))
        w.rod(np.array(pts), 7, 15, 22, W.BLUE if step % 2 else W.TEAMS[k % 3], normal=W.unit, closed=True, fill=0.84)


def build(w):
    feet = np.array(FEET)
    team = [W.TEAMS[i % 3] for i in range(N)]

    def colour(p, n):
        i = int(np.argmax(feet @ W.unit(p)))
        r = float(np.linalg.norm(p))
        if 560 < r < 860 and math.sin(r / 15 + 1.6 * math.sin(i)) > 0.86:
            return W.BLUE                                      # a pale year in the stone
        return team[(i + int(r < 540)) % N] if i + 1 < N or r > 540 else W.JADE
    mark = (FLOOR, ROOF, N, GIRTH, FEET)
    q = Q.kept(KEY, stone, (62, 42), seed=SEED, hold=0.6, along=drip, mark=mark, inside=lambda P, slack: rooms(P, slack, False))
    shafts = Q.kept(KEY + "_columns", stone, (58, 22), seed=SEED, hold=1.0, along=lambda P, N: P, mark=mark, inside=lambda P, slack: rooms(P, slack, True))
    pits = np.array(PITS)

    def fallen(p, n):
        r = np.linalg.norm(p)
        near = float((pits @ (p / r)).max())
        edge = 0.02 * math.sin(p[0] / 37) + 0.02 * math.sin(p[1] / 29)
        return near > (math.cos(0.335) if r > 900 else math.cos(0.345)) + edge and (r > 850 or r < 520)
    w.part = "pool"
    for k, d in enumerate(PITS):
        pool(w, d, k)
        w.sow(d * (FLOOR - 24), d, W.CLIMB)
    w.part = "stone"
    Q.lay(w, shafts, 6, colour, 0.88)
    Q.lay(w, q, 6, colour, 0.88, skip=fallen)
    w.part = "curtain"
    done = 0
    for i in range(N):
        for j in range(i + 1, N):
            mid = W.unit(FEET[i] + FEET[j])
            if FEET[i] @ FEET[j] > 0.62 and float((pits @ mid).max()) < math.cos(0.36) and done < 9:
                curtain(w, FEET[i], FEET[j], i + j, team[(i + j) % N])
                done += 1
    w.part = "spike"
    spots = [d for d in W.fibonacci(170) if float((feet @ d).max()) < math.cos(0.17) and float((pits @ d).max()) < math.cos(0.35)]
    for k, d in enumerate(spots):
        i = int(np.argmax(feet @ d))
        L = 110 + 190 * w.rng.random() ** 1.4
        spike(w, d, ROOF - 10, L, 12 + L / 9, False, team[i], k)
        if k % 2 == 0:
            spike(w, d, FLOOR + 4, L * 0.6, 14 + L / 9, True, team[i], k)
    where = [d for d in W.fibonacci(260) if float((feet @ d).max()) < math.cos(0.19)]
    for k, d in enumerate(where):
        near = float((pits @ d).max())
        if near < math.cos(0.38):
            if min(math.acos(min(1.0, float(d @ s))) for s in spots) > 0.055:
                w.sow(d * (ROOF - 26), -d, (W.WATER, W.WATER, W.BASKET)[k % 3])
            w.sow(d * (FLOOR + 5), d, (W.BED, W.LEDGE)[k % 2])


def eye(at, to, fov=84):
    return {"pos": np.asarray(at).tolist(), "target": np.asarray(to).tolist(), "fov": fov}


_m = W.unit(FEET[5] + FEET[8])
SHOTS = {
    "whole": {"azimuth": 34, "elevation": 20, "radius": 1010, "distance": 1.0, "centreOrigin": True, "fov": 48},
    "hall": eye(PITS[0] * 700, W.unit(PITS[0] + 0.8 * W.tangent_pair(PITS[0])[0]) * 740, 88),
    "forest": eye(PITS[3] * 620, W.unit(PITS[3] - 0.8 * W.tangent_pair(PITS[3])[1]) * 720, 88),
    "pit": eye(PITS[1] * 1330, PITS[1] * 500, 66),
}
PARTS = {"nucleus": "Stormcloud", "membrane": "Shallibemother", "cytoplasm": ("Cavern", "streams"), "sky": "Upwelling"}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 9, "cap": 11, "sites": W.WATER, "scale": 2.4},
    {"species": "CaveFlower", "element": "Time", "count": 12, "cap": 14, "sites": W.LEDGE, "scale": 2.24},
    {"species": "GhostBells", "element": "Time", "count": 10, "cap": 14, "sites": W.BED, "scale": 2.24},
    {"species": "Morel", "element": "Time", "count": 8, "cap": 12, "sites": W.BED, "scale": 2.24},
    {"species": "Tendril", "element": "Time", "count": 6, "cap": 8, "sites": W.BASKET, "scale": 0.84},
    {"species": "TubeWorm", "element": "Space", "count": 6, "cap": 7, "sites": W.CLIMB, "scale": 1.26},
    {"species": "StarMoss", "element": "Space", "count": 10, "cap": 14, "sites": W.BED, "scale": 1.68},
    {"species": "RootCurtain", "element": "Space", "count": 7, "cap": 9, "sites": W.WATER, "scale": 1.1},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("CaveFish", "Time"), ("Wisp", "Time"), ("Flittermouse", "Space"), ("Lantern", "Time"), ("WhipSpider", "Charge"), ("Olm", "Mass"), ("Clawfish", "Space"))]
HIVES = []
