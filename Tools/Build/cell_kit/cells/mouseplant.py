"""One mouse plant flower, the back half of a brown and white mouse going into the leaves head first with its long tail in the air, and the core inside.

There are about a dozen of them, and none of them has come out.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "mouseplant"
SEED = 3517
NAME = "Where Are They All Going"
DESCRIPTION = "You part the leaves, and there are mice. There are about a dozen mice, and they have all got their heads down a hole, and all you can see is the back half, brown on the top and white underneath, and a tail. A great long tail, straight up in the air. And you jump, and then you wait, and nobody moves. And they are flowers. It is called the mouse plant. It is not even trying to be a mouse. It is trying to be a mushroom, for a gnat. It has a sort of white sponge inside, and the gnat thinks, that is a nice mushroom, and goes in, and it is all part of the plan. And nobody has mentioned the mouse. It has been doing a perfect mouse, every spring, for about ten million years, and it thinks it is a mushroom. Well, I am not going to be the one. Fly in at the side, round the light, along the white part, and out underneath the tail. Quietly."
ORIGIN = {
    "maker": "a damp shady bank, a gnat that likes mushrooms, and no mirror",
    "today": "a flora knows what it looks like",
    "needs": "a flora that is a very good likeness of the wrong thing",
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
    X = W.unit(P(-0.86, 0.42, -0.10))                            # nose down in the leaves, this end up
    Y = W.unit(U - X * (U @ X)); Z = np.cross(X, Y)
    rad = lambda v: 640 * math.sin(math.pi * (0.10 + 0.84 * v ** 1.15)) ** 0.62
    A, V = np.linspace(0, math.tau, 53), np.linspace(0, 1, 27)
    f = lambda a, v: X * (-720 + 1450 * v) + (Y * math.cos(a) + Z * math.sin(a)) * rad(v)
    def way(a, v):                                              # the side it is open at, towards us
        d = W.unit(f(a, v))
        return d @ G > 0.66 or d @ W.unit(-G + 0.3 * U) > 0.93
    w.part = "great mouse"                                      # brown on the top and white underneath
    T.sheet(w, f, A, V, lambda i, j: subject if math.cos(mid(A, i)) > -0.12 + 0.07 * math.sin(1.3 * j) else second, thick=13, skip=lambda i, j: way(mid(A, i), mid(V, j)) or not ok(f(mid(A, i), mid(V, j))))
    w.part = "great fur"
    for k in range(330):
        a, v = k * W.GOLDEN, 0.06 + 0.88 * ((k * 0.7549) % 1)
        if way(a, v) or math.cos(a) < 0.0:
            continue
        p = f(a, v); n_ = W.unit(Y * math.cos(a) + Z * math.sin(a)); h = W.unit(X + n_ * 0.45)
        if ok(p + n_ * 60):
            w.plate(p + n_ * 40 + h * 20, W.unit(np.cross(h, np.cross(n_, h))), h, (17, 13, 76), subject)
    w.part = "great sponge"                                     # a nice mushroom
    B_, V2 = np.linspace(0, math.tau, 37), np.linspace(0.10, 0.90, 19)
    g = lambda a, v: f(a, v) * 0.80
    T.sheet(w, g, B_, V2, leaf_, thick=11, skip=lambda i, j: way(mid(B_, i), mid(V2, j)) or not 462 < np.linalg.norm(g(mid(B_, i), mid(V2, j))) or (i + j) % 3 == 0)
    w.part = "great haunches"                                   # there are two, naturally
    for z in (-1, 1):
        c = X * 330 - Y * 260 + Z * z * 520
        for k, e in enumerate(W.fibonacci(60)):
            p = c + e * 180
            if np.linalg.norm(p) > 660 and ok(p) and e @ (Z * z) > -0.2 and clear(p, 260):
                w.plate(p, e, T.round_about(e, k), (54, 14, 54), subject)
        foot = [c - Y * 170 + X * (20 + 190 * t) + Z * z * 40 for t in np.linspace(0, 1, 8)]
        for x, y in zip(foot, foot[1:]):
            if ok((x + y) / 2):
                w.plate((x + y) / 2, Y, X, (74, 40, 26), second)
    w.part = "great tail"                                       # straight up, or nearly
    e0 = X * 738
    run = [e0 + X * 150 * t + U * (660 * t ** 0.9) + S * (1050 * max(0, t - 0.28) ** 1.35) + G * 130 * math.sin(3 * t) for t in np.linspace(0, 1, 50)]
    run = [p * min(1, 1090 / np.linalg.norm(p)) for p in run]
    run = [p for p in W.resample(run, 36) if ok(p)]
    T.stem(w, run, lambda t: 60 * (1 - t) ** 0.7 + 16, 9, 36, lambda k, i: second if k % 5 == 0 else subject, thick=12)
    def mouse(c, x, L, bend):
        """Another one, going the same way."""
        y = W.unit(U - x * (U @ x)); z = np.cross(x, y)
        w.part = "others"
        T.turned(w, c - x * L * 0.5, x, lambda v: (0.40 * L * math.sin(math.pi * (0.12 + 0.80 * v)) ** 0.65, L * v), 12, 8, lambda i, j: subject, thick=11)
        w.part = "others tails"
        q_ = [c + x * L * (0.52 + 0.25 * t) + U * L * 1.05 * t + z * bend * L * t * t for t in np.linspace(0, 1, 16)]
        q_ = [p for p in W.resample(q_, 32) if ok(p)]
        if len(q_) > 3:
            w.rod(q_, 20, 20, 30, second)
    for q in range(11):
        a = math.pi / 2 + math.tau * (q + 0.5) / 11
        r = 850 if q % 2 else 760
        s, g_ = r * math.cos(a), r * math.sin(a)
        c = P(s, land(s, g_) + 150, g_)
        if clear(c, 380) and ok(c):
            mouse(c, W.unit(T.round_about(U, 1.7 * q) + U * 0.75), 230, 0.5 if q % 2 else -0.5)
    w.part = "leaves"                                           # like arrowheads, all pointing at nothing in particular
    for i in range(84):
        a = i * W.GOLDEN; r = 330 + 680 * ((i * 0.7549) % 1)
        s, g_ = r * math.cos(a), r * math.sin(a)
        b0 = P(s, land(s, g_) + 14, g_); o = T.round_about(U, 2.3 * i)
        hgt = 150 + 170 * ((i * 0.5698) % 1)
        tip = b0 + U * hgt + o * 40
        if not ok(tip) or not clear(tip, 300) or np.linalg.norm(tip) < 560:
            continue
        w.rod([b0 + U * 20, b0 + U * hgt * 0.5 + o * 8, tip], 14, 14, 60, leaf_)
        h = W.unit(o + U * 0.1); sd = np.cross(U, h)
        T.leaf(w, tip, h, W.unit(U - h * 0.25), 190, 74, leaf_, fold=0.2, thick=11)
        for z in (-1, 1):
            T.leaf(w, tip + sd * z * 34, W.unit(-h + sd * z * 0.75), W.unit(U), 84, 34, leaf_, fold=0.1, thick=11)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great tail", "great haunches", "great mouse")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-640, 260, 866).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-960, 360, 380).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(420, 880, 490).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(330, -430, 960).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Acorns", "membrane": "Insideflower", "cytoplasm": ("Crumbs", "layers"), "sky": "Catwatch"}
FLORA = [
    {"species": "Haircap", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Time"), ("Midge", "Space"), ("Beetle", "Charge"), ("Wisp", "Mass"), ("Ladybird", "Time"), ("Rootvole", "Space"))]
HIVES = []
