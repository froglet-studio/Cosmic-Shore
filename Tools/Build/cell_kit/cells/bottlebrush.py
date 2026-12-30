"""One bottlebrush in full flower, a great drum of bristles with the core down the middle of it, last year's buttons at one end and next year's leaves at the other.

It is thinking of offering a service.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "bottlebrush"
SEED = 2953
NAME = "Good for Tall Glasses"
DESCRIPTION = "It does not know. Nobody has liked to say. It has gone to all this trouble, four hundred stamens, every one by hand, with a gold bead on the end, and it holds the whole thing out over the path for the honeyeaters, who think it is marvellous. And the people come by and stop and look at it, and they all say the same thing, and laugh, and it wonders what a bottle is. Fly in down the side where the birds have parted it, round the core, out at the leafy end. There is a bit of leaf on the end because it has not stopped, it never stops, it just goes on through itself and starts again further along. You could get right into the corners with it."
ORIGIN = {
    "maker": "a dry creek, a great many honeyeaters, and a branch that will not stop",
    "today": "a flora ends where its last prism is laid",
    "needs": "a flora that grows on through its own flower, and leaves a ring of closed seed behind for every season",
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


def brush(w, c, k, ax, x, bristle, bead, wood, green, big=True):
    """A drum of stamens round a stem that comes in at one end and goes on out of the other."""
    y = np.cross(ax, x)
    ok = (lambda p: 440 < np.linalg.norm(p) < 1108 and clear(p, 200)) if big else (lambda p: np.linalg.norm(p) < 1108)
    part = w.part
    o_ = lambda a: x * math.cos(a) + y * math.sin(a)
    if not big:
        w.part = part + " stems"
        w.rod([c - ax * 640 * k, c + ax * 700 * k], 16, 14, 1340 * k / 2, wood)
        w.part = part + " bristles"
        for j in range(6):
            h = -330 + 132 * j
            for i in range(8):
                o = o_(math.tau * (i + 0.5 * (j % 2)) / 8)
                R = 560 * math.sqrt(max(0.05, 1 - (h / 640) ** 2))
                w.rod([c + (o * 170 + ax * h) * k, c + (o * R + ax * (h + 50)) * k], 10, 10, (R - 170) * k, bristle if (i + j) % 3 else bead)
        w.part = part
        return
    w.part = part + " stem"                                     # hollow round the core, and open between the ridges
    na, nv = 24, 20
    A, V = np.linspace(0, math.tau, na + 1), np.linspace(-560, 560, nv + 1)
    f = lambda a, h: c + o_(a + 0.0012 * h) * 462 + ax * h
    way = lambda a: abs((a + math.pi) % math.tau - math.pi) < 0.46       # where the birds have parted it
    T.sheet(w, f, A, V, wood, thick=16, skip=lambda i, j: i % 3 == 2 or way(A[i] + math.pi / na) or not ok(f((A[i] + A[i + 1]) / 2, (V[j] + V[j + 1]) / 2)))
    w.part = part + " bristles"
    n = 0
    for j in range(25):
        h = -600 + 50 * j
        for i in range(24):
            a = math.tau * (i + 0.5 * (j % 2)) / 24 + 0.05 * j
            if way(a):
                continue
            o = o_(a)
            R = 470 + 400 * math.sqrt(max(0.0, 1 - (h / 700) ** 2)) * (0.92 + 0.08 * math.sin(2.4 * n))
            n += 1
            q = [c + o * r + ax * (h + 130 * ((r - 480) / 400) ** 2) for r in np.linspace(484, R, 5)]
            q = [p for p in q if ok(p)]
            if len(q) < 3:
                continue
            w.rod(q, 13, 12, 96, bristle)
            e = W.unit(q[-1] - q[-2])
            if np.linalg.norm(q[-1] + e * 24) < 1106:
                w.plate(q[-1] + e * 14, e, ax, (30, 20, 30), bead)
    w.part = part + " buttons"                                  # last year's, and the year before's
    for j in range(5):
        h = -660 - 62 * j
        r = 330 - 44 * j
        m = max(6, int(math.tau * r / 86))
        for i in range(m):
            o = o_(math.tau * (i + 0.5 * (j % 2)) / m)
            p = c + o * r + ax * h
            if ok(p):
                T.turned(w, p, o, lambda v: (36 * (1 - 0.35 * v), 44 * v), 6, 2, wood, thick=13)
    w.part = part + " twig"
    for z in (-1, 1):
        pts = [c + ax * z * h for h in (640, 800, 960, 1090)]
        pts = [p for p in W.resample(pts, 34) if ok(p)]
        if len(pts) > 3:
            T.stem(w, pts, lambda t: (90 if z < 0 else 62) - 30 * t, 9, 33, wood, thick=13)
    w.part = part + " leaves"                                   # it has not stopped
    for i in range(26):
        o = o_(i * W.GOLDEN)
        h = 660 + 13 * i
        L = 330 - 6 * i
        d = W.unit(ax * (0.45 + 0.03 * i) + o)
        p = c + ax * h + o * 82
        while L > 90 and np.linalg.norm(p + d * L) > 1104:
            L -= 20
        if ok(p) and ok(p + d * L):
            T.leaf(w, p, d, W.unit(ax - d * (ax @ d)), L, 52, green, fold=0.12, thick=12)
    w.part = part


def bird(w, c, d, up, L, body, wing):
    """A honeyeater, leaning in."""
    s = np.cross(d, up)
    T.turned(w, c - d * L * 0.45, d, lambda v: (L * 0.17 * math.sin(math.pi * (0.08 + 0.86 * v)) ** 0.8, L * 0.9 * v), 8, 6, body, thick=11)
    w.rod([c + d * L * 0.48, c + d * L * 0.66 - up * 3, c + d * L * 0.82 - up * 12], 11, 11, L * 0.17, wing)
    for m in (-1, 1):
        T.leaf(w, c + s * m * L * 0.17 + up * L * 0.10, W.unit(s * m - d * 0.45 + up * 0.55), up, L * 0.72, L * 0.34, wing, fold=0.10, thick=11)
    T.leaf(w, c - d * L * 0.5, W.unit(-d - 0.15 * up), up, L * 0.55, L * 0.22, wing, fold=0.10, thick=11)


def build(w):
    leaf_, bead, bristle = W.TEAMS
    ax = W.unit(S * 0.86 + U * 0.47 - G * 0.18)
    x = W.unit(G * 0.94 + U * 0.34); x = W.unit(x - ax * (x @ ax))
    w.part = "great"
    brush(w, U * 0, 1.0, ax, x, bristle, bead, bead, leaf_)
    w.part = "birds"
    for q, (s, u, g, L) in enumerate(((-560, 640, 470, 150), (420, -250, 790, 130), (-640, -320, 620, 140), (80, 890, 420, 120), (780, -330, 420, 120))):
        c = P(s, u, g)
        if clear(c, 270) and 600 < np.linalg.norm(c) < 1010:
            d = W.unit(-c + ax * (c @ ax) + 160 * S * math.sin(3 * q))
            bird(w, c, d, W.unit(U - d * (U @ d)), L, leaf_, bead)
    w.part = "bushes"                                           # and it is not the only one
    for q, (s, g) in enumerate(((-600, 440), (560, 520), (-860, -20), (870, 40), (-640, -520), (620, -560), (-120, -860), (60, 800))):
        b = P(s, land(s, g), g)
        for m in range(4):
            o = T.round_about(U, math.tau * m / 4 + q)
            L = 330 + 60 * ((q + m) % 3)
            t_ = b + U * L * 0.86 + o * L * 0.5
            if not clear(t_, 300) or not 640 < np.linalg.norm(t_) < 1000:
                continue
            w.rod([b + o * 20, b + U * L * 0.5 + o * L * 0.16, t_], 17, 15, 60, leaf_)
            a2 = W.unit(U * 0.6 + o * 0.7)
            brush(w, t_ + a2 * 90, 0.125, a2, T.round_about(a2, q), bristle, bead, leaf_, leaf_, big=False)
            for z in range(3):
                e = T.round_about(U, 2.1 * z + m)
                T.leaf(w, b + U * L * (0.2 + 0.18 * z) + o * L * 0.09, W.unit(e + 0.6 * U), U, 120, 34, leaf_, fold=0.1, thick=10)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, bead, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(30, 190, 1110).tolist(), "target": P(0, 30, 0).tolist(), "fov": 122},
    "side": {"pos": P(-960, 160, 530).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
    "above": {"pos": P(-260, 960, 520).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "low": {"pos": P(330, -400, 990).tolist(), "target": P(0, 80, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Greenhouse", "membrane": "Bottles", "cytoplasm": ("Kitchen", "layers"), "sky": "Allpoints"}
FLORA = [
    {"species": "StarMoss", "element": "Charge", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "Haircap", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Charge"), ("Wisp", "Time"), ("Beetle", "Space"), ("Ant", "Mass"), ("Butterfly", "Time"), ("Beetle", "Charge"))]
HIVES = []
