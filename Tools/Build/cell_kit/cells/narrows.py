"""One slot canyon that winds once round the whole cell and closes on itself. The river that cut it swung from side to side,
so the walls lean over each other and swell into rooms. Tilted beds of three colours run through both walls and still match.
"""
import math

import numpy as np

import quilt as Q
import world as W

KEY = "narrows"
SEED = 17
NAME = "Narrows"
DESCRIPTION = "One canyon, barely wider than your wings, winding all the way round the cell and back to where it began. The stripes run straight through the rock, so where they climb, you are falling."
ORIGIN = {
    "maker": "cut, not built: a river swung from wall to wall and carried the stone away, bed by bed",
    "today": "grazers eat a path through what stands (Docs/ECOSYSTEM.md); the world lays the walls that are left",
    "needs": "a current that wears away the prisms it passes, faster on the outside of a bend",
}
_T = W.frame([0.3, 0.86, 0.42], [0.75, -0.1, 0.4])
M = 2000
FLOOR, RIM = 452.0, 1150.0


def course(t):
    """The canyon seen from the core: the seam of a tennis ball, with a wobble."""
    a, b = np.asarray(t) * math.tau, 0.40
    p = np.stack([(1 - b) * np.cos(a) + b * np.cos(3 * a), (1 - b) * np.sin(a) - b * np.sin(3 * a), 2 * math.sqrt(b * (1 - b)) * np.sin(2 * a)], -1)
    q = np.stack([np.sin(5 * a + 1), np.sin(7 * a + 2), np.cos(6 * a)], -1)
    return W.unit(p + 0.045 * q) @ _T.T


_D = course(np.arange(M) / M)
_G = W.unit(np.roll(_D, -1, 0) - np.roll(_D, 1, 0))            # onwards
_S = np.cross(_D, _G)                                          # to the right
_LONG = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(_D, axis=0), axis=1))])


def where(P):
    """(place along the course, how far to its side, depth) of each point."""
    P = np.asarray(P, float)
    r = np.linalg.norm(P, axis=1)
    d = P / r[:, None]
    i = np.empty(len(P), int)
    for k in range(0, len(P), 20000):
        i[k:k + 20000] = np.argmax(d[k:k + 20000] @ _D.T, 1)
    on = (d * _G[i]).sum(1)
    side = np.arcsin(np.clip((d * _S[i]).sum(1), -1, 1))
    return _LONG[i] + on, side * r, r


def swing(s, r):
    """How far the slot has shifted aside at depth r: the river moved over as it cut down."""
    n = _LONG[-1] / math.tau
    k = lambda m, p: np.cos(m * s / n + p)
    return 62 * k(9, 0.4) * np.sin(r / 118 + 1.6 * k(4, 1)) + 34 * k(17, 2) * np.sin(r / 74 + 2 * k(5, 0.2))


def width(s, r):
    """Half the way across: narrow in the middle depths, open at the rim, with rooms every so often."""
    n = _LONG[-1] / math.tau
    rooms = np.clip(np.cos(6 * s / n + 0.8), 0, 1) ** 3 * np.exp(-((r - 700) / 150) ** 2)
    return 58 + 95 * rooms + 105 * np.clip((r - 830) / 320, 0, 1) ** 1.7 + 26 * np.exp(-((r - 500) / 90) ** 2) + 9 * np.sin(r / 31 + 2 * np.cos(11 * s / n))


_tilt = W.unit(np.array([0.5, 0.3, -0.8]))
BED = 36.0


def bed(p):
    """The height of a point among the beds. They are level but for a slow fold, and run through both walls."""
    p = np.asarray(p, float)
    r = np.linalg.norm(p, axis=-1)
    return (r + 60 * np.sin((p @ _tilt) / 260) + 30 * np.sin(p[..., 0] / 170 + 1)) / BED


HARD = (0, 0, 0, 1, 1, 3, 2, 2, 2, 0, 0, 3, 1, 1, 1, 1, 2, 2, 3)   # the order the beds were laid down: a team each, 3 a thin hard one


def wall(side):
    """(place, depth) -> a point of one wall, on a grid of every step of the course by every 6 units of depth."""
    r = np.arange(446.0, RIM + 1, 6)
    S, R_ = np.meshgrid(_LONG, r, indexing="ij")
    o = swing(S, R_) + side * width(S, R_)
    return r, W.unit(_D[:, None] + _S[:, None] * np.tan(o / R_)[..., None]) * R_[..., None]


STARTS = ((9, 920, 285),)                                      # nine pilots have room here, for 16 stones out of the walls


def build(w):
    w.part = "wall"
    worn = Q.lane(STARTS, 88)
    P, N = [], []
    for side in (-1, 1):
        r, X = wall(side)
        B = bed(X)
        for k in range(int(B.min()), int(B.max()) + 1):        # one course of stone after another, each following its bed
            kind = HARD[k % len(HARD)]
            over = B >= k + 0.5
            j = over.argmax(1)
            ok = over.any(1) & (j > 0)
            j = np.maximum(j, 1)
            i = np.arange(len(j))
            f = (k + 0.5 - B[i, j - 1]) / np.maximum(B[i, j] - B[i, j - 1], 1e-6)
            line = X[i, j - 1] + (X[i, j] - X[i, j - 1]) * f[:, None]
            rise = W.unit(X[i, np.minimum(j + 2, len(r) - 1)] - X[i, np.maximum(j - 3, 0)])
            cut = [q for q in np.split(i, np.where(~ok)[0]) if len(q) > 12]
            for q in cut:
                q = q[ok[q]]
                run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line[q], axis=0), axis=1))])
                n = max(1, int(round(run[-1] / 58)))
                for m in range(n):
                    a_, m_, b_ = (q[min(np.searchsorted(run, run[-1] * (m + t) / n), len(q) - 1)] for t in (0, 0.5, 1))
                    go = line[b_] - line[a_]
                    L = np.linalg.norm(go)
                    if L < 14 or worn((line[a_] + line[b_]) / 2):
                        continue
                    n_ = W.unit(np.cross(rise[m_], go))
                    n_ = n_ if n_ @ (_D[m_] * np.linalg.norm(line[m_]) - line[m_]) > 0 else -n_
                    at = (line[a_] + line[b_]) / 2
                    if kind == 3:                              # the hard bed stands out as a ledge
                        w.plate(at + n_ * 9, n_, go, (13, 24, L * 0.92), W.BLUE)
                    else:
                        w.plate(at, n_, go, (BED * 0.88, 7, L * 0.92), W.TEAMS[kind])
                        P.append(at), N.append(n_)
    P, N = np.array(P), np.array(N)
    D = _D
    w.part = "mesa"                                            # the rock steps back from the rim in terraces
    for side in (-1, 1):
        for k in range(9):
            i = np.arange(0, M, 6)
            o = swing(_LONG[i], RIM) + side * (width(_LONG[i], RIM) + 40 + 58 * k)
            d = W.unit(D[i] + _S[i] * np.tan(o / RIM)[:, None])
            good = np.abs(where(d * RIM)[1] - o) < 26          # nearer to this stretch of canyon than to any other
            run = []
            for p, g in zip(d * (RIM - 16 - 7 * k), good):
                if g and (not run or np.linalg.norm(p - run[-1]) < 90):
                    run.append(p)
                    continue
                if len(run) > 5:
                    w.rod(run, 48, 8, 60, W.TEAMS[(k // 2 + (side > 0)) % 3] if k % 4 != 3 else W.BLUE, normal=W.unit, fill=0.88)
                run = [p] if g else []
            if len(run) > 5:
                w.rod(run, 48, 8, 60, W.TEAMS[(k // 2 + (side > 0)) % 3] if k % 4 != 3 else W.BLUE, normal=W.unit, fill=0.88)
    w.part = "bed"                                             # the dry river: ripples of gravel that lean the way it ran
    for i in range(0, M, 9):
        s = _LONG[i]
        half = float(width(s, 480.0)) - 12
        for k, x in enumerate(np.linspace(-half, half, 5)):
            j = (i + int(8 * math.sin(k * 1.3 + i / 40))) % M
            o = float(swing(_LONG[j], 480.0)) + x
            d = W.unit(D[j] + _S[j] * o / 440)
            w.plate(d * 438, d, _S[j] + 0.35 * _G[j] * math.sin(i / 50 + k), (13, 9, half * 0.34), W.BLUE)
    w.part = "chockstone"                                      # boulders that fell in and stuck
    for i in np.linspace(90, M - 90, 15).astype(int):
        s, r = _LONG[i], 930 + 60 * math.sin(i)
        c = D[i] * r + _S[i] * float(swing(s, r))
        R = W.frame(D[i] + 0.4 * _G[i], _S[i])
        a = float(width(s, r)) * 1.05
        for ax, h in ((0, 0.62), (1, 0.62), (2, 0.62)):
            z = np.eye(3)[ax]
            for sgn in (-1, 1):
                w.plate(c + R @ (z * sgn * a * h * 0.72), R @ z, R @ np.eye(3)[(ax + 1) % 3], (a * 0.8, 9, a * 0.8), W.BLUE)
    order = w.rng.permutation(len(P))
    for k, j in enumerate(Q.spaced(P[order], 150, 120)):
        i = order[j]
        r = np.linalg.norm(P[i])
        w.sow(P[i] + N[i] * 5, N[i], W.BASKET if r > 850 else (W.LEDGE, W.CLIMB)[k % 2])
    for i in range(20, M, 48):
        w.sow(W.unit(D[i] + _S[i] * float(swing(_LONG[i], 480.0)) / 440) * 446, D[i], W.BED)


def eye(at, to, fov=84):
    return {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}


def fly(i, r):
    i %= M
    return _D[i] * r + _S[i] * float(swing(_LONG[i], float(r)))


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 20, "radius": 1010, "distance": 1.04, "centreOrigin": True, "fov": 48},
    "slot": eye(fly(300, 640), fly(375, 660), 88),
    "room": eye(fly(1050, 760), fly(1120, 700), 88),
    "rim": eye(fly(700, 1290), fly(790, 900), 74),
}
PARTS = {"nucleus": "Ziggurat", "cytoplasm": ("Drought", "streams"), "sky": "Spiral"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 10, "cap": 14, "sites": W.BED, "scale": 1.4},
    {"species": "Rosette", "element": "Time", "count": 9, "cap": 12, "sites": W.LEDGE, "scale": 1.6},
    {"species": "Fiddlehead", "element": "Time", "count": 9, "cap": 12, "sites": W.CLIMB, "scale": 1.3},
    {"species": "GlowThreads", "element": "Mass", "count": 9, "cap": 12, "sites": W.BASKET, "scale": 1.3},
    {"species": "MapLichen", "element": "Mass", "count": 9, "cap": 12, "sites": W.LEDGE, "scale": 1.5},
    {"species": "StarMoss", "element": "Mass", "count": 9, "cap": 12, "sites": W.BED, "scale": 1.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Tern", "Mass"), ("Wisp", "Charge"), ("Copepod", "Charge"), ("Ammon", "Space"), ("Spore", "Time"), ("Shark", "Mass"))]
HIVES = []
