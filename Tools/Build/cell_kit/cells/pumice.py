"""A stone that is nearly all bubbles. Each bubble is a room with one colour, and where two bubbles touched the wall between
them burst and left a round window with a pale rim. The outermost are broken open.
"""
import math

import numpy as np

import quilt as Q
import room
import world as W

KEY = "pumice"
SEED = 23
NAME = "Pumice"
DESCRIPTION = "A stone that is nearly all bubbles. Every bubble is a room, every window is a place where two of them touched and burst. Thread them from the broken rim to the core and out again."
ORIGIN = {
    "maker": "blown, not built: gas swelled in the melt, neighbour pressed on neighbour until the walls gave way, and then it all set",
    "today": "nothing in the game swells; the world lays the walls as they set",
    "needs": "a growth that swells from its crystal as a sphere, and a rule for the wall where two of them meet",
}
PANE = 72.0


def bubbles():
    """[(centre, radius)]: big ones first, then smaller ones wherever there is still room, each pressed a little into its neighbours."""
    rng = np.random.default_rng(SEED)
    C, R = np.zeros((0, 3)), np.zeros(0)
    for size, tries in ((315, 4000), (265, 5000), (215, 6000), (170, 9000), (150, 9000)):
        for _ in range(tries):
            p = W.unit(rng.normal(size=3)) * rng.uniform(400 + size * 0.62, 1110)
            if not len(C):
                C, R = p[None], np.array([size], float)
                continue
            if (np.linalg.norm(C - p, axis=1) > 0.90 * (R + size)).all():
                C, R = np.vstack([C, p]), np.append(R, size)
    for _ in range(60):                                        # swell each until it presses into its three nearest
        for i in range(len(C)):
            gap = np.sort(np.linalg.norm(C - C[i], axis=1) - R - R[i])[1:5].mean()
            R[i] = np.clip(R[i] + 0.2 * (gap + 0.13 * R[i]), 110, 335)
    return C, R


_C, _R = bubbles()


def foam(P):
    """Negative inside a bubble."""
    return (np.linalg.norm(np.asarray(P)[:, None] - _C[None], axis=2) - _R).min(1)


def windows():
    """[(i, j, centre, axis, radius)] of the round holes between bubbles."""
    out = []
    for i in range(len(_C)):
        for j in range(i + 1, len(_C)):
            d = np.linalg.norm(_C[i] - _C[j])
            if d < _R[i] + _R[j] - 6:
                a = (d * d + _R[i] ** 2 - _R[j] ** 2) / (2 * d)
                h = _R[i] ** 2 - a * a
                if h > 34 ** 2:
                    ax = (_C[j] - _C[i]) / d
                    out.append((i, j, _C[i] + ax * a, ax, math.sqrt(h)))
    return out


def paint():
    """A colour for each bubble: unlike its neighbours where it can be, and the three evenly shared by wall."""
    near = {i: set() for i in range(len(_C))}
    for i, j, *_ in windows():
        near[i].add(j)
        near[j].add(i)
    has, out = {t: 0.0 for t in W.TEAMS}, {}
    for i in np.argsort(-_R):
        cost = {t: has[t] / 4e5 + 2.5 * sum(out.get(j) == t for j in near[i]) for t in W.TEAMS}
        out[i] = min(cost, key=cost.get)
        has[out[i]] += _R[i] ** 2
    return out


def build(w):
    team = paint()
    w.part = "rim"
    W_ = windows()
    for i, j, c, ax, h in W_:
        w.ring(c, ax, h + 9, 15, 13, max(8, int(math.tau * h / 45)), W.BLUE, face="out")
    w.part = "break"
    Q.lip(w, foam, 1150, 15, 15, 48)
    H = np.array([h for *_, h in W_])
    M = np.array([c for _, _, c, _, _ in W_])
    w.part = "wall"                                            # level rows round each room, open where a window is
    P, N, owner = [], [], []
    for i, (c, r) in enumerate(zip(_C, _R)):
        up = W.unit(c + 0.35 * r * W.unit(w.rng.normal(size=3)))
        u, v = W.tangent_pair(up)
        rows = int(round(math.pi * r / PANE))
        for a in range(rows):
            t = math.pi * (a + 0.5) / rows
            n = max(3, int(round(math.tau * r * math.sin(t) / PANE)))
            wide = math.tau * r * math.sin(t) / n
            for b in range(n):
                f = math.tau * (b + 0.5 * (a % 2)) / n
                side = u * math.cos(f) + v * math.sin(f)
                d = up * math.cos(t) + side * math.sin(t)
                p = c + d * r
                if not 432 < np.linalg.norm(p) < 1160:
                    continue
                near = np.linalg.norm(_C - p, axis=1) - _R
                near[i] = 1e3
                if near.min() < 4:                             # inside a neighbour: this is a window
                    continue
                if any(np.linalg.norm(p - M[k]) < H[k] + 34 for k in range(len(W_)) if i in W_[k][:2]):
                    s = 0.62                                   # small panes run up to the rim
                else:
                    s = 0.9
                w.plate(p, d, np.cross(up, d), (PANE * s, 7, wide * s), team[i])
                P.append(p), N.append(d), owner.append(i)
    P, N, owner = np.array(P), np.array(N), np.array(owner)
    w.part = "crystal"                                         # what grew in the bubbles after: a spray of needles on one side of each
    for i, (c, r) in enumerate(zip(_C, _R)):
        mine = np.where(owner == i)[0]
        if len(mine) < 14:
            continue
        pick = w.rng.permutation(mine)[:200]
        for k in np.array(pick)[Q.spaced(P[pick], 1.1 * r, 1)]:
            u, v = W.tangent_pair(N[k])
            for s in range(9):
                a, lean = s * W.GOLDEN, 0.20 * math.sqrt(s)
                d = W.unit(-N[k] + (u * math.cos(a) + v * math.sin(a)) * lean)
                L = (54 - 4 * s) * (0.7 + r / 700)
                w.add(P[k] - N[k] * 7 + d * (L / 2 + 8 + 14 * lean) + (u * math.cos(a) + v * math.sin(a)) * lean * 22, W.frame(d, u), (7, 7, L), W.BLUE)
    order = w.rng.permutation(len(P))
    for k, j in enumerate(Q.spaced(P[order], 165, 150)):
        i = order[j]
        up = -N[i]
        kind = W.WATER if up @ W.unit(P[i]) < -0.5 else W.BED if up @ W.unit(P[i]) > 0.35 else (W.LEDGE, W.BASKET)[k % 2]
        w.sow(P[i] + up * 5, up, kind)
    room.open_starts(w)                                        # the walls go all the way round: leave windows for the start


def eye(at, to, fov=84):
    return {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}


_B = sorted((x for x in windows() if 650 < np.linalg.norm(x[2]) < 1000), key=lambda x: -x[4])
_i, _j, _c, _a, _h = _B[0]
_k = max((x for x in windows() if _j in x[:2] and _i not in x[:2]), key=lambda x: x[4])
_o = int(np.argmax([np.linalg.norm(c) + 0.3 * r for c, r in zip(_C, _R)]))
SHOTS = {
    "whole": {"azimuth": -114, "elevation": 35, "radius": 1010, "distance": 1.04, "centreOrigin": True, "fov": 48},
    "room": eye(_C[_i] - _a * _R[_i] * 0.8, _c, 88),
    "through": eye(_c - _a * 10, _k[2], 92),
    "break": eye(W.unit(_C[_o]) * 1330 + W.tangent_pair(_C[_o])[0] * 90, _C[_o], 74),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Flames", "cytoplasm": ("Grain", "globes"), "sky": "Divers"}
FLORA = [
    {"species": "CaveFlower", "element": "Mass", "count": 9, "cap": 12, "sites": W.LEDGE, "scale": 2.0},
    {"species": "GlowThreads", "element": "Charge", "count": 11, "cap": 14, "sites": W.WATER, "scale": 1.7},
    {"species": "Rosette", "element": "Mass", "count": 9, "cap": 12, "sites": W.BED, "scale": 2.0},
    {"species": "StarMoss", "element": "Charge", "count": 9, "cap": 12, "sites": W.BED, "scale": 2.2},
    {"species": "GhostBells", "element": "Space", "count": 8, "cap": 10, "sites": W.BASKET, "scale": 1.6},
    {"species": "MapLichen", "element": "Space", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 1.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Copepod", "Mass"), ("Wisp", "Time"), ("Ammon", "Time"), ("Salp", "Charge"), ("Spore", "Space"), ("Shark", "Time"))]
HIVES = []
