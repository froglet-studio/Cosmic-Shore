"""Boxwork: when the rock had cracked, crystal filled the cracks, and when the rock was gone the crystal stayed. A dozen
great blades cross the cell, each flat and of one colour, and cut it into rooms with sharp corners and round doors.
"""
import math

import numpy as np

import quilt as Q
import world as W

KEY = "boxwork"
SEED = 53
NAME = "Boxwork"
DESCRIPTION = "Rock cracked, crystal filled the cracks, and then the rock was gone. What is left is a maze of flat blades, each of one colour from rim to rim. Find the round doors, and count the corners."
ORIGIN = {
    "maker": "left behind: crystal filled every crack in a rock that has since washed away",
    "today": "the world lays the blades; nothing in the game yet leaves the cast of a thing that has gone",
    "needs": "a mould: prisms that take the shape of the gaps between others and stay when those are eaten",
}
EDGE, PITCH = 1146.0, 60.0


def blades():
    """[(normal, distance from the core, one side of these blades only)]"""
    rng = np.random.default_rng(SEED)
    N = W.unit(W.fibonacci(13) @ W.frame([0.2, 0.7, 0.5]).T + 0.22 * rng.normal(size=(13, 3)))
    H = np.array([470, 640, 545, 760, 480, 690, 600, 500, 830, 560, 720, 455, 620], float)
    out = []
    for i in range(13):
        stop = [j for j in range(i) if (i * 7 + j * 5) % 11 == 0 and abs(N[i] @ N[j]) < 0.9]      # a later crack ended at an earlier one
        out.append((N[i], H[i], stop))
    return out


BLADES = blades()


def on(i, P, slack=0.0):
    """Is a point of blade i really part of it?"""
    P = np.atleast_2d(P)
    r = np.linalg.norm(P, axis=1)
    ok = (r < EDGE + slack) & (r > 430 - slack)
    for j in BLADES[i][2]:
        ok &= P @ BLADES[j][0] < BLADES[j][1] + slack
    return ok


def doors():
    """{blade: [(centre, radius)]}: one round door in every panel big enough to hold it, in the widest place."""
    out = {}
    for i, (n, h, stop) in enumerate(BLADES):
        u, v = W.tangent_pair(n)
        g = np.arange(-EDGE, EDGE, 22)
        X, Y = np.meshgrid(g, g)
        P = n * h + X.reshape(-1, 1) * u + Y.reshape(-1, 1) * v
        P = P[on(i, P)]
        r = np.linalg.norm(P, axis=1)
        room = np.minimum(EDGE - r, r - 425) if h < 425 else EDGE - r
        for j, (m, k, _) in enumerate(BLADES):
            if j != i:
                s = np.sqrt(1 - (n @ m) ** 2)
                d = np.abs(P @ m - k) / s
                room = np.minimum(room, d)
        mine = []
        for a in np.argsort(-room):
            if room[a] < 92 or len(mine) >= 6:
                break
            if all(np.linalg.norm(P[a] - c) > 340 for c, _ in mine):
                mine.append((P[a], float(min(84, room[a] - 34))))
        out[i] = mine
    return out


DOORS = doors()
_near = [[j for j in range(13) if j != i and abs(BLADES[i][0] @ BLADES[j][0]) > 0.35] for i in range(13)]


def paint():
    """A colour each: blades that nearly face the same way differ."""
    out, has = {}, {t: 0.0 for t in W.TEAMS}
    for i, (n, h, _) in enumerate(BLADES):
        cost = {t: has[t] / 9e5 + sum(out[j] == t for j in _near[i] if j in out) for t in W.TEAMS}
        out[i] = min(cost, key=cost.get)
        has[out[i]] += EDGE ** 2 - h * h
    return out


def build(w):
    team = paint()
    w.part = "door"
    for i, (n, h, _) in enumerate(BLADES):
        for c, r in DOORS[i]:
            w.ring(c, n, r + 8, 16, 18, int(math.tau * r / 38), W.BLUE)
    w.part = "seam"                                            # where two blades cross
    for i, (n, h, _) in enumerate(BLADES):
        for j in range(i + 1, 13):
            m, k, _ = BLADES[j]
            go = W.unit(np.cross(n, m))
            at = np.linalg.solve(np.array([n, m, go]), np.array([h, k, 0.0]))
            for s in np.arange(-EDGE, EDGE, 50.0):
                p = at + go * s
                if on(i, p, 8)[0] and on(j, p, 8)[0]:
                    w.add(p, W.frame(go, W.unit(n + m)), (17, 17, 44), W.BLUE)
    w.part = "rim"
    for i, (n, h, _) in enumerate(BLADES):
        u, v = W.tangent_pair(n)
        R = math.sqrt(min(EDGE + 6, 1142) ** 2 - h * h)      # a rim past 1144 would not fit inside the wall of the world
        many = int(math.tau * R / 68)
        for a in np.arange(many) * math.tau / many:
            o = u * math.cos(a) + v * math.sin(a)
            p = n * h + o * R
            if on(i, p, 14)[0]:
                w.plate(p, o, np.cross(n, o), (14, 14, 60), W.BLUE)
    w.part = "blade"
    P_, N_ = [], []
    for i, (n, h, _) in enumerate(BLADES):
        u, v = W.tangent_pair(n)
        many = int(EDGE / PITCH) + 1
        for a in range(-many, many + 1):
            for b in range(-many, many + 1):
                p = n * h + u * (a * PITCH + (b % 2) * PITCH / 2) + v * b * PITCH
                if not on(i, p, -22)[0]:
                    continue
                size = 1.0
                gap = min([abs(p @ m - k) / math.sqrt(1 - (n @ m) ** 2) for j, (m, k, _) in enumerate(BLADES) if j != i and on(j, p, 20)[0]] + [99])
                if gap < 20:
                    continue
                if gap < 42:
                    size = (gap - 9) / 33 if gap < 40 else 0.95
                d = min([abs(np.linalg.norm(p - c) - r) if np.linalg.norm(p - c) > r else 0 for c, r in DOORS[i]] + [99])
                if d < 24:
                    continue
                if d < 52:
                    size = min(size, (d - 6) / 46 + 0.1)
                size = min(0.92, size)
                if w.plate(p, n, u, (PITCH * size, 7, PITCH * size), team[i]):
                    P_.append(p), N_.append(n)
    P_, N_ = np.array(P_), np.array(N_)
    w.part = "frost"                                           # finer blades that grew across the corners, like shelves
    rng = w.rng
    for i, (n, h, _) in enumerate(BLADES):
        for j in range(i + 1, 13):
            m, k, _ = BLADES[j]
            go = W.unit(np.cross(n, m))
            at = np.linalg.solve(np.array([n, m, go]), np.array([h, k, 0.0]))
            for s in np.arange(-EDGE + 25, EDGE, 100.0):
                p = at + go * (s + 20 * math.sin(s + i))
                if not (on(i, p, -70)[0] and on(j, p, -70)[0]):
                    continue
                q = int(rng.integers(4))
                e = W.unit((n - m * (n @ m)) * (1 if q % 2 else -1) + (m - n * (n @ m)) * (1 if q > 1 else -1))
                size = 26 + 22 * rng.random()
                w.plate(p + e * (size * 0.5 + 14), go, e, (size, 5, size), W.BLUE)
                w.sow(p + e * 26, e, (W.CLIMB, W.LEDGE)[(i + j) % 2])
    order = rng.permutation(len(P_))
    for k, a in enumerate(Q.spaced(P_[order], 190, 110)):
        i = order[a]
        s = 1 if k % 2 else -1
        w.sow(P_[i] + N_[i] * s * 5, N_[i] * s, (W.BED, W.WATER)[(k // 2) % 2])


def eye(at, to, fov=84):
    return {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}


_i = max(DOORS, key=lambda i: max([r for _, r in DOORS[i]] + [0]) - BLADES[i][1] / 40)
_c, _r = DOORS[_i][0]
_n = BLADES[_i][0]
_t = W.tangent_pair(_n)[0]
SHOTS = {
    "whole": {"azimuth": 127, "elevation": 44, "radius": 1010, "distance": 1.04, "centreOrigin": True, "fov": 48},
    "door": eye(_c - _n * 190 + _t * 70, _c + _n * 200, 88),
    "corner": eye(_c + _n * 130 + _t * 40, _c + _n * 160 + _t * 700 - W.unit(_c) * 200, 92),
    "rim": eye(W.unit(_c) * 1330 + _t * 420, W.unit(_c) * 650, 74),
}
PARTS = {"nucleus": "DesertRose", "membrane": "Ammonites", "cytoplasm": ("Splinter", "even"), "sky": "Shallows"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 9, "cap": 12, "sites": W.CLIMB, "scale": 1.6},
    {"species": "CaveFlower", "element": "Space", "count": 9, "cap": 12, "sites": W.LEDGE, "scale": 1.7},
    {"species": "MapLichen", "element": "Charge", "count": 10, "cap": 14, "sites": W.BED, "scale": 1.8},
    {"species": "GlowThreads", "element": "Mass", "count": 10, "cap": 14, "sites": W.WATER, "scale": 1.6},
    {"species": "Rosette", "element": "Charge", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.9},
    {"species": "StarMoss", "element": "Time", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 1.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Glasscud", "Charge"), ("Wisp", "Time"), ("Copepod", "Mass"), ("Spore", "Mass"), ("Harvestman", "Charge"), ("Shark", "Charge"))]
HIVES = []
