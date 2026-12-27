"""One maple key on its way down, a pair of veined wings with the core where the two of them meet.

There are two seeds in it and one idea.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "maplekey"
SEED = 2477
NAME = "Nobody Is Flying This"
DESCRIPTION = "There are two of them in there, one on each side, and each of them thinks that it is the other one who is flying it. It is going round and round. It has been going round and round since the tree let go. They have been over the hedge and the road, and past a window where somebody looked up, and neither of them has liked to ask. It will be all right. It always comes down. Fly in at the front where the two seeds meet, round the core, out along one great wing by the ribs, and off the tip with the spin."
ORIGIN = {
    "maker": "a big tree that does not want its children standing in its light",
    "today": "the seeds of a flora fall where they fall",
    "needs": "a flora whose seeds come down spinning on wings of their own, and drift further in a wind",
}
U = W.unit(np.array([0.02, 0.99, 0.04]))
G = W.unit(np.array([0.69, -0.05, 0.72]) - U * (np.array([0.69, -0.05, 0.72]) @ U))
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



KX = np.linspace(0, 1, 41)
_K = lambda v: np.convolve(np.pad(np.interp(KX, [0, 0.25, 0.5, 0.72, 0.88, 1], v), 5, mode="edge"), np.ones(11) / 11, "valid")
KS, KH = _K([60, 440, 800, 1010, 1075, 1040]), _K([560, 740, 680, 440, 110, -230])


def key(w, c, k, x, y, n, skin, vein, seed, nt=30, nv=11, ribs=10, thick=10, pods=True):
    """A pair of winged seeds about c, k its size: x sideways, y the way the wings rise, n the way it faces."""
    ok = lambda p: 424 < np.linalg.norm(p) < 1122
    part = w.part
    for e in (-1, 1):
        def spine(t):                                           # the stiff front edge, which does all the work
            X = np.interp(t, KX, KS)
            Y = np.interp(t, KX, KH)
            return x * e * X + y * Y + n * (70 * math.sin(math.pi * t) - 50 * e * t)
        def f(v, t):
            p = spine(t)
            d = W.unit(spine(min(1, t + 0.02)) - spine(max(0, t - 0.02)))
            o = W.unit(np.cross(n, d))
            wd = np.interp(t, [0, 0.10, 0.30, 0.55, 0.80, 0.94, 1], [60, 190, 380, 560, 580, 430, 170])
            q = p + inward(p, o) * wd * v + n * (30 * math.sin(3.1 * v + 5 * t) * v - 60 * v * v)
            return c + q * k
        def inward(p, o):
            return -o if (o @ p) > 0 else o
        w.part = part + " wings"
        T.sheet(w, f, np.linspace(0, 1, nv), np.linspace(0, 1, nt), skin, thick=thick,
                skip=lambda i, j, f=f: (pods and np.linalg.norm(f((i + 0.5) / (nv - 1), (j + 0.5) / (nt - 1)) - c) < 530 * k) or not ok(f((i + 0.5) / (nv - 1), (j + 0.5) / (nt - 1))) or not clear(f((i + 0.5) / (nv - 1), (j + 0.5) / (nt - 1)), 170))
        w.part = part + " edge"
        pts = [f(-0.06, t) for t in np.linspace(0, 0.98, 40)]
        w.rod([p for p in W.resample(pts, 42 if k > 0.5 else 32) if ok(p) and clear(p, 200)], max(16, 52 * k), max(14, 40 * k), 41 if k > 0.5 else 31, seed)
        if ribs:                                                # they all leave the edge together and fan out
            w.part = part + " ribs"
            for q in range(ribs):
                t0 = 0.02 + 0.60 * q / ribs
                pts = [f(0.04 + 0.92 * s, min(0.985, t0 + (0.16 + 0.24 * q / ribs) * s ** 1.6)) + n * 26 for s in np.linspace(0, 1, 14)]
                pts = [p for p in pts if np.linalg.norm(p - c) > 545 * k]
                if len(pts) < 3:
                    continue
                w.rod([p for p in W.resample(pts, 38) if ok(p) and clear(p, 200)], 15, 12, 37, vein, taper=lambda t: 1 - 0.4 * t)
        if pods:
            w.part = part + " pods"
            z = np.cross(x, y)
            def g(a, b):
                r = 472 + 30 * math.sin(math.pi * min(1, b / 1.5)) + 7 * math.cos(9 * a)
                d = x * e * math.cos(b) + (y * math.cos(a) + z * math.sin(a)) * math.sin(b)
                return c + d * r * k * (1 + 0.10 * math.cos(b) ** 4)
            T.sheet(w, g, [math.tau * i / 30 for i in range(31)], np.linspace(0.04, 1.44, 12), seed, thick=12,
                    skip=lambda i, j, g=g: W.unit(g(math.tau * (i + 0.5) / 30, 0.04 + 1.40 * (j + 0.5) / 11) - c) @ n > 0.52 or W.unit(g(math.tau * (i + 0.5) / 30, 0.04 + 1.40 * (j + 0.5) / 11) - c) @ y > 0.34)
    w.part = part


def maple(w, c, d, n, r, dom, vein=None):
    """A maple leaf, five points, lying at c and pointing along d."""
    s = np.cross(n, d)
    for a, L in ((0, 1.0), (0.85, 0.82), (-0.85, 0.82), (1.85, 0.50), (-1.85, 0.50)):
        o = d * math.cos(a) + s * math.sin(a)
        T.leaf(w, c + o * r * 0.10, o, W.unit(n + 0.1 * o), r * L, r * 0.36, dom, fold=0.10, thick=11)
        if vein:
            w.rod([c + o * r * 0.12 + n * 22, c + o * r * L * 0.8 + n * 20], 11, 10, 34, vein)


def build(w):
    leaf_, rib, skin = W.TEAMS
    n = W.unit(G * 0.90 + U * 0.42)
    x = W.unit(S * 0.99 + U * 0.12)
    x = W.unit(x - n * (x @ n))
    y = np.cross(n, x)
    y = y if y @ U > 0 else -y
    w.part = "key"
    key(w, U * 0, 1.0, x, y, n, skin, leaf_, rib)
    w.part = "stem"                                             # where it used to be held
    w.rod([-y * 590 - n * 20, -y * 700 - n * 30, -y * 790 + x * 40 - n * 60], 40, 34, 40, leaf_)
    w.part = "others"
    for q, (s, u, g, k, a) in enumerate(((-700, 560, -330, 0.18, 0.5), (690, 620, -300, 0.17, -0.4), (120, 900, -330, 0.17, 0.2), (-330, 660, -700, 0.16, -0.7), (520, 230, -790, 0.17, 0.8), (-800, 60, -330, 0.17, -0.2), (830, -30, -260, 0.17, 0.3))):
        c = P(s, u, g)
        if np.linalg.norm(c) > 1000:
            c = c * 1000 / np.linalg.norm(c)
        nn = W.unit(G + 0.5 * U + 0.4 * S * math.sin(3 * q))
        xx = W.unit(np.cross(U, nn))
        yy = np.cross(nn, xx)
        xx, yy = xx * math.cos(a) + yy * math.sin(a), yy * math.cos(a) - xx * math.sin(a)
        key(w, c, k, xx, yy, nn, skin, leaf_, rib, nt=9, nv=5, ribs=0, thick=11, pods=False)
        for e in (-1, 1):
            T.turned(w, c + xx * e * 60 * k, xx * e, lambda t: (250 * k * math.sin(math.pi * (0.10 + 0.82 * t)) + 5, 520 * k * t), 9, 5, leaf_, thick=11)
        for m in range(5):                                      # each on its own string of air
            p = c + U * (70 + 46 * m) + S * 26 * math.sin(2.2 * m + q)
            if np.linalg.norm(p) < 1100:
                w.rod([p, p + U * 26], 10, 10, 26, rib)
    w.part = "fallen"
    for q in range(20):
        a = 2.39996 * q + 0.6
        r = 260 + 480 * math.sqrt((q + 0.5) / 20)
        s, g = r * math.cos(a), r * math.sin(a)
        c = P(s, land(s, g) + 34, g)
        if not clear(c, 230) or not 600 < np.linalg.norm(c) < 1080:
            continue
        nn = W.unit(U + 0.24 * S * math.sin(2 * q) + 0.24 * G * math.cos(3 * q))
        d = W.unit(np.cross(nn, P(math.cos(5 * q), 0, math.sin(5 * q))))
        maple(w, c, d, nn, 118 + 22 * math.sin(q), skin if q % 3 else leaf_, rib)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 940 or foot @ G > 200):
            tree(w, foot, 980, 48, rib, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 940 or p @ G > 200):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(-90, 420, 1060).tolist(), "target": P(0, 60, 0).tolist(), "fov": 122},
    "above": {"pos": P(330, 960, 520).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
    "side": {"pos": P(1080, -200, 420).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
    "below": {"pos": P(-330, -500, 960).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Dirigible", "membrane": "Airport", "cytoplasm": ("Samara", "layers"), "sky": "Cloudtops"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Beetle", "Mass"), ("Dragonfly", "Space"), ("Hornet", "Charge"), ("Butterfly", "Space"))]
HIVES = []
