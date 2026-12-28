"""One bleeding tooth fungus, a fat white cushion that is oozing red beads at every pore, with the core as the biggest bead of all.

It is only jam. Nobody has checked.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "bleedingtooth"
SEED = 3259
NAME = "It Is Probably Jam"
DESCRIPTION = "Somebody has left a bun out in a pine wood. It is a very nice bun, it is white, it is soft, it is about so big, and it has jam coming out of it. It is coming out all over the top in beads, bright red, very shiny, one to every hole. And you think, how kind. And you get down on your knees in the needles. And you see that it has teeth. They are underneath, hundreds of them, pointing down, it is sort of standing on them. Well, you think, I shall not have any after all. In one book it is called strawberries and cream, and in the other book it is called the bleeding tooth, and I should say it depends which side you came from. It is quite harmless. It tastes terribly of pepper. Somebody checked, once, and wrote it down with a rather shaky hand. Fly over the top between the beads, round the big one, off the edge, and home underneath, through the teeth."
ORIGIN = {
    "maker": "a pine root, a very wet week, and more sap than it knew what to do with",
    "today": "a flora keeps its Etherion in its heart until something comes and takes it",
    "needs": "a flora that sweats out what it cannot hold, in beads, for anybody passing",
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


def build(w):
    leaf_, jam, bun = W.TEAMS
    ok = lambda p: 446 < np.linalg.norm(p) < 1104 and clear(p, 190)
    mid = lambda B, i: (B[i] + B[i + 1]) / 2
    ax = W.unit(U + 0.42 * G)                                   # tipped, to show the top
    x = W.unit(G - ax * (G @ ax)); y = np.cross(ax, x)
    lump = lambda a, r: 46 * math.sin(3 * a + 0.7) + 34 * math.sin(5 * a - 1.9 + r / 160) + 22 * math.cos(8 * a + r / 90)
    def top(a, v):                                              # out of the dip the big bead sits in, over, and down to the edge
        r = 470 + 470 * v + lump(a, 0) * v
        h = -190 + 250 * math.sin(math.pi * min(1, 0.10 + 0.80 * v)) ** 0.8 + 0.5 * lump(2 * a, r) * math.sin(math.pi * v) - 160 * v ** 4
        return (x * math.cos(a) + y * math.sin(a)) * r + ax * h
    A, V = np.linspace(0, math.tau, 61), np.linspace(0, 1, 13)
    pores = []
    for i in range(3, 60, 5):
        for j in (2, 5, 8):
            pores.append(((i + (2 if j == 5 else 0)) % 60, j + (i // 5) % 2))
    hole = {(i, j) for i, j in pores}
    w.part = "great bun"
    T.sheet(w, top, A, V, bun, thick=6, skip=lambda i, j: (i, j) in hole or not ok(top(mid(A, i), mid(V, j))))
    w.part = "great rim"                                        # a paler edge where it is still growing
    run = [top(a, 1.0) + ax * 10 + W.unit(top(a, 1.0)) * 40 for a in np.linspace(0, math.tau, 90)]
    run = [p for p in W.resample(run, 48) if ok(p)]
    for p in run:
        w.plate(p, W.unit(p), W.unit(np.cross(ax, p)), (58, 18, 44), leaf_)
    w.part = "great beads"                                      # one to every hole
    for k, (i, j) in enumerate(pores):
        a, v = mid(A, i), mid(V, j)
        c = top(a, v)
        e = 0.01
        nrm = W.unit(np.cross(top(a + e, v) - c, top(a, v + e) - c))
        nrm = nrm if nrm @ ax > 0 else -nrm
        r = 42 + 22 * abs(math.sin(2.3 * k))
        if ok(c + nrm * 2 * r):
            T.turned(w, c - nrm * r * 0.2, nrm, lambda v, r=r: (r * math.sin(math.pi * (0.10 + 0.84 * v)) ** 0.8, 2.2 * r * v), 9, 6, jam, thick=16)
        if k % 4 == 1 and v > 0.5:                              # and some of it is running
            run = [top(a, z) + nrm * 32 for z in np.linspace(v + 0.06, 1.0, 5)]
            run = [p for p in W.resample(run, 34) if ok(p)]
            if len(run) > 1:
                w.rod(run, 28, 18, 32, jam, normal=nrm)
    w.part = "great teeth"                                      # hundreds, pointing down
    for i in range(330):
        a, r = i * W.GOLDEN, 480 + 440 * math.sqrt((i + 0.5) / 330)
        p = (x * math.cos(a) + y * math.sin(a)) * r + ax * (-250 - 40 * math.sin(3 * a))
        L = 190 + 90 * math.sin(1.7 * i) - 0.14 * (r - 480)
        d = W.unit(-U * 0.8 - ax * 0.4)
        if ok(p) and ok(p + d * L):
            w.plate(p + d * L * 0.30, x, d, (25, 22, L * 0.58), bun)
            w.plate(p + d * L * 0.80, x, d, (15, 13, L * 0.38), bun)
    w.part = "foot"
    T.stem(w, [p for p in W.resample([-ax * 480, -U * 720, -U * 900 - G * 40], 33) if ok(p)], lambda t: 210 + 70 * t, 19, 32, bun, thick=7)
    w.part = "others"                                           # the rest of the batch
    for q, (s, g, k) in enumerate(((-800, 330, 0.24), (820, 300, 0.22), (-860, -260, 0.28), (870, -240, 0.27), (-420, -840, 0.3), (430, -850, 0.27), (-330, 800, 0.15), (380, 780, 0.17))):
        lo = land(s, g)
        c = P(s, lo + 330 * k + 150, g)
        if not clear(c, 320) or np.linalg.norm(c) > 1060:
            continue
        w.part = "others"
        aa, vv = np.linspace(0, math.tau, 13), np.linspace(0, 1, 6)
        g_ = lambda a, v, c=c, k=k: c + (S * math.cos(a) + G * math.sin(a)) * (60 + 760 * v) * k * (1 + 0.1 * math.sin(3 * a)) + U * k * (330 * math.cos(math.pi / 2 * v * 0.96) + 60 * math.sin(4 * a) * v)
        T.sheet(w, g_, aa, vv, bun, thick=6, skip=lambda i, j, g_=g_: np.linalg.norm(g_(aa[i], vv[j + 1])) > 1104)
        w.part = "others beads"
        for j in range(9):
            a, v = j * W.GOLDEN, 0.25 + 0.6 * ((j * 0.7549) % 1)
            p = g_(a, v) + U * 34
            if np.linalg.norm(p) < 1090:
                w.plate(p, U, T.round_about(U, a), (34, 38, 34), jam)
    w.part = "pine needles"                                     # in pairs, as they fall
    for i in range(230):
        a, r = i * W.GOLDEN + 0.2, 1000 * math.sqrt((i + 0.5) / 230)
        s, g = r * math.cos(a), r * math.sin(a)
        p = P(s, land(s, g) + 46, g)
        if np.linalg.norm(p) < 1110 and clear(p, 210):
            d = T.round_about(U, 2.7 * i)
            for z in (-1, 1):
                e = W.unit(d + z * 0.12 * np.cross(U, d) + 0.05 * U)
                w.plate(p + e * 70 + z * 12 * np.cross(U, d), U, e, (11, 10, 130), leaf_)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, leaf_, leaf_, q, n=16, L=185)
    first(w, "great beads")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, 330, 1060).tolist(), "target": P(0, -30, 0).tolist(), "fov": 122},
    "side": {"pos": P(900, 120, 650).tolist(), "target": P(0, -60, 0).tolist(), "fov": 120},
    "above": {"pos": P(-480, 820, 580).tolist(), "target": P(0, -30, 0).tolist(), "fov": 120},
    "low": {"pos": P(-320, -480, 950).tolist(), "target": P(0, -60, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Sundae", "membrane": "Toadstools", "cytoplasm": ("Drop", "even"), "sky": "Justacheckup"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Spruce", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ant", "Time"), ("Ant", "Mass"), ("Beetle", "Space"), ("Wisp", "Charge"), ("Tarsier", "Space"), ("Cassida", "Mass"))]
HIVES = []
