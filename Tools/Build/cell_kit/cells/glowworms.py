"""A cavern whose roof is alive with glow-worms. Each lets down a line of bright drops, and the worms
sit in rows along the ribs of the roof, so that the lines hang as curtains with halls between them and a river through all.
"""
import math

import numpy as np

import ground as G
import quilt as Q
import world as W

KEY = "glowworms"
SEED = 29
NAME = "Glow-worm Grotto"
DESCRIPTION = "Thousands of glow-worms hang their sticky lines from the roof of one dark cavern. Follow the river where the lines are short, or part the curtains and see what is behind them."
ORIGIN = {
    "maker": "living fauna: each glow-worm spun a hammock on the roof and let down its own lines, drop by drop",
    "today": "Weaver spiders spin and hang prisms from what stands (Docs/ECOSYSTEM.md); here the lines are laid by the world, and the Glow Threads plant grows more",
    "needs": "a grazer that sits still, spins straight down from its seat, and lights up when something flies near",
}
ROOF = 1108.0
CURTAINS = 5.0                                                 # how many times the roof's roll is hung with a row of worms
_T = W.frame([0.2, 0.55, 0.8], [0.9, 0.3, -0.2])
MOUTHS = [W.unit(np.array(v)) @ _T.T for v in ((1, 0.15, 0.3), (-0.6, 0.85, 0.2), (-0.35, -0.9, 0.35), (0.1, 0.3, -1.0), (0.05, 0.1, 1.0))]


def river(t):
    """The way through: one long bend after another, right round the cavern."""
    a, b = np.asarray(t) * math.tau, 0.38
    p = np.stack([(1 - b) * np.cos(a) + b * np.cos(3 * a), (1 - b) * np.sin(a) - b * np.sin(3 * a), 2 * math.sqrt(b * (1 - b)) * np.sin(2 * a)], -1)
    return W.unit(p + 0.05 * np.stack([np.sin(5 * a), np.cos(7 * a), np.sin(6 * a + 1)], -1)) @ _T.T


_R = river(np.arange(900) / 900)
_w = np.random.default_rng(SEED)
_K, _P = W.unit(_w.normal(size=(9, 3))) * _w.uniform(2.6, 5.5, (9, 1)), _w.uniform(0, math.tau, 9)


def swell(d):
    """A slow roll over the roof, about -1 to 1."""
    return np.sin(np.atleast_2d(d) @ _K.T + _P).sum(1) / 3.4


def roof(d):
    """How far out the rock is: domes between ribs."""
    return ROOF - 34 * swell(d)


def off_river(d):
    return np.arccos(np.clip((np.atleast_2d(d) @ _R.T).max(1), -1, 1))


def reach(d):
    """How low the lines hang at d: short over the river, and long beside it, in folds like a curtain."""
    away = np.clip((off_river(d) - 0.13) / 0.16, 0, 1)
    away = away * away * (3 - 2 * away)
    d = np.atleast_2d(d)
    fold = 0.5 + 0.5 * np.sin(7 * swell(d) + 5 * (d @ _K[0]) / 3)
    return 90 + away * (190 + 330 * fold)


def seats(n):
    d = W.fibonacci(n)
    return d[np.min([np.arccos(np.clip(d @ m, -1, 1)) for m in MOUTHS], axis=0) > 0.25]


_HALLS = W.fibonacci(14) @ _T.T
_FAMILY = (0, 1, 2, 1, 2, 0, 2, 0, 1, 0, 2, 1, 2, 0)


def hue(d):
    """Colonies: every worm shines like the family it hangs with, a hall at a time."""
    d = np.asarray(d) + 0.07 * np.sin(9 * np.asarray(d)[[1, 2, 0]])
    return _FAMILY[int(np.argmax(_HALLS @ d))]


def build(w):
    w.part = "mouth"
    for m in MOUTHS:
        u, v = W.tangent_pair(m)
        for k in range(40):
            f = math.tau * k / 40
            d = W.unit(m * math.cos(0.235) + (u * math.cos(f) + v * math.sin(f)) * math.sin(0.235))
            w.plate(d * float(roof(d)[0]), d, np.cross(d, m), (20, 16, 37), W.BLUE)
    w.part = "line"
    n = 0
    for run in G.zero_lines(lambda d: np.sin(CURTAINS * swell(d)), 5):
        walk = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(run, axis=0), axis=1))])
        if walk[-1] < 0.25:
            continue
        many = int(walk[-1] * 1000 / 38)
        swag = max(1, round(walk[-1] / 0.42))
        for k in range(many):
            t = (k + 0.5) / many
            d = W.unit(np.array([np.interp(t * walk[-1], walk, run[:, j]) for j in range(3)]))
            if min(math.acos(np.clip(d @ m, -1, 1)) for m in MOUTHS) < 0.27:
                continue
            h = float(roof(d)[0])
            c = W.TEAMS[hue(d)]
            sag = abs(math.sin(math.pi * swag * t))            # gathered up at intervals, as a curtain is
            l = float(reach(d)[0]) * (0.42 + 0.58 * sag)
            low = max(h - l, 500)
            u, v = W.tangent_pair(d)
            w.plate(d * (h - 9), d, u, (18, 16, 18), c)        # the worm in its hammock
            z = h - 40 - 20 * (n % 2)
            while z > low:
                a = z * 0.02 + n
                w.add(d * z, W.frame(d, u * math.cos(a) + v * math.sin(a)), (17, 17, 27), c)
                z -= 36
            w.add(d * (z + 8), W.frame(d, u), (30, 30, 30), c)   # the drop at the end
            n += 1
    w.part = "roof"                                            # dark rock, so that only the worms shine
    D = seats(2500)
    H = roof(D)
    X = swell(D)
    for d, h, x in zip(D, H, X):
        u, v = W.tangent_pair(d)
        rib = abs(math.sin(CURTAINS * x))
        down = W.unit(sum(e * float(swell(W.unit(d + 0.02 * e))[0] - x) for e in (u, v)) + 1e-9 * u)
        w.plate(d * min(h + 16, 1126), W.unit(d + down * 0.18), down, (62, 8, 64) if rib > 0.35 else (44, 14, 60), W.BLUE)
    w.part = "river"                                           # quiet water: long blue strokes that run with the bends
    for k in range(-5, 6):
        for j in range(0, 900, 6):
            i = (j + 3 * (k % 2)) % 900
            g = W.unit(_R[(i + 1) % 900] - _R[i - 1])
            s = np.cross(_R[i], g)
            d = W.unit(_R[i] + s * (0.030 * k + 0.012 * math.sin(i / 23)))
            w.plate(d * (433 + 2.5 * math.sin(i / 9 + k)), d, g, (8, 3, 20 - abs(k)), W.BLUE)
    w.part = "bank"                                            # gravel, coarser away from the water, and stumps of rock
    for d in W.fibonacci(1500):
        o = float(off_river(d)[0])
        if o > 0.2:
            g = 12 + 20 * min(1, (o - 0.2) / 0.3)
            w.plate(d * (440 + g * 0.5), W.unit(d + 0.3 * w.rng.normal(size=3)), W.tangent_pair(d)[0], (g, g * 0.6, g * 1.2), W.BLUE)
    banks = [d for d in W.fibonacci(420) if 0.17 < off_river(d)[0]]
    for k in Q.spaced(np.array(banks) * 440, 105):
        d = banks[k]
        w.sow(d * 446, d, (W.BED, W.LEDGE)[k % 2])
    for k, d in enumerate(seats(90)):
        w.sow(d * (float(roof(d)[0]) - 12), -d, W.WATER)


def eye(at, to, fov=84):
    return {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 20, "radius": 1010, "distance": 1.04, "centreOrigin": True, "fov": 48},
    "river": eye(_R[100] * 760, _R[155] * 790, 88),
    "curtain": eye(W.unit(_R[400] + 0.1 * np.cross(_R[400], _R[430])) * 600, W.unit(_R[440] + 0.5 * np.cross(_R[400], _R[430])) * 900, 88),
    "mouth": eye(MOUTHS[0] * 1330 + W.tangent_pair(MOUTHS[0])[0] * 120, MOUTHS[0] * 600, 74),
}
PARTS = {"nucleus": "Thisisnottheallotment", "membrane": "Undersoil", "cytoplasm": ("Afterlightsout", "clumps"), "sky": "Slowlyatfirst"}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 9, "cap": 13, "sites": W.WATER, "scale": 2.0},
    {"species": "GlowThreads", "element": "Space", "count": 7, "cap": 11, "sites": W.WATER, "scale": 1.6},
    {"species": "LanternCap", "element": "Time", "count": 9, "cap": 12, "sites": W.BED, "scale": 1.6},
    {"species": "GhostBells", "element": "Mass", "count": 8, "cap": 10, "sites": W.LEDGE, "scale": 1.3},
    {"species": "StarMoss", "element": "Space", "count": 9, "cap": 12, "sites": W.BED, "scale": 1.6},
    {"species": "CaveFlower", "element": "Charge", "count": 8, "cap": 10, "sites": W.LEDGE, "scale": 1.7},
    {"species": "FallFern", "element": "Mass", "count": 7, "cap": 9, "sites": W.WATER, "scale": 1.0},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wisp", "Space"), ("CaveFish", "Space"), ("Spore", "Charge"), ("Olm", "Mass"), ("Glasscud", "Time"), ("Flittermouse", "Space"), ("Firefly", "Mass"))]
HIVES = []
