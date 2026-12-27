"""A can left out under the hedge at the end of one summer, and not looked for until the next.

What rust takes from a can it gives to the ground in iron, and the seedlings do not mind where it came from.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "wateringcan"
SEED = 1311
NAME = "The Watering Can"
DESCRIPTION = "Somebody put the can down to answer the gate. The core sits inside where the water was. Drop in at the top under the handle, or through the hole the rust has made in the back, and leave by the spout with the last of the rain. Beneath the rose the seedlings are up, and a robin has the handle."
ORIGIN = {
    "maker": "a gardener who meant to come straight back",
    "today": "a plant drinks from the ground it stands on and from nowhere else",
    "needs": "a dead flora that holds what falls into it, and gives it out slowly to whatever is planted near",
}
U = W.unit(np.array([0.06, 0.99, 0.14]))
G = W.unit(np.array([0.3, 0.0, 0.95]) - U * (np.array([0.3, 0.0, 0.95]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



TOP, FOOT = 430.0, -500.0


def body(a, v, r=0.0):
    """`a` from the spout side (S), v 0 at the foot to 1 at the rim: an oval, a little wider at the foot, dented."""
    k = 590 - 50 * v + r - 46 * math.exp(-((a - 1.9) / 0.35) ** 2 - ((v - 0.62) / 0.20) ** 2)
    return P(k * math.cos(a), FOOT + (TOP - FOOT) * v, 0.94 * k * math.sin(a))


def build(w):
    wet, tin, brass = W.TEAMS
    an = np.linspace(0, math.tau, 45)
    vs = np.linspace(0, 1, 16)

    def rust(i, j):
        a, v = (an[i] + an[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2
        back = ((a - 3.75) / 0.36) ** 2 + ((v - 0.40) / 0.25) ** 2 < 1 + 0.35 * math.sin(7 * a + 5 * v)
        low = ((a - 1.15) / 0.17) ** 2 + ((v - 0.20) / 0.10) ** 2 < 1
        door = min(a, math.tau - a) < 0.20 and 0.10 < v < 0.36     # where the spout goes in
        return back or low or door

    def edge(i, j):
        return not rust(i, j) and any(rust((i + p) % 44, min(14, max(0, j + q))) for p, q in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    w.part = "can"
    T.sheet(w, body, an, vs, lambda i, j: brass if edge(i, j) else tin, thick=11, skip=rust, fill=0.95)
    w.part = "band"
    for v, r, t in ((0.0, 14, 40), (0.36, 16, 26), (0.70, 16, 26), (1.0, 14, 44)):
        pts = [body(a, v, r) for a in np.linspace(0, math.tau, 80)]
        w.rod([p for p in pts if not (0.3 < v < 0.5 and 3.40 < math.atan2(p @ G, p @ S) % math.tau < 4.10)], t, 18, 50, brass, normal=lambda p: W.unit(p - U * (p @ U)))
    w.part = "foot"
    for r in range(2, 9):
        n = 7 * r
        for k in range(n):
            a = k * math.tau / n
            if (k * 5 + r * 3) % 11 == 0:
                continue
            w.plate(P(64 * r * math.cos(a), FOOT - 6, 60 * r * math.sin(a)), U, P(-math.sin(a), 0, math.cos(a)), (56, 11, 58 * 0.92), tin)
    # the hood over the front half of the mouth
    w.part = "hood"
    f = lambda a, q: P((570 - 330 * q) * math.cos(a), TOP + 14 + 170 * math.sin(math.pi / 2 * q), 0.94 * (570 - 200 * q) * math.sin(a))
    T.sheet(w, f, np.linspace(-1.35, 1.35, 17), np.linspace(0, 1, 6), tin, thick=11)
    w.rod([f(a, 1) for a in np.linspace(-1.35, 1.35, 30)], 40, 24, 50, brass, normal=lambda p: U)
    # the handles
    w.part = "handle"
    hoop = lambda t: P(500 * math.cos(math.pi * t) * (1.0 + 0.12 * math.sin(math.pi * t)), TOP + 60 + 520 * math.sin(math.pi * t) ** 0.8, 0)
    grip = [hoop(t) for t in np.linspace(0.06, 1, 60)]
    w.rod(W.resample(grip, 50), 74, 34, 50, lambda k, n: brass if 0.34 < k / n < 0.62 else tin, normal=lambda p: W.unit(p - U * TOP))
    back = lambda t: P(-560 - 420 * math.sin(math.pi * t) ** 0.8, 330 - 640 * t, 0)
    w.rod(W.resample([back(t) for t in np.linspace(0, 1, 40)], 48), 66, 28, 48, tin, normal=lambda p: S)
    # the spout and its rose
    w.part = "spout"
    path = [P(530 + 440 * t, -290 + 760 * t ** 1.25, 0) for t in np.linspace(0, 0.86, 12)]
    T.stem(w, path, lambda t: 142 - 74 * t, 12, 58, lambda k, i: brass if k in (0, 6) else tin, thick=11, fill=0.95)
    for z in (-1, 1):
        w.rod([P(540 + 300 * t, 250 + 20 * t, z * 40 * (1 - t)) for t in np.linspace(0, 1, 6)], 24, 16, 50, brass)
    tip = path[-1]
    d = W.unit(path[-1] - path[-3])
    w.part = "rose"
    T.turned(w, tip, d, lambda v: (66 + 96 * v ** 0.8, 96 * v), 18, 3, brass, thick=12)
    for r, n in ((0, 1), (42, 6), (84, 12), (128, 18)):
        for k in range(n):
            o = T.round_about(d, k * math.tau / n + r)
            w.plate(tip + d * (102 + 6 * (r < 90)) + o * r, d, o, (30, 9, 30), brass if (k + r) % 3 else tin)
    # the last of the rain: threads that leave the rose, bend over and fall
    w.part = "rain"
    s0 = tip + d * 116
    for k in range(38):
        o = T.round_about(d, k * W.GOLDEN) * math.sqrt((k + 0.5) / 38)
        v0 = d * 250 + o * 300 + G * 0
        run = [s0 + o * 120 + v0 * t - U * 560 * t * t for t in np.linspace(0, 1.75, 34)]
        run = [p for p in run if 440 < np.linalg.norm(p) < 1150 and p @ U > -900 and np.linalg.norm(p - np.array(SHOTS["rose"]["pos"])) > 300]
        for q in range(1, len(run) - 1, 2):
            if (q + k) % 5 == 0:
                continue
            h = run[q + 1] - run[q - 1]
            w.plate(run[q], G, h, (12, 12, np.linalg.norm(h) * 0.50), wet)
    # drips off the foot, and the ground: a bed of rows
    w.part = "clod"
    for k in range(230):
        a = k * W.GOLDEN
        r = 660 * math.sqrt((k + 0.5) / 230)
        p = P(r * math.cos(a), -930 + 22 * math.sin(r * math.cos(a) / 38), r * math.sin(a))
        w.plate(p, W.unit(U + T.round_about(U, a) * 0.3 * math.sin(k * 1.7)), T.round_about(U, a + 1), (52, 18, 66), brass if k % 5 else tin)
    w.part = "seedling"
    for k in range(66):
        s, g = -600 + 120 * (k % 11), -300 + 120 * (k // 11)
        s += 26 * math.sin(k * 2.7)
        if math.hypot(s, g) > 640:
            continue
        H = 120 + 90 * (s + 600) / 1200 + 40 * math.sin(k * 1.9) + 70 * (s > 250)
        foot = P(s, -910, g)
        w.rod([foot + U * H * t + S * 16 * math.sin(3 * t + k) for t in np.linspace(0, 1, 5)], 13, 13, H / 4, wet)
        for j in range(3 if H < 200 else 5):
            for z in (0, math.pi):
                o = T.round_about(U, k * 0.7 + j * 1.57 + z)
                dd = W.unit(o + U * (0.25 + 0.12 * j))
                T.leaf(w, foot + U * H * (1.0 - 0.19 * j) + dd * 8, dd, W.unit(U - dd * (U @ dd)), 62 + 9 * j, 48, wet, fold=0.3, thick=10)
        if k % 6 == 0:
            w.sow(foot + G * 50, U, W.BED)
    # bindweed up the back, in flower
    w.part = "bindweed"
    for q, (a0, turn) in enumerate(((2.45, 0.9), (4.55, -0.8), (5.35, 0.5))):
        line = [body(a0 + turn * t + 0.10 * math.sin(9 * t), -0.36 + 1.34 * t, 40 + 12 * math.sin(11 * t)) for t in np.linspace(0, 1, 60)]
        line = inside(line)
        w.rod(W.resample(line, 42), 17, 13, 42, wet)
        for k in range(3, len(line) - 2, 3):
            o = W.unit(line[k] - U * (line[k] @ U))
            go = W.unit(np.cross(o, U) * (-1) ** k + U * 0.25)
            T.leaf(w, line[k] + o * 14 + go * 12, go, o, 88, 66, wet, fold=0.25, thick=10)
            if k % 12 == 3:
                c = line[k] + o * 26
                ax = W.unit(o + U * 0.35)
                T.turned(w, c, ax, lambda v: (14 + 66 * v ** 1.8, 104 * v), 10, 4, lambda i, j: tin if i % 2 and j < 3 else brass, thick=9)
    w.part = "robin"
    c = hoop(0.47) + U * 74
    bird(w, c, W.unit(S + G * 0.5), U, 150, brass, tin, -0.5)
    for k in range(3):
        a = 2.2 + 1.5 * k
        c = P(830 * math.cos(a), 130 + 170 * k, 830 * math.sin(a))
        go = W.unit(np.cross(U, W.unit(c)) + U * 0.2)
        bird(w, c, go, W.unit(U - go * (U @ go)), 130, brass, tin, 0.5)
    w.part = "moss"
    for k in range(20):
        w.sow(body(k * math.tau / 20, 1.0, 0) + U * 30, U, W.LEDGE)
    for d in T.spread(14, 91, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(330, 260, 1120).tolist(), "target": P(60, -20, 0).tolist(), "fov": 112},
    "rose": {"pos": P(1050, 60, 480).tolist(), "target": P(620, 40, 0).tolist(), "fov": 104},
    "rust": {"pos": P(-880, -160, -640).tolist(), "target": P(-200, -60, -100).tolist(), "fov": 96},
    "top": {"pos": P(-560, 960, 250).tolist(), "target": P(0, 180, 0).tolist(), "fov": 100},
}
PARTS = {"nucleus": "Druse", "membrane": "Tendrils", "cytoplasm": ("Afterrain", "layers"), "sky": "Overgrown"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "StarMoss", "element": "Space", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.5},
    {"species": "FallFern", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Beetle", "Mass"), ("Ant", "Mass"), ("Hummingbird", "Charge"), ("TreeFrog", "Space"), ("Wisp", "Space"))]
HIVES = []
