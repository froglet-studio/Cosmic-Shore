"""A suitcase open on the ground in a wood, neatly packed, with the core on the top where you put the last thing.

There is a label on it for somewhere that has changed its name.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "suitcase"
SEED = 2053
NAME = "Did You Pack This Yourself"
DESCRIPTION = "Two shirts, five pairs of socks for four days, a toothbrush, and a book that has been on every holiday and never been past page nine. The last thing went in on the top, and it will not shut. Fly in over the clasps, round the core, up behind the pocket in the lid, and out by the handle. There are stickers on the outside from all the places that it has been to. The wood is not one of them yet."
ORIGIN = {
    "maker": "somebody who likes to be at the station an hour before",
    "today": "a pilot takes nothing from one cell to the next",
    "needs": "a dead flora with a lid, that remembers one thing from every cell you have been to",
}
U = W.unit(np.array([-0.04, 0.99, 0.07]))
G = W.unit(np.array([0.71, 0.05, 0.7]) - U * (np.array([0.71, 0.05, 0.7]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 870.0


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



def box(w, c, a, b, h, dom, tile=80, thick=10, skip=()):
    """A hollow box about `c`: half extents a (along S), b (along U), h (along G), tiled; `skip` names faces left off."""
    ax = {"s": (S, a), "u": (U, b), "g": (G, h)}
    for k, (n, d) in ax.items():
        (p, dp), (q, dq) = [ax[j] for j in "sug" if j != k]
        for z in (-1, 1):
            if (k, z) in skip:
                continue
            i, j = max(1, round(2 * dp / tile)), max(1, round(2 * dq / tile))
            for x in range(i):
                for y in range(j):
                    w.plate(c + n * d * z + p * dp * (2 * (x + 0.5) / i - 1) + q * dq * (2 * (y + 0.5) / j - 1), n, q,
                            (2 * dp / i * 0.95, thick, 2 * dq / j * 0.95), dom(k, x, y) if callable(dom) else dom)



def build(w):
    leaf_, cloth, hide = W.TEAMS
    A_, H_, LO, HI = 700.0, 440.0, -770.0, -450.0
    w.part = "case"                                             # the bottom half, in leather, with its corners on
    box(w, P(0, (LO + HI) / 2, 0), A_, (HI - LO) / 2, H_, hide, 74, 15, skip=(("u", 1), ("u", -1)))
    for z in (-1, 1):
        w.rod([P(s, HI + 10, z * H_) for s in np.linspace(-A_, A_, 30)], 32, 24, 46, leaf_)
        w.rod([P(z * A_, HI + 10, g) for g in np.linspace(-H_, H_, 19)], 32, 24, 46, leaf_)
        for q in (-1, 1):                                       # the corners, and their rivets
            for u in (LO + 34, HI - 34):
                w.plate(P(z * (A_ - 40), u, q * (H_ + 18)), G, S, (76, 14, 76), cloth)
                w.plate(P(z * (A_ + 18), u, q * (H_ - 40)), S, G, (76, 14, 76), cloth)
                w.plate(P(z * (A_ - 40), u, q * (H_ + 34)), G, U, (20, 14, 20), hide)
    lid0 = P(0, HI + 26, -H_ - 34)                              # the lid, thrown back
    d = W.unit(P(0, 1, -0.20))
    nn = W.unit(P(0, 0.20, 1))
    LH = 1050.0
    w.part = "lid"
    at = lambda s, v, h: lid0 + S * s + d * v + nn * h
    n, m = 19, 14
    for i in range(n):
        for j in range(m):
            p = at(A_ * (2 * (i + 0.5) / n - 1), LH * (j + 0.5) / m, -110)
            if np.linalg.norm(p) < 1150:
                w.plate(p, nn, d, (2 * A_ / n * 0.95, 14, LH / m * 0.95), hide)
    for j in range(m):
        for z in (-1, 1):
            for h in (-72, -16):
                p = at(z * A_, LH * (j + 0.5) / m, h)
                if np.linalg.norm(p) < 1150:
                    w.plate(p, S, d, (52, 15, LH / m * 0.95), hide)
            p = at(z * A_, LH * (j + 0.5) / m, 22)
            if np.linalg.norm(p) < 1150:
                w.plate(p, nn, d, (32, 24, LH / m * 0.95), leaf_)
    for i in range(n):
        for h in (-72, -16):
            p = at(A_ * (2 * (i + 0.5) / n - 1), LH, h)
            if np.linalg.norm(p) < 1150:
                w.plate(p, d, S, (52, 15, 2 * A_ / n * 0.95), hide)
        p = at(A_ * (2 * (i + 0.5) / n - 1), LH, 22)
        if np.linalg.norm(p) < 1150:
            w.plate(p, nn, S, (32, 24, 2 * A_ / n * 0.95), leaf_)
    w.part = "pocket"                                           # gathered along the top, with a postcard in it
    f = lambda s, v: at(s, 60 + 380 * v, -84 + 24 * abs(math.sin(s / 38)) + 34 * math.sin(math.pi * v))
    T.sheet(w, f, np.linspace(-620, 620, 34), np.linspace(0, 1, 8), cloth, thick=12)
    w.rod([at(s, 452, -58) for s in np.linspace(-620, 620, 28)], 32, 20, 44, leaf_)
    for i in range(5):
        for j in range(3):
            w.plate(at(240 + 42 * i, 506 + 42 * j, -78), nn, W.unit(d + S * 0.0), (39, 13, 39), leaf_ if j == 0 or i == 4 else hide)
    w.part = "straps"
    for z in (-1, 1):
        for h in range(18):
            w.plate(at(z * 330, LH * (h + 0.5) / 18, -134) if h < 18 else 0, nn, d, (62, 14, LH / 18 * 0.94), leaf_) if np.linalg.norm(at(z * 330, LH * (h + 0.5) / 18, -134)) < 1150 else None
        for k in range(5):
            w.plate(P(z * 330, HI - 34 - 58 * k, H_ + 20), G, U, (62, 14, 54), leaf_)
        w.ring(P(z * 330, HI - 70, H_ + 44), G, 44, 18, 18, 10, cloth)
        for k in range(9):                                      # the loose ends, trailing over the front
            t = k / 8
            p = P(z * (330 + 40 * t), HI + 40 + 90 * math.sin(math.pi * t) - 330 * t * t, H_ + 90 + 150 * t)
            w.plate(p, W.unit(G * (0.2 + t) + U * (1 - t)), W.unit(P(0.1 * z, 0.8 - 2.2 * t, 0.7)), (58, 13, 46), leaf_)
    w.part = "handle"
    pts = [P(-120, -590, H_ + 24), P(-110, -580, H_ + 84), P(0, -570, H_ + 104), P(110, -580, H_ + 84), P(120, -590, H_ + 24)]
    w.rod(W.resample(pts, 28), 36, 36, 27, cloth)
    for z in (-1, 1):
        w.ring(P(z * 124, -590, H_ + 26), S, 30, 15, 15, 8, hide)
    c = P(210, -650, H_ + 60)                                   # and its label, on a bit of string
    w.rod([P(126, -596, H_ + 44), P(160, -620, H_ + 56), c + U * 56 - S * 20], 10, 10, 30, leaf_)
    for i in range(2):
        for j in range(4):
            w.plate(c + S * 34 * (i - 0.5) - U * 34 * (j - 0.6), G, U, (32, 13, 32), hide)
    for j in range(3):
        w.plate(c - U * (14 + 26 * j) + G * 16, G, S, (8, 11, 50 - 12 * (j == 2)), cloth)
    w.part = "shirts"                                           # folded, with the collars showing, in two piles
    for z in (-1, 1):
        for lay in range(3):
            u = -700 + 62 * lay
            dom = (cloth, leaf_, hide)[(lay + (z > 0)) % 3]
            for i in range(6):
                for j in range(7):
                    s, g = z * (350 + 92 * (i - 2.5) * 0.98), -330 + 100 * j
                    p = P(s, u + 10 * math.sin(i + j), g)
                    if np.linalg.norm(p) > 440:
                        w.plate(p, U, G, (88, 40, 96), dom)
        c = P(z * 440, -505, 180)
        for q in (-1, 1):
            w.rod([c + S * q * (12 + 70 * t) - G * (70 - 160 * t) + U * 12 * math.sin(3 * t) for t in np.linspace(0, 1, 5)], 48, 15, 40, cloth if z < 0 else leaf_)
        for k in range(4):
            T.turned(w, c + G * (30 - 74 * k * -0.0 - 60 * k) + U * -14, U, lambda t: (13, 22 * t), 7, 1, hide, thick=11)
    w.part = "socks"                                            # rolled in pairs, down the one side
    for k in range(5):
        c = P(-590, -500, -330 + 150 * k)
        T.turned(w, c - S * 50, S, lambda t: (58 * math.sin(math.pi * (0.14 + 0.72 * t)) ** 0.7, 100 * t), 13, 6, lambda i, j, k=k: (cloth, leaf_, hide)[(j // 2 + k) % 3], thick=13)
    w.part = "washbag"                                          # a toothbrush, and the book
    c = P(560, -478, 240)
    e = W.unit(P(0.35, 0.10, -0.93))
    w.rod([c + e * v for v in np.linspace(0, 330, 11)], 22, 15, 31, leaf_)
    for k in range(6):
        w.plate(c + e * (8 + 17 * k) + U * 26, e, U, (24, 11, 34), hide)
    c = P(556, -470, -240)
    box(w, c, 78, 22, 108, lambda k, x, y: leaf_ if k != "u" else cloth, 54, 13)
    w.part = "stickers"                                         # on the outside, all over the back and the ends
    for k in range(9):
        s, v = -520 + 260 * (k % 5) + 60 * math.sin(3 * k), 230 + 350 * (k // 5) + 50 * math.sin(5 * k)
        c = at(s, v, -140)
        if abs(abs(s) - 330) < 80 or np.linalg.norm(c) > 1080:
            continue
        x, y = S * math.cos(0.4 * math.sin(k)) + d * math.sin(0.4 * math.sin(k)), None
        y = W.unit(np.cross(nn, x))
        if k % 3 == 0:
            for r, q_, dom in ((62, 14, cloth), (32, 7, leaf_)):
                w.ring(c, nn, r, 28, 14, q_, dom)
        else:
            for i in range(4):
                for j in range(3):
                    w.plate(c + x * 40 * (i - 1.5) + y * 40 * (j - 1), nn, x, (37, 13, 37), cloth if (j == 1) == (k % 2 == 0) else leaf_)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (abs(foot @ S) < 860 and -650 < foot @ G < 750):
            tree(w, foot, 980, 48, cloth, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (abs(p @ S) < 860 and -650 < p @ G < 750):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(330, 330, 1030).tolist(), "target": P(0, -30, 0).tolist(), "fov": 118},
    "clasps": {"pos": P(-880, 160, 700).tolist(), "target": P(0, -60, 0).tolist(), "fov": 112},
    "above": {"pos": P(460, 920, 460).tolist(), "target": P(0, -60, 0).tolist(), "fov": 112},
    "stickers": {"pos": P(480, 200, -1010).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
}
PARTS = {"nucleus": "Doingthehall", "membrane": "Doorwasopen", "cytoplasm": ("Button", "layers"), "sky": "Everythingtheyown"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Gecko", "Time"), ("TreeFrog", "Charge"))]
HIVES = []
