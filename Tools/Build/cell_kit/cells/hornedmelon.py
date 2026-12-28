"""One horned melon with its top cut off, a shell of blunt horns, and inside it row on row of glass sacs with a seed in each and the core where the spoon would go.

It looks like that on purpose.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "hornedmelon"
SEED = 2957
NAME = "Nobody Has Ever Bought Two"
DESCRIPTION = "It sits in the greengrocer's between the lemons and the limes, and it is orange, and it has horns. Everybody picks it up. Everybody says what on earth is that, and gets pricked, and puts it down, and there is a small card that says exotic. And once a year somebody takes one home and puts it on the side and looks at it for nine days. Then they cut the top off. And it is bright green in there, it is like the inside of a lamp, hundreds of little glass bags each with a pip in it, and it is so beautiful that nobody speaks. And then they taste it, and it is a bit like cucumber. Fly in over the cut edge, between the green, round the core. Mind the horns."
ORIGIN = {
    "maker": "a hot dry country, a long memory for antelope, and a small card that says exotic",
    "today": "a flora is eaten from the outside in",
    "needs": "a flora with a shell that hurts and a middle that feeds, so that only what finds the opening gets any",
}
U = W.unit(np.array([-0.05, 0.99, -0.02]))
G = W.unit(np.array([0.7, 0.05, 0.71]) - U * (np.array([0.7, 0.05, 0.71]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 930.0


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


def horn(w, p, o, k, dom, big):
    if big:
        y = T.round_about(o, 0.3)
        T.turned(w, p - o * 6, o, lambda v: (52 * (1 - v) ** 0.8 + 11, 118 * v), 6, 3, dom, thick=13)
    else:
        w.plate(p + o * 30 * k / 0.15, o, T.round_about(o, 0.3), (15, 56, 15), dom)


def melon(w, c, k, ax, x, skin, rind, big=True, cut=0.60):
    """The shell standing along `ax`, sliced across at `cut` of its height when it is the great one."""
    y = np.cross(ax, x)
    ok = (lambda p: 444 < np.linalg.norm(p) < 1108 and clear(p, 190)) if big else (lambda p: np.linalg.norm(p) < 1108)
    prof = lambda v: (690 * math.sin(math.pi * (0.02 + 0.96 * v)) ** 0.62, -800 + 1600 * v)
    na, nv = (44, 34) if big else (8, 7)
    top = cut if big else 1.0
    A, V = np.linspace(0, math.tau, na + 1), np.linspace(0, top, int(nv * top) + 1)
    def f(a, v, more=1.0):
        r, h = prof(v)
        return c + ((x * math.cos(a) + y * math.sin(a)) * r + ax * h) * k * more
    part = w.part
    w.part = part + " shell"
    T.sheet(w, f, A, V, skin, thick=16 if big else 12, skip=lambda i, j: not ok(f((A[i] + A[i + 1]) / 2, (V[j] + V[j + 1]) / 2)))
    if big:
        w.part = part + " lining"
        T.sheet(w, lambda a, v: f(a, v, 0.93), A[::2], V, rind, thick=12, skip=lambda i, j: not ok(f((A[::2][i] + A[::2][i + 1]) / 2, (V[j] + V[j + 1]) / 2, 0.93)))
    w.part = part + " horns"
    nj = 7 if big else 4
    for j in range(nj):
        v = top * (j + 0.6) / nj
        r = prof(v)[0]
        m = max(4, int(math.tau * r / (330 if big else 700)))
        for i in range(m):
            a = math.tau * (i + 0.5 * (j % 2)) / m
            p, q_ = f(a, v), f(a, min(v + 0.02, 0.98))
            o = W.unit(np.cross(np.cross(ax, x * math.cos(a) + y * math.sin(a)), q_ - p))
            o = o if o @ (p - c) > 0 else -o
            if ok(p) and np.linalg.norm(p + o * 125 * (k if not big else 1)) < 1106:
                horn(w, p + o * (15 if big else 8), o, k, skin if big else rind, big)
    w.part = part
    return f


def build(w):
    leaf_, rind, skin = W.TEAMS
    ax = W.unit(G * 0.66 + U * 0.74 - S * 0.14)
    x = W.unit(S - ax * (S @ ax)); y = np.cross(ax, x)
    w.part = "great"
    f = melon(w, U * 0, 1.0, ax, x, skin, rind)
    w.part = "rim"                                              # the cut, wide and pale
    na = 52
    A = np.linspace(0, math.tau, na + 1)
    T.sheet(w, lambda a, v: f(a, 0.60, 0.91 + 0.14 * v) + ax * 18, A, np.linspace(0, 1, 3), rind, thick=14, skip=lambda i, j: not clear(f(A[i], 0.6), 190))
    w.part = "sacs"                                             # glass bags in double rows, a pip in each
    for q in range(6):
        a0 = math.tau * (q + 0.5) / 6
        for z in (-1, 1):
            for j in range(5):
                a = a0 + z * 0.25 + 0.05 * (j % 2)
                v = 0.17 + 0.102 * j
                p = f(a, v, 0.79)
                if np.linalg.norm(p) < 500 or not clear(p, 220):
                    p = W.unit(p) * 512
                d = W.unit(-p + ax * 330)
                T.turned(w, p - d * 40, d, lambda t: (58 * math.sin(math.pi * (0.10 + 0.84 * t)) ** 0.7, 104 * t), 8, 5, leaf_, thick=11, skip=lambda i, m: i % 4 == 0 and 0 < m < 4)
    w.part = "walls"                                            # between one double row and the next
    for q in range(6):
        a = math.tau * q / 6
        T.sheet(w, lambda v, m: f(a, v, m), np.linspace(0.16, 0.585, 13), np.linspace(0.72, 0.90, 4), rind, thick=12,
                skip=lambda i, j: not 452 < np.linalg.norm(f(a, 0.16 + 0.0354 * (i + 0.5), 0.72 + 0.06 * (j + 0.5))) or not clear(f(a, 0.4), 220))
    w.part = "pips"
    for q in range(6):                                          # some have come out on the rim
        a = math.tau * q / 6 + 0.2
        for m in range(3):
            p = f(a + 0.11 * m, 0.60, 0.94) + ax * (46 + 10 * (m % 2))
            if clear(p, 220):
                w.plate(p, ax, W.unit(x * math.cos(a) + y * math.sin(a) + 0.5 * m * x), (26, 16, 62), leaf_)
    w.part = "lid"                                              # laid by, horns up
    lc = P(-560, 640, -250)
    la = W.unit(U * 0.7 - S * 0.65 + G * 0.35)
    lx = T.round_about(la, 0.4); ly = np.cross(la, lx)
    g = lambda a, v: lc + (lx * math.cos(a) + ly * math.sin(a)) * 300 * math.sin(math.pi / 2 * v) + la * 190 * math.cos(math.pi / 2 * v)
    B, Vv = np.linspace(0, math.tau, 25), np.linspace(0.08, 1, 8)
    fine = lambda p: 520 < np.linalg.norm(p) < 1106
    T.sheet(w, g, B, Vv, skin, thick=14, skip=lambda i, j: not fine(g((B[i] + B[i + 1]) / 2, (Vv[j] + Vv[j + 1]) / 2)))
    for i in range(9):
        p = g(math.tau * i / 9, 0.72 if i % 2 else 0.42)
        o = W.unit(p - lc + la * 60)
        if fine(p + o * 125):
            horn(w, p + o * 14, o, 1, skin, True)
    w.part = "others"                                           # on the vine, being left alone
    for q, (s, u, g_) in enumerate(((-620, -330, 560), (610, -300, 580), (-900, -120, 60), (900, 60, 0), (600, 560, -420), (-640, -420, -560), (640, -430, -520), (120, -560, 760), (380, 780, -300))):
        c = P(s, u, g_)
        if not clear(c, 290) or not 680 < np.linalg.norm(c) < 980:
            continue
        a2 = W.unit(U + 0.5 * S * math.sin(2 * q) + 0.4 * G * math.cos(q))
        melon(w, c, 0.15, a2, T.round_about(a2, q), skin, skin, big=False)
        w.rod([c + a2 * 128, c + a2 * 170 + S * 14, c + a2 * 205 + S * 52], 14, 12, 40, leaf_)
    w.part = "vine"
    for z in range(3):
        pts = []
        for i in range(56):
            a = 2.1 * z + 0.075 * i
            pts.append(S * 870 * math.cos(a) + G * 870 * math.sin(a) + U * (-420 + 290 * z + 90 * math.sin(3 * a + z)))
        run = []
        for p in list(W.resample(pts, 36)) + [None]:
            if p is not None and 660 < np.linalg.norm(p) < 1060 and clear(p, 290) and np.linalg.norm(p - lc) > 390 and not (p @ G > 60 and p @ U < 0):
                run.append(p)
                continue
            if len(run) > 5:
                w.rod(run, 19, 17, 35, leaf_)
                for i in range(1, len(run) - 1, 4):
                    t_ = W.unit(run[i + 1] - run[i - 1])
                    o = W.unit(np.cross(t_, U)) * (1 if i % 8 == 1 else -1)
                    e = W.unit(o + 0.5 * U)
                    for m in (-0.7, 0, 0.7):                    # a leaf in three points
                        e2 = W.unit(e + m * t_)
                        if np.linalg.norm(run[i] + e2 * 150) < 1104:
                            T.leaf(w, run[i] + e2 * 22, e2, W.unit(U - 0.4 * o), 130 - 30 * abs(m), 74, leaf_, fold=0.14, thick=11)
            run = []
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, rind, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 960 or p @ G > 200):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, 350, 1050).tolist(), "target": P(0, 0, 0).tolist(), "fov": 122},
    "side": {"pos": P(970, 60, 560).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-90, 1060, 330).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "low": {"pos": P(-420, -330, 980).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Exactchange", "cytoplasm": ("Minnow", "layers"), "sky": "Notseenyou"}
FLORA = [
    {"species": "Haircap", "element": "Charge", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Ant", "Space"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Time"), ("Ant", "Charge"))]
HIVES = []
