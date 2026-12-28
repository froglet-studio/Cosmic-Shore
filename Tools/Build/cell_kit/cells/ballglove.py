"""A baseball glove on a stump at the edge of a wood, with the core in it, caught.

It was going over the fence. Everybody saw it. It came down here, and here it is.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "ballglove"
SEED = 2099
NAME = "Got It"
DESCRIPTION = "It went up, and it kept on going up, and he ran back, and back, looking at nothing else, through a hedge and across a road and into the wood, and put up his hand. Fly in over the thumb, through the webbing, round the core, and out between the fingers. He did not drop it. There was nobody there to see, and he has had to tell people, and you can see from their faces that they are being kind."
ORIGIN = {
    "maker": "a cow, a saddler, and an uncle who once had a trial",
    "today": "the core of a cell was never anywhere else",
    "needs": "a dead flora with four fingers and a thumb, that closes when something quick goes into it",
}
U = W.unit(np.array([0.05, 0.99, -0.06]))
G = W.unit(np.array([0.7, 0.01, 0.71]) - U * (np.array([0.7, 0.01, 0.71]) @ U))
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
    leaf_, lace, hide = W.TEAMS
    AXIS = W.unit(P(0.0, -0.42, -0.91))                         # the bottom of the pocket
    x, y = W.unit(np.cross(AXIS, U)), None
    y = np.cross(x, AXIS)
    y = y if y @ U > 0 else -y
    x = x if x @ S > 0 else -x
    dirn = lambda a, b: AXIS * math.cos(b) + (x * math.cos(a) + y * math.sin(a)) * math.sin(b)
    n = 54
    A = [math.tau * i / n for i in range(n + 1)]
    w.part = "pocket"                                           # the palm, worn to the shape of a ball
    T.sheet(w, lambda a, b: dirn(a, b) * (470 + 14 * math.cos(b * 5)), A, np.linspace(0.06, 1.16, 10), hide, thick=11)
    T.sheet(w, lambda a, b: dirn(a, b) * (560 + 40 * math.sin(b * 2.4)), A, np.linspace(0.06, 1.16, 10), hide, thick=11)
    w.part = "heel"                                             # the padded roll round the bottom
    pts = [dirn(a, 1.20) * 540 for a in np.linspace(math.pi - 0.05, math.tau + 0.05, 34)]
    T.stem(w, W.resample(pts, 42), lambda t: 78 + 26 * math.sin(math.pi * t), 13, 42, hide, thick=11)
    def finger(p0, p1, p2, p3, r0, r1, dom=hide):
        path = W.resample([p0, p1, p2, p3], 42)
        path = [p if np.linalg.norm(p) > 440 + r0 else W.unit(p) * (440 + r0) for p in path]
        T.stem(w, path, lambda t: r0 + (r1 - r0) * t, 13, 42, dom, thick=11)
        e, d = path[-1], W.unit(path[-1] - path[-2])
        T.turned(w, e, d, lambda t: (r1 * math.cos(1.45 * t), r1 * 0.9 * math.sin(1.45 * t)), 13, 4, dom, thick=13)
        for i in range(2, len(path) - 1, 2):                    # stitched up the back
            o = W.unit(path[i])
            f = r0 + (r1 - r0) * i / (len(path) - 1)
            w.plate(path[i] + o * (f + 14), o, W.unit(np.cross(o, path[i + 1] - path[i - 1])), (12, 12, 46), lace)
        return path
    w.part = "fingers"
    tips = []
    for k in range(4):
        s0, s1, s2 = -60 - 150 * k, -40 - 210 * k, -20 - 205 * k
        lift = (0, 26, -20, -120)[k]
        tips.append(finger(P(s0, 230, -500), P(s1, 470 + lift * 0.6, -440), P(s2, 730 + lift, -270 + 26 * k), P(s2 * 0.98, 880 + lift * 1.4, -60 + 50 * k), 112, 100))
    w.part = "thumb"
    th = finger(P(540, -140, -260), P(660, 130, -190), P(690, 430, -40), P(590, 690, 90), 118, 104)
    w.part = "web"                                              # a basket weave, between the thumb and the first finger
    a_, b_ = tips[0], th
    def net(u, v):
        p = a_[int(round(v * (len(a_) - 1)))] * (1 - u) + b_[int(round(v * (len(b_) - 1)))] * u
        return p - G * 90 * math.sin(math.pi * u) * 1.0
    grid = lambda u, v: net(0.17 + 0.66 * u, 0.30 + 0.62 * v)
    for q in range(6):
        pts = [grid(u, q / 5) for u in np.linspace(0, 1, 12)]
        w.rod([p for p in W.resample(pts, 38) if np.linalg.norm(p) > 440], 42, 14, 36, hide if q % 2 else lace)
    for q in range(5):
        pts = [grid((q + 0.5) / 5, v) + W.unit(grid((q + 0.5) / 5, v)) * 26 for v in np.linspace(0, 1, 12)]
        w.rod([p for p in W.resample(pts, 38) if np.linalg.norm(p) > 440], 34, 14, 36, lace)
    w.part = "laces"                                            # joining the tops of the fingers, with the ends left long
    for k in range(3):
        for t in (0.72, 0.90):
            p, q = tips[k][int(t * (len(tips[k]) - 1))], tips[k + 1][int(t * (len(tips[k + 1]) - 1))]
            c = (p + q) / 2
            w.rod([p + (q - p) * v + W.unit(c) * 98 for v in np.linspace(0.1, 0.9, 5)], 22, 16, 40, lace)
    for c, d in ((tips[3][-3], P(-0.5, -0.5, 0.7)), (th[-3], P(0.8, -0.3, 0.5)), (th[4], P(0.9, -0.5, 0.2))):
        for z in (-1, 1):
            pts = [c + W.unit(c) * 106 + W.unit(d) * v + U * -0.0016 * v * v + S * 24 * z * math.sin(v / 60) for v in np.linspace(0, 230, 8)]
            w.rod([p for p in pts if np.linalg.norm(p) < 1140], 15, 13, 34, lace)
    w.part = "strap"                                            # across the wrist, with the maker's label on it
    pts = [dirn(a, 1.02) * 660 for a in np.linspace(math.pi + 0.45, math.tau - 0.45, 26)]
    w.rod(W.resample(pts, 40), 118, 15, 38, lace)
    c = dirn(1.5 * math.pi, 1.02) * 684
    o = W.unit(c)
    for i in range(4):
        for j in range(2):
            w.plate(c + x * 40 * (i - 1.5) + np.cross(o, x) * 38 * (j - 0.5), o, x, (35, 13, 37), leaf_)
    w.part = "stump"
    foot = P(0, land(0, -200) - 10, -200)
    T.stem(w, [foot + U * v for v in np.linspace(0, 170, 5)], lambda t: 330 - 60 * t, 26, 46, leaf_, thick=15, furrow=0.1)
    for r in (80, 150, 220):
        w.ring(foot + U * 180, U, r, 30, 14, int(r / 8), leaf_)
    w.part = "bat"                                              # and what hit it, some time later
    a, d = P(700, land(700, 330) + 60, 330), W.unit(P(-0.62, 0.04, 0.78))
    prof = lambda t: (np.interp(t, [0, 0.03, 0.07, 0.35, 0.62, 0.93, 1], [36, 38, 21, 23, 48, 56, 30]), 620 * t)
    T.turned(w, a - d * 210, d, prof, 12, 17, lambda i, j: lace if 1 < j < 6 else hide, thick=13)
    w.part = "cap"                                              # it came off when he ran
    c = P(-560, land(-560, 560) + 14, 560)
    T.turned(w, c, U, lambda t: (112 * math.cos(1.45 * t), 104 * math.sin(1.45 * t)), 18, 5, lambda i, j: lace if i % 3 else leaf_, thick=13)
    for i in range(7):
        for j in range(3):
            a = 0.9 + 0.22 * (i - 3)
            w.plate(c + (S * math.cos(a) + G * math.sin(a)) * (134 + 34 * j) + U * (10 - 6 * j), U, W.unit(P(-math.sin(a), 0, math.cos(a))), (32, 13, (134 + 34 * j) * 0.21), leaf_)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 760 or foot @ G > 350):
            tree(w, foot, 980, 48, lace, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 760 or p @ G > 350):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(150, 180, 1110).tolist(), "target": P(0, 80, 0).tolist(), "fov": 118},
    "thumb": {"pos": P(960, 330, 420).tolist(), "target": P(0, 60, 0).tolist(), "fov": 112},
    "fingers": {"pos": P(-900, 420, 480).tolist(), "target": P(0, 60, 0).tolist(), "fov": 112},
    "behind": {"pos": P(330, 330, -1040).tolist(), "target": P(0, 60, 0).tolist(), "fov": 112},
}
PARTS = {"nucleus": "Ballelephant", "membrane": "Lastonehome", "cytoplasm": ("Secondserve", "layers"), "sky": "Rightthroughthemiddle"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Gecko", "Time"), ("Hummingbird", "Mass"))]
HIVES = []
