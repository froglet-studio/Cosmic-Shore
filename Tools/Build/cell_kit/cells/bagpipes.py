"""A set of bagpipes put down among thistles, still full, with the core where the breath is.

Everybody within a mile is being very quiet and hoping.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "bagpipes"
SEED = 1873
NAME = "Nobody Asked"
DESCRIPTION = "The piper put them down for a moment to take a stone out of a shoe, and three people he had never met ran off with him. They are still full. Fly in where the seam has gone, round the core inside the bag, and out between the cords, then follow the big drone up to the top and look down the hole. There is a last note in there. Leave it where it is."
ORIGIN = {
    "maker": "a farmer with one sheep too many",
    "today": "the core of a cell gives out light and no sound",
    "needs": "a dead fauna that is mostly breath, and plays one long chord when a pilot flies out of it",
}
U = W.unit(np.array([0.1, 0.98, 0.13]))
G = W.unit(np.array([0.68, -0.17, 0.71]) - U * (np.array([0.68, -0.17, 0.71]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 830.0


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
    leaf_, cloth_, bone = W.TEAMS
    w.part = "bag"                                              # a pear on its side, in a check
    n, m = 44, 28
    A = 735
    def bag(v, a):
        x = math.cos(math.pi * v)
        r = 560 * math.sin(math.pi * v) ** 0.72 * (1 + 0.10 * x)
        return P(A * x, -20 + r * math.sin(a) * 0.98 + 60 * x * x * x, r * math.cos(a))
    us, vs = np.linspace(0.05, 0.955, m + 1), np.linspace(0, math.tau, n + 1)
    def check(i, j):
        if i % 7 == 3 or j % 11 == 5:
            return bone
        return cloth_ if (i % 7 < 3) == (j % 11 < 5) else leaf_
    def seam(i, j):                                             # split along the front
        c = ((i + 0.5) / m - 0.47) / 0.21
        a = (vs[j] + vs[j + 1]) / 2
        a = (a + math.pi) % math.tau - math.pi
        return c * c + ((a + 0.12) / 0.62) ** 2 < 1
    T.sheet(w, bag, us, vs, check, skip=seam, thick=11)
    w.part = "stitches"
    for k in range(20):
        t = math.tau * k / 20
        v, a = 0.05 + 0.905 * (0.47 + 0.235 * math.cos(t)), -0.12 + 0.70 * math.sin(t)
        p, q = bag(v, a), bag(v - 0.02 * math.cos(t), a - 0.08 * math.sin(t))
        o = W.unit(p + U * 20)
        w.plate(p + o * 20, o, W.unit(q - p), (15, 15, 66), bone)
    def tube(path, prof, dom, step=44, n_=11):
        T.stem(w, W.resample(path, step), prof, n_, step, dom, thick=13)
    def ferrule(p, d, r, deep=30):
        w.ring(p, d, r, deep, 26, max(9, int(math.tau * r / 26)), bone)
    # three drones over the shoulder that is not there
    w.part = "drones"
    for k, (s0, lean, L, r) in enumerate(((330, 0.30, 560, 52), (90, 0.06, 470, 43), (-130, -0.16, 440, 40))):
        d = W.unit(U + S * lean - G * 0.16)
        base = P(s0, 505, -70 - 20 * k)
        L = min(L, max(v for v in range(200, 700, 10) if np.linalg.norm(base + d * v) < 1110))
        tube([base + d * v for v in np.linspace(-10, L, 9)], lambda t, r=r: r * (1 + 0.16 * math.sin(3 * math.tau * t) ** 2) * (0.92 if t < 0.55 else 1.18), cloth_, 38)
        for t in (0.02, 0.30, 0.56, 0.80):
            ferrule(base + d * L * t, d, r * 1.42)
        T.turned(w, base + d * (L - 6), d, lambda t, r=r: (r * (1.2 + 0.75 * t ** 2), 66 * t), 15, 2, bone, thick=15)
    w.part = "cords"                                            # and the tasselled cord that ties them together
    tops = [P(460, 860, -130), P(130, 850, -150), P(-190, 830, -170)]
    for a, b in zip(tops, tops[1:]):
        for z in (0, 1):
            w.rod([a + (b - a) * t - U * (90 + 50 * z) * math.sin(math.pi * t) + G * (60 + 16 * z) for t in np.linspace(0, 1, 13)], 16, 16, 31, leaf_)
    for c in (P(300, 700, -10), P(-30, 690, -20)):
        T.turned(w, c, -U, lambda t: (28 * math.sin(math.pi * (0.15 + 0.7 * t)), 44 * t), 9, 3, bone, thick=13)
        for q in range(8):
            o = T.round_about(U, math.tau * q / 8)
            w.rod([c - U * (44 + v) + o * (16 + 0.12 * v) for v in (0, 40, 80)], 12, 12, 36, leaf_)
    w.part = "blowpipe"
    base, d = P(620, 330, 60), W.unit(P(0.62, 0.72, 0.30))
    L = 300
    tube([base + d * v for v in np.linspace(-20, L, 7)], lambda t: 38 - 10 * t, cloth_, 38, 9)
    for t in (0.0, 0.45, 0.96):
        ferrule(base + d * L * t, d, 54 - 12 * t)
    w.part = "chanter"                                          # with its holes, and a flared foot
    base, d = P(-700, -60, 150), W.unit(P(-0.42, -0.80, 0.42))
    L = max(v for v in range(200, 700, 10) if np.linalg.norm(base + d * v) < 1090)
    tube([base + d * v for v in np.linspace(-20, L, 10)], lambda t: 34 + 16 * t, cloth_, 38, 9)
    side = W.unit(G - d * (G @ d))
    for t in (0.0, 0.94):
        ferrule(base + d * L * t, d, 58 + 14 * t)
    T.turned(w, base + d * L, d, lambda t: (52 + 40 * t, 50 * t), 15, 2, bone, thick=15)
    for k in range(7):
        w.ring(base + d * L * (0.16 + 0.10 * k) + side * 56, side, 14, 12, 14, 7, bone)
    # thistles, who were here first
    w.part = "thistles"
    for k in range(26):
        a = 2.4 * k + 0.5
        r = 890 + 70 * math.sin(2.2 * k)
        s, g = r * math.cos(a), r * math.sin(a)
        p = P(s, land(s, g), g)
        up = W.unit(U - P(s, 0, g) / 2300)
        h = 330 + 190 * math.sin(3.1 * k)
        c = p + up * h
        if np.linalg.norm(p) > 1140 or not clear(c, 360) or not clear(p + up * h * 0.5, 330) or (s < -560 and g > 0):
            continue
        w.rod([p + up * v + T.round_about(up, k) * 14 * math.sin(v / 70) for v in np.linspace(6, h, max(3, int(h / 42)))], 22, 22, 39, leaf_)
        R = 62 + 14 * math.sin(k)
        T.turned(w, c - up * 10, up, lambda t: (R * math.sin(math.pi * (0.10 + 0.72 * t)), R * 1.7 * t), 13, 5, leaf_, thick=13)
        for q in range(16):                                     # spines, and the shock of purple on top
            o = T.round_about(up, 2.4 * q)
            b = c + up * R * (0.25 + 0.9 * q / 16) + o * (R + 20)
            w.plate(b, np.cross(o, up), W.unit(o + up * 0.4), (11, 11, 42), bone)
        for q in range(19):
            o = T.round_about(up, 2.4 * q)
            f = 0.75 * math.sqrt((q + 0.5) / 19)
            h_ = W.unit(up + o * f)
            w.plate(c + up * R * 1.55 + o * f * R * 0.75 + h_ * R * 0.75, np.cross(o, h_), h_, (16, 14, R * 1.35), cloth_)
        for q in range(max(2, int(h / 110))):                   # and leaves that mean it
            o = T.round_about(up, 2.4 * q + k)
            b = p + up * (40 + 100 * q)
            for j in range(4):
                x = b + W.unit(o + up * 0.5) * (30 + 42 * j)
                for z in (-1, 1):
                    y = W.unit(np.cross(up, o) * z + o * 0.8 + up * 0.3)
                    w.plate(x + y * 30, np.cross(y, o), y, (24, 12, 58 - 8 * j), leaf_)
    w.part = "stone"                                            # the one out of the shoe, for scale
    c = P(-300, land(-300, 760) + 40, 760)
    T.turned(w, c - U * 30, U, lambda t: (74 * math.sin(math.pi * (0.12 + 0.76 * t)), 78 * t), 12, 4, bone, thick=14)
    w.part = "ground"
    floor(w, leaf_, 540, 0.4)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(-90, 130, 1120).tolist(), "target": P(0, 90, 0).tolist(), "fov": 116},
    "drones": {"pos": P(690, 590, 660).tolist(), "target": P(0, 170, 0).tolist(), "fov": 112},
    "chanter": {"pos": P(-960, 90, 560).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
    "behind": {"pos": P(-330, 380, -980).tolist(), "target": P(0, 60, 0).tolist(), "fov": 112},
}
PARTS = {"nucleus": "Radiolarian", "membrane": "Tussock", "cytoplasm": ("Pappus", "layers"), "sky": "Gauze"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Hummingbird", "Mass"), ("Ant", "Charge"))]
HIVES = []
