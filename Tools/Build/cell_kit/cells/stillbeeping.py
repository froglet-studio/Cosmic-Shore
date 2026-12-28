"""A small round satellite in the crater it made, in a wood that has grown up since.

It went round fifteen hundred times saying one thing. It is still saying it.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "stillbeeping"
SEED = 1697
NAME = "Still Beeping"
DESCRIPTION = "They said it had burnt up. It came down here one night, very small and very hot, and the wood shut behind it. The core got in through the place where the shell split. Follow the furrow down from the broken trees, in at the split and round the core inside the polished ball, then run along the longest of its four whiskers and listen."
ORIGIN = {
    "maker": "a great many people in a hurry, who polished it so that it would be seen",
    "today": "a crystal can be heard before it can be seen",
    "needs": "a living flora that says one thing, over and over, to nobody, until somebody answers",
}
U = W.unit(np.array([-0.16, 0.96, 0.23]))
G = W.unit(np.array([0.76, -0.04, 0.65]) - U * (np.array([0.76, -0.04, 0.65]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 700.0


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


R = 560.0
SPLIT = W.unit(P(0.30, 0.28, 0.91))
TIP = W.unit(P(-0.80, -0.34, 0.42))                              # which way it was pointing when it stopped


def dish(s, g):
    """The ground: a crater, with a lip, and a furrow leading in to it."""
    r = math.hypot(s, g)
    v = -640 + 330 * math.exp(-((r - 800) / 120) ** 2) + 60 * math.sin(3 * math.atan2(g, s) + 1) * math.exp(-((r - 800) / 160) ** 2)
    if s > 0:
        v -= 300 * math.exp(-(g / 170) ** 2) * math.exp(-((r - 820) / 200) ** 2)
    v = v - 40 if r < 600 else v
    return max(v, -math.sqrt(max(1.0, 1140 ** 2 - r * r)))


def build(w):
    leaf_, scorch, metal = W.TEAMS
    x_ = W.unit(np.cross(U, TIP))
    y_ = np.cross(TIP, x_)
    def on(b, a, r=R):
        return (TIP * math.cos(b) + (x_ * math.cos(a) + y_ * math.sin(a)) * math.sin(b)) * r
    def torn(d):
        q = math.acos(max(-1, min(1, d @ SPLIT)))
        a = math.atan2(d @ np.cross(SPLIT, U), d @ U)
        return q < 0.47 + 0.11 * math.sin(3 * a + 1) + 0.08 * math.sin(7 * a)
    w.part = "ball"
    m = 26
    for i in range(m):
        b = math.pi * (i + 0.5) / m
        k_ = max(5, round(56 * math.sin(b)))
        for k in range(k_):
            a = math.tau * (k + 0.5 * (i % 2)) / k_
            p = on(b, a)
            d = p / R
            if torn(d):
                continue
            burnt = d @ -U > 0.62 + 0.10 * math.sin(5 * a)
            w.plate(p, d, np.cross(TIP, d), (R * math.pi / m * 0.95, 14, R * math.sin(b) * math.tau / k_ * 0.95), scorch if burnt else metal)
    w.part = "split"                                            # the shell, peeled back round the hole
    e = W.unit(np.cross(SPLIT, U))
    f_ = np.cross(SPLIT, e)
    for k in range(3):
        a = 0.5 + 0.75 * k
        o = e * math.cos(a) + f_ * math.sin(a)
        c = W.unit(SPLIT * math.cos(0.60) + o * math.sin(0.60))
        f = lambda t, q: c * (R + 16) + W.unit(o * (0.5 - 0.2 * t) + SPLIT * 0.9) * 150 * t + np.cross(c, o) * q * 88 * (1 - t) ** 0.7
        T.sheet(w, f, np.linspace(0, 1, 5), np.linspace(-1, 1, 4), metal, thick=13)
    w.part = "belt"                                             # where its two halves were bolted
    for k in range(60):
        a = math.tau * k / 60
        d = on(math.pi / 2, a, 1.0)
        if not torn(d):
            w.plate(d * (R + 24), d, TIP, (30, 26, 74), scorch)
            if k % 2:
                w.plate(d * (R + 48), d, TIP, (20, 20, 20), leaf_)
    w.part = "whiskers"
    ends = []
    for k, L in enumerate((900, 1010, 620, 800)):
        a = 0.6 + math.tau * k / 4
        root = on(0.62, a, R + 10)
        o = W.unit(root - TIP * (root @ TIP))
        go = W.unit(-TIP * 0.56 + o * 0.84)
        T.turned(w, root, W.unit(root), lambda t: (58 - 26 * t, 80 * t), 10, 3, scorch, thick=13)
        line = [root + W.unit(root) * 70 + go * L * t + (o * 90 * t * t if k != 2 else U * 200 * t * t) for t in np.linspace(0, 1, 24)]
        line = [p for p in line if R + 30 < np.linalg.norm(p) < 1135]
        if len(line) > 3:
            w.rod(line, 32, 32, 44, metal)
            ends.append((L, line[-1], W.unit(line[-1] - line[-2])))
    w.part = "beeps"                                            # what comes off the longest one
    _, c, go = max(ends, key=lambda q: q[0])
    x_ = W.unit(np.cross(U, go))
    y_ = np.cross(go, x_)
    for i in range(4):
        r = 90 + 80 * i
        for k in range(26 + 8 * i):
            a = math.tau * k / (26 + 8 * i)
            if (k // 4 + i) % 3 == 2:
                continue
            p = c + go * (40 - 85 * i) + (x_ * math.cos(a) + y_ * math.sin(a)) * r
            if np.linalg.norm(p) < 1130:
                w.plate(p, go, np.cross(go, x_ * math.cos(a) + y_ * math.sin(a)), (18, 15, math.tau * r / (26 + 8 * i) * 0.86), scorch if i % 2 else leaf_)
    # the crater, burnt in the middle and green outside; the furrow; the trees it broke
    w.part = "ground"
    for m_ in range(620):
        a, r = m_ * W.GOLDEN, 1110 * math.sqrt((m_ + 0.5) / 620)
        s, g = r * math.cos(a), r * math.sin(a)
        v = dish(s, g)
        up = W.unit(P(-(dish(s + 14, g) - dish(s - 14, g)) / 28, 1, -(dish(s, g + 14) - dish(s, g - 14)) / 28))
        p = P(s, v, g)
        w.plate(p, up, T.round_about(U, 1.3 * m_), (60, 13, 66), scorch if r < 700 + 60 * math.sin(5 * a) or (s > 0 and abs(g) < 130) else leaf_)
        if m_ % 46 == 0:
            w.sow(p + up * 14, up, W.BED)
    w.part = "clods"
    for k in range(34):
        a = 2.4 * k
        r = 800 + 80 * math.sin(5 * k)
        s, g = r * math.cos(a), r * math.sin(a)
        d = W.unit(T.round_about(U, k) + U * 0.5)
        w.plate(P(s, dish(s, g) + 40, g), d, T.round_about(d, k), (46 + 24 * abs(math.sin(k)), 30, 52), scorch)
    w.part = "broken"                                           # snapped off along the way it came in, and sprouting
    for k, (s, g) in enumerate(((880, 300), (860, -330), (1000, 210), (985, -190))):
        f = P(s, dish(s, g), g)
        H = 260 + 90 * math.sin(2 * k)
        lean = W.unit(U + S * -0.35)
        path = [f + lean * H * t for t in np.linspace(0, 1, 6)]
        path = [p for p in path if np.linalg.norm(p) < 1130]
        if len(path) < 3 or not clear(path[-1], 260):
            continue
        T.stem(w, path, lambda t: 50 - 8 * t, 8, 52, scorch, thick=13)
        for q in range(7):
            o = T.round_about(lean, math.tau * q / 7)
            w.plate(path[-1] + o * 38 + lean * (30 + 26 * (q % 3)), o, lean, (24, 14, 84 + 30 * (q % 3)), metal)
            T.leaf(w, path[-1] + o * 56, W.unit(o + U * 0.7), W.unit(U - o), 110, 60, leaf_, fold=0.3, thick=12)
    w.part = "saplings"
    for k in range(20):
        a = 2.4 * k + 1.0
        r = 900 + 70 * math.sin(3 * k)
        s, g = r * math.cos(a), r * math.sin(a)
        p = P(s, dish(s, g) + 10, g)
        if clear(p, 280) and np.linalg.norm(p) < 1100 and not (s > 0 and abs(g) < 250):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 180, leaf_)
    w.part = "trees"
    for k, (a, H) in enumerate(((2.7, 1150), (3.5, 1200), (4.2, 1250), (4.9, 1200))):
        s, g = 985 * math.cos(a), 985 * math.sin(a)
        tree(w, P(s, dish(s, g), g), H, 46, scorch, leaf_, k, low=0.40, n=22, L=210)
    for d in T.spread(14, 313, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(-110, 330, 1050).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
    "furrow": {"pos": P(1080, 60, 230).tolist(), "target": P(0, -40, 0).tolist(), "fov": 108},
    "beeps": {"pos": P(-260, 420, 1010).tolist(), "target": P(-160, 160, 0).tolist(), "fov": 108},
    "above": {"pos": P(-560, 880, 420).tolist(), "target": P(0, 0, 0).tolist(), "fov": 108},
}
PARTS = {"nucleus": "Countdown", "membrane": "Windingthemoon", "cytoplasm": ("Meteors", "layers"), "sky": "Moonwalkers"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wisp", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Butterfly", "Time"), ("Gecko", "Mass"))]
HIVES = []
