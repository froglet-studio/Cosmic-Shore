"""One glass slipper, on the bottom steps of a stair that goes up into a wood.

The other one went home. There was nobody to try this one on, so it has been waiting for something to fit.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "slipper"
SEED = 1609
NAME = "It Fits"
DESCRIPTION = "She lost it on the stairs at midnight, and they tried it on everybody. Nobody thought to ask the core. Slide in over the heel and down along the sole, round the core with the light coming through the glass, and out by the toe, where it has chipped. Then go under the arch and up the steps, before somebody with a cushion gets here."
ORIGIN = {
    "maker": "a godmother, in a hurry, out of whatever was to hand",
    "today": "a cell is made to fit whatever lands in it",
    "needs": "a dead flora clear enough to see the light through, that was grown for one foot and no other",
}
U = W.unit(np.array([0.0, 1.0, 0.0]))
G = W.unit(np.array([0.9, 0.0, -0.44]) - U * (np.array([0.9, 0.0, -0.44]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 726.0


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


X = W.unit(S * 0.964 + U * 0.267)                               # from the toe to the heel of the shoe
Y = W.unit(np.cross(G, X)) if np.cross(G, X) @ U > 0 else -W.unit(np.cross(G, X))
SOLE = -470.0


def Q(x, y, z):
    return X * x + Y * y + G * z


def line(x, pts):
    return float(np.interp(x, [p[0] for p in pts], [p[1] for p in pts]))


WIDE = [(-1020, 40), (-960, 130), (-860, 236), (-700, 356), (-500, 446), (-300, 490), (0, 505), (300, 500)]
HIGH = [(-1020, -410), (-900, -300), (-740, -140), (-560, 60), (-430, 170)]


def vamp(x, a, r=0.0):
    """The closed front of the shoe, over the toes."""
    wd, hi = line(x, WIDE) + r, line(x, HIGH) - SOLE + r
    c, s = math.cos(a), math.sin(a)
    return Q(x, SOLE + hi * abs(s) ** 0.82, wd * math.copysign(abs(c) ** 0.8, c))


def quarter(q, t, r=0.0):
    """The open part, from one side of the vamp (-1) round the heel (0) to the other (1); `t` from the sole to the rim."""
    a = q * math.pi / 2
    x = -430 + 1085 * math.cos(a) ** 0.75
    rim = line(x, [(-430, 150), (-310, -90), (-120, -250), (180, -250), (420, -60), (560, 170), (655, 330)])
    z = math.copysign(abs(math.sin(a)) ** 0.62, a) * ((470 + 28 * min(1.0, (x + 430) / 200)) + r) * (1 - 0.06 * t)
    return Q(x + r * math.cos(a) + 30 * t * math.cos(a), SOLE + (rim - SOLE) * t, z)


def build(w):
    glass, rose, gold = W.TEAMS
    chip = lambda x, a: math.hypot((x + 800) / 110, (a - 2.0) / 0.42) < 1 or math.hypot((x + 520) / 80, (a - 0.7) / 0.22) < 1
    w.part = "vamp"
    xs, an = np.linspace(-1015, -430, 12), np.linspace(0.0, math.pi, 21)
    T.sheet(w, lambda x, a: vamp(x, a), xs, an, glass, thick=20, skip=lambda i, j: chip((xs[i] + xs[i + 1]) / 2, (an[j] + an[j + 1]) / 2))
    w.part = "quarter"
    T.sheet(w, lambda t, q: quarter(q, t), np.linspace(0, 1, 11), np.linspace(-1, 1, 49), glass, thick=20, skip=lambda i, j: i in (4, 5) and j in (12, 13, 14))
    w.part = "rim"                                              # a line of gold where the glass was cut
    w.rod([quarter(q, 1.0, 4) + Y * 14 for q in np.linspace(-1, 1, 60)], 30, 30, 50, gold, normal=lambda p: Y)
    w.rod([vamp(-428, a, 4) for a in np.linspace(0.62, math.pi - 0.62, 26)], 30, 30, 50, gold, normal=lambda p: X)
    w.part = "sole"
    for i in range(23):
        x = -990 + 70 * i
        wd = line(x, WIDE) if x < -330 else (497 * max(0.0, 1 - ((x + 330) / 985) ** 2.6) ** 0.5)
        n = max(1, int(2 * wd / 76))
        for j in range(n):
            w.plate(Q(x, SOLE - 14, -wd + 2 * wd * (j + 0.5) / n), Y, X, (2 * wd / n * 0.94, 24, 66), glass)
    w.part = "heel"
    top, tip = Q(560, SOLE - 30, 0), Q(664, -905, 0)
    T.stem(w, [top + (tip - top) * t for t in np.linspace(0, 1, 9)], lambda t: 150 * (1 - t) ** 1.7 + 44, 9, 48, glass, thick=20)
    T.turned(w, tip, U, lambda t: (56, -16 + 24 * t), 9, 1, gold, thick=16)
    # the buckle: a butterfly of cut stones on the front
    w.part = "buckle"
    c = vamp(-520, math.pi / 2, 40)
    n = W.unit(Y * 0.8 - X * 0.6)
    u = W.unit(np.cross(n, G)) if np.cross(n, G) @ Y > 0 else -W.unit(np.cross(n, G))
    for z in (-1, 1):
        for L, wd, lift in ((250, 150, 0.62), (180, 118, -0.45)):
            h = W.unit(G * z + u * lift)
            for k in range(4):
                t = (k + 0.7) / 4
                w.plate(c + h * L * t + n * (18 + 40 * t), W.unit(n - G * z * 0.3), h, (wd * math.sin(math.pi * (0.18 + 0.66 * t)), 18, L / 4 * 0.94), rose if k % 2 else gold)
    w.rod([c + u * t + n * 30 for t in np.linspace(-110, 120, 6)], 36, 34, 42, gold, normal=lambda p: n)
    # the light it was made of, still coming off it
    w.part = "stars"
    for k in range(34):
        t = k / 33
        a = 0.6 + 9.5 * t
        p = Q(-120 + 760 * math.cos(a) * (0.8 + 0.2 * t), 0, 700 * math.sin(a)) + U * (-420 + 1000 * t)
        if 520 < np.linalg.norm(p) < 1110 and clear(p, 250):
            m_ = W.unit(p)
            e = 60 + 40 * abs(math.sin(3 * k))
            for q in range(2):
                w.plate(p, m_, T.round_about(m_, q * math.pi / 2), (13, 13, e), gold)
            w.plate(p, m_, T.round_about(m_, math.pi / 4), (26, 18, 26), rose)
    # the stair, coming down out of the wood, with a carpet on it
    w.part = "stair"
    for j in range(9):
        g = -520 - 66 * j
        v = -712 + 74 * j
        half = 640 - 26 * j
        for i in range(int(2 * half / 92)):
            s = -half + 92 * (i + 0.5)
            p = P(s, v, g)
            if np.linalg.norm(p) > 1140 or np.linalg.norm(p + G * 30 - Q(560, SOLE, 0)) < 0:
                continue
            red = abs(s) < 190
            w.plate(p, U, S, (62, 20, 86), rose if red else gold)
            w.plate(p + G * 32 - U * 36, G, S, (54, 16, 86), rose if red else gold)
        for z in (-1, 1):
            q = P(z * (half + 30), v + 76, g)
            if np.linalg.norm(q) < 1120:
                T.turned(w, q - U * 66, U, lambda t: (24 + 13 * math.sin(math.pi * 2 * t) ** 2, 130 * t), 7, 4, gold, thick=12)
    for z in (-1, 1):
        w.rod([p for p in (P(z * (670 - 26 * j), -712 + 74 * j + 154, -520 - 66 * j) for j in np.linspace(-0.6, 8, 12)) if np.linalg.norm(p) < 1130], 46, 30, 84, gold, normal=lambda p: U)
    w.part = "landing"                                          # chequered, and going back to moss
    for i in range(-10, 11):
        for j in range(-5, 11):
            p = P(88 * i, -738, 88 * j)
            r = math.hypot(88 * i, 88 * j)
            if r < 800 and np.linalg.norm(p) < 1130 and 88 * j > -500:
                w.plate(p, U, S, (82, 20, 82), (gold, rose)[(i + j) % 2] )
    w.part = "moss"
    floor(w, gold, 560, 0.4, 800)
    # the wood, with roses over it
    w.part = "roses"
    for k, (s0, g0, z) in enumerate(((-930, 260, 1), (900, -60, -1), (-860, -330, 1), (850, -360, -1))):
        for q in range(3):
            f0 = P(s0, land(s0, g0), g0)
            path = [f0 + U * (900 + 80 * q) * math.sin(1.45 * t) + S * z * (330 + 90 * q) * t ** 2.2 + G * (130 * (q - 1) * t) for t in np.linspace(0, 1, 17)]
            path = [p for p in path if 700 < np.linalg.norm(p) < 1130 and clear(p, 300)]
            if len(path) < 5:
                continue
            w.rod(path, 20, 18, 56, rose)
            for i, p in enumerate(path[1:]):
                o = W.unit(p)
                for y in range(2):
                    h = W.unit(T.round_about(o, 2.4 * i + 3.0 * y + q) + 0.2 * o)
                    T.leaf(w, p + h * 14, h, o, 92, 62, rose, fold=0.3, thick=12)
                if i % 3 == 1:
                    for ring_, m, b in ((50, 5, 0.35), (26, 4, 1.1)):
                        for y in range(m):
                            d = W.unit(T.round_about(o, math.tau * y / m + ring_) - o * b * -0.6)
                            w.plate(p - o * 54 + d * ring_, W.unit(-o + d * 0.3), d, (46, 12, 44), gold)
    w.part = "trees"
    for k, (a, r, H) in enumerate(((-0.35, 970, 820), (-2.8, 970, 860), (-1.05, 1010, 640), (-2.1, 1010, 640))):
        s, g = r * math.cos(a), r * math.sin(a)
        tree(w, P(s, land(s, g), g), H, 48, gold, rose, k, n=22, L=200)
    w.part = "mice"
    for k, (s, g) in enumerate(((420, 760), (300, 830), (520, 690))):
        p = P(s, -704, g)
        d = W.unit(-S * 0.9 - G * (0.5 - 0.3 * k))
        T.turned(w, p + U * 26, d, lambda t: (44 * math.sin(math.pi * (0.06 + 0.86 * t)) ** 0.8 * (1.1 - 0.5 * t), 120 * (t - 0.5)), 7, 5, rose, thick=11)
        for z in (-1, 1):
            w.plate(p + U * 66 + d * 26 + np.cross(U, d) * z * 24, d, U, (30, 11, 32), gold)
        w.rod([p - d * (58 + 120 * t) + U * (12 + 40 * math.sin(4 * t)) for t in np.linspace(0, 1, 5)], 11, 11, 32, rose)
    for d in T.spread(14, 251, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(-120, -200, 1110).tolist(), "target": P(-110, -190, 0).tolist(), "fov": 114},
    "heel": {"pos": P(930, 440, 480).tolist(), "target": P(-60, -60, 0).tolist(), "fov": 106},
    "toe": {"pos": P(-700, 420, 760).tolist(), "target": P(0, -30, 0).tolist(), "fov": 108},
    "above": {"pos": P(300, 960, 500).tolist(), "target": P(-60, 0, 0).tolist(), "fov": 108},
}
PARTS = {"nucleus": "Swordinstone", "membrane": "Castlekeep", "cytoplasm": ("Topofthestairs", "layers"), "sky": "Beacon"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Butterfly", "Charge"), ("Butterfly", "Space"), ("Wisp", "Charge"), ("Beetle", "Mass"), ("Hummingbird", "Mass"))]
HIVES = []
