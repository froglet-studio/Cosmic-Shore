"""One jelly ear on an elder branch, an ear in every fold, with the core where the hearing would be.

It heard that.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "jellyear"
SEED = 3137
NAME = "It Heard That"
DESCRIPTION = "There is an old elder tree at the bottom of the garden and it is covered in ears. They are brown and they are soft and they are cold, and they have got the fold, and the lobe, and that bit in the middle, and if you hold one it feels exactly, and I mean exactly, like somebody's ear. They come out when it rains. They have been out all week. Last night two people came down here and stood by this tree, in the dark, in their coats, and one of them said a thing to the other that they had never said to anybody. It is all right. It is a mushroom. It has not told a soul. But all of the ears were round the other side of the tree yesterday, and now they are round this side. Fly in along the fold, round and down to the middle, and whisper."
ORIGIN = {
    "maker": "an old elder, a wet week, and a secret",
    "today": "a flora does not notice anybody",
    "needs": "a flora that turns, all of it, slowly, to face whoever is making the most noise",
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


def ear(w, c, k, out, up, flesh, pale, big=True):
    """An outer rim that curls right round and in, a fold inside it, a dish, a flap in front, and a lobe."""
    s = np.cross(up, out)
    ok = (lambda p: 446 < np.linalg.norm(p) < 1104 and clear(p, 190)) if big else (lambda p: 440 < np.linalg.norm(p) < 1104)
    at = lambda x, y, z: c + (s * x + up * y + out * z) * k
    mid = lambda B, i: (B[i] + B[i + 1]) / 2
    part = w.part
    def edge(a):                                                # the outline of an ear, from above
        y = 890 * math.sin(a)
        x = 770 * math.cos(a) * (1.0 if math.sin(a) > 0 else 1 - 0.36 * math.sin(a) ** 2)
        return x, y - 40
    w.part = part + " dish"                                     # behind, a shallow bowl
    na, nv = (52, 12) if big else (10, 3)
    A, V = np.linspace(0, math.tau, na + 1), np.linspace(0.0 if not big else 0.10, 1, nv + 1)
    def f(a, v):
        x, y = edge(a)
        return at(x * v, y * v + 0, -560 + 470 * v ** 2.2)
    T.sheet(w, f, A, V, (lambda i, j: pale if (i * 3 + j * 7) % 23 == 0 else flesh) if big else flesh, thick=15 if big else 11, skip=lambda i, j: not ok(f(mid(A, i), mid(V, j))))
    if not big:
        w.part = part + " rim"
        run = [at(*[q * 1.02 for q in edge(a)], 0) for a in np.linspace(-0.9, 4.0, 9)]
        run = [p for p in run if ok(p)]
        if len(run) > 2:
            w.rod(run, 150 * k, 110 * k, 420 * k, pale)
        w.part = part
        return
    w.part = part + " rim"                                      # the roll round the outside, and its tail going in to the middle
    def helix(t):
        a = -1.05 + 5.0 * t
        x, y = edge(a)
        z = 40 + 40 * math.sin(math.pi * t)
        if t > 0.86:                                            # turns in, over the hole
            q = (t - 0.86) / 0.14
            x, y = x * (1 - 0.18 * q), y * (1 - 0.30 * q)
        return at(x, y, z)
    n, m = 84, 9
    ts = np.linspace(0, 1, n + 1)
    pts = [helix(t) for t in ts]
    B = np.linspace(-0.4, math.pi * 1.35, m + 1)
    def roll(t, b):
        i = min(n - 1, max(0, int(t * n)))
        g = W.unit(pts[i + 1] - pts[i])
        o = W.unit(helix(t) - at(0, -40, 40)); o = W.unit(o - g * (o @ g))
        r = 112 * (0.62 + 0.38 * math.sin(math.pi * min(1, t * 1.15)))
        return helix(t) + o * r * math.cos(b) + W.unit(np.cross(g, o) if np.cross(g, o) @ out > 0 else -np.cross(g, o)) * r * math.sin(b)
    T.sheet(w, lambda b, t: roll(t, b), B, ts, lambda i, j: pale if i == m - 1 or j % 14 == 0 else flesh, thick=15, skip=lambda i, j: not ok(roll(mid(ts, j), mid(B, i))))
    w.part = part + " fold"                                     # the second ridge, forked at the top
    for run in ([(505 * math.cos(a) - 10, 640 * math.sin(a) - 60) for a in np.linspace(-1.0, 1.75, 40)], [(395 - 330 * t, 330 + 250 * t) for t in np.linspace(0, 1, 9)]):
        P3 = [at(x, y, 90) for x, y in run]
        P3 = [p for p in W.resample(P3, 36) if ok(p)]
        if len(P3) > 3:
            T.stem(w, P3, lambda t: 50 + 22 * math.sin(math.pi * t), 9, 35, pale, thick=13)
    w.part = part + " flap"                                     # the small one in front of the hole
    T.turned(w, at(-640, -60, 40), W.unit(out * 0.6 + s * 0.8), lambda v: (150 * math.sin(math.pi * (0.10 + 0.80 * v)) ** 0.7, 190 * v), 14, 6, flesh, thick=13)
    w.part = part + " lobe"
    T.turned(w, at(-60, -800, -100), out, lambda v: (235 * math.sin(math.pi * (0.08 + 0.84 * v)) ** 0.6, 200 * v), 18, 7, flesh, thick=13)
    w.part = part


def build(w):
    leaf_, bark, flesh = W.TEAMS
    out = W.unit(G * 0.97 + S * 0.14 + U * 0.08)
    up = W.unit(U - out * (U @ out) + 0.10 * S)
    up = W.unit(up - out * (up @ out))
    w.part = "great"
    ear(w, U * 0, 1.0, out, up, flesh, bark)
    w.part = "elder"                                            # the branch it is on, going up behind
    pts = [P(-760 + 1500 * t, -560 + 1160 * t + 90 * math.sin(5 * t), -760 - 40 * math.sin(3 * t)) for t in np.linspace(0, 1, 50)]
    pts = [p for p in W.resample(pts, 42) if 600 < np.linalg.norm(p) < 1000]
    T.stem(w, pts, lambda t: 128 - 26 * t, 13, 41, bark, thick=15)
    for q, (t, a) in enumerate(((0.2, 0.7), (0.55, -0.8), (0.8, 0.9))):
        b = pts[int(t * (len(pts) - 1))]
        o = W.unit(U * (1 if a > 0 else -0.6) + S * a - G * 0.1)
        run = [p for p in W.resample([b + o * 130, b + o * 330, b + o * 520 + S * 60], 37) if np.linalg.norm(p) < 1080]
        if len(run) > 3:
            T.stem(w, run, lambda t: 46 - 26 * t, 7, 36, bark, thick=12)
            for m in (-1, 1):
                for g in (0.5, 0.95):
                    T.leaf(w, run[int(g * (len(run) - 1))], W.unit(np.cross(o, G) * m + 0.5 * o), G, 170, 60, leaf_, fold=0.15, thick=11)
    w.part = "listeners"                                        # the rest of them, all turned this way
    for q, (s, u, g, k) in enumerate(((-820, 330, 260, 0.22), (840, 260, 220, 0.22), (-560, 690, 210, 0.19), (560, 720, 120, 0.20), (-900, -130, -60, 0.22), (900, -160, -120, 0.22), (-640, -420, 520, 0.15), (660, -430, 500, 0.15), (-640, 330, -640, 0.24), (200, 860, -330, 0.22))):
        c = P(s, u, g)
        if not clear(c, 320) or not 660 < np.linalg.norm(c) < 980:
            continue
        o2 = W.unit(P(0, 100, 1100) - c)
        u2 = W.unit(U + 0.2 * S * math.sin(2 * q)); u2 = W.unit(u2 - o2 * (u2 @ o2))
        ear(w, c, k, o2, u2, flesh, bark, big=False)
        foot = P(s * 1.0, max(land(s, g), u - 560), g) - o2 * 110
        run = [p for p in W.resample([c - o2 * 600 * k + U * 170, c - o2 * 600 * k, foot], 54) if 560 < np.linalg.norm(p) < 1105]
        if len(run) > 3:
            T.stem(w, run, lambda t: 30, 6, 52, bark, thick=12)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, bark, leaf_, q, n=16, L=185)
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
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(110, 70, 1112).tolist(), "target": P(0, 0, 0).tolist(), "fov": 122},
    "side": {"pos": P(850, 150, 740).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "above": {"pos": P(-400, 860, 610).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "low": {"pos": P(-330, -470, 970).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Accordion", "membrane": "Elevenofthem", "cytoplasm": ("Swarm", "even"), "sky": "Phonographs"}
FLORA = [
    {"species": "StarMoss", "element": "Mass", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "Haircap", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wisp", "Time"), ("Beetle", "Space"), ("Ant", "Mass"), ("Wisp", "Mass"), ("Beetle", "Charge"), ("Ant", "Space"))]
HIVES = []
