"""The inside of a lung. Ten windpipes go in at the rim and fork, and fork again, each branch a tunnel held open by pale
rings of gristle, until the last of them end in bunches of round air sacs round the core. Ribs close over it all.
"""
import math

import numpy as np

import land
import quilt as Q
import world as W

KEY = "airways"
SEED = 97
PIPE, SAC, BONE = W.RUBY, W.JADE, W.GOLD                         # each part of the body keeps one colour
NAME = "Airways"
DESCRIPTION = "The inside of a lung. Slip between the ribs and into a windpipe, count the pale rings as they pass, and choose a side at every fork. The tunnels end in bunches of round sacs, each with a door to the next."
ORIGIN = {
    "maker": "grown by one living giant: a tube that forked wherever there was still room to fill",
    "today": "Slime Mould and the coral plants fork as they grow, but only as solid limbs; here the hollow tubes are laid by the world",
    "needs": "a plant that grows hollow, with a ring of prisms for each step, so that a pilot can fly in at the root",
}


def bend(a, b, c, n=14):
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 2 * a + 2 * t * (1 - t) * b + t ** 2 * c


def tree():
    """[(line, first radius, last radius, windpipe, order)] and [(sac, radius, windpipe)]: ten windpipes, twice forked."""
    rng = np.random.default_rng(SEED)
    tubes, sacs = [], []
    for k, d in enumerate(W.fibonacci(10) @ W.frame([.4, .5, .77]).T):
        u, v = W.tangent_pair(d)
        a = rng.uniform(0, math.tau)
        side = u * math.cos(a + 1.6) + v * math.sin(a + 1.6)
        top, fork = d * 1108, d * 930
        tubes.append((bend(top, d * 1010 + side * 34, fork), 112, 98, k, 0))
        for s in (0, 1):
            f = a + math.pi * s
            out = u * math.cos(f) + v * math.sin(f)
            e = W.unit(d + out * 0.42)
            end = e * 752
            tubes.append((bend(fork, W.unit(d + out * 0.26) * 860, end), 84, 74, k, 1))
            for s2 in (0, 1):
                g = f + (math.pi / 2) * (1 if s2 else -1)
                out2 = u * math.cos(g) + v * math.sin(g)
                e2 = W.unit(e + out2 * 0.30 + out * 0.08)
                tubes.append((bend(end, W.unit(e + out2 * 0.20) * 680, e2 * 590), 66, 58, k, 2))
                sacs.append((e2 * 540, 98.0, k))
    for d in W.fibonacci(170):                                 # fill what room is left on the core with more sacs, each touching one
        p = d * (546 + 24 * math.sin(d[0] * 7 + d[1] * 5))
        r = 84.0 + 12 * math.sin(d[2] * 9)
        D = np.array([np.linalg.norm(x - p) - q for x, q, _ in sacs])
        T = min(np.linalg.norm(l - p, axis=1).min() for l, _, _, _, o in tubes)
        if D.min() > r * 0.62 and T > r + 60:
            sacs.append((p, r, sacs[int(D.argmin())][2]))
    return tubes, sacs


TUBES, SACS = tree()
_S, _R = np.array([p for p, _, _ in SACS]), np.array([r for _, r, _ in SACS])


def in_tube(p, skip=-1):
    """How far a point is from the nearest tunnel's wall, negative inside one."""
    best = 9e2
    for m, (l, r, r2, _, _) in enumerate(TUBES):
        if m != skip and np.linalg.norm(l - p, axis=1).min() < 260:
            best = min(best, float(Q.tube(p[None], l, np.linspace(r, r2, len(l)))[0]))
    return best


def in_sac(p, skip=-1):
    D = np.linalg.norm(_S - p, axis=1) - _R
    if skip >= 0:
        D[skip] = 9e2
    return float(D.min())


UP = W.unit(np.array([0.22, 0.95, 0.2]))
_back, _side = W.tangent_pair(UP)


def rib(h, hand, t):
    """A point of one rib: out from the spine, round the flank and down to the breastbone. t = 0..1."""
    a = t * math.pi * 0.95
    lat = h - 0.42 * math.sin(a / 2) ** 2 + 0.10 * math.sin(a)
    flat = math.cos(lat) * (_back * math.cos(a) + hand * _side * math.sin(a))
    return W.unit(flat + UP * math.sin(lat)) * 1128


def build(w):
    mouths = np.array([W.unit(TUBES[k * 7][0][0]) for k in range(10)])
    free = lambda p: (p @ mouths.T).max() < 1146 * math.cos(0.155)
    w.part = "bone"
    for h in np.linspace(-0.72, 1.12, 10):
        for hand in (-1, 1):
            T = np.linspace(0.035, 1, 200)
            L = np.array([rib(h, hand, t) for t in T])
            run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))])
            n = int(run[-1] / 60)
            for k in range(n):
                p, q = (np.array([np.interp(run[-1] * x / n, run, L[:, j]) for j in range(3)]) for x in (k, k + 1))
                c = (p + q) / 2
                if free(c):
                    thick = 0.72 + 0.28 * math.sin(math.pi * (k + 0.5) / n)
                    w.plate(c, W.unit(c), q - p, (62 * thick, 17, 54), W.BLUE if k > n * 0.86 else BONE)
    for a, wide in ((0.0, 74), (math.pi * 0.97, 62)):          # the spine, and the breastbone
        for lat in np.arange(-0.86, 1.2, 0.062):
            shift = 0 if a == 0 else -0.42
            d = W.unit(math.cos(lat + shift) * (_back * math.cos(a) + _side * math.sin(a)) + UP * math.sin(lat + shift))
            if free(d * 1146) and (a == 0 or -0.70 < lat < 1.12):
                w.plate(d * 1124, d, np.cross(d, W.unit(UP - d * (d @ UP))), (54, 26, wide), BONE if a == 0 else W.BLUE)
                if a == 0:
                    w.plate(d * 1088, W.unit(UP - d * (d @ UP)), d, (16, 40, 26), W.BLUE)
    w.part = "tunnel"                                          # a pale ring, a row of panes, a pale ring
    seats = []
    for m, (line, r, r2, k, order) in enumerate(TUBES):
        run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
        rows = max(2, int(round(run[-1] / 62)))
        gap = run[-1] / rows
        at = lambda s: np.array([np.interp(s, run, line[:, j]) for j in range(3)])
        for row in range(rows):
            for kind, s in ((0, row * gap + 7), (1, (row + 0.5) * gap + 7)):
                c = at(min(s, run[-1]))
                go = W.unit(at(min(s + 8, run[-1])) - at(max(s - 8, 0)))
                R = r + (r2 - r) * min(1, s / run[-1])
                u, v = W.tangent_pair(go)
                many = int(round(math.tau * R / (34 if kind == 0 else 50)))
                for q in range(many):
                    f = math.tau * (q + 0.5 * kind) / many
                    o = u * math.cos(f) + v * math.sin(f)
                    p = c + o * (R + (3 if kind == 0 else 0))
                    if in_tube(p, m) < 9 or in_sac(p) < 9:
                        continue
                    if kind == 0:
                        w.plate(p, o, np.cross(go, o), (13, 15, math.tau * R / many * 0.9), W.BLUE)
                    elif w.plate(p, o, go, (math.tau * R / many * 0.9, 6, gap - 20), PIPE):
                        seats.append((p, -o, False))
    w.part = "sac"
    for i, (c, r, _) in enumerate(SACS):
        up = W.unit(c)
        u, v = W.tangent_pair(up)
        rows = int(round(math.pi * r / 47))
        for a in range(rows):
            t = math.pi * (a + 0.5) / rows
            n = max(3, int(round(math.tau * r * math.sin(t) / 47)))
            for b in range(n):
                f = math.tau * (b + 0.5 * (a % 2)) / n
                o = u * math.cos(f) + v * math.sin(f)
                d = up * math.cos(t) + o * math.sin(t)
                p = c + d * r
                if in_tube(p) < 6 or in_sac(p, i) < 5:
                    continue
                if w.plate(p, d, np.cross(up, d), (math.pi * r / rows * 0.9, 6, math.tau * r * math.sin(t) / n * 0.9), SAC):
                    seats.append((p, -d, True))
    w.part = "door"                                            # the pale rim where two sacs open into each other
    for i in range(len(SACS)):
        for j in range(i + 1, len(SACS)):
            d = np.linalg.norm(_S[i] - _S[j])
            if d < _R[i] + _R[j] - 5:
                a = (d * d + _R[i] ** 2 - _R[j] ** 2) / (2 * d)
                h = math.sqrt(max(0, _R[i] ** 2 - a * a))
                if h > 26:
                    ax = (_S[j] - _S[i]) / d
                    w.ring(_S[i] + ax * a, ax, h + 4, 9, 9, max(6, int(math.tau * h / 32)), W.BLUE)
    w.part = "mote"                                            # what was breathed in: dust on its way down each tunnel
    for m, (line, r, r2, k, order) in enumerate(TUBES):
        for j, i in enumerate(range(1, 13, 2)):
            go = W.unit(line[i + 1] - line[i])
            u, v = W.tangent_pair(go)
            f = j * 2.4 + m
            w.plate(line[i] + (u * math.cos(f) + v * math.sin(f)) * r2 * 0.6, u, go, (7, 7, 15), W.BLUE)
    order_ = w.rng.permutation(len(seats))
    P = np.array([p for p, _, _ in seats])
    for k, j in enumerate(Q.spaced(P[order_], 135, 150)):
        p, n, sac = seats[order_[j]]
        w.sow(p + n * 5, n, (W.BED, W.LEDGE)[k % 2] if sac else (W.BASKET, W.CLIMB)[k % 2])
    land.first(w, "door")


def eye(at, to, fov=84):
    return {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 20, "radius": 1010, "distance": 1.04, "centreOrigin": True, "fov": 48},
    "windpipe": eye(TUBES[14][0][1], TUBES[14][0][-1], 92),
    "fork": eye(TUBES[14][0][8], TUBES[15][0][6] * 0.5 + TUBES[18][0][6] * 0.5, 96),
    "sacs": eye(_S[8], _S[int(np.argsort(np.linalg.norm(_S - _S[8], axis=1))[1])], 96),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Bodyworks", "cytoplasm": ("Spore", "streams"), "sky": "Gullet"}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 9, "cap": 12, "sites": W.BASKET, "scale": 1.1},
    {"species": "CaveFlower", "element": "Time", "count": 9, "cap": 12, "sites": W.CLIMB, "scale": 1.3},
    {"species": "Anemone", "element": "Time", "count": 9, "cap": 12, "sites": W.BED, "scale": 1.2},
    {"species": "StarMoss", "element": "Mass", "count": 9, "cap": 12, "sites": W.LEDGE, "scale": 1.4},
    {"species": "GhostBells", "element": "Space", "count": 8, "cap": 10, "sites": W.LEDGE, "scale": 1.0},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Spore", "Mass"), ("Spore", "Charge"), ("Salp", "Time"), ("Copepod", "Space"), ("Wisp", "Time"), ("Nettle", "Mass"))]
HIVES = []
