"""One bishop's cap cactus, a five-ribbed star of speckled stone with one side open, the core inside and a flower on its head.

He said he would only be a minute.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "bishopscap"
SEED = 3271
NAME = "He Said He Would Only Be a Minute"
DESCRIPTION = "It is in a stony place in Mexico, sitting on the ground, and it looks exactly like a bishop's hat. It has five sides and it comes up to a point, and it is grey, with little white specks on, like old stone in a church. There are no prickles on it. It has no leaves. It does not do anything. And you do begin to think that it is not a hat that somebody has left, it is a hat with somebody in it. He went in to have a think. He said he would only be a minute. And that was some time ago, and there are smaller hats now, all round, in order, waiting for him to come out, and nobody likes to knock. But there is a light on in there, and once a year, at the very top, a flower. Fly in by the open side, round the light, up under the point, and out again between the ribs. You might just ask if he wants anything."
ORIGIN = {
    "maker": "forty dry years, and a great deal to think over",
    "today": "a flora is all outside, with its heart in the open air",
    "needs": "a flora that is a room, with walls, and one side it leaves open in case of visitors",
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
    leaf_, trim, stone = W.TEAMS
    ok = lambda p: 446 < np.linalg.norm(p) < 1104 and clear(p, 190)
    mid = lambda B, i: (B[i] + B[i + 1]) / 2
    f0 = math.pi / 2                                            # the open side is a valley between two ribs, facing us
    def star(a):
        return abs(math.cos(2.5 * (a - f0) + math.pi / 2)) ** 1.25
    def f(a, v, m=1.0, k=1.0, c=None):
        th = math.pi * (0.965 - 0.95 * v)
        body = 900 * math.sin(th) ** (0.80 if v < 0.5 else 0.80 + 1.3 * (v - 0.5)) * (0.62 + 0.38 * star(a))
        y = -640 * math.cos(math.pi * v) * (1 if v < 0.5 else 1.40) - 40
        p = P(body * m * math.cos(a), y * m, body * m * math.sin(a)) * k
        return p if c is None else c + p
    na, nv = 60, 26
    A, V = np.linspace(0, math.tau, na + 1), np.linspace(0, 1, nv + 1)
    gap = lambda a, v: abs((a - f0 + math.pi) % math.tau - math.pi) < 0.50 * math.sin(math.pi * min(1, max(0, (v - 0.14) / 0.72))) ** 0.6 and 0.14 < v < 0.86
    side = lambda a, v: abs((a - f0) % math.tau - math.tau * 2 / 5) < 0.17 and 0.40 < v < 0.66 or abs((a - f0) % math.tau - math.tau * 3 / 5) < 0.17 and 0.40 < v < 0.66
    w.part = "great hat"
    T.sheet(w, f, A, V, stone, thick=8, skip=lambda i, j: gap(mid(A, i), mid(V, j)) or side(mid(A, i), mid(V, j)) or not ok(f(mid(A, i), mid(V, j))))
    w.part = "great ribs"                                       # braid, on the seams
    for q in range(5):
        a = f0 + math.tau * (q + 0.5) / 5
        o = P(math.cos(a), 0, math.sin(a))
        run = [f(a, v) + o * 34 for v in np.linspace(0.06, 0.95, 26)]
        run = [p for p in W.resample(run, 46) if ok(p)]
        for z, p in enumerate(run):
            w.plate(p, o, U, (62, 30, 36), trim)
    w.part = "great door"                                       # the edge of the open side, a pointed arch
    for z in (-1, 1):
        run = []
        for v in np.linspace(0.15, 0.855, 26):
            d = 0.50 * math.sin(math.pi * min(1, max(0, (v - 0.14) / 0.72))) ** 0.6
            run.append(f(f0 + z * (d + 0.02), v, 1.045))
        run = [p for p in W.resample(run, 44) if ok(p)]
        w.rod(run, 44, 24, 42, trim, normal=G)
    w.part = "great specks"                                     # like old stone in a church
    for i in range(420):
        a, v = i * W.GOLDEN, 0.10 + 0.80 * ((i * 0.7549) % 1)
        if gap(a, v) or gap(a + 0.08, v) or gap(a - 0.08, v) or side(a, v) or star(a) > 0.80:
            continue
        p = f(a, v); e = 0.012
        n_ = W.unit(np.cross(f(a + e, v) - p, f(a, v + e) - p)); n_ = n_ if n_ @ p > 0 else -n_
        if ok(p + n_ * 46):
            w.plate(p + n_ * 46, n_, T.round_about(n_, i), (34, 16, 34), leaf_)
    w.part = "great flower"                                     # once a year
    top = P(0, 868, 0)
    for r_, L, el, m_ in ((40, 250, 0.45, 13), (28, 200, 1.0, 10)):
        for j in range(m_):
            o = T.round_about(U, math.tau * j / m_ + r_)
            d = W.unit(o + el * U)
            if np.linalg.norm(top + o * r_ + d * L) < 1104 and clear(top + d * L, 200):
                T.leaf(w, top + o * r_ + U * 14, d, U, L, 64, trim, fold=0.15, thick=11)
    w.part = "great flower heart"
    T.turned(w, top + U * 30, U, lambda v: (46 * math.sin(math.pi * (0.2 + 0.7 * v)), 110 * v), 8, 4, leaf_, thick=12)
    w.part = "chapter"                                          # in order, waiting
    for q in range(17):
        a = math.radians(-196 + 13.6 * q) if q < 17 else 0
        r = 830 + 70 * (q % 2)
        s, g = r * math.cos(a), r * math.sin(a)
        k = 0.17 + 0.05 * abs(math.sin(1.3 * q))
        c = P(s, max(land(s, g), -640) + 700 * k, g)
        if not clear(c, 300) or np.linalg.norm(c) > 1015 or np.linalg.norm(c) < 800:
            continue
        w.part = "chapter"
        aa, vv = np.linspace(0, math.tau, 21), np.linspace(0.05, 0.98, 8)
        T.sheet(w, lambda a_, v, c=c, k=k: f(a_, v, 1.0, k, c), aa, vv, lambda i, j: trim if i % 4 in (1, 2) else stone, thick=10, skip=lambda i, j, c=c, k=k: not ok(f(mid(aa, i), mid(vv, j), 1.0, k, c)))
    w.part = "stones"
    for i in range(110):
        a, r = i * W.GOLDEN + 0.5, 1000 * math.sqrt((i + 0.5) / 110)
        s, g = r * math.cos(a), r * math.sin(a)
        p = P(s, land(s, g) + 52, g)
        if np.linalg.norm(p) < 1105 and clear(p, 210):
            w.plate(p, U, T.round_about(U, 2 * i), (50 + 20 * (i % 3), 34, 60), stone if i % 4 else trim)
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
    first(w, "great specks", "great flower", "great ribs", "great door")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-60, 60, 1114).tolist(), "target": P(0, 40, 0).tolist(), "fov": 122},
    "side": {"pos": P(860, 200, 680).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
    "above": {"pos": P(-500, 860, 500).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
    "low": {"pos": P(-340, -500, 930).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Leaveitwithme", "membrane": "Canyon", "cytoplasm": ("Drought", "layers"), "sky": "Allintogether"}
FLORA = [
    {"species": "Lithops", "element": "Mass", "count": 3, "cap": 5, "sites": W.WATER, "scale": 0.5},
    {"species": "Hoodia", "element": "Charge", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Ant", "Space"), ("Wisp", "Time"), ("Echidna", "Mass"), ("Wisp", "Charge"), ("Beetle", "Time"))]
HIVES = []
