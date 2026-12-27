"""A vault that never comes down: sixteen piers stand on the core and open upwards into fans of ribs, and every fan leans
on its neighbours. Between the piers there is one long hall with no end; above it hang the bosses where three fans meet.
"""
import math

import numpy as np

import quilt as Q
import world as W

KEY = "vault"
SEED = 61
NAME = "Fan Vault"
DESCRIPTION = "Sixteen pillars open into fans of stone, and each fan holds up the next. Weave between the pillars, climb inside a fan, or slip out through the rose where three of them meet."
ORIGIN = {
    "maker": "living flora: sixteen trees that grew until their crowns touched, and turned to stone standing",
    "today": "a trumpet fungus opens like this on one stem (Trumpets cell); here the world lays them full grown",
    "needs": "crown shyness turned round: a plant whose branches stop and set where they touch a neighbour's",
}
N = 16
RIBS = 18
SPRING, CROWN = 600.0, 1120.0
BASE = 0.098                                                   # half the width of a pier, in radians


def heads():
    P = W.fibonacci(N) @ W.frame([0.35, 0.6, 0.72], [0.8, 0.1, -0.6]).T
    for _ in range(400):                                       # push apart until every fan has the same room
        D = P[:, None] - P[None]
        L = np.linalg.norm(D, axis=2) + np.eye(N)
        P = W.unit(P + 0.02 * (D / L[..., None] ** 3).sum(1))
    return P


HEADS = heads()


def span(t):
    """(depth, half angle) of a fan at t = 0 (springing) .. 1 (crown): a quarter of an ellipse."""
    a = t * math.pi / 2
    return SPRING + (CROWN - SPRING) * np.sin(a), BASE + 0.64 * (1 - np.cos(a))


def point(i, f, t):
    r, q = span(t)
    u, v = W.tangent_pair(HEADS[i])
    return r * (HEADS[i] * math.cos(q) + (u * math.cos(f) + v * math.sin(f)) * math.sin(q))


def mine(i, p, slack=0.0):
    """Is a point on fan i's own side of every neighbour?"""
    d = HEADS @ W.unit(p)
    e = d[i] - np.max(np.delete(d, i))
    return e > slack


def paint():
    out, has = {}, {t: 0 for t in W.TEAMS}
    near = np.argsort(-(HEADS @ HEADS.T), axis=1)[:, 1:6]
    for i in range(N):
        cost = {t: has[t] * 0.45 + sum(out.get(j) == t for j in near[i]) for t in W.TEAMS}
        out[i] = min(cost, key=cost.get)
        has[out[i]] += 1
    return out


TS = np.linspace(0, 1, 200)
_X = np.array([span(t)[0] * np.array([math.cos(span(t)[1]), math.sin(span(t)[1])]) for t in TS])
_RUN = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(_X, axis=0), axis=1))])


def at_length(s):
    return float(np.interp(s, _RUN, TS))


def build(w):
    team = paint()
    LEVELS = np.arange(0, _RUN[-1], 62.0)
    ends = {}
    w.part = "rib"
    for i in range(N):
        for k in range(RIBS):
            f = math.tau * k / RIBS
            for a, s in enumerate(LEVELS[:-1]):
                p, q = point(i, f, at_length(s)), point(i, f, at_length(s + 62))
                c = (p + q) / 2
                if not mine(i, c, 0.012):
                    break
                ends[i, k] = a
                n = W.unit(np.cross(q - p, np.cross(q - p, HEADS[i])))
                w.add(c, W.frame(q - p, n), (9, 20, 55), W.BLUE)
    w.part = "web"                                             # the panels between ribs, each cut to the width it has there
    for i in range(N):
        for k in range(RIBS):
            f = math.tau * (k + 0.5) / RIBS
            for a, s in enumerate(LEVELS[:-1]):
                t = at_length(s + 31)
                r, q = span(t)
                c = point(i, f, t)
                if not mine(i, c, 0.03):
                    break
                wide = math.tau * r * math.sin(q) / RIBS - 14
                go = point(i, f, at_length(s + 55)) - point(i, f, at_length(s + 6))
                side = np.cross(go, HEADS[i]) if np.linalg.norm(np.cross(go, HEADS[i])) > 1 else W.tangent_pair(go)[0]
                n = W.unit(np.cross(side, go))
                if a == 6:                                     # a level band of open tracery
                    w.ring(c, n, min(wide, 48) * 0.36, 6, 7, 6, team[i], face="axis")
                    continue
                w.plate(c, n, go, (wide, 6, 54), team[i])
    w.part = "pier"
    for i in range(N):
        u, v = W.tangent_pair(HEADS[i])
        for b, r in enumerate(np.arange(462, SPRING - 8, 34.0)):
            R = SPRING * math.sin(BASE) * (1.0 if 0 < b else 1.25)
            for k in range(10):
                f = math.tau * (k + 0.5 * (b % 2)) / 10
                o = u * math.cos(f) + v * math.sin(f)
                w.plate(HEADS[i] * r + o * R, o, HEADS[i], (R * 0.56, 9, 30), W.BLUE if b in (0, 4) else team[i])
    w.part = "rose"                                            # where three fans meet
    from itertools import combinations
    roses = []
    for a, b, c in combinations(range(N), 3):
        n = np.cross(HEADS[b] - HEADS[a], HEADS[c] - HEADS[a])
        d = W.unit(n) * (1 if n @ HEADS[a] > 0 else -1)
        if (HEADS @ d).max() < HEADS[a] @ d + 1e-6 and all(np.linalg.norm(d - x) > 0.1 for x, _ in roses):
            roses.append((d, math.acos(min(1, HEADS[a] @ d))))
    for d, away in roses:
        r = CROWN + 14
        for R, many, big in ((34, 9, 12), (74, 13, 14)):
            w.ring(d * (r if R > 40 else r - 26), d, R, big, big, many, W.BLUE)
        u, v = W.tangent_pair(d)
        for k in range(9):
            f = math.tau * k / 9
            o = u * math.cos(f) + v * math.sin(f)
            w.plate(d * (r - 13) + o * 54, d, o, (9, 7, 24), W.BLUE)
    w.part = "ridge"                                           # the line where two fans lean on each other
    for a in range(N):
        for b in range(a + 1, N):
            m = W.unit(HEADS[a] + HEADS[b])
            if (HEADS @ m).max() > HEADS[a] @ m + 1e-6:
                continue
            g = W.unit(np.cross(HEADS[a], HEADS[b]))
            for s in np.arange(-0.6, 0.6, 0.043):
                d = m * math.cos(s) + g * math.sin(s)
                if (HEADS @ d).max() > HEADS[a] @ d + 1e-6 or any(np.linalg.norm(d - x) < 0.088 for x, _ in roses):
                    continue
                q = math.acos(HEADS[a] @ d)
                t = math.acos(np.clip(1 - (q - BASE) / 0.64, -1, 1)) / (math.pi / 2)
                w.plate(d * (float(span(min(1, t))[0]) + 4), d, g * math.cos(s) - m * math.sin(s), (15, 17, 42), W.BLUE)
    w.part = "floor"                                           # paving laid in rings round every pier
    for i in range(N):
        u, v = W.tangent_pair(HEADS[i])
        for ring in range(1, 8):
            q = 0.10 + 0.062 * ring
            many = int(math.tau * 436 * math.sin(q) / 44)
            for k in range(many):
                f = math.tau * (k + 0.5 * (ring % 2)) / many
                o = u * math.cos(f) + v * math.sin(f)
                d = HEADS[i] * math.cos(q) + o * math.sin(q)
                if mine(i, d, 0.012):
                    w.plate(d * 439, d, np.cross(d, o), (24, 6, 38), W.BLUE if ring % 3 else team[i])
    for i in range(N):
        u, v = W.tangent_pair(HEADS[i])
        for k in range(6):
            f = math.tau * (k + 0.3) / 6
            o = u * math.cos(f) + v * math.sin(f)
            w.sow(HEADS[i] * 424 * math.cos(0.3) + o * 424 * math.sin(0.3), W.unit(HEADS[i] * math.cos(0.3) + o * math.sin(0.3)), (W.BED, W.LEDGE)[k % 2])
        for k in range(3):
            f = math.tau * (k * 7 + 0.5) / RIBS
            p = point(i, f, 0.42 + 0.1 * k)
            o = u * math.cos(f) + v * math.sin(f)
            w.sow(p + (o - HEADS[i] * 0.6) * 8, W.unit(o - HEADS[i] * 0.6), W.BASKET)
    for d, _ in roses:
        w.sow(d * (CROWN - 26), -d, W.WATER)


def eye(at, to, fov=84):
    return {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}


_a = 3
_b = int(np.argsort(-(HEADS @ HEADS[_a]))[1])
_m = W.unit(HEADS[_a] + HEADS[_b])
_g = W.unit(np.cross(HEADS[_a], HEADS[_b]))
SHOTS = {
    "whole": {"azimuth": 34, "elevation": 20, "radius": 1010, "distance": 1.04, "centreOrigin": True, "fov": 48},
    "nave": eye(W.unit(_m - 0.35 * _g) * 600, W.unit(_m + 0.5 * _g) * 760, 92),
    "up": eye(W.unit(_m - 0.12 * _g) * 520, W.unit(_m + 0.12 * _g) * 1100, 96),
    "above": eye(HEADS[_a] * 1330 + W.tangent_pair(HEADS[_a])[0] * 330, HEADS[_a] * 800, 74),
}
PARTS = {"nucleus": "Radiolarian", "membrane": "Weathercocks", "cytoplasm": ("Vespers", "layers"), "sky": "Galleries"}
FLORA = [
    {"species": "GlowThreads", "element": "Charge", "count": 12, "cap": 16, "sites": W.WATER, "scale": 1.8},
    {"species": "LanternCap", "element": "Charge", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.6},
    {"species": "CaveFlower", "element": "Mass", "count": 9, "cap": 12, "sites": W.BASKET, "scale": 1.6},
    {"species": "GhostBells", "element": "Charge", "count": 8, "cap": 10, "sites": W.LEDGE, "scale": 1.4},
    {"species": "StarMoss", "element": "Mass", "count": 9, "cap": 12, "sites": W.BED, "scale": 1.7},
    {"species": "Rosette", "element": "Space", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 1.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Flittermouse", "Time"), ("Wisp", "Mass"), ("Spore", "Charge"), ("Copepod", "Time"), ("Glasscud", "Space"), ("Ammon", "Mass"))]
HIVES = []
