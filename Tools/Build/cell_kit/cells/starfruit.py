"""A star fruit cut across, five deep wings to it, with the core in the middle of the star and slices going off like stars.

Cut it the long way and it is only a sort of plum.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "starfruit"
SEED = 2687
NAME = "The Wrong Way Across"
DESCRIPTION = "Everybody in the family had always cut it from end to end, and got long wet pieces, and thought no more about it. Then one day the youngest did it the wrong way across, and was told off for it, and then nobody said anything for quite a while. It had been doing that in there the whole time. There is no telling what else has got one in it. The slices have gone up through the trees and one of them is nearly out of sight. Fly in at the face of the star, down one of its five valleys, round the core, and up from slice to slice."
ORIGIN = {
    "maker": "a hot garden, a kitchen knife, and the youngest",
    "today": "a flora in a cell looks the same inside whichever way it is cut",
    "needs": "a flora fruit with one shape along it and another across it, so that where a pilot cuts it is worth thinking about",
}
U = W.unit(np.array([0.05, 0.99, 0.02]))
G = W.unit(np.array([-0.67, 0.06, -0.74]) - U * (np.array([-0.67, 0.06, -0.74]) @ U))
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


LONG = W.unit(G * 0.74 + U * 0.34 + S * 0.58)                   # out of the cut face
UP5 = W.unit(U - LONG * (U @ LONG))
AC5 = np.cross(UP5, LONG)


def five(a, sharp=1.0):
    """How far out the skin is at an angle: five wings with round edges and deep valleys."""
    x = abs(((a * 5 / math.tau) % 1) - 0.5) * 2                 # 1 on a wing, 0 in a valley
    x = x ** (1.25 * sharp)
    return 0.565 + 0.435 * x


def star_slice(w, c, n, spin, R, dom, rind, seed, na=40):
    x = T.round_about(n, spin); y = np.cross(n, x)
    def f(a, t):
        return c + (x * math.cos(a) + y * math.sin(a)) * R * five(a) * (0.26 + 0.70 * t)
    A = [math.tau * i / na for i in range(na + 1)]
    ok = lambda p: 560 < np.linalg.norm(p) < 1116
    T.sheet(w, f, A, np.linspace(0, 1, 4), dom, thick=13, skip=lambda i, j: not ok(f(A[i], (j + 0.5) / 3)))
    pts = [c + (x * math.cos(a) + y * math.sin(a)) * R * five(a) for a in A]
    for i in range(na):
        m = (pts[i] + pts[i + 1]) / 2
        d = pts[i + 1] - pts[i]
        L = np.linalg.norm(d)
        if ok(m):
            w.plate(m, n, W.unit(d), (13, 26, L * 0.92), rind)
    for q in range(5):
        a = math.tau * (q + 0.5) / 5 + math.tau / 10
        o = x * math.cos(a) + y * math.sin(a)
        if ok(c + o * R * 0.15):
            w.plate(c + o * R * 0.15, n, o, (15, 13, R * 0.17), seed)


def build(w):
    leaf_, flesh, skin = W.TEAMS
    ok = lambda p: 436 < np.linalg.norm(p) < 1114
    X, Y = AC5, UP5
    # the half that is left, with its cut face just in front of the core
    FACE = 120
    prof = lambda t: float(np.interp(t, [0, 0.25, 0.5, 0.75, 0.92, 1], [985, 960, 860, 640, 330, 60]))
    def body(a, t, s=1.0):
        aa = a + 0.10 * t
        r = prof(t) * five(a, 1.0) * s
        return (X * math.cos(aa) + Y * math.sin(aa)) * r + LONG * (FACE - 1010 * t)
    na = 80
    A = [math.tau * i / na for i in range(na + 1)]
    w.part = "skin"
    T.sheet(w, body, A, np.linspace(0, 1, 17), skin, thick=13, skip=lambda i, j: not ok(body((A[i] + A[i + 1]) / 2, (j + 0.5) / 16)) or not clear(body(A[i], (j + 0.5) / 16), 170))
    w.part = "face"                                             # wet, and the same star again
    def face(a, t):
        r0 = 500
        r1 = 985 * five(a) * 0.955
        return (X * math.cos(a) + Y * math.sin(a)) * (r0 + (max(r1, r0 + 6) - r0) * t) + LONG * (FACE - 6)
    T.sheet(w, face, A, np.linspace(0, 1, 7), flesh, thick=13, skip=lambda i, j: 985 * five((A[i] + A[i + 1]) / 2) * 0.955 < 520 or not ok(face((A[i] + A[i + 1]) / 2, (j + 0.5) / 6)) or not clear(face(A[i], 0.5), 170))
    w.part = "hollow"                                           # where the core sits, five rooms and a wall between each
    def hollow(a, t):
        b = math.pi / 2 + 0.05 + 1.25 * t
        return (X * math.cos(a) + Y * math.sin(a)) * 520 * math.sin(b) + LONG * (520 * math.cos(b))
    AH = np.linspace(0, math.tau, 41)
    T.sheet(w, hollow, AH, np.linspace(0, 1, 9), flesh, thick=11, skip=lambda i, j: not ok(hollow(AH[i], (j + 0.5) / 8)))
    w.part = "seeds"
    for q in range(5):
        a = math.tau * (q + 0.5) / 5
        o = X * math.cos(a) + Y * math.sin(a)
        for m in range(2):
            p = o * (610 + 130 * m) + LONG * (FACE + 26)
            if ok(p):
                T.turned(w, p - o * 48, o, lambda t: (24 * math.sin(math.pi * (0.08 + 0.84 * t ** 0.8)) + 2, 96 * t), 8, 5, leaf_, thick=11)
    w.part = "edges"                                            # waxy, and darker, the way that they go when they are ready
    for q in range(5):
        a = math.tau * q / 5
        pts = [body(a, t, 1.0) + (X * math.cos(a) + Y * math.sin(a)) * 25 for t in np.linspace(0.01, 0.92, 30)]
        pts = [p for p in W.resample(pts, 42) if ok(p) and clear(p, 180)]
        if len(pts) > 2:
            w.rod(pts, 30, 17, 41, leaf_)
    w.part = "slices"                                           # up through the trees
    way = lambda t: LONG * (640 - 200 * t) + Y * (300 + 640 * t) - X * (640 - 760 * t)
    for q in range(7):
        c = way(q / 6)
        c = c * min(1, 960 / np.linalg.norm(c))
        R = 175 - 13 * q
        if not clear(c, 260) or np.linalg.norm(c) < 700:
            continue
        n = W.unit(LONG + 0.7 * X * math.sin(1.7 * q) + 0.6 * Y * math.cos(2.1 * q))
        star_slice(w, c, n, 0.8 * q, R, flesh, skin, leaf_)
    w.part = "whole ones"
    for q, (s, u, g, k) in enumerate(((-700, 400, -430, 0.17), (720, 330, -470, 0.17), (-380, 760, -420, 0.15), (480, 740, -380, 0.15), (-830, 60, -300, 0.16))):
        c = P(s, u, g)
        if not 700 < np.linalg.norm(c) < 960 or not clear(c, 290):
            continue
        ax = W.unit(U + 0.2 * S * math.sin(q))
        x = T.round_about(ax, q); y = np.cross(ax, x)
        def wh(a, t, c=c, ax=ax, x=x, y=y, k=k):
            r = 760 * math.sin(math.pi * (0.06 + 0.88 * t)) ** 0.7 * five(a)
            return c + ((x * math.cos(a) + y * math.sin(a)) * r + ax * (980 - 1960 * t)) * k
        AW = np.linspace(0, math.tau, 21)
        T.sheet(w, wh, AW, np.linspace(0, 1, 9), skin, thick=11)
        w.rod(list(W.resample([c + ax * 990 * k, c + ax * 990 * k + U * 60 + S * 20, c + U * (990 * k + 130) - G * 60], 26)), 14, 13, 25, leaf_)
        for m in range(3):
            o = W.unit(S * math.cos(2.1 * m + q) + G * math.sin(2.1 * m + q))
            T.leaf(w, c + U * (990 * k + 90) + o * 24, W.unit(o - 0.2 * U), U, 170, 70, leaf_, fold=0.12, thick=11)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, leaf_, leaf_, q, n=16, L=185)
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
    "whole": {"pos": (LONG * 1090 + P(-60, 150, 0)).tolist(), "target": P(0, 0, 0).tolist(), "fov": 122},
    "side": {"pos": P(1040, 330, -120).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "above": {"pos": P(-200, 1020, 420).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "low": {"pos": P(-560, -160, 960).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Smallworld", "membrane": "Restaurant", "cytoplasm": ("Midnight", "layers"), "sky": "Well"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hummingbird", "Time"), ("Wisp", "Charge"), ("Butterfly", "Time"), ("Gecko", "Mass"), ("Butterfly", "Space"), ("Beetle", "Mass"))]
HIVES = []
