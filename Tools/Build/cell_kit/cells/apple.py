"""One red apple, very shiny, with a single bite out of it.

It was given to somebody by an old woman at a window. The tree it came from has no other fruit, and the grass will not grow under it.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "apple"
SEED = 1613
NAME = "Just One Bite"
DESCRIPTION = "Half of it is red and half of it is not, and only one half was ever meant to be eaten. There is one bite gone. Go in by that, past the marks of the teeth, and round the core, where you would expect to find it. A caterpillar has made another way out, and seems perfectly well. Then climb the stalk, and look back down at how pretty it is."
ORIGIN = {
    "maker": "a queen with a looking glass and a good knowledge of chemistry",
    "today": "whatever grows in a cell is safe to touch, if it is your colour",
    "needs": "a flora with two sides, one that feeds whoever bites it and one that puts them to sleep",
}
U = W.unit(np.array([0.1, 0.99, 0.06]))
G = W.unit(np.array([0.62, 0.0, 0.78]) - U * (np.array([0.62, 0.0, 0.78]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 860.0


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
        w.plate(p, up, T.round_about(U, 1.3 * m), (62, 14, 66), turf)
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
                T.leaf(w, y + h * 12, h, W.unit(U + o * 0.4), 92, 62, leaves, fold=0.3, thick=12)


BITE = W.unit(P(0.34, 0.10, 0.94))
HOLE = W.unit(P(-0.86, -0.22, 0.42))


def skin(b, a, r=0.0):
    """The apple: `b` from the stalk (0) to the eye (pi), `a` round it. Dimpled at both ends, five-sided below."""
    q = 640 * (1 - 0.50 * math.exp(-(b / 0.42) ** 2) - 0.24 * math.exp(-((math.pi - b) / 0.34) ** 2)) + 34 * math.sin(b) ** 2
    q *= 1 + 0.030 * math.cos(5 * a) * max(0.0, -math.cos(b)) ** 0.8
    q *= 1 - 0.13 * max(0.0, -math.cos(b)) + 0.05 * math.exp(-((b - 0.95) / 0.45) ** 2)
    q += r
    return P(q * math.sin(b) * math.cos(a), q * math.cos(b) * 1.0, q * math.sin(b) * math.sin(a))


def mouth(d):
    """How far inside the bite a direction is (under 1 is bitten): three scoops, as teeth leave them."""
    x = W.unit(np.cross(U, BITE))
    y = np.cross(BITE, x)
    return min(math.acos(max(-1, min(1, d @ W.unit(BITE + x * dx + y * dy)))) / r for dx, dy, r in ((0, 0, 0.60), (0.50, 0.10, 0.34), (-0.48, 0.14, 0.36), (0.16, -0.42, 0.36), (-0.22, 0.44, 0.32)))


def build(w):
    leaf_, red, pale = W.TEAMS
    n, m = 58, 34
    bs = np.linspace(0.09, math.pi - 0.09, m + 1)
    an = np.linspace(0, math.tau, n + 1)
    def gone(i, j, pad=1.0):
        d = W.unit(skin((bs[i] + bs[i + 1]) / 2, (an[j] + an[j + 1]) / 2))
        return mouth(d) < pad or math.acos(max(-1, min(1, d @ HOLE))) < 0.19
    def blush(i, j):                                            # the side that is safe
        a, b = (an[j] + an[j + 1]) / 2, (bs[i] + bs[i + 1]) / 2
        k = math.cos(a - 3.6) * math.sin(b) + 0.10 * math.sin(5 * a) + 0.10 * math.cos(9 * a + 2 * b)
        return pale if k > 0.62 else red
    w.part = "skin"
    for i in range(m):                                          # fewer plates toward the ends, so that none is a sliver
        b = (bs[i] + bs[i + 1]) / 2
        k_ = max(6, round(n * math.sin(b)))
        for q in range(k_):
            a = math.tau * (q + 0.5 * (i % 2)) / k_
            p = skin(b, a)
            d = W.unit(p)
            if mouth(d) < 1 or math.acos(max(-1, min(1, d @ HOLE))) < 0.19:
                continue
            e, f = W.unit(skin(b + 0.03, a) - skin(b - 0.03, a)), W.unit(skin(b, a + 0.03) - skin(b, a - 0.03))
            nn = W.unit(np.cross(e, f))
            nn = nn if nn @ d > 0 else -nn
            side = math.cos(a - 3.6) * math.sin(b) + 0.10 * math.sin(5 * a) + 0.10 * math.cos(9 * a + 2 * b)
            w.plate(p, nn, f, (np.linalg.norm(skin(bs[i + 1], a) - skin(bs[i], a)) * 0.94, 20, np.linalg.norm(p - U * (p @ U)) * math.tau / k_ * 0.94), pale if side > 0.62 else red)
    # the flesh, where the bite was taken, cut back in scoops
    w.part = "flesh"
    x = W.unit(np.cross(U, BITE))
    y = np.cross(BITE, x)
    for j in range(7):
        for q in range(64):
            a = math.tau * (q + 0.5 * (j % 2)) / 64
            o = x * math.cos(a) + y * math.sin(a)
            lo, hi = 0.2, 1.3                                   # find the lip in this direction
            for _ in range(12):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if mouth(W.unit(BITE * math.cos(mid) + o * math.sin(mid))) < 1 else (lo, mid)
            t = (j + 0.5) / 7
            th = lo - 0.02 - 0.20 * t
            d = BITE * math.cos(th) + o * math.sin(th)
            r = 648 - 178 * t
            nn = W.unit(BITE * 0.75 - o * 0.65)
            w.plate(d * r, nn, W.unit(np.cross(nn, o)), (30, 18, math.sin(th) * r * math.tau / 64 * 0.94), pale)
    w.part = "pips"                                             # the star in the middle
    for q in range(5):
        h = T.round_about(U, math.tau * q / 5 + 0.3)
        c = h * 505 - U * 60
        if mouth(W.unit(c)) > 1.1:
            T.turned(w, c, U, lambda t: (34 * math.sin(math.pi * (0.04 + 0.92 * t)) * (1.2 - 0.6 * t), 118 * (t - 0.5)), 6, 5, leaf_, thick=11)
    w.part = "stalk"
    path = [U * (380 + 130 * 0) + U * 640 * t + S * 90 * math.sin(1.9 * t) * t for t in np.linspace(0.12, 1, 11)]
    T.stem(w, path, lambda t: 26 + 14 * t, 7, 52, leaf_, thick=13)
    c = path[6]
    for z, L in ((1, 440), (-1, 300)):
        h = W.unit(S * z * 0.9 + G * 0.35 + U * 0.25)
        x_ = np.cross(U, h)
        f = lambda t, q: c + h * L * t + U * (60 * math.sin(2.6 * t) - 40 * t) + x_ * q * L * 0.27 * math.sin(math.pi * (0.04 + 0.93 * t)) ** 0.8 - U * 26 * abs(q)
        T.sheet(w, f, np.linspace(0.04, 0.98, 11), np.linspace(-1, 1, 7), leaf_, thick=14)
    w.part = "eye"                                              # what is left of the flower, underneath
    for q in range(5):
        h = W.unit(T.round_about(U, math.tau * q / 5) * 0.75 - U)
        T.leaf(w, -U * 470 + h * 20 + T.round_about(U, math.tau * q / 5) * 40, h, W.unit(np.cross(np.cross(U, h), h)), 100, 44, leaf_, fold=0.3, thick=12)
    # the caterpillar, on its way out
    w.part = "caterpillar"
    e = W.unit(np.cross(U, HOLE))
    path = [HOLE * (560 + 320 * t) + U * (90 * math.sin(4.6 * t)) + e * 130 * t * t for t in np.linspace(0, 1, 9)]
    for k, p in enumerate(path):
        d = W.unit(path[min(k + 1, 8)] - path[max(k - 1, 0)])
        r = 56 - 1.5 * k if k < 8 else 60
        T.turned(w, p, d, lambda t: (r * math.sin(math.pi * (0.12 + 0.76 * t)), 50 * (t - 0.5)), 10, 3, pale if k == 8 else leaf_ if k % 2 else pale, thick=12)
    p, d = path[-1], W.unit(path[-1] - path[-2])
    for z in (-1, 1):
        w.plate(p + d * 40 + e * z * 26 + U * 22, W.unit(d + e * z), U, (22, 18, 24), red)
        w.rod([p + d * 16 + e * z * (12 + 26 * t) + U * (54 + 60 * t) for t in (0, 0.5, 1)], 10, 10, 34, red)
    # the bough, and what came down from it
    w.part = "bough"
    b = [P(-1000 + 1950 * t, 940 + 90 * math.sin(2.7 * t) - 190 * abs(2 * t - 1) ** 2, -330 + 330 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 19)]
    b = [q for q in b if np.linalg.norm(q) < 1110]
    T.stem(w, b, lambda t: 58 - 26 * t, 8, 74, leaf_, thick=15, furrow=0.12)
    for k in range(34):
        q = b[1 + k % (len(b) - 2)]
        o = W.unit(T.round_about(S, 2.4 * k) * 0.9 + S * 0.35 * (-1) ** k - U * 0.25)
        tw = [q + o * (30 + 190 * t) - U * 60 * t * t for t in np.linspace(0, 1, 4)]
        if max(np.linalg.norm(v) for v in tw) > 1130 or not clear(tw[-1], 280) or min(np.linalg.norm(v) for v in tw) < 740:
            continue
        w.rod(tw, 12, 12, 62, leaf_)
        for i, v in enumerate(tw[1:]):
            for z in (-1, 1):
                h = W.unit(o + np.cross(U, o) * z * 0.9 - U * 0.3)
                T.leaf(w, v + h * 12, h, W.unit(U + o * 0.3), 104, 62, leaf_, fold=0.3, thick=12)
    w.part = "grass"
    for m_ in range(420):
        a, r = m_ * W.GOLDEN, 1105 * math.sqrt((m_ + 0.5) / 420)
        s, g = r * math.cos(a), r * math.sin(a)
        up = W.unit(U - P(s, 0, g) / 1140 * (0.9 if r > 760 else 0.1))
        p = P(s, land(s, g), g)
        bare = r < 520 + 60 * math.sin(3 * a)
        w.plate(p, up, T.round_about(U, 1.3 * m_), (72, 14, 78), pale if bare else leaf_)
        if m_ % 40 == 0:
            w.sow(p + up * 14, up, W.BED)
        if not bare and m_ % 2 and clear(p + up * 80, 260):
            for q in range(4):
                h = W.unit(up + T.round_about(up, 1.6 * q + m_) * 0.5)
                H = 110 + 60 * abs(math.sin(m_))
                w.rod([p + h * H * t for t in (0.1, 0.55, 1.0)], 22, 11, H * 0.45, leaf_, taper=lambda t: 1.2 - 0.7 * t)
    w.part = "briar"                                            # the hedge that has started to grow round all this
    for q in range(9):
        a0 = math.tau * q / 9 + 0.2
        f = lambda t: P(math.cos(a0 + 0.55 * t), 0, math.sin(a0 + 0.55 * t)) * (900 + 60 * math.sin(3 * t + q)) + U * (-690 + (560 + 90 * math.sin(2 * q)) * math.sin(math.pi * t))
        path = [v for v in (f(t) for t in np.linspace(0, 1, 22)) if np.linalg.norm(v) < 1130 and clear(v, 290)]
        if len(path) < 5:
            continue
        w.rod(path, 26, 24, 52, red)
        for k, v in enumerate(path[1:]):
            o = T.round_about(W.unit(v), 2.4 * k)
            w.plate(v + o * 34, np.cross(o, W.unit(v)), o, (14, 13, 52), red)
            if k % 2:
                T.leaf(w, v - o * 14, -o, W.unit(v), 80, 54, leaf_, fold=0.3, thick=11)
    for d in T.spread(14, 257, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(330, 400, 990).tolist(), "target": P(0, 40, 0).tolist(), "fov": 112},
    "caterpillar": {"pos": P(-640, 330, 850).tolist(), "target": P(0, 0, 0).tolist(), "fov": 104},
    "stalk": {"pos": P(330, 860, 640).tolist(), "target": P(0, 160, 0).tolist(), "fov": 108},
    "below": {"pos": P(-560, -640, 660).tolist(), "target": P(0, 0, 0).tolist(), "fov": 108},
}
PARTS = {"nucleus": "SeedHead", "membrane": "Tendrils", "cytoplasm": ("Orchard", "layers"), "sky": "Justacheckup"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Butterfly", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Hornet", "Charge"), ("LeafInsect", "Mass"))]
HIVES = []
