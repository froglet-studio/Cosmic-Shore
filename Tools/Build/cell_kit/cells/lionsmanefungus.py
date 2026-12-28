"""One lion's mane fungus on a dead oak, a white beard of long hanging teeth all round the core.

It has never been to a barber and it would not know how to sit.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "lionsmanefungus"
SEED = 3119
NAME = "Has Never Been to a Barber"
DESCRIPTION = "High up on a dead oak, where a branch came off, there is a head of white hair. That is all there is. There is no face, there are no ears, there is nobody in it. It began as a small pale lump, and it had a think, and it grew a tooth, straight down, very soft, about as long as a fingernail. And then it had nothing else on, so it grew eleven thousand. Every one of them hangs dead straight, because the rain has to know where to go. A squirrel comes and looks at it. It tastes of crab, apparently. It would like to be asked, first, if you would not mind. Fly up under the fringe, in between the teeth, once round the light, and out through the parting. Nobody has touched it before. It is so soft."
ORIGIN = {
    "maker": "a dead oak, a wet October, and a wound that never closed",
    "today": "a flora grows up, toward where the light is",
    "needs": "a flora that only grows down, one tooth at a time, each dead straight, and drips from the ends",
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


def mane(w, c, k, back, tooth, tip, seed, big=True):
    """Tier over tier of teeth, each tier wider and lower than the one above, all hanging straight down."""
    part = w.part
    ok = (lambda p: 452 < np.linalg.norm(p) < 1104 and clear(p, 190)) if big else (lambda p: 440 < np.linalg.norm(p) < 1104)
    f_ = W.unit(G - U * (G @ U)); s = np.cross(U, f_)
    tiers = ((90, 900, 170, 6), (210, 850, 210, 14), (330, 780, 260, 22), (450, 690, 330, 30), (560, 580, 470, 38), (660, 440, 600, 44), (750, 270, 640, 50), (830, 90, 560, 54)) if big else ((160, 700, 520, 4), (430, 560, 760, 7), (680, 240, 820, 9))
    for q, (r, y, L, n) in enumerate(tiers):
        for i in range(n):
            a = math.tau * (i + 0.5 * (q % 2)) / n
            r_ = r + 26 * math.sin(3.7 * i + q)
            front = max(0.0, math.cos(a))                       # a parting, for the face there is not
            if big and q > 4 and front > 0.84:
                continue
            if back is not None and math.cos(a) < -0.93 and q > 4:
                continue
            L_ = L * (1 + 0.22 * math.sin(2.9 * i + 1.7 * q)) * (1 - 0.30 * front * (q > 3))
            o = f_ * math.cos(a) + s * math.sin(a)
            top = c + (o * r_ * (0.90 if q > 2 else 1.0) + U * y) * k
            elbow = c + (o * (r_ + 26) + U * (y - 46)) * k
            end = c + (o * (r_ + 30) + U * (y - 46 - L_)) * k
            if big:
                run = [p for p in W.resample([top, elbow, end], 40) if ok(p)]
                if len(run) < 3:
                    continue
                w.part = part + " teeth"
                cut = max(2, len(run) - 3)
                w.rod(run[:cut + 1], 50 - 2 * q, 15, 38, tooth, normal=o)
                w.part = part + " tips"
                if len(run) > cut + 1:
                    w.rod(run[cut:], 19, 13, 36, tip, normal=o)
            elif ok(top) and ok(end):
                w.rod([top, end], 72 * k, 60 * k, np.linalg.norm(end - top) / 2, tooth)
    if big:
        w.part = part + " crown"                                # the lump it all comes out of
        A, V = np.linspace(0, math.tau, 25), np.linspace(0, 1, 9)
        def f(a, v):
            return c + (f_ * math.cos(a) + s * math.sin(a)) * (30 + 430 * math.sin(math.pi / 2 * v)) + U * (430 + 320 * math.cos(math.pi / 2 * v))
        mid = lambda B, i: (B[i] + B[i + 1]) / 2
        T.sheet(w, f, A, V, lambda i, j: tip if (3 * i + 5 * j) % 13 == 0 else tooth, thick=14, skip=lambda i, j: not ok(f(mid(A, i), mid(V, j))))
    w.part = part


def build(w):
    leaf_, bark, tooth = W.TEAMS
    w.part = "great"
    mane(w, U * 0, 1.0, G, tooth, bark, 0)
    w.part = "oak"                                              # dead, and holding it up from behind
    pts = [P(-60 + 30 * math.sin(3 * t), -760 + 1460 * t, -760 + 60 * math.sin(2 * t)) for t in np.linspace(0, 1, 40)]
    pts = [p for p in W.resample(pts, 44) if np.linalg.norm(p) < 1010]
    T.stem(w, pts, lambda t: 178 - 26 * t, 15, 43, bark, thick=16)
    for (a, L, u) in ((2.6, 420, 260), (-2.4, 380, 420), (2.9, 330, -300)):      # and stubs of branches
        o = W.unit(G * math.cos(a) + S * math.sin(a) + 0.5 * U)
        b = P(-40, u, -760)
        run = [p for p in W.resample([b + o * 190, b + o * (190 + L)], 38) if np.linalg.norm(p) < 1080 and clear(p, 250)]
        if len(run) > 2:
            T.stem(w, run, lambda t: 60 - 26 * t, 9, 37, bark, thick=13)
    w.part = "small ones"                                       # sons, on other trees
    for q, (s, u, g, k) in enumerate(((-880, 420, -220, 0.23), (890, 380, -260, 0.23), (-690, 60, -620, 0.23), (700, 120, -620, 0.23), (-930, -160, -180, 0.19), (930, -190, -220, 0.19))):
        c = P(s, u, g)
        if not clear(c, 320) or not 660 < np.linalg.norm(c) < 960:
            continue
        mane(w, c, k, None, tooth, bark, q, big=False)
        o = W.unit(P(s, 0, g))
        lo, hi = max(land(s, g), u - 700), u + 260
        run = [p for p in W.resample([c * 1.0 + o * 210 + U * (lo - u), c + o * 200 + U * (hi - u)], 52) if 560 < np.linalg.norm(p) < 1108]
        if len(run) > 3:
            T.stem(w, run, lambda t: 44 - 10 * t, 7, 50, bark, thick=13)
    w.part = "drips"
    for i in range(54):
        a, r = i * W.GOLDEN, 480 + 380 * ((i * 0.7549) % 1)
        p = P(r * math.cos(a), -330 - 380 * ((i * 0.377) % 1), r * math.sin(a))
        if 480 < np.linalg.norm(p) < 1080 and clear(p, 210) and p @ U > land(p @ S, p @ G) + 40:
            w.plate(p, T.round_about(U, i), U, (16, 13, 44), leaf_)
    w.part = "ferns on the floor"
    for i in range(14):
        a = i * W.GOLDEN + 0.5
        s, g = 800 * math.cos(a), 800 * math.sin(a)
        p = P(s, land(s, g) + 20, g)
        if np.linalg.norm(p) < 1080 and clear(p, 330):
            for j in range(5):
                o = T.round_about(U, math.tau * j / 5 + i)
                T.leaf(w, p + o * 20, W.unit(o + U * 0.8), U, 170, 46, leaf_, fold=0.15, thick=11)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, bark, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(50, 60, 1115).tolist(), "target": P(0, 30, 0).tolist(), "fov": 122},
    "side": {"pos": P(850, 60, 740).tolist(), "target": P(0, 30, 0).tolist(), "fov": 120},
    "above": {"pos": P(-480, 830, 610).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "low": {"pos": P(-360, -560, 890).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Lionrock", "membrane": "Justthefringe", "cytoplasm": ("Jelly", "even"), "sky": "Highplace"}
FLORA = [
    {"species": "StarMoss", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "Haircap", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Space"), ("Wisp", "Mass"), ("Ant", "Time"), ("Beetle", "Charge"), ("Butterfly", "Space"), ("Wisp", "Time"))]
HIVES = []
