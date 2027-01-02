"""One broad bean pod run open down the side, lined with white fur as thick as a glove, with four fat beans tucked up in it and the core where the fifth one was.

It is warmer in there than in the kitchen.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "broadbean"
SEED = 3613
NAME = "It Has Got a Fur Coat In"
DESCRIPTION = "If you are ever sent to do the beans, do them slowly. Because you get hold of a broad bean, and it is a great green thing like a sleeping bag, and you run your thumb down it, and it opens. And it is lined. It is lined with fur. White fur, thick, like the inside of a glove, all the way down, and every bean has got his own place in it, dented to fit him. And they are sat there. They have never been cold in their lives. And I looked at mine. And I thought, somebody has gone to all this trouble, for soup. My gran had a coat, and it was not as nice as that. She did not even wear it, she kept it for best. And I did three, and I had to stop and have a sit down. I put the lid back on one. Fly in where it is open, along over the beans, round the light, and out at the stalk end. You can stroke it."
ORIGIN = {
    "maker": "a kitchen garden in June, a colander, and somebody's thumb",
    "today": "a flora wraps a seed in whatever there is",
    "needs": "a flora that has got the best coat out, for people it has never met",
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
    X = W.unit(P(-0.96, 0.24, 0.12)); N = W.unit(G * 0.95 + U * 0.32 - X * ((G * 0.95 + U * 0.32) @ X)); Y = np.cross(N, X)
    # a long bag round the core and off to both sides, open towards us
    rad = lambda s: 600 * (0.42 + 0.58 * math.exp(-(s / 0.44) ** 2) + 0.10 * math.exp(-((abs(s) - 0.74) / 0.16) ** 2)) * max(0.02, 1 - abs(s) ** 7) ** 0.5
    bend = lambda s: Y * (-150 * s * s) + N * (-190 * s * s)
    def f(s, a, k=1.0):
        r = rad(s) * k
        return X * 1060 * s + bend(s) + (Y * math.sin(a) - N * math.cos(a)) * r
    lip = lambda s: 2.05 - 0.55 * max(0, abs(s) - 0.62) / 0.38 * -1
    ss, as_ = np.linspace(-0.99, 0.99, 53), np.linspace(-1, 1, 33)
    g = lambda s, u, k=1.0: f(s, u * min(2.95, lip(s)), k)
    w.part = "great pod"
    T.sheet(w, g, ss, as_, leaf_, thick=5, skip=lambda i, j: not ok(g(mid(ss, i), mid(as_, j))) or not clear(g(mid(ss, i), mid(as_, j)), 230) or (24 < i < 28 and 14 < j < 18))
    w.part = "great seam"
    for z in (-1, 1):
        run = [p for p in W.resample([g(s, z, 1.02) for s in np.linspace(-0.97, 0.97, 90)], 42) if ok(p)]
        for x, y in zip(run, run[1:]):
            if np.linalg.norm(y - x) < 80:
                w.plate((x + y) / 2, W.unit(N + Y * z * 0.4), W.unit(y - x), (44, 34, np.linalg.norm(y - x) * 0.94), second)
    w.part = "great fur"                                        # as thick as a glove
    for i in range(1500):
        s = -0.94 + 1.88 * ((i * 0.7549) % 1); u = -0.96 + 1.92 * ((i * 0.5698) % 1)
        p, q = g(s, u, 0.95), g(s, u, 0.80)
        h = W.unit(q - p + 26 * T.round_about(W.unit(q - p), 2.1 * i)); L = 62
        p = p + h * L * 0.5
        if ok(p) and np.linalg.norm(p) > 478 and clear(p, 230):
            w.plate(p, W.unit(np.cross(h, X + 0.2 * Y)), h, (19, 11, L), second)
    for k, s in enumerate((-0.86, -0.60, 0.60, 0.86)):          # they have never been cold in their lives
        R_ = 0.60 * rad(s); c = X * 1060 * s + bend(s) - N * R_ * 0.15
        w.part = "great beans"
        for i, e in enumerate(W.fibonacci(int(60 + R_ * 0.30))):
            e = P(*e); p = c + X * e[0] * min(120, R_ * 0.86) + Y * (e[1] * R_ * 1.0) + N * e[2] * R_ * 0.72
            n_ = W.unit(X * e[0] / min(120, R_ * 0.86) + Y * e[1] / R_ + N * e[2] / (0.72 * R_))
            if ok(p):
                w.plate(p, n_, T.round_about(n_, i), (42, 34, 42), subject)
        w.part = "great smiles"                                 # where it was joined on
        for m in range(5):
            b = (m - 2) * 0.34; p = c + Y * (R_ * 0.98 * math.cos(b)) + X * (105 * math.sin(b)) + N * 24
            if ok(p):
                w.plate(p, W.unit(Y + 0.4 * N), X, (30, 18, 32), leaf_)
    w.part = "great stalk"
    e0 = g(0.985, 0)
    run = [e0 + X * 40 * t + U * 210 * t + N * -60 * t for t in np.linspace(0, 1, 9)]
    run = [p for p in W.resample(run, 34) if ok(p)]
    if len(run) > 2:
        T.stem(w, run, lambda t: 44 + 10 * t, 8, 34, leaf_, thick=12)
    for q in range(7):                                          # mind the rows
        a = -math.pi / 2 + (q - 3) * 0.50; r = 900; s, g_ = r * math.cos(a), r * math.sin(a)
        run = [P(s + 30 * math.sin(3 * t + q), land(s, g_) + 1150 * t, g_) for t in np.linspace(0, 1, 28)]
        run = [p for p in W.resample(run, 46) if ok(p) and clear(p, 300)]
        if len(run) < 6:
            continue
        w.part = "canes"
        T.stem(w, run, lambda t: 38 - 10 * t, 4, 46, second, thick=12)
        for k in range(1, len(run) - 1, 2):
            for z in (-1, 1):
                h = W.unit(P(-math.sin(a) * z, 0.45, math.cos(a) * z)); c = run[k] + h * 34
                if ok(c + h * 180):
                    w.part = "leaves"; T.leaf(w, c, h, W.unit(-run[k] * P(1, 0, 1) + 200 * U), 180, 58, second, fold=0.2, thick=11)
        w.part = "flowers"
        for k in range(2, len(run) - 1, 3):
            c = run[k] + W.unit(-run[k] * P(1, 0, 1)) * 74
            for m in range(4):
                h = W.unit(T.round_about(U, 1.6 * m) + 0.5 * U)
                if ok(c + h * 34):
                    w.plate(c + h * 30, W.unit(np.cross(h, X)), h, (44, 26, 52), subject)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great seam", "great smiles", "great beans", "flowers")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-640, 460, 770).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(60, 240, 1080).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(420, 900, 440).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-300, -280, 1025).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Pomegranate", "membrane": "Allotments", "cytoplasm": ("Spice", "even"), "sky": "Onetoplease"}
FLORA = [
    {"species": "Clover", "element": "Charge", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "CottonGrass", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Bee", "Time"), ("Ladybird", "Charge"), ("Mouse", "Mass"), ("Butterfly", "Space"), ("Wisp", "Mass"), ("Beetle", "Time"))]
HIVES = []
