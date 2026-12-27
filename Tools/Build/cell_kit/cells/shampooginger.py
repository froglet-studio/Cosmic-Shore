"""One shampoo ginger, a red cone of cups laid like a pine cone, every cup of it full, and the core inside where the cups are missing.

It really is shampoo.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "shampooginger"
SEED = 3499
NAME = "Squeeze It"
DESCRIPTION = "Now this one is true. There is a plant in the forest in Hawaii and it is about knee high, and it has a red thing on it like a pine cone, made of cups. And you get hold of it, and you squeeze, and it is shampoo. I am not making it up. It comes out all over your hand. It is thick and it is clear and it smells of ginger, and you put it on your head, in the rain, and it lathers. And it is better than the one in the bathroom. They put it in the one in the bathroom. And you do stand there, soaking wet, in a forest, with your eyes shut, and you wonder what it was thinking of. Who was it for? It was there forty million years before anybody had any hair. It must have been the nicest surprise. Fly in where the cups have gone, round the light, up the middle, and out over the rims. Shut your eyes if it gets in."
ORIGIN = {
    "maker": "a wet black hillside, forty million years, and nobody with any hair",
    "today": "a flora keeps its water to itself",
    "needs": "a flora that is a rack of cups, and pours if you ask it",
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
    leaf_, second, subject = W.TEAMS
    ok = lambda p: 446 < np.linalg.norm(p) < 1104 and clear(p, 190)
    mid = lambda B, i: (B[i] + B[i + 1]) / 2
    rows = 15
    prof = lambda v: 610 * math.sin(math.pi * (0.16 + 0.76 * v)) ** 0.55
    y_ = lambda v: -720 + 1500 * v
    for j in range(rows):
        v = (j + 0.3) / rows
        R_ = prof(v); y = y_(v)
        n = max(5, int(math.tau * R_ / 262))
        for i in range(n):
            a = math.tau * (i + 0.5 * (j % 2)) / n + 0.05 * j
            d_ = abs((a - math.pi / 2 + math.pi) % math.tau - math.pi)
            if d_ < 0.72 and 0.22 < v < 0.74:
                continue                                        # somebody has been washing
            o = P(math.cos(a), 0, math.sin(a)); sd = np.cross(U, o)
            wd = math.tau * R_ / n * 0.56; c = o * R_ + U * y
            us, vs = np.linspace(-1, 1, 7), np.linspace(0, 1, 6)
            f = lambda u, t: c + sd * u * wd * math.sin(math.pi * (0.24 + 0.36 * t)) + U * (-70 + 176 * t - 26 * u * u * t) + o * (18 + 104 * t ** 0.7 * (1 - 0.62 * u * u) + 10 * t)
            w.part = "great cups"
            T.sheet(w, f, us, vs, lambda p, q: second if q == 4 else subject, thick=12, skip=lambda p, q: not ok(f(mid(us, p), mid(vs, q))))
            w.part = "great water"                              # full to here
            p = c + U * 66 + o * 46
            if ok(p) and (i * 3 + j) % 5:
                w.plate(p, W.unit(U + 0.08 * o), sd, (56, 16, wd * 1.05), leaf_)
    w.part = "great lining"
    A, V = np.linspace(0, math.tau, 41), np.linspace(0.08, 0.92, 23)
    g = lambda a, v: P(0.80 * prof(v) * math.cos(a), y_(v) * 0.94, 0.80 * prof(v) * math.sin(a))
    T.sheet(w, g, A, V, second, thick=10, skip=lambda i, j: not 462 < np.linalg.norm(g(mid(A, i), mid(V, j))) or (abs((mid(A, i) - math.pi / 2 + math.pi) % math.tau - math.pi) < 0.74 and 3 < j < 18) or (i % 8 in (3, 4) and j % 6 in (2, 3, 4)))
    w.part = "great froth"                                      # it does go everywhere
    for i in range(150):
        h = 1 - (i + 0.5) / 150
        a = math.pi / 2 + 1.1 * math.sin(i * W.GOLDEN); r = 640 + 130 * math.sin(2.7 * i)
        p = P(r * 0.62 * math.cos(a) * 1.1, -380 - 500 * h ** 0.7, 380 + 300 * ((i * 0.7549) % 1) - 60 * h)
        if ok(p) and clear(p, 240):
            e = W.unit(P(math.sin(3.1 * i), 1.2, math.cos(2.3 * i)))
            s = 24 + 34 * ((i * 0.5698) % 1)
            w.plate(p, e, T.round_about(e, i), (s, s * 0.8, s), leaf_)
    w.part = "great stalk"
    run = [p for p in W.resample([P(0, -740 - 180 * t, 0) for t in np.linspace(0, 1, 8)], 40) if ok(p)]
    if len(run) > 2:
        T.stem(w, run, lambda t: 120, 12, 40, second, thick=13)
    for q in range(8):
        a = -math.pi / 2 + (q - 3.5) * 0.50
        o = P(math.cos(a), 0, math.sin(a)); sd = np.cross(U, o)
        w.part = "canes"
        run = [o * (900 - 40 * t) + U * (-600 + 1200 * t) + sd * 40 * math.sin(3 * t + q) for t in np.linspace(0, 1, 30)]
        run = [p for p in W.resample(run, 44) if ok(p) and clear(p, 330)]
        if len(run) < 6:
            continue
        T.stem(w, run, lambda t: 34 - 8 * t, 7, 44, leaf_, thick=11)
        w.part = "leaves"
        for k in range(3, len(run) - 1, 3):
            z = 1 if (k // 3) % 2 else -1
            h = W.unit(sd * z + U * 0.45 - o * 0.10)
            if ok(run[k] + h * 300) and clear(run[k] + h * 200, 280):
                T.leaf(w, run[k] + h * 44, h, W.unit(U * 0.6 - o * 0.7), 280, 78, leaf_, fold=0.2, thick=11)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great water", "great cups")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(0, 60, 1108).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(870, 180, 670).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-420, 900, 440).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-370, -430, 950).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Slices", "cytoplasm": ("Rain", "even"), "sky": "Veil"}
FLORA = [
    {"species": "Muguet", "element": "Space", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "TreeFern", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gecko", "Time"), ("Hummingbird", "Charge"), ("TreeFrog", "Mass"), ("Butterfly", "Space"), ("Wisp", "Time"), ("Silkmoth", "Charge"))]
HIVES = []
