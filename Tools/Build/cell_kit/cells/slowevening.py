"""The inside of a lava lamp that has been on since the afternoon."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle

KEY = "slowevening"
SEED = 373
NAME = "Slow Evening"
DESCRIPTION = "The inside of a lava lamp that has been on since the afternoon. The wax goes up hot and orange, turns over under the lid, and comes down again violet when it has thought better of it. Every blob is hollow. Go in at the bottom of one, come out at the top, and take your time."
ORIGIN = {
    "maker": "switched on by somebody who then sat down in front of it",
    "today": "nothing in a cell melts; here nothing has been the same shape twice",
    "needs": "a body that swells and sinks by its own warmth, and joins whatever it touches",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.16, 0.95, -0.27]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


def wax():
    """[(centre, radius, how)]: blobs with room between them, some touching. how is 0 going up, 1 coming down, 2 still settled."""
    rng = np.random.default_rng(SEED)
    C, R = [], []
    for size, many, near in ((178, 9, 1.16), (132, 13, 1.08), (96, 13, 0.92), (66, 12, 1.0)):
        got = 0
        for _ in range(6000):
            p = W.unit(rng.normal(size=3)) * rng.uniform(FLOOR + 26 + size * 1.1, WALL - 46 - size * 1.1)
            if got < many and all(np.linalg.norm(p - c) > near * (size + r) + (0 if size < 120 else 14) for c, r in zip(C, R)):
                C.append(p)
                R.append(float(size))
                got += 1
    return np.array(C), np.array(R)


_C, _R = wax()
HOW = [2 if W.unit(c) @ AXIS < -0.62 else i % 2 for i, c in enumerate(_C)]
INK = (GOLD, RUBY, JADE)


def skin(P):
    """The wax: round blobs drawn out up and down, running into each other where they come near."""
    P = np.asarray(P, float)
    out = None
    for c, r in zip(_C, _R):
        v = P - c
        h = v @ AXIS
        d = np.sqrt(np.maximum((v * v).sum(1) - h * h, 0) + (h / 1.16) ** 2) - r
        out = d if out is None else Q.smin(out, d, 46.0)
    return out


def ports():
    """[(blob, axis, half angle)]: every big blob is open at two ends, along the line that is most clear of its neighbours."""
    out = []
    for i in range(len(_C)):
        if _R[i] < 90:
            continue
        near = [W.unit(_C[j] - _C[i]) for j in range(len(_C)) if j != i and np.linalg.norm(_C[j] - _C[i]) < 1.35 * (_R[i] + _R[j])] or [_x]
        o = min(W.fibonacci(160), key=lambda o: max(abs(float(o @ n)) for n in near) - 0.25 * abs(float(o @ AXIS)))
        out += [(i, o * e, 0.60 if _R[i] < 120 else 0.52) for e in (-1, 1)]
    return out


PORTS = ports()


def open_(p):
    """Is a point of the wax in one of the mouths?"""
    return any(angle(W.unit(p - _C[i]), o) < h + 0.10 and np.linalg.norm(p - _C[i]) < 1.35 * _R[i] for i, o, h in PORTS)


def build(w):
    w.part = "mouth"
    for i, o, h in PORTS:
        s = 1.0 + 0.16 * abs(float(o @ AXIS))
        w.ring(_C[i] + o * _R[i] * math.cos(h) * s, o, _R[i] * math.sin(h) * (1.0 if abs(float(o @ AXIS)) > 0.7 else 1.05), 20, 16, max(9, int(_R[i] * 0.10)), W.BLUE, fill=0.95)
    w.part = "wax"
    q = Q.kept(KEY, skin, (46, 58), along=lambda P, N: np.cross(np.cross(N, AXIS[None]), N), inside=lambda P, m: (np.linalg.norm(P, axis=1) > FLOOR + 14 - m) & (np.linalg.norm(P, axis=1) < WALL - 20 + m), mark=(_C.tolist(), _R.tolist()))
    near = lambda p: int(np.argmin(np.linalg.norm(_C - p, axis=1) - _R))
    Q.lay(w, q, thick=11, dom=lambda p, n: INK[HOW[near(p)]], fill=0.92, skip=lambda p, n: open_(p))
    w.part = "coil"                                            # the warm end, and the lid at the other
    pts = [at(-math.pi / 2 + 0.10 + 0.40 * t, 26 * t) * (WALL - 34) for t in np.linspace(0, 1, 170)]
    w.rod(pts, 34, 26, 44, GOLD, normal=lambda p: p, fill=0.95)
    for a, t in ((0.30, RUBY), (0.42, JADE), (0.54, RUBY)):
        w.ring(AXIS * (WALL - 30) * math.cos(a), AXIS, (WALL - 30) * math.sin(a), 40, 26, 40, t, fill=0.95)
    w.part = "glass"
    rows = 34
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 170)))
        if la > math.pi / 2 - 0.27:
            continue                                           # the lid is off
        for b in range(n):
            d = at(la, math.tau * b / n)
            w.plate(d * (WALL + 8), d, W.unit(np.cross(AXIS, d)), (math.pi / rows * WALL * 0.90, 13, math.tau * math.cos(la) * WALL / n * 0.95), W.BLUE)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(200) if min(np.linalg.norm(_C - d * 500, axis=1) - _R) > 40]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if abs(x @ AXIS) < 0.8][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    Q.first(w, "mouth")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


B = max(PORTS, key=lambda t: _R[t[0]] + 60 * abs(float(t[1] @ AXIS)))
SHOTS = {
    "whole": eye(np.array([570, -265, 572.0]), np.array([303, -445, 335.0]), AXIS, 96),
    "round": eye(np.array([-673, -441, 275.0]), np.array([-372, -421, 13.0]), AXIS, 96),
    "mouth": eye(_C[B[0]] + B[1] * 400, _C[B[0]], AXIS, 84),
    "within": eye(_C[B[0]] - B[1] * 40, _C[B[0]] + B[1] * 400, _x, 104),
    "up": eye(np.array([5, -618, -584.0]), np.array([95, -505, -211.0]), AXIS, 96),
    "lid": eye(AXIS * 560 + _x * 200, AXIS * 1110, _y, 100),
}
PARTS = {"nucleus": "Volcano", "membrane": "Secretbase", "cytoplasm": ("Teatime", "clumps"), "sky": "Sundown"}
FLORA = [
    {"species": "GhostBells", "element": "Mass", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 1.2},
    {"species": "StarMoss", "element": "Time", "count": 7, "cap": 10, "sites": W.BED, "scale": 1.3},
    {"species": "GlowThreads", "element": "Charge", "count": 6, "cap": 9, "sites": W.WATER, "scale": 1.2},
    {"species": "Haircap", "element": "Space", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Copepod", "Mass"), ("Copepod", "Space"), ("Firefly", "Time"), ("Silkmoth", "Charge"), ("Copepod", "Charge"))]
HIVES = []
