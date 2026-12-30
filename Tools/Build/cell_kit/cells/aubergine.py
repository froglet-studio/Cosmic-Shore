"""One aubergine that grew a nose. It is hanging upside down in a hat, and the core is the nose.

He was always going to be in a photograph.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "aubergine"
SEED = 3253
NAME = "It Is Just How He Grew"
DESCRIPTION = "One in every few thousand of them does it. All the others in the crate are perfectly smooth, they are very elegant, they go to a restaurant. And then there is one with a nose. It is a big nose. It is right in the middle. He has got a little green hat on that he cannot take off, and he has been held up in every kitchen he was ever in, and somebody has said, oh look at him, and somebody has gone to get the camera. He does not mind it. He used to mind it. But he has noticed that they put the others in the oven quite early on, and that he has been on the windowsill since a week last Thursday. And lately the nose has started to glow. Fly round it. Go in at one nostril of the thing, so to speak, once round behind the smile, and out past the ear. He has a lovely smile. People never mention it."
ORIGIN = {
    "maker": "a warm wet week, and one cell that divided when it should not have",
    "today": "a flora grows the way its species grows, every time",
    "needs": "a flora that now and then grows one part wrong, and lives longer because of it",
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
    leaf_, face_, skin = W.TEAMS
    ok = lambda p: 446 < np.linalg.norm(p) < 1104 and clear(p, 190)
    mid = lambda B, i: (B[i] + B[i + 1]) / 2
    na, nv = 52, 36
    A, V = np.linspace(0, math.tau, na + 1), np.linspace(0.03, 0.985, nv + 1)
    def f(a, v, m=0.0):                                         # narrow under the hat, and a great deal of chin
        y = 720 - 1560 * v
        r = 330 + 400 * math.sin(math.pi / 2 * min(1, 1.45 * v)) ** 1.6
        r *= math.sqrt(max(0.0, 1 - max(0, (v - 0.56) / 0.44) ** 2.4))
        r = max(r, 1.0) + m
        return P(r * math.sin(a) + 50 * math.sin(2.4 * v), y, r * math.cos(a) * 0.95 - 30)
    def on(x, y, out):                                          # a point of the face, this far proud of the skin
        v = (720 - y) / 1560
        rr = np.linalg.norm(f(math.pi / 2, v) - f(-math.pi / 2, v)) / 2
        x0 = 50 * math.sin(2.4 * v)
        q = max(-1, min(1, (x - x0) / rr))
        return P(x, y, 0.95 * rr * math.sqrt(1 - q * q) - 30 + out)
    nose = lambda p: p @ G > 0 and math.hypot(p @ S, p @ U) < 238
    ear = lambda a, v: math.cos(a) < -0.35 and 0.30 < v < 0.80 and int(a / math.tau * na) % 7 > 1
    w.part = "great skin"
    T.sheet(w, f, A, V, skin, thick=7, skip=lambda i, j: nose(f(mid(A, i), mid(V, j))) or ear(mid(A, i), mid(V, j)) or not ok(f(mid(A, i), mid(V, j))))
    w.part = "great rim"                                        # where the nose comes out
    for i in range(26):
        a = math.tau * i / 26
        o = S * math.cos(a) + U * math.sin(a)
        p = on(266 * math.cos(a), 266 * math.sin(a), 30)
        if ok(p):
            w.plate(p, W.unit(G + 0.5 * o), np.cross(G, o), (52, 17, 68), face_)
    w.part = "great eyes"                                       # small, close together, very kind
    for m in (-1, 1):
        c = on(m * 150, 385, 46)
        n_ = W.unit(G + 0.3 * m * S + 0.2 * U)
        x = W.unit(S - n_ * (S @ n_)); y = np.cross(n_, x)
        for i in range(12):
            a = math.tau * i / 12
            o = x * math.cos(a) + y * math.sin(a)
            w.plate(c + o * 62, n_, np.cross(n_, o), (30, 15, 32), face_)
        w.plate(c + n_ * 14 - U * 12, n_, y, (46, 24, 56), face_)
    w.part = "great brows"
    for m in (-1, 1):
        run = [on(m * x, 480 + 34 * math.sin((x - 60) / 210 * math.pi) - 0.10 * (x - 60), 50) for x in range(70, 270, 26)]
        w.rod(W.resample(run, 32), 34, 22, 30, face_, normal=G)
    w.part = "great smile"
    run = [on(x, -345 - 105 * (1 - (x / 330) ** 2), 48) for x in range(-330, 331, 30)]
    w.rod(W.resample(run, 34), 60, 22, 32, face_, normal=G)
    for m in (-1, 1):
        run = [on(m * (334 + 30 * math.sin(t)), -335 + 52 * math.sin(t), 48) for t in np.linspace(-1.1, 1.1, 5)]
        w.rod(W.resample(run, 30), 36, 22, 28, face_, normal=W.unit(G + S * m))
    w.part = "great hat"                                        # cannot be taken off
    n = 40
    AA, VV = np.linspace(0, math.tau, n + 1), np.linspace(0, 1, 9)
    def hat(a, v):
        pt = abs(math.sin(2.5 * a)) ** 0.7                      # five points, turned up at the ends
        r = 90 + 330 * v ** 0.8 + 120 * v * pt
        return P(r * math.sin(a) + 20, 850 - 60 * v - 210 * v * v * (0.45 + 0.75 * pt) + 90 * max(0, v - 0.75) / 0.25 * pt, r * math.cos(a) * 0.95 - 30)
    T.sheet(w, hat, AA, VV, leaf_, thick=17, skip=lambda i, j: not ok(hat(mid(AA, i), mid(VV, j))))
    w.part = "great stalk"
    T.stem(w, W.resample([P(20, 870, -30), P(40, 960, -60), P(120, 1040, -140)], 27), lambda t: 74 - 10 * t, 9, 26, leaf_, thick=13)
    w.part = "crate"                                            # the smooth ones
    for q, (s, g, k, tilt) in enumerate(((-900, -20, 0.21, 0.2), (910, -60, 0.21, -0.2), (-820, -360, 0.23, 0.15), (830, -390, 0.23, -0.1), (-560, -740, 0.25, 0.2), (540, -760, 0.25, -0.2), (0, -950, 0.25, 0.1), (-300, -900, 0.24, 0.1), (300, -900, 0.24, -0.1))):
        ax = W.unit(U + S * tilt)
        lo = land(s, g)
        c = P(s, lo + 760 * k + 130, g)
        if not clear(c, 330) or np.linalg.norm(c) > 1010:
            continue
        w.part = "crate"
        T.turned(w, c - ax * 700 * k, ax, lambda v, k=k: ((330 + 330 * math.cos(math.pi / 2 * min(1, max(0, v))) ** 1.2) * k * math.sin(math.pi * min(0.5, 0.06 + 1.6 * v)) ** 0.7, 1400 * k * v), 12, 10, face_, thick=15)
        w.part = "crate hats"
        t_ = c + ax * 720 * k
        for j in range(5):
            o = T.round_about(ax, math.tau * j / 5 + q)
            if np.linalg.norm(t_ + o * 200 * k) < 1090:
                T.leaf(w, t_ + o * 30 * k, W.unit(o - 0.75 * ax), ax, 480 * k, 150 * k, leaf_, fold=0.15, thick=11)
        if np.linalg.norm(t_ + ax * 90) < 1090:
            w.rod([t_, t_ + ax * 90], 34, 30, 44, leaf_)
    w.part = "flowers"                                          # which is where they all start, with a nose, every one
    for q in range(16):
        a, r = q * W.GOLDEN + 1, 480 + 470 * ((q * 0.7549) % 1)
        s, g = r * math.cos(a), r * math.sin(a)
        c = P(s, land(s, g) + 70, g)
        if np.linalg.norm(c) < 1080 and clear(c, 260):
            for j in range(5):
                o = T.round_about(U, math.tau * j / 5 + q)
                w.plate(c + o * 46, W.unit(U - 0.4 * o), o, (62, 11, 78), face_)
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
    first(w, "great eyes", "great brows", "great smile", "great rim")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, 30, 1116).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(700, 60, 860).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-470, 700, 730).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
    "low": {"pos": P(-300, -500, 950).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Pomegranate", "membrane": "Mobiles", "cytoplasm": ("Upsidedownday", "even"), "sky": "Untildark"}
FLORA = [
    {"species": "Maize", "element": "Mass", "count": 2, "cap": 3, "sites": W.WATER, "scale": 0.4},
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Cassida", "Time"), ("Beetle", "Mass"), ("Wisp", "Space"), ("Ant", "Charge"), ("GiraffeWeevil", "Time"), ("Wisp", "Charge"))]
HIVES = []
