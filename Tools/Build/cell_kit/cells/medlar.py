"""One medlar in the straw, a brown fruit with a wide open end and five long sepals round it like a crown put on in a hurry, and the core in the eye of it.

It is not ready until it is past it.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "medlar"
SEED = 3373
NAME = "You Have to Let It Go Off"
DESCRIPTION = "Do not eat it. Not yet. It is quite ripe, it has come off the tree, and if you bite it now you will be sorry until Tuesday. You have to put it in some straw, in a cool place, the right way up, and go away. And it goes brown. And then it goes soft. And it wrinkles. And there comes a day when anybody with any sense would throw it out. And that is the day. That is the day you eat it, with a small spoon, and it tastes like apples that have been to university. There is not another fruit in the world that goes about it like that. And people looked at the end of it, for about six hundred years, and they gave it a name, and it was a very rude name. I shall not tell you. It has a crown on. Fly in past the crown, down into the eye, round the light, and out through the side where it has gone."
ORIGIN = {
    "maker": "an old orchard, the first hard frost, and a tray of clean straw",
    "today": "a flora's fruit is ready, and then it is over",
    "needs": "a flora whose fruit is over first, and ready afterwards",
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
    X = W.unit(G * 0.80 + U * 0.60)                             # the way the eye looks
    Y = W.unit(U - X * (U @ X)); Z = np.cross(X, Y)
    Q = lambda a, r, h: X * h + (Y * math.cos(a) + Z * math.sin(a)) * r
    A, V = np.linspace(0, math.tau, 47), np.linspace(0, 1, 23)
    def f(a, v, m=0.0):                                         # flat at the shoulders, open at the end, and it has started to sag
        th = math.pi * (0.03 + 0.77 * v)
        r = 690 * math.sin(th) ** 0.80 + m
        return Q(a, r * (1 + 0.035 * math.sin(5 * a) * math.sin(2 * th)), -620 * math.cos(th))
    gone = lambda d: d @ W.unit(-S + 0.1 * U) > 0.90 or d @ W.unit(S - 0.7 * G) > 0.93
    w.part = "great skin"
    T.sheet(w, f, A, V, subject, thick=12, skip=lambda i, j: not ok(f(mid(A, i), mid(V, j))) or gone(W.unit(f(mid(A, i), mid(V, j)))) or (i * 5 + j * 3) % 17 == 0)
    w.part = "great rust"                                       # the freckles, stood on it
    for k in range(150):
        p = f(k * W.GOLDEN, 0.10 + 0.80 * ((k * 0.7549) % 1), 62)
        if ok(p) and not gone(W.unit(p)):
            w.plate(p, W.unit(p), T.round_about(W.unit(p), k), (32 + 12 * (k % 3), 14, 38), second)
    for q in range(5):
        a0 = math.tau * q / 5
        us, vs = np.linspace(-1, 1, 7), np.linspace(0, 1, 17)
        g = lambda u, v: Q(a0 + u * 0.52 * (1 - v) ** 0.7 * (1 - 0.18 * v) + 0.10 * v * math.sin(3 * q), 440 + 560 * math.sin(math.pi / 2 * min(1, 1.15 * v)) - 70 * v * v, 480 + 230 * math.sin(2.7 * v) - 150 * v)
        w.part = "great crown"                                  # five, put on in a hurry
        T.sheet(w, g, us, vs, second, thick=13, skip=lambda i, j: not ok(g(mid(us, i), mid(vs, j))))
        w.part = "great crown rib"
        run = [p for p in W.resample([g(0, v) + X * 52 for v in np.linspace(0.04, 0.95, 30)], 38) if ok(p)]
        w.rod(run, 26, 18, 36, subject, normal=X)
    w.part = "great eye"                                        # the rim of it
    w.rod([p for p in (Q(a, 452, 452) for a in np.linspace(0, math.tau, 90)) if ok(p)], 34, 30, 30, leaf_, normal=X)
    w.part = "great stalk"
    run = [p for p in W.resample([-X * (640 + 330 * t) + U * 90 * t * t for t in np.linspace(0, 1, 12)], 40) if ok(p)]
    if len(run) > 3:
        T.stem(w, run, lambda t: 56 + 20 * t, 9, 40, second, thick=13)
    w.part = "straw"                                            # clean, please
    for i in range(520):
        a, r = i * W.GOLDEN, 1020 * math.sqrt((i + 0.5) / 520)
        s, g_ = r * math.cos(a), r * math.sin(a)
        h = 40 + 170 * ((i * 0.7549) % 1) + (160 if 380 < r < 800 else 0) * ((i * 0.5698) % 1)
        p = P(s, land(s, g_) + h, g_)
        e = W.unit(T.round_about(U, 2.6 * i) + U * 0.5 * ((i * 0.37) % 1 - 0.4))
        if ok(p) and ok(p + e * 90) and ok(p - e * 90) and clear(p, 230):
            w.plate(p, W.unit(np.cross(e, np.cross(U, e))), e, (15, 13, 190), leaf_)
    for q, (s, g_, k) in enumerate(((-800, 280, 0.25), (820, 260, 0.27), (-840, -300, 0.3), (830, -330, 0.28), (-400, -850, 0.31), (430, -850, 0.29))):
        c = P(s, land(s, g_) + 720 * k, g_)
        if not clear(c, 330) or np.linalg.norm(c) > 1000:
            continue
        o = W.unit(U * 0.8 + 0.5 * T.round_about(U, 1.7 * q + 0.6))
        w.part = "others"
        T.turned(w, c - o * 600 * k, o, lambda v: (690 * k * math.sin(math.pi * (0.05 + 0.75 * v)) ** 0.8, 1080 * k * v), 13, 7, subject, thick=11)
        w.part = "others crown"
        for z in range(5):
            h = T.round_about(o, math.tau * z / 5)
            T.leaf(w, c + o * 520 * k + h * 450 * k, W.unit(h + o * 0.4), W.unit(o - h * 0.4), 560 * k, 300 * k, second, fold=0.15, thick=11)
    w.part = "boughs"
    for q in range(6):
        a = -math.pi / 2 + (q - 2.5) * 0.46
        c = P(860 * math.cos(a), 470 + 90 * math.sin(2 * q), 860 * math.sin(a))
        c = c * min(1, 1020 / np.linalg.norm(c))
        for z in range(5):
            h = W.unit(T.round_about(U, z * 1.257 + q) - U * 0.35)
            if clear(c + h * 200, 300) and ok(c + h * 270) and ok(c + h * 40):
                T.leaf(w, c + h * 40, h, W.unit(U + h * 0.35), 250, 92, leaf_, fold=0.25, thick=11)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great eye", "great crown", "great crown rib")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(0, 190, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(860, 220, 660).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-440, 900, 440).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-380, -410, 960).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Roundtable", "membrane": "Castlekeep", "cytoplasm": ("Bee", "layers"), "sky": "Errantry"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "LanternCap", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Time"), ("Beetle", "Space"), ("Wasp", "Charge"), ("Hedgehog", "Mass"), ("Wisp", "Mass"), ("Ladybird", "Charge"))]
HIVES = []
