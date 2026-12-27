"""A silver thimble on its side in the moss, with the core in it, and a needle standing by with the thread still through.

Something here was being mended, in long green stitches, and is not quite finished.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "thimble"
SEED = 2137
NAME = "Nearly Mended"
DESCRIPTION = "The ground had a tear in it, over by the big trees, and somebody very small or very large came out with a needle and sat down to see to it. Fly in at the open end of the thimble, round the core, and out where it has been worn through at the tip, then follow the thread. It goes up through the eye, over and down, and in and out of the moss. There are four more stitches to do. The needle has been left where it can be found."
ORIGIN = {
    "maker": "a silversmith, for a thumb",
    "today": "a hole in a cell stays a hole",
    "needs": "a dead flora that draws the two sides of a gap together, a stitch for each pilot who flies the thread",
}
U = W.unit(np.array([0.03, 0.99, 0.06]))
G = W.unit(np.array([0.71, 0.03, -0.7]) - U * (np.array([0.71, 0.03, -0.7]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 880.0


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
    leaf_, thread, silver = W.TEAMS
    D = W.unit(P(-0.72, 0.16, -0.68))                           # from the open end to the tip
    e1 = W.unit(np.cross(U, D))
    e2 = np.cross(D, e1)
    n = 60
    A = [math.tau * i / n for i in range(n + 1)]
    keys_ = ([-440, -400, 0, 400, 560, 660, 712], [650, 640, 588, 530, 460, 330, 150])
    # the profile runs along the side and over the dome at the tip
    def prof(t):
        s = [0, 0.03, 0.34, 0.66, 0.80, 0.91, 1.0]
        return np.interp(t, s, keys_[1]), np.interp(t, s, keys_[0])
    def cup(a, t, more=0.0):
        r, v = prof(t)
        return D * v + (e1 * math.cos(a) + e2 * math.sin(a)) * (r + more)
    w.part = "thimble"
    Tt = np.linspace(0, 1, 27)
    worn = lambda i, j: j >= 23 and i % 60 > 38                  # she always pushed with the same bit of it
    T.sheet(w, cup, A, Tt, silver, skip=worn, thick=12)
    w.part = "lining"
    T.sheet(w, lambda a, t: D * (-420 + 700 * t) + (e1 * math.cos(a) + e2 * math.sin(a)) * (606 - 70 * t), A, np.linspace(0, 1, 13), silver, thick=10)
    w.part = "rim"
    w.ring(D * -452, D, 652, 54, 44, 80, thread)
    for v, r in ((-330, 654), (-190, 636)):                     # a band round it, with a pattern of leaves
        w.ring(D * v, D, r, 20, 26, 84, thread)
    for k in range(26):
        a = math.tau * k / 26
        o = e1 * math.cos(a) + e2 * math.sin(a)
        for z in (-1, 1):
            w.plate(D * (-260 + 22 * z) + o * 652, o, W.unit(np.cross(D, o) + 0.7 * z * D), (26, 15, 66), leaf_)
    w.part = "dimples"                                          # where the end of the needle sits
    for j in range(13):
        t = 0.37 + 0.044 * j
        r, v = prof(t)
        m = int(math.tau * r / 92)
        for k in range(m):
            a = math.tau * (k + 0.5 * (j % 2)) / m
            o = e1 * math.cos(a) + e2 * math.sin(a)
            out = W.unit(o + D * max(0, (t - 0.62) * 2.2))
            w.plate(D * v + o * r + out * 24, out, D, (40, 16, 40), leaf_ if (j + k) % 5 else thread)
    w.part = "needle"                                           # stood up in the moss
    foot = P(640, land(640, 430) - 6, 430)
    d = W.unit(P(0.13, 1, 0.10))
    q = W.unit(np.cross(d, G))
    L = 1130.0
    tip = lambda v: np.interp(v, [0, 160, 760, L], [7, 27, 33, 30])
    vs = np.arange(20, 850, 41)
    T.stem(w, [foot + d * v for v in vs], lambda t: tip(20 + 830 * t), 8, 41, silver, thick=12)
    eye = foot + d * 960
    w.rod([eye + q * 46 * math.cos(a) + d * 120 * math.sin(a) for a in np.linspace(0, math.tau, 19)], 30, 26, 32, silver)
    w.part = "thread"                                           # through the eye, over, and in and out of the ground
    pts = [eye + P(60, -60, -240), eye + P(10, 20, -110), eye, eye + P(-40, -20, 110), eye + P(-120, -240, 200), P(470, -120, 640), P(330, -430, 720), P(240, land(240, 720) + 20, 720)]
    path = [p for p in W.resample(pts, 36) if np.linalg.norm(p) < 1120]
    w.rod(path, 30, 26, 37, thread)
    loose = [eye + P(60, -60, -240), eye + P(110, -260, -330), eye + P(60, -520, -330), eye + P(130, -760, -400)]
    w.rod([p for p in W.resample(loose, 36) if np.linalg.norm(p) < 1120], 28, 24, 37, thread)
    w.part = "stitches"                                         # each one goes over the tear and down again
    for k in range(9):
        s = 240 - 118 * k
        g = 700 - 14 * abs(k - 4)
        c = P(s, land(s, g), g)
        if np.linalg.norm(c) > 1110:
            continue
        w.rod([c + G * 120 * math.cos(a) + S * 34 * math.cos(a) + U * (24 + 92 * math.sin(a)) for a in np.linspace(0.05, math.pi - 0.05, 8)], 36, 13, 40, thread)
        for z in (-1, 1):
            w.plate(c + S * 58 + G * z * 22 + U * 16, W.unit(U - G * z * 0.6), S, (30, 13, 60), leaf_)
    w.part = "button"                                           # it had come off, which is how all this began
    c = P(-540, land(-540, 420) + 96, 440)
    o = W.unit(P(0.30, 0.72, 0.62))
    x = W.unit(np.cross(U, o))
    y = np.cross(o, x)
    for r2, m in ((66, 9), (106, 15), (146, 21)):
        for k in range(m):
            a = math.tau * k / m
            f = x * math.cos(a) + y * math.sin(a)
            w.plate(c + f * r2, o, np.cross(o, f), (37, 16, math.tau * r2 / m * 0.93), silver)
    w.ring(c + o * 14, o, 176, 26, 40, 30, thread)
    for z in (-1, 1):
        w.rod([c + (x * z + y) * v + o * 26 for v in (-34, 0, 34)], 16, 13, 33, thread)
    w.part = "pins"                                             # to hold it, while she thought about it
    for k in range(5):
        s, g = -160 - 110 * k, 560 + 22 * math.sin(2 * k)
        c = P(s, land(s, g), g)
        f = W.unit(P(0.3 * math.sin(3 * k), 1, 0.35))
        if np.linalg.norm(c) < 1100:
            w.rod([c + f * v for v in (20, 58, 96, 134)], 13, 13, 37, silver)
            T.turned(w, c + f * 150, f, lambda t: (28 * math.sin(math.pi * (0.1 + 0.8 * t)), 52 * t), 9, 4, (leaf_, thread)[k % 2], thick=11)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 800 or foot @ G > 330):
            tree(w, foot, 980, 48, thread, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 800 or p @ G > 330):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(330, 170, 1070).tolist(), "target": P(100, 0, 0).tolist(), "fov": 120},
    "side": {"pos": P(-640, 330, 880).tolist(), "target": P(0, 0, 0).tolist(), "fov": 116},
    "needle": {"pos": P(1010, 330, -220).tolist(), "target": P(40, 0, 60).tolist(), "fov": 116},
    "tip": {"pos": P(-880, 430, -560).tolist(), "target": P(0, 0, 0).tolist(), "fov": 114},
}
PARTS = {"nucleus": "Sewingmachine", "membrane": "Workbasket", "cytoplasm": ("Sprig", "layers"), "sky": "Yarnballs"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Ant", "Time"), ("Hummingbird", "Mass"))]
HIVES = []
