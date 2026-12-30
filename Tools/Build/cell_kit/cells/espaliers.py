"""An orchard trained flat: pear trees grown on wires until each is a drawing of a tree, and every drawing is a different one.

A gardener ties each shoot down for a summer and lets it up again, so a tree becomes a candlestick, a fan, a fence of
diamonds or a cup. They stand edge to the core like screens in a wing: from the side a wall of bars, from the end a line.
"""
import math

import numpy as np

import land
import detail
import world as W
import wood as T

KEY = "espaliers"
SEED = 401
NAME = "Espaliers"
DESCRIPTION = "Pear trees trained flat, into candlesticks, fans, fences and cups. Weave between the screens, thread the bars, and drop down the middle of a cup."
ORIGIN = {
    "maker": "living trees whose shoots were tied to a wire each summer by something patient",
    "today": "plants grow toward open room; none can be led along a line",
    "needs": "a shoot that follows whatever is flown past it, so pilots train the tree by where they fly",
}
FEET = T.spread(17, 53, jitter=0.3)
KINDS = ("candle", "fan", "fence", "cup", "candle", "tiers", "fan", "cup", "fence", "candle", "tiers", "fan", "candle", "cup", "fence", "tiers", "candle")
WEIGHT = {"candle": 5.0, "fan": 4.0, "fence": 4.4, "cup": 4.4, "tiers": 4.0}
DOMS = T.share([WEIGHT[k] for k in KINDS])


def limb(w, pts, wide, dom, face, leafy=(0.3, 1.0), every=30, k=0, pears=True):
    """One trained shoot with short spurs of leaf both sides of the screen, and now and then a pear."""
    w.part = "shoot"
    w.rod(pts, wide, wide * 0.85, 34, dom, normal=face, fill=0.93, taper=lambda t: 1.15 - 0.5 * t)
    path = W.resample(pts, every)
    n = len(path) - 1
    for i in range(1, n + 1):
        t = i / n
        if not leafy[0] <= t <= leafy[1]:
            continue
        go = W.unit(path[i] - path[i - 1])
        q = 1 if (i + k) % 2 else -1
        side = np.cross(go, face)
        o = W.unit(face * q * 0.9 + go * 0.55 + side * (0.5 if i % 4 < 2 else -0.5))
        w.part = "leaf"
        T.leaf(w, path[i] + o * wide * 0.7, o, W.unit(go - o * np.dot(go, o)), 31, 21, dom)
        if pears and (i * 3 + k) % 11 == 0:
            pear(w, path[i] - face * q * (wide * 0.7 + 22), T.after(dom, 2))


def pear(w, c, dom):
    w.part = "pear"
    d = W.unit(c)
    for j in range(3):
        o = T.round_about(d, j * math.tau / 3)
        w.plate(c - d * 13 + o * 6.5, o, d, (12, 6, 17), dom)
    w.add(c + d * 5, W.frame(d, T.round_about(d, 0)), (9, 9, 14), dom)


def tree(w, d, k, kind, dom):
    o = T.round_about(d, k * 1.93)
    f = np.cross(d, o)
    H = 600 - 50 * (k % 3)
    P = lambda x, h: d * (T.FLOOR + 8 + h) + o * x
    bark = T.after(dom)
    if kind == "candle":                                        # nested candlesticks: the lowest arm is the widest
        n = 3                                                  # six uprights, no middle one: the leader was cut on purpose
        for i in range(n):
            x, h = 88 * i + 46, 84 + 84 * (n - 1 - i)
            for q in (-1, 1):
                bend = [P(q * (x - 30 + 30 * math.sin(a)), h + 30 - 30 * math.cos(a)) for a in np.linspace(0, math.pi / 2, 5)]
                limb(w, [P(0, h)] + [P(q * (x - 30) * t, h) for t in (0.35, 0.7)] + bend + [P(q * x, h + 30 + (H - h - 40 - 62 * (n - 1 - i)) * t) for t in np.linspace(0.12, 1, 7)], 13, dom, f, (0.22, 1), k=k + i)
        top = 252
    elif kind == "fan":
        for i in range(11):
            a = (i - 5) * 0.205
            L = (H - 60) * (0.80 + 0.20 * math.cos(a * 1.4))
            limb(w, [P(math.sin(a) * (L * t + 8) * (1 + 0.1 * t), 96 + math.cos(a) * L * t) for t in np.linspace(0.05, 1, 9)], 13, dom, f, (0.35, 1), k=k + i)
        top = 100
    elif kind == "fence":                                       # leaning shoots, crossed: one storey in front, one behind
        for q in (-1, 1):
            for i in range(6):
                x0 = (i - 2.5) * 84 - q * 120
                limb(w, [P(x0 + q * 0.62 * h, h) + f * q * 8 for h in np.linspace(40 if i else 4, H - 80, 8)], 13, dom, f, (0.12, 1), k=k + i, every=40)
        limb(w, [P(x, H - 62) for x in np.linspace(-300, 300, 9)], 13, bark, d, (2, 3))
        top = 0
    elif kind == "tiers":
        for i in range(5):
            h, L = 92 + 104 * i, 262 - 28 * i
            for q in (-1, 1):
                limb(w, [P(q * L * t, h + 16 * t * t) for t in np.linspace(0.04, 1, 7)], 14, dom, d, (0.15, 1), k=k + i)
        top = H
    else:                                                       # a cup: eight shoots led out and up, tied with three hoops
        r = lambda t: 30 + 128 * math.sin(min(1, t * 1.5) * math.pi / 2)
        for i in range(9):
            u = T.round_about(d, i * math.tau / 9 + k)
            limb(w, [d * (T.FLOOR + 60 + (H - 80) * t) + u * r(t) for t in np.linspace(0, 1, 10)], 13, dom, u, (0.32, 1), k=k + i)
        w.part = "hoop"
        for t in (0.42, 0.70, 0.985):
            w.ring(d * (T.FLOOR + 60 + (H - 80) * t), d, r(t) + 13, 8, 7, 21, bark)
        top = 58
    w.part = "trunk"
    if top:
        T.stem(w, [P(0, h) for h in np.linspace(0, top, 5)], lambda t: 15 + 13 * math.exp(-t * 6), 6, 28, bark, thick=6, stagger=0.5)
    if kind not in ("cup",):                                    # the posts and the wires they were tied to
        w.part = "post"
        for q in (-1, 1):
            w.rod([P(q * 306, h) for h in np.linspace(-62, H * 0.72, 6)], 9, 9, 42, bark, normal=f)
    for i in range(4):
        b = T.ground(d, T.round_about(d, i * math.tau / 4 + k + 0.4), 74 + 26 * (i % 2), 2)
        w.sow(b, b, W.BED)
    if kind != "cup":
        w.sow(P(20, top * 0.5 + 40) + f * 14, f, W.CLIMB)


def build(w):
    for k, d in enumerate(FEET):
        tree(w, d, k, KINDS[k], DOMS[k])
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    detail.paint(w, shoot=W.TEAMS[1], leaf=W.TEAMS[0], trunk=W.TEAMS[2], post=W.TEAMS[2], hoop=W.TEAMS[2], pear=W.TEAMS[2])
    land.first(w, "pear")


D0, D1 = FEET[0], FEET[3]
O0 = T.round_about(D0, 0.0)
F0 = np.cross(D0, O0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "candle": {"pos": (D0 * 700 + F0 * 330).tolist(), "target": (D0 * 700).tolist(), "fov": 92},
    "along": {"pos": (D0 * 760 + O0 * 420 + F0 * 70).tolist(), "target": (D0 * 690 - F0 * 30).tolist(), "fov": 86},
    "cup": {"pos": (D1 * 1150).tolist(), "target": (D1 * 480).tolist(), "fov": 82},
}
PARTS = {"nucleus": "Cucumberslices", "membrane": "Doorwasopen", "cytoplasm": ("Orchard", "streams"), "sky": "Witheverything"}
FLORA = [
    {"species": "Foxglove", "element": "Charge", "count": 14, "cap": 20, "sites": W.BED, "scale": 0.8},
    {"species": "Edelweiss", "element": "Mass", "count": 14, "cap": 20, "sites": W.BED, "scale": 1.0},
    {"species": "Allium", "element": "Time", "count": 14, "cap": 20, "sites": W.BED, "scale": 0.8},
    {"species": "JugVine", "element": "Space", "count": 6, "cap": 10, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Peafowl", "Time"), ("Peafowl", "Charge"), ("Butterfly", "Time"), ("Butterfly", "Mass"), ("Hornet", "Charge"), ("Mantid", "Time"), ("Hummingbird", "Space"))]
HIVES = [("Bee Hive", "Time")]
