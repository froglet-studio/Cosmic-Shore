"""An ants' nest of low wide storeys, one above another all round the core. They are not stacked: every floor climbs round
fourteen wells and becomes the floor above, so two endless ramps, one wound inside the other, reach every room there is.
"""
import math

import numpy as np

import quilt as Q
import room
import world as W

KEY = "formicary"
SEED = 29
NAME = "Formicary"
DESCRIPTION = "An ants' nest of low, wide storeys. No floor ever ends, it climbs round a well and becomes the next one up. Stay level and race between the pillars, or drop straight down a well."
ORIGIN = {
    "maker": "built by a colony of living builders, a pinch of earth at a time, each laying its own where the last had climbed a little",
    "today": "builder colonies lay walls from stolen prisms and stop at a set size (Docs/BUILDERS_AND_THIEVES.md); the nest is laid by the world",
    "needs": "a builder that follows the edge of the last floor laid and turns it into a ramp when it comes round to itself",
}
CLIMB, BASE = 440.0, 505.0                                     # two floors share this rise, so a storey is half of it
WELL = 80.0
_T = W.frame([0.32, 0.21, 0.92], [0.1, 0.97, -0.2])
AXES = W.fibonacci(14)
SENSE = np.array([1 if i % 2 else -1 for i in range(14)])      # as many wells turn one way as the other, so the floors close up


def _flat(d):
    d = np.atleast_2d(d)
    return (d[:, 0] + 1j * d[:, 1]) / (1.0000001 - d[:, 2])


_at = _flat(AXES)


def turn(P):
    """How far round the wells a direction is, in whole turns."""
    z = _flat(W.unit(np.atleast_2d(P) @ _T))
    out = np.ones(len(z), complex)
    for a, s in zip(_at, SENSE):
        k = z - a
        k = k / np.maximum(np.abs(k), 1e-12)
        out = out * (k if s > 0 else k.conj())
    return np.angle(out) / math.tau


HEADS = AXES @ _T.T


def height(P):
    """The number of floors below a point, in pairs: whole and half numbers are floors."""
    return (np.linalg.norm(P, axis=1) - BASE) / CLIMB - turn(P)


def floors(P):
    return np.sin(math.tau * height(np.atleast_2d(P)))


def off_well(P):
    """How far to the side of the nearest well's middle."""
    P = np.atleast_2d(P)
    along = P @ HEADS.T
    side = np.sqrt(np.maximum(0, (P * P).sum(1)[:, None] - along ** 2))
    return np.where(along > 0, side, 9e3).min(1)


def round_wells(P, N):
    i = np.argmax(P @ HEADS.T, 1)
    return np.cross(HEADS[i], P)


BANDS = (600.0, 742.0, 890.0, 1040.0)


def storey(p):
    r = np.linalg.norm(p) + 14 * math.sin(p[0] / 90) * math.sin(p[1] / 110)
    return sum(r > b for b in BANDS)


def build(w):
    w.part = "lip"                                             # the edge of every ramp, winding down its well
    for i, d in enumerate(HEADS):
        u, v = W.tangent_pair(d)
        a = np.linspace(0, math.tau, 121)
        for half in (0.0, 0.5):
            pts = []
            for lap in range(-3, 4):
                for x in a[:-1]:
                    o = u * math.cos(x) + v * math.sin(x)
                    r = 800.0
                    for _ in range(4):
                        c = W.unit(d * math.sqrt(max(r * r - WELL ** 2, 1)) + o * WELL)
                        r = BASE + CLIMB * (float(turn(c)[0]) + half + lap)
                        if not 300 < r < 1400:
                            break
                    if 440 < r < 1160:
                        pts.append((r, x, c * r))
            pts = np.array([p for _, _, p in pts])
            left = list(range(len(pts)))                       # chain them: each to its nearest neighbour
            while left:
                run = [left.pop(0)]
                for end in (0, -1):
                    while left:
                        g = np.linalg.norm(pts[left] - pts[run[end]], axis=1)
                        k = int(np.argmin(g))
                        if g[k] > 14:
                            break
                        run.insert(0, left.pop(k)) if end == 0 else run.append(left.pop(k))
                if len(run) > 8:
                    w.rod(pts[run], 15, 13, 34, W.BLUE, normal=d, fill=0.87)
    Q.lip(w, floors, 1150, 14, 14, 44)
    q = Q.kept(KEY, floors, (67, 67), seed=SEED, hold=0.7, along=round_wells, mark=(CLIMB, BASE, HEADS.round(5).tolist(), SENSE.tolist()))
    w.part = "pillar"                                          # squat pillars, waisted, from floor to roof
    stand = []
    for d in W.fibonacci(520):
        d = W.unit(d + 0.03 * w.rng.normal(size=3))
        t = float(turn(d)[0])
        for k in range(-2, 5):
            lo, hi = BASE + CLIMB * (t + k / 2), BASE + CLIMB * (t + (k + 1) / 2)
            m = d * (lo + hi) / 2
            if lo > 440 and hi < 1140 and off_well(m)[0] > 190 and all(np.linalg.norm(m - x) > 400 for x in stand):
                stand.append(m)
                u, v = W.tangent_pair(d)
                c = W.TEAMS[(storey(d * lo) + 1) % 3]
                for b, (z, R) in enumerate(((0.10, 34), (0.28, 23), (0.47, 19), (0.66, 23), (0.85, 34))):
                    for s in range(6):
                        f = math.tau * (s + 0.5 * (b % 2)) / 6
                        o = u * math.cos(f) + v * math.sin(f)
                        w.plate(d * (lo + (hi - lo) * z) + o * R, W.unit(o - d * (0.35, 0.2, 0, -0.2, -0.35)[b]), d, (R * 0.98, 7, (hi - lo) * 0.165), W.BLUE if b == 2 else c)
    w.part = "floor"
    Q.lay(w, q, 6, lambda p, n: W.TEAMS[storey(p) % 3], 0.9, skip=lambda p, n: off_well(p)[0] < WELL + 28)
    w.part = "keep"                                            # what the ants store: brood, seed and the fungus they farm
    P, N = q["pos"], q["normal"]
    up = N * np.sign((N * P).sum(1))[:, None]
    ok = [i for i in w.rng.permutation(len(P)) if off_well(P[i])[0] > 170 and np.linalg.norm(P[i]) < 1080]
    spots = [ok[k] for k in Q.spaced(P[ok], 185, 130)]
    for m, i in enumerate(spots):
        y = up[i]
        x, z = W.tangent_pair(y)
        if min(np.linalg.norm(P[i] - s) for s in stand) < 95 or m % 3 == 2:
            w.sow(P[i] + y * 5, y, (W.BED, W.BASKET, W.LEDGE)[m // 3 % 3])
            w.sow(P[i] - y * 5, -y, W.WATER)
            continue
        for k in range(16):
            o = x * math.cos(k * W.GOLDEN) + z * math.sin(k * W.GOLDEN)
            s = 13 * math.sqrt(k + 0.4)
            if m % 3 == 0:                                     # brood: pale drops in a round clutch
                w.plate(P[i] + y * (14 + 6 * (k < 5)) + o * s, W.unit(y + o * 0.4), o, (11, 11, 17), W.BLUE)
            else:                                              # a fungus garden: upright lobes
                tall = 20 + 30 * (1 - k / 16)
                w.plate(P[i] + y * (6 + tall / 2) + o * s, o, y, (17, 5, tall), W.TEAMS[(storey(P[i]) + 2) % 3])
    for d in HEADS:
        w.sow(d * 424, d, W.CLIMB)
    room.open_starts(w)                                        # the floors close all the way round: leave windows for the start


def eye(at, to, fov=84):
    return {"pos": np.asarray(at).tolist(), "target": np.asarray(to).tolist(), "fov": fov}


_d = HEADS[4]
_u, _v = W.tangent_pair(_d)
_e = W.unit(HEADS[4] + HEADS[7])


def between(d, k=0.75):
    return d * (BASE + CLIMB * (float(turn(d)[0]) + k))


_h = W.unit(_d + _u * 0.42)
_k = next(k for k in (0.25, 0.75, 1.25) if np.linalg.norm(between(_h, k)) > 620)
SHOTS = {
    "whole": {"azimuth": 34, "elevation": 20, "radius": 1010, "distance": 1.04, "centreOrigin": True, "fov": 48},
    "storey": eye(between(_h, _k), between(W.unit(_h + 0.35 * _v + 0.1 * _u), _k), 92),
    "well": eye(_d * 1090 + _u * 20, _d * 500, 92),
    "ramp": eye(W.unit(_d + 0.24 * _u) * 860, W.unit(_d - 0.1 * _u + 0.16 * _v) * 790, 92),
}
PARTS = {"nucleus": "Anthill", "membrane": "Circuit", "cytoplasm": ("Foragers", "clumps"), "sky": "Wishingwells"}
FLORA = [
    {"species": "StarMoss", "element": "Time", "count": 12, "cap": 16, "sites": W.BED, "scale": 1.2},
    {"species": "LanternCap", "element": "Time", "count": 12, "cap": 16, "sites": W.BASKET, "scale": 1.56},
    {"species": "Earthstar", "element": "Mass", "count": 8, "cap": 12, "sites": W.BASKET, "scale": 0.84},
    {"species": "Haircap", "element": "Space", "count": 10, "cap": 14, "sites": W.BED, "scale": 0.84},
    {"species": "GlowThreads", "element": "Time", "count": 10, "cap": 12, "sites": W.WATER, "scale": 0.84},
    {"species": "Marram", "element": "Time", "count": 10, "cap": 14, "sites": W.CLIMB, "scale": 1.44},
    {"species": "Rosette", "element": "Time", "count": 12, "cap": 16, "sites": W.LEDGE, "scale": 1.56},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Time"), ("Beetle", "Space"), ("Beetle", "Mass"), ("Weaver", "Charge"), ("StarMole", "Mass"), ("Wisp", "Time"), ("Dragonfly", "Space"))]
HIVES = []
