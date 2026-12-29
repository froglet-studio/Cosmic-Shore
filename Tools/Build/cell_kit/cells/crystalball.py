"""A crystal ball on three claws, left on its shawl in a wood. A ball of glass shows whatever is behind it, upside down.

So it has always told the truth: you will meet a tall dark wood.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

from cells.stavechurch import fir

KEY = "crystalball"
SEED = 1787
NAME = "A Tall Dark Wood"
DESCRIPTION = "She set it on its three claws, looked into it for a long while, and said that you would meet a tall dark wood. People asked for their money back. Look into it now. The whole wood is in there, hanging from its roots, just as glass always has it. Fly in where the glass has gone, round the core among the tops of the little trees, and out between two claws."
ORIGIN = {
    "maker": "a glassblower, for somebody who knew what people wanted to hear",
    "today": "the membrane of a cell keeps the outside out",
    "needs": "a dead flora of glass that grows a small copy of the cell it stands in, the wrong way up",
}
U = W.unit(np.array([-0.05, 0.99, 0.12]))
G = W.unit(np.array([0.66, 0.05, 0.75]) - U * (np.array([0.66, 0.05, 0.75]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 900.0


def land(s, g):
    r = math.hypot(s, g)
    return -min(DEEP + 14 * math.sin(s / 105) * math.cos(g / 95), math.sqrt(max(1.0, 1135 ** 2 - r * r)))


def fern(w, p, up, m, L, dom):
    """A shuttlecock of fronds, each with its pinnae in pairs."""
    for q in range(6):
        h = T.round_about(up, 1.047 * q + m)
        b = [p + up * L * 0.8 * math.sin(1.9 * t) + h * L * t for t in np.linspace(0.05, 1, 6)]
        if max(np.linalg.norm(x) for x in b) > 1140 or min(np.linalg.norm(x) for x in b) < 450:
            continue
        w.rod(b, 11, 11, L * 0.25, dom)
        for k, (x, y) in enumerate(zip(b[1:], b)):
            for z in (-1, 1):
                d = W.unit(np.cross(up, h) * z + W.unit(x - y) * 0.5)
                e = L * 0.21 * (1 - 0.13 * k)
                w.plate(x + d * e, W.unit(np.cross(d, x - y)), d, (L * 0.075, 11, e), dom)


def floor(w, turf, n=560, seed=0.0, skip=0.0):
    for m in range(n):
        a, r = m * W.GOLDEN + seed, 1105 * math.sqrt((m + 0.5) / n)
        s, g = r * math.cos(a), r * math.sin(a)
        if r < skip:
            continue
        up = W.unit(U - P(s, 0, g) / 1140 * (0.9 if r > 780 else 0.1))
        p = P(s, land(s, g), g)
        w.plate(p, up, T.round_about(U, 1.3 * m), (62, 6, 66), turf)
        if m % 50 == 0:
            w.sow(p + up * 14, up, W.BED)


def tree(w, foot, H, girth, bark, leaves, k, low=0.45, n=22, L=230):
    """A broad tree of the wood's edge: a trunk, boughs, and leaves in sprays."""
    lean = T.round_about(U, k * 2.1) * 0.10
    f = lambda t: foot + (U + lean * t) * H * t + T.round_about(U, k) * 18 * math.sin(5 * t)
    path = [p for p in (f(t) for t in np.linspace(0, 1, 13)) if np.linalg.norm(p) < 1120]
    T.stem(w, path, lambda t: girth * (1 - 0.62 * t), 8, 64, bark, thick=15, furrow=0.10)
    m = len(path) - 1
    for q in range(n):
        x = low + (0.99 - low) * q / (n - 1)
        p = path[int(m * x)]
        o = T.round_about(U, q * W.GOLDEN + k)
        d = W.unit(o + U * 0.55)
        e = L * (1.15 - 0.6 * abs(x - 0.72) / 0.3)
        b = [p + d * e * t - U * e * 0.22 * t * t for t in np.linspace(0, 1, 5)]
        if any(not 640 < np.linalg.norm(y) < 1135 or not clear(y, 280) for y in b):
            continue
        w.rod(b, 15, 13, e / 4.2, bark)
        for j, y in enumerate(b[1:]):
            for z in (-1, 1):
                h = W.unit(np.cross(U, o) * z + d * 0.6)
                T.leaf(w, y + h * 12, h, W.unit(U + o * 0.4), 92, 62, leaves, fold=0.3, thick=8)


R = 655.0
at = lambda la, lo, r=R: P(math.cos(la) * math.cos(lo), math.sin(la), math.cos(la) * math.sin(lo)) * r
HOLE = W.unit(P(0.62, 0.42, 0.66))


def build(w):
    leaf_, glass, brass = W.TEAMS
    w.part = "glass"                                            # drawn as fine lines, with a few whole panes
    n, m = 36, 18
    us, vs = np.linspace(-1.36, 1.36, m + 1), np.linspace(0, math.tau, n + 1)
    gone = lambda p: W.unit(p) @ HOLE > 0.885
    for i in range(1, m):
        for j in range(n):
            p = at(us[i], (vs[j] + vs[j + 1]) / 2)
            L = math.tau * R * math.cos(us[i]) / n
            if not gone(p) and L > 24:
                w.plate(p, W.unit(p), W.unit(np.cross(U, p)), (11, 14, L * 0.94), glass)
    for j in range(0, n, 2):
        for i in range(m):
            p = at((us[i] + us[i + 1]) / 2, vs[j])
            if not gone(p) and (abs(us[i]) < 1.0 or j % 4 == 0):
                w.plate(p, W.unit(p), W.unit(np.cross(p, np.cross(U, p))), (11, 14, R * (us[1] - us[0]) * 0.80), glass)
    w.part = "shine"                                            # the window in it, which is always there
    for a0 in (2.45, 5.75):
        for i in range(6):
            for j in range(4):
                p = at(0.30 + 0.115 * i, a0 + (0.15 * j - 0.22) / math.cos(0.30 + 0.115 * i) * 0.9, R + 24)
                if i != 3 and not gone(p):
                    w.plate(p, W.unit(p), W.unit(np.cross(U, p)), (62, 18, 78), glass)
    x, y = W.tangent_pair(HOLE)
    w.part = "break"                                            # the edge where it has gone, and the piece itself
    for k in range(26):
        a = math.tau * k / 26
        d = W.unit(HOLE + (x * math.cos(a) + y * math.sin(a)) * (0.60 + 0.05 * (k % 3)))
        w.plate(d * (R + 22), W.unit(d), W.unit(d - HOLE), (26, 16, 60 + 30 * (k % 3)), glass)
    # the wood, hanging in it by its roots
    w.part = "inside"
    for k, d in enumerate(T.spread(46, 1787, jitter=0.25)):
        d = W.unit(d)
        if d @ U < 0.12 or d @ HOLE > 0.80:
            continue
        h = 118 + 26 * math.sin(2.4 * k)
        T.stem(w, [d * r for r in np.linspace(R - 36, R - 36 - h * 0.45, 3)], lambda t: 9, 4, 30, brass, thick=10)
        for j in range(3):                                      # tiers pointing at the core
            r = R - 66 - (h - 20) * j / 3
            ex, ey = W.tangent_pair(d)
            for q in range(5):
                o = ex * math.cos(math.tau * q / 5 + j) + ey * math.sin(math.tau * q / 5 + j)
                g_ = 50 - 12 * j
                w.plate(d * r + o * g_ * 0.62, W.unit(d + o * 0.8), W.unit(o - d * 0.5 * -1), (g_ * 0.72, 11, g_), leaf_)
    w.part = "turf"                                             # and the ground it hangs from
    for k, d in enumerate(T.spread(150, 88, jitter=0.2)):
        d = W.unit(d)
        if d @ U > 0.16 and d @ HOLE < 0.85:
            w.plate(d * (R - 22), d, T.round_about(d, k), (50, 11, 54), leaf_)
    # the stand
    w.part = "claws"
    for q in range(3):
        a0 = math.tau * q / 3 + 0.12
        o = P(math.cos(a0), 0, math.sin(a0))
        leg = [o * 260 - U * 868, o * 470 - U * 842, o * 690 - U * 690, o * 800 - U * 440, o * 770 - U * 215, o * 716 - U * 60]
        T.stem(w, W.resample(leg, 44), lambda t: 58 - 20 * t, 10, 50, brass, thick=13, furrow=0.12)
        knee = o * 795 - U * 330
        side = np.cross(U, o)
        for z in (-1, 0, 1):                                    # three toes and three nails round the glass
            toe = [W.unit(o * 716 - U * 60 + side * z * 300 * t + U * (330 if z == 0 else 170) * t) * (R + 62 + 34 * math.sin(math.pi * t)) for t in np.linspace(0.06, 1, 7)]
            T.stem(w, toe, lambda t: 32 - 8 * t, 8, 44, brass, thick=12)
            tip = toe[-1]
            d = W.unit(toe[-1] - toe[-2])
            w.rod([tip + d * v - W.unit(tip) * v * v / 300 for v in np.linspace(6, 104, 5)], 26, 22, 30, glass, taper=lambda t: 1 - 0.7 * t)
        T.turned(w, o * 300 - U * 868, W.unit(o - U * 0.1), lambda t: (70 * math.sin(math.pi * (0.2 + 0.6 * t)), 90 * t), 11, 3, brass, thick=14)
    T.turned(w, P(0, -905, 0), U, lambda t: (270 - 60 * t + 26 * math.cos(9 * t), 96 * t), 34, 4, brass, thick=16)
    # her shawl, with its fringe
    w.part = "shawl"
    def shawl(u, v):
        s, g = 640 * u, 640 * v
        r = math.hypot(s, g)
        return P(s, -min(944 + 16 * math.sin(s / 70) * math.cos(g / 84), math.sqrt(max(1, 1092 ** 2 - r * r))), g)
    k_ = 19
    T.sheet(w, shawl, np.linspace(-1, 1, k_ + 1), np.linspace(-1, 1, k_ + 1), lambda i, j: brass if (i % 6 in (2, 3) and j % 6 in (2, 3)) or min(i, j, k_ - 1 - i, k_ - 1 - j) == 1 else glass, thick=12)
    for k in range(34):
        t = -1 + 2 * (k + 0.5) / 34
        for u, v, d in ((t, 1.0, G), (t, -1.0, -G), (1.0, t, S), (-1.0, t, -S)):
            p = shawl(u, v) + d * 44
            if np.linalg.norm(p) < 1168:
                w.plate(p, U, d, (9, 11, 62), brass)
    w.part = "cards"                                            # the three that were turned over
    for k, (s, g, a) in enumerate(((-560, 640, 0.5), (-250, 800, 0.1), (610, 560, -0.6))):
        up = W.unit(U + P(-s, 0, -g) / 2200)
        c = P(s, land(s, g) + 64, g)
        n_ = W.unit(U * 0.8 + P(math.sin(a), 0, math.cos(a)) * 0.8)
        e1 = W.unit(np.cross(n_, P(math.cos(a), 0, -math.sin(a))))
        e2 = np.cross(n_, e1)
        for i in range(4):
            for j in range(3):
                edge = i in (0, 3) or j in (0, 2)
                w.plate(c + e1 * 52 * (i - 1.5) + e2 * 52 * (j - 1), n_, e1, (49, 13, 49), brass if edge else leaf_)
    w.part = "wood"
    for q in range(17):
        a = math.tau * q / 17 + 0.12 * math.sin(3 * q)
        r = 985 - 90 * (q % 3 == 1)
        foot = P(r * math.cos(a), 0, r * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        H = 560 + 150 * math.sin(2 * q)
        if all(clear(foot + U * v, 330) for v in (0, 250, 500)):
            fir(w, foot, H, 150, leaf_, 7, 9, None)
    w.part = "ground"
    floor(w, leaf_, 560, 0.4, 640)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(-330, 210, 1060).tolist(), "target": P(0, -60, 0).tolist(), "fov": 112},
    "break": {"pos": (HOLE * 1080).tolist(), "target": P(0, 0, 0).tolist(), "fov": 108},
    "claw": {"pos": P(960, -330, -380).tolist(), "target": P(0, -90, 0).tolist(), "fov": 110},
    "above": {"pos": P(-520, 900, 330).tolist(), "target": P(0, 0, 0).tolist(), "fov": 108},
}
PARTS = {"nucleus": "Savings", "membrane": "Woodside", "cytoplasm": ("Toasting", "layers"), "sky": "Rightthroughthemiddle"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Wisp", "Time"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Heron", "Mass"))]
HIVES = []
