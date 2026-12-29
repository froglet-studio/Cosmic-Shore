"""A nutcracker up to his collar in fallen leaves, with the core between his teeth.

He has been told that it is not a nut. He is waiting for a second opinion.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

from cells.stavechurch import fir

KEY = "nutcracker"
SEED = 1811
NAME = "Not a Nut"
DESCRIPTION = "Somebody put it in his mouth on Christmas Eve, for a joke, and pulled the lever, and nothing cracked but the lever. He has kept it there ever since, because he was brought up not to speak with his mouth full. Fly in over his bottom teeth, round the core, and out past the hinge of his jaw, and mind the moustache. He would like a walnut, if you see one."
ORIGIN = {
    "maker": "a carver in a cold valley, in the long evenings",
    "today": "a creature in a cell eats what it can break",
    "needs": "a dead fauna with a lever, whose jaw shuts a little for each pilot who pulls it",
}
U = W.unit(np.array([-0.04, 0.99, 0.05]))
G = W.unit(np.array([0.7, 0.04, 0.71]) - U * (np.array([0.7, 0.04, 0.71]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 850.0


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


MOUTH = 0.98                                                    # half the width of the open mouth, in radians


def build(w):
    leaf_, coat, face = W.TEAMS
    R = 640
    near = lambda a: (a - math.pi / 2 + math.pi) % math.tau - math.pi       # 0 in front
    at = lambda a, u, r=R: P(math.cos(a) * r, u, math.sin(a) * r)
    out = lambda a: at(a, 0, 1)
    n = 58
    def band(us, dom, r=R, skip=None, thick=11):
        T.sheet(w, lambda u, a: at(a, u, r(u) if callable(r) else r), us, np.linspace(0, math.tau, n + 1), dom, skip=skip, thick=thick)
    w.part = "head"
    band(np.linspace(240, 610, 6), face)                        # the brow
    band(np.linspace(-300, 240, 9), face, skip=lambda i, j: abs(near(math.tau * (j + 0.5) / n)) < MOUTH + 0.10)
    w.part = "jaw"                                              # a block of its own, that slides
    band(np.linspace(-600, -330, 5), face, r=R - 22, skip=lambda i, j: abs(near(math.tau * (j + 0.5) / n)) > MOUTH - 0.02)
    for z in (-1, 1):
        a = math.pi / 2 + z * (MOUTH + 0.04)
        for k in range(12):                                     # the slots it runs in
            w.plate(at(a, -560 + 72 * k, R + 14), out(a), U, (26, 24, 67), coat)
    w.part = "teeth"
    for u, h, wd in ((196, 92, 11), (-286, 84, 13)):
        for k in range(wd):
            a = math.pi / 2 + (k - (wd - 1) / 2) * 1.80 * MOUTH / wd
            for i in range(2):
                w.plate(at(a, u + h * 0.5 * (i - 0.5), R - 20), out(a), U, (1.80 * MOUTH / wd * R * 0.88, 26, h * 0.47), leaf_)
    w.part = "lips"                                             # painted on with one pass of the brush
    for k in range(26):
        a = math.pi / 2 + (k - 12.5) * 2 * MOUTH / 26
        for u, r in ((262, R + 18), (-352, R + 2)):
            w.plate(at(a, u, r), out(a), np.cross(U, out(a)), (30, 18, 2 * MOUTH / 26 * R * 0.95), coat)
    w.part = "nose"
    T.stem(w, [P(0, 480, R + 6), P(0, 430, R + 40), P(0, 370, R + 84), P(0, 346, R + 60)], lambda t: 24 + 30 * t, 9, 34, coat, thick=13)
    w.part = "eyes"
    for z in (-1, 1):
        a = math.pi / 2 + z * 0.31
        c = at(a, 474, R + 24)
        for r, k_, wd in ((66, 16, 40), (24, 8, 34)):
            w.ring(c, out(a), r, wd, 18, k_, leaf_ if r > 40 else coat, face="axis")
        w.rod([at(a + (t - 0.5) * 0.36, 576 + 24 * math.sin(math.pi * t), R + 24) for t in np.linspace(0, 1, 6)], 36, 26, 46, coat)
        b = a + z * 0.34
        T.turned(w, at(b, 372, R + 12), out(b), lambda t: (52 * math.cos(1.4 * t), 20 * math.sin(1.4 * t)), 13, 3, coat, thick=13)
    w.part = "moustache"                                        # which he is proud of
    for z in (-1, 1):
        for q in range(4):
            pts = [at(math.pi / 2 + z * (0.05 + 0.92 * t), 296 - 13 * q + 46 * math.sin(math.pi * t) * (1 - 0.3 * q) - 60 * t + 250 * max(0, t - 0.62) ** 1.2, R + 66 + 30 * q * (1 - t) + 40 * t) for t in np.linspace(0, 1, 15)]
            w.rod(pts, 30, 24, 44, leaf_, taper=lambda t: 1.15 - 0.75 * t)
    w.part = "beard"                                            # rabbit fur, once
    for k in range(21):
        a = math.pi / 2 + (k - 10) * 0.088
        L = 300 - 1.6 * (k - 10) ** 2 + 24 * math.sin(3 * k)
        for j in range(5):
            t = (j + 0.5) / 5
            p = at(a + 0.03 * math.sin(4 * t + k), -400 - L * t * 1.15, R + 34 + 60 * math.sin(math.pi * t * 0.7))
            if np.linalg.norm(p) < 1140:
                w.plate(p, W.unit(at(a, 0.2, 1)), U, (46 * (1 - 0.4 * t), 24, L * 1.15 / 5 * 0.92), leaf_)
    w.part = "hair"
    for k in range(34):
        a = math.pi / 2 + (1.30 + (math.tau - 2.60) * k / 33)
        for j in range(8):
            w.plate(at(a, 330 - 66 * j, R + 34 + 13 * math.sin(1.4 * j + k)), W.unit(out(a) + U * 0.4 * math.cos(1.4 * j + k)), U, (72, 24, 60), leaf_)
    w.part = "hat"
    band(np.linspace(650, 985, 6), coat, r=lambda u: 500 + 50 * (u - 650) / 335, thick=13)
    for u in (640, 985):
        for k in range(50):
            a = math.tau * (k + 0.5) / 50
            w.plate(at(a, u, 580), out(a), np.cross(U, out(a)), (44, 30, math.tau * 566 / 50 * 0.95), face)
    for z in (-1, 1):                                           # crossed cords, and a badge
        w.rod([at(math.pi / 2 + z * (0.80 - 1.60 * t), 940 - 230 * math.sin(math.pi * t) ** 0.8, 582) for t in np.linspace(0, 1, 17)], 20, 20, 48, face)
    T.turned(w, at(math.pi / 2, 880, 560), G, lambda t: (92 * math.cos(1.4 * t), 40 * math.sin(1.4 * t)), 14, 4, face, thick=14)
    w.part = "lever"                                            # down his back, like a coat tail
    path = W.resample([P(0, -330, -560), P(0, -280, -720), P(0, -60, -860), P(0, 190, -940), P(0, 420, -930)], 48)
    for a, b in zip(path, path[1:]):
        d = W.unit(b - a)
        for x in (-1, 0, 1):
            w.plate((a + b) / 2 + S * 62 * x, np.cross(S, d), d, (57, 40, 45), coat if x else face)
    w.part = "collar"
    for z in (-1, 1):
        for k in range(20):
            a = math.pi / 2 + z * (0.98 + 1.05 * k / 19)
            for j in range(3):
                w.plate(at(a, -500 - 74 * j, R + 66 + 34 * j), W.unit(out(a) + U * 0.5), U, (62, 15, 68), face if j == 0 else coat)
    w.part = "wood"
    for q in range(17):
        a = math.tau * q / 17 + 0.12 * math.sin(3 * q)
        foot = P(1000 * math.cos(a), 0, 1000 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 430) for v in (0, 250, 500)) and abs(near(a)) > 0.75:
            fir(w, foot, 560 + 130 * math.sin(2 * q), 130, leaf_, 7, 9, None)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "nuts"                                             # the ones he did manage
    for k in range(10):
        a = math.pi / 2 + (k - 4.5) * 0.26
        r = 900 + 60 * math.sin(3 * k)
        c = P(r * math.cos(a), 0, r * math.sin(a))
        c = c + U * (land(c @ S, c @ G) + 46)
        up = W.unit(U + 0.8 * T.round_about(U, 2.4 * k))
        if np.linalg.norm(c) < 1110 and clear(c, 200):
            T.turned(w, c, up * (1 if k % 3 else -1), lambda t: (62 * math.cos(1.4 * t), 62 * math.sin(1.4 * t)), 12, 4, face if k % 2 else coat, thick=13)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(70, 200, 1120).tolist(), "target": P(0, 110, 0).tolist(), "fov": 116},
    "teeth": {"pos": P(560, -330, 870).tolist(), "target": P(0, 60, 0).tolist(), "fov": 112},
    "lever": {"pos": P(-640, 420, -840).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
    "hat": {"pos": P(-520, 560, 840).tolist(), "target": P(0, 200, 0).tolist(), "fov": 110},
}
PARTS = {"nucleus": "Nutcracker", "membrane": "PaperChains", "cytoplasm": ("Snowmen", "layers"), "sky": "Itisforthewinter"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Wisp", "Time"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Hummingbird", "Charge"))]
HIVES = []
