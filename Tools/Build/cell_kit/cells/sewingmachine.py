"""An old sewing machine in a clearing, half way along a seam, with the core under its arm.

It is hemming the wood. There is a great deal of wood.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "sewingmachine"
SEED = 1789
NAME = "One More Seam"
DESCRIPTION = "Somebody said they would just finish this seam and come to bed. The cloth ran out in 1911 and it went on to the leaves, and after the leaves it started on the path. Fly in under the arm, round the core, and out past the needle, which is not moving just now. Then follow the thread from the reel to the lever and down, or follow the stitches, and see how far it has got."
ORIGIN = {
    "maker": "a factory with its own railway, and an aunt",
    "today": "things in a cell are joined where they touch",
    "needs": "a dead flora with a needle, that joins whatever is laid under it and does not ask what it is",
}
U = W.unit(np.array([0.05, 0.99, -0.08]))
G = W.unit(np.array([0.77, -0.02, 0.63]) - U * (np.array([0.77, -0.02, 0.63]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 800.0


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


NEEDLE = 585.0


def build(w):
    leaf_, iron, gilt = W.TEAMS
    w.part = "machine"                                          # one casting: pillar, arm and head
    spine = W.resample([P(-640, -520, 0), P(-625, -250, 0), P(-618, 120, 0), P(-618, 420, 0), P(-560, 570, 0), P(-400, 618, 0),
                        P(-60, 624, 0), P(320, 622, 0), P(500, 604, 0), P(578, 510, 0), P(590, 330, 0), P(590, 130, 0)], 58)
    m = len(spine)
    tan = [W.unit(spine[min(i + 1, m - 1)] - spine[max(i - 1, 0)]) for i in range(m)]
    def size(t):                                                # waisted in the pillar, slimmer along the arm
        return 96 + 46 * max(0, 1 - 5 * t) - 14 * math.sin(math.pi * t), 118 + 60 * max(0, 1 - 5 * t) - 26 * math.sin(math.pi * t)
    def casting(u, v):
        i = int(round(u * (m - 1)))
        a, b = size(u)
        c, s = math.cos(v), math.sin(v)
        e = 0.55                                                # a rounded box
        return spine[i] + np.cross(G, tan[i]) * a * math.copysign(abs(c) ** e, c) + G * b * math.copysign(abs(s) ** e, s)
    q = 16
    T.sheet(w, casting, np.linspace(0, 1, m), np.linspace(0, math.tau, q + 1) + math.tau / q / 2, iron, thick=9)
    end = spine[-1]
    for i in range(3):
        for j in range(3):
            w.plate(end - U * 4 + S * 60 * (i - 1) + G * 76 * (j - 1), U, G, (56, 13, 72), iron)
    w.part = "gilding"                                          # scrolls down the arm, both sides
    for z in (-1, 1):
        for t0 in (0.40, 0.53, 0.66):
            i = int(t0 * (m - 1))
            c, b = spine[i], size(t0)[1]
            for h in (-1, 1):
                pts = [c + tan[i] * (h * (30 + 62 * t) + 24 * math.cos(9 * t) * (1 - t)) + np.cross(G, tan[i]) * (36 * math.sin(9 * t) * (1 - 0.5 * t)) + G * z * (b + 22) for t in np.linspace(0, 1, 15)]
                w.rod(pts, 12, 13, 17, gilt)
        for i in range(4, m - 3):                               # and a line either side of them
            for h in (-1, 1):
                if 0.06 < i / m < 0.95 and i % 1 == 0:
                    a, b = size(i / (m - 1))
                    w.plate(spine[i] + np.cross(G, tan[i]) * h * (a - 26) + G * z * (b + 20), G, tan[i], (9, 12, 50), gilt)
    w.part = "bed"
    box(w, P(0, -590, 0), 800, 58, 235, iron, 84, 9, skip=(("s", 1),))
    for z in (-1, 1):
        for h in (-1, 1):
            w.rod([P(s, -590 + h * 66, z * 247) for s in np.linspace(-790, 790, 20)], 20, 20, 78, gilt)
        for s in (-700, 700):
            T.turned(w, P(s, -655, z * 170), -U, lambda t: (40 + 16 * math.cos(5 * t), 110 * t), 9, 3, gilt, thick=14)
    w.part = "handwheel"
    c, r = P(-838, 470, 0), 214
    for k in range(34):
        o = T.round_about(S, math.tau * k / 34)
        for d in (-30, 0, 30):
            w.plate(c + o * r + S * d, o, S, (math.tau * r / 34 * 0.94, 34, 27), gilt)
    for k in range(6):
        o = T.round_about(S, math.tau * k / 6)
        w.rod([c + o * v + S * 14 * math.sin(v / 40) for v in np.linspace(46, r - 16, 5)], 30, 20, 40, gilt)
    T.turned(w, c - S * 40, S, lambda t: (44, 150 * t), 10, 3, gilt, thick=14)
    T.stem(w, [c + T.round_about(S, 0.9) * r - S * v for v in np.linspace(20, 120, 4)], lambda t: 20 + 8 * t, 7, 32, iron, thick=12)
    w.part = "needle"
    w.rod([P(NEEDLE, u, 0) for u in np.linspace(118, -120, 7)], 34, 34, 38, gilt)
    T.turned(w, P(NEEDLE, -120, 0), -U, lambda t: (36, 46 * t), 9, 2, iron, thick=13)
    w.rod([P(NEEDLE, u, 0) for u in np.linspace(-170, -520, 9)], 17, 17, 42, gilt)
    w.rod([P(NEEDLE + 74, u, 0) for u in np.linspace(118, -430, 13)], 26, 26, 42, iron)
    for z in (-1, 1):                                           # the foot, with its two toes
        w.plate(P(NEEDLE + z * 34, -492, 26), W.unit(U + G * -0.05), G, (32, 16, 170), gilt)
        w.plate(P(NEEDLE + z * 34, -470, 130), W.unit(G * 0.6 - U * 0.8), W.unit(U * 0.6 + G * 0.8), (32, 15, 60), gilt)
    w.plate(P(NEEDLE + 40, -452, -40), U, S, (60, 26, 110), gilt)
    # the thread
    w.part = "reel"
    top = P(-300, 712, 0)
    T.turned(w, top + U * 24, U, lambda t: (96, 22 * t), 20, 1, gilt, thick=16)
    T.turned(w, top + U * 214, U, lambda t: (96, 22 * t), 20, 1, gilt, thick=16)
    for j in range(8):
        w.ring(top + U * (58 + 20 * j), W.unit(U + S * 0.05), 66 + 14 * math.sin(math.pi * (j + 0.5) / 8), 18, 24, 18, leaf_)
    w.rod([top + U * v for v in (230, 262, 290)], 20, 20, 28, gilt)
    w.part = "thread"
    path = [top + S * 84 + U * 130, P(-40, 800, 60), P(300, 770, 90), P(500, 760, 150), P(560, 690, 176), P(580, 470, 170), P(600, 330, 176), P(560, 560, 200), P(600, 720, 190), P(NEEDLE + 14, 330, 178), P(NEEDLE, 90, 130), P(NEEDLE - 6, -200, 46), P(NEEDLE, -480, 30)]
    w.rod(W.resample(path, 40), 13, 13, 38, leaf_)
    # what it is sewing: a quilt of leaves, off both ends of the bed and down on to the ground
    w.part = "cloth"
    line = W.resample([P(NEEDLE, -515, 0) + v for v in (P(60, -285, -930), P(30, -250, -640), P(0, -140, -400), P(0, -6, -270), P(0, 4, 0), P(0, -6, 270), P(-20, -140, 400), P(-60, -270, 620), P(-190, -285, 860))], 62)
    L = len(line)
    ld = [W.unit(line[min(i + 1, L - 1)] - line[max(i - 1, 0)]) for i in range(L)]
    k_ = 6
    def cloth(u, v):
        i = int(round(u * (L - 1)))
        side = W.unit(np.cross(U, ld[i]))
        return line[i] + side * v + U * 12 * math.sin(0.9 * i + v / 60) * (abs(line[i] @ G) > 290)
    T.sheet(w, cloth, np.linspace(0, 1, L), np.linspace(-190, 190, k_ + 1), lambda i, j: [leaf_, iron, leaf_, gilt][(i // 3 + 2 * (j // 3)) % 4], skip=lambda i, j: np.linalg.norm(line[i]) > 1130, thick=13)
    w.part = "stitches"
    for i in range(1, L - 1):
        if line[i] @ G < 20 and np.linalg.norm(line[i]) < 1120:
            w.plate(line[i] + W.unit(np.cross(ld[i], np.cross(U, ld[i]))) * 24, U, ld[i], (15, 14, 40), gilt)
    for k in range(24):                                         # and on across the ground, where it ran out of cloth
        t = k / 23
        a = -1.05 - 2.3 * t
        r = 930 - 60 * math.sin(3 * t)
        s, g = r * math.cos(a), r * math.sin(a)
        p = P(s, land(s, g) + 24, g)
        d = W.unit(P(-math.sin(a), 0, math.cos(a)))
        if np.linalg.norm(p) < 1168:
            for z in (-1, 1):
                w.plate(p + U * (5 * z), W.unit(U - P(s, 0, g) / 1900), W.unit(d + W.unit(P(s, 0, g)) * z), (18, 9, 120), gilt)
    w.part = "leaves"
    for q in range(10):
        a = math.tau * q / 10 + 0.25
        foot = P(965 * math.cos(a), 0, 965 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 640) for v in (0, 400, 800)):
            tree(w, foot, 900, 58, iron, leaf_, q, n=18, L=200)
    w.part = "ground"
    floor(w, leaf_, 540, 0.6)
    w.part = "ferns"
    for k in range(18):
        a_ = 2.4 * k + 1.3
        r = 820 + 70 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1118 and clear(p, 260) and abs(s - NEEDLE) > 330:
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(120, 150, 1110).tolist(), "target": P(0, 30, 0).tolist(), "fov": 114},
    "needle": {"pos": P(1010, 40, 440).tolist(), "target": P(0, 0, 0).tolist(), "fov": 110},
    "wheel": {"pos": P(-930, 60, 600).tolist(), "target": P(0, 60, 0).tolist(), "fov": 110},
    "back": {"pos": P(330, 420, -1000).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
}
PARTS = {"nucleus": "Cranes", "membrane": "Telegraph", "cytoplasm": ("Bolt", "layers"), "sky": "Patchwork"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Ant", "Charge"), ("Gecko", "Time"))]
HIVES = []
