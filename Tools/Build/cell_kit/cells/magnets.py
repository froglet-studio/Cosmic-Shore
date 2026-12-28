"""Five bar magnets hung round a world that is a magnet too, and iron filings caught along every line between them.

Nothing here is drawn by hand: each line is walked from a north end, always the way a compass would point, until it comes to a south end or the
ground. Lines never cross, so between them there is always a way through.
"""
import math

import numpy as np

import land
import world as W

KEY = "magnets"
SEED = 857
NAME = "Opposites Attract"
DESCRIPTION = "Great bar magnets hang round the core, and iron filings hang along every line of pull between them. Follow a line from north to south, bank with the compass needles, and skim the spikes the ground puts up."
ORIGIN = {
    "maker": "small bodies that hold hands along a pull that nobody can see",
    "today": "forces here push a creature about, but none of them is ever drawn (ECOSYSTEM 41.3)",
    "needs": "a field that living things line up in",
}
H = W.frame([0.30, 0.42, 0.86], [0.9, 0.1, -0.4])
HALF, FACE = 150.0, 46.0
BARS = []
for _k, (_v, _t, _r) in enumerate((((1, 0.15, 0.25), (0.1, 1, 0.3), 770), ((-0.35, 1, -0.2), (0.6, 0.3, 1), 800), ((-0.75, -0.55, 0.45), (0.3, 0.2, 1), 760),
                                   ((0.35, -0.9, -0.45), (1, 0.3, -0.2), 810), ((-0.1, 0.1, -1), (0.8, -0.7, 0.1), 780))):
    _d = W.unit(H @ np.array(_v, float))
    _a = H @ np.array(_t, float)
    BARS.append((_d * _r, W.unit(_a - _d * (_a @ _d) * 0.75)))
POLE = H[:, 2]
Q = [(c + a * s * HALF * 0.86, s * 1.0) for c, a in BARS for s in (1, -1)] + [(POLE * s * 300, s * 1.5) for s in (1, -1)]
QP, QS = np.array([p for p, _ in Q]), np.array([s for _, s in Q])


def field(p):
    v = p - QP
    r = np.linalg.norm(v, axis=1)
    return ((QS / r ** 3)[:, None] * v).sum(0)


def inside(p, grow=0.0):
    for c, a in BARS:
        v = p - c
        x = v @ a
        if abs(x) < HALF + grow and np.linalg.norm(v - a * x) < FACE * 1.15 + grow:
            return True
    return False


def walk(p, s, step=11.0, most=260):
    """From p along the field (s = 1) or against it, until it ends in iron, in the ground or at the wall."""
    pts = [p]
    for _ in range(most):
        b = W.unit(field(p))
        b = W.unit(field(p + b * s * step / 2))
        p = p + b * s * step
        r = np.linalg.norm(p)
        if r < 462 or r > 1130 or inside(p, 4):
            break
        pts.append(p)
    return np.array(pts)


def magnet(w, k):
    """A bar with a north half and a south half, a band at each end, and a hole through the middle to fly in by."""
    c, a = BARS[k]
    x, y = W.tangent_pair(a)
    n = 6
    for side in range(4):
        o = (x, y, -x, -y)[side]
        t = np.cross(a, o)
        for i in range(n):
            u = (i + 0.5) / n * 2 - 1
            for j in (-1, 1):
                if i in (2, 3) and side % 2 == 0:
                    continue                                     # the window
                w.part = "magnet"
                w.plate(c + a * HALF * u + o * FACE + t * j * FACE * 0.47, o, a, (FACE * 0.86, 10, 2 * HALF / n * 0.93), (W.TEAMS[1] if u > 0 else W.TEAMS[0]) if i not in (0, n - 1) else W.BLUE)
    for s in (-1, 1):
        for j in (-1, 1):
            for m in (-1, 1):
                w.plate(c + a * s * (HALF + 6) + x * j * FACE * 0.5 + y * m * FACE * 0.5, a, x, (FACE * 0.86, 9, FACE * 0.86), W.TEAMS[1] if s > 0 else W.TEAMS[0])
        w.sow(c + a * s * (HALF + 14), a * s, W.BASKET)


def lines(w):
    """The filings: short flakes nose to tail along each line, wider where the pull is weak, with a third colour where north turns to south."""
    seen = []
    for k, (c, a) in enumerate(BARS):
        for s in (1, -1):
            x, y = W.tangent_pair(a)
            for ring, (m, tilt) in enumerate(((5, 0.45), (9, 1.05), (11, 1.65))):
                for i in range(m):
                    e = math.tau * (i + 0.5 * ring) / m
                    o = x * math.cos(e) + y * math.sin(e)
                    p = c + a * s * HALF * 0.86 + (a * s * math.cos(tilt) + o * math.sin(tilt)) * 86
                    if inside(p, 6) or np.linalg.norm(p) < 470:
                        continue
                    pts = walk(p, s)
                    if len(pts) < 7:
                        continue
                    if seen:                                     # a line that another magnet has already drawn from its far end
                        S = np.concatenate(seen)
                        mid = pts[len(pts) // 2]
                        if np.linalg.norm(S - mid, axis=1).min() < 26:
                            continue
                    seen.append(pts[::3])
                    w.part = "line"
                    q = W.resample(pts, 31)
                    for j in range(len(q) - 1):
                        m0 = (q[j] + q[j + 1]) / 2
                        weak = min(1.0, 0.00006 / (np.linalg.norm(field(m0)) + 1e-9))
                        g = q[j + 1] - q[j]
                        half = j / (len(q) - 1)
                        near_n = half < 0.5 if s > 0 else half > 0.5
                        w.plate(m0, m0 - c, g, (8 + 5 * weak, 6, np.linalg.norm(g) * 0.80), W.TEAMS[2] if abs(half - 0.5) < 0.17 else W.BLUE if j % 4 == 3 else W.TEAMS[1] if near_n else W.TEAMS[0])


def needles(w):
    """Compass needles, each a long diamond on a ring, pointing wherever the field says."""
    n = 0
    for p in W.fibonacci(38):
        c = p * (610 + 170 * ((n * 7) % 5) / 4 + 90)
        n += 1
        if inside(c, 105):
            continue
        b = W.unit(field(c))
        o = W.unit(c - b * (c @ b))
        t = np.cross(b, o)
        w.part = "needle"
        for s in (-1, 1):
            for wide, lo, hi in ((23, 6, 36), (13, 37, 62)):
                w.plate(c + b * s * (lo + hi) / 2, o, b, (wide, 7, hi - lo), W.TEAMS[2] if s > 0 else W.BLUE)
        w.part = "card"
        for i in range(12):
            e = math.tau * (i + 0.5) / 12
            v = b * math.cos(e) + t * math.sin(e)
            w.plate(c - o * 12 + v * 78, o, np.cross(o, v), (8, 6, 32), W.BLUE)


def ground(w):
    """Iron sand: flat where the pull lies along the ground, and up in spikes where it comes out."""
    for i, p in enumerate(W.fibonacci(640)):
        b = field(p * 462)
        out = abs(W.unit(b) @ p)
        a, _b = W.tangent_pair(p)
        lie = b - p * (b @ p)
        lie = W.unit(lie) if np.linalg.norm(lie) > 1e-9 else a
        w.part = "sand"
        w.plate(p * 449, p, lie, (37, 6, 45), W.BLUE)
        if out > 0.58:
            tall = 40 + 170 * (out - 0.58) / 0.42 * (0.7 + 0.3 * ((i * 5) % 7) / 6)
            u = W.unit(b) * (1 if b @ p > 0 else -1)
            u = W.unit(u + p)
            w.part = "spike"
            team = W.TEAMS[1] if b @ p > 0 else W.TEAMS[0]
            for j in range(3):
                q0, q1 = tall * j / 3, tall * (j + 1) / 3
                e = 0.6 * j
                v = lie * math.cos(e) + np.cross(p, lie) * math.sin(e)
                w.plate(p * 455 + u * (q0 + q1) / 2, v, u, (25 - 8 * j, 13 - 3 * j, (q1 - q0) * 0.94), team if j == 2 else W.BLUE)
        elif i % 7 == 0:
            w.sow(p * 456, p, (W.BED, W.CLIMB, W.LEDGE, W.WATER)[(i // 7) % 4])


def build(w):
    for k in range(5):
        magnet(w, k)
    needles(w)
    lines(w)
    ground(w)


def by(k, along, off, up, look, fov=90):
    c, a = BARS[k]
    d = W.unit(c)
    s = W.unit(np.cross(d, a))
    return {"pos": (c + a * along + s * off + d * up).tolist(), "target": (c + a * look).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 52},
    "bar": by(0, 60, 420, 130, 0),
    "lines": by(1, 430, 60, 60, -200, 96),
    "ground": by(2, -120, 260, -210, 300, 96),
    "above": by(3, 200, -330, 230, 0),
}
PARTS = {"nucleus": "Magnet", "membrane": "Buildingsite", "cytoplasm": ("Filings", "streams"), "sky": "Pylons"}
FLORA = [
    {"species": "Allium", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "SeaPen", "element": "Mass", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.6},
    {"species": "Clover", "element": "Space", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 7), ("Beetle", "Mass", 5), ("Swallow", "Space", 5), ("Ray", "Space", 4), ("Hummingbird", "Charge", 5), ("Jerboa", "Time", 4))]
HIVES = []
