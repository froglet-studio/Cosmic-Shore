"""Cup lichens grown to the size of towers: goblets that bud more goblets from their rims, storey on storey.

A lichen is a fungus that farms. Some lift their farm on a stalk that opens into a cup, and when the cup is full grown its
rim buds three or four more, and theirs bud again. Beside them stand their cousins that never learned to make a cup, and
end every branch in a bright knob.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "pixiecups"
SEED = 467
NAME = "Pixie Cups"
DESCRIPTION = "Goblets taller than ships, with more goblets growing from their rims. Dive into a cup, turn inside the bowl, and hop up the storeys from rim to rim."
ORIGIN = {
    "maker": "living lichens, a fungus and its garden of algae grown as one body",
    "today": "no two species in the game can grow as one",
    "needs": "a plant that is two: one kind builds the cup, the other feeds it, and neither stands alone",
}
STANDS = T.spread(20, 131, jitter=0.35)
KIND = ["cup" if k % 5 < 3 else "knob" for k in range(20)]
DOMS = T.share([3.0 if x == "cup" else 2.0 for x in KIND])


def goblet(w, foot, up, h, r, dom, k):
    """A stalk that opens like a trumpet, a double lip, and meal on its walls. Returns the middle of the mouth."""
    prof = lambda t: r * (0.20 + 0.10 * math.exp(-t * 9) + 0.70 * max(0.0, (t - 0.34) / 0.66) ** 1.9)
    n = max(7, round(r / 8.2))
    w.part = "cup"
    T.stem(w, [foot + up * h * t for t in np.linspace(0, 1, 12)], prof, n, max(24, h / 6.5), dom, thick=5, stagger=0.5, long=0.88,
           skip=lambda t, a, j, i: t < 0.45 and (i % 2 == 1) and n > 9)
    top = foot + up * h
    w.part = "lip"
    m = max(9, round(r * 1.02 / 4))
    for i in range(m):                                          # a scalloped rim, standing out
        o = T.round_about(up, i * math.tau / m + k)
        w.plate(top + o * (r + 7) + up * (5 + 5 * math.cos(i * math.tau / m * 5)), up - o * 0.5, np.cross(up, o), (17, 5, math.tau * (r + 7) / m * 0.86), W.BLUE if i % 7 == 3 else dom)
    return top


def stack(w, d, k, dom):
    bright = T.after(dom)
    lean = T.round_about(d, k * 2.1)
    r0 = 92 + 16 * math.sin(k * 2.3)
    h0 = 236 + 46 * math.sin(k * 1.3)
    up = W.unit(d + lean * 0.10)
    a = goblet(w, d * (T.FLOOR + 4), up, h0, r0, dom, k)
    w.sow(a - up * 6, up, W.BASKET)
    for i in range(3 + k % 2):
        o = T.round_about(up, i * math.tau / (3 + k % 2) + k)
        u = W.unit(up + o * 0.36)
        r1 = 56 + 9 * math.sin(i * 2.6 + k)
        b = goblet(w, a + o * (r0 + 10) + up * 6, u, 168 + 34 * math.sin(i * 1.9 + k), r1, dom, k + i)
        for j in range(2 + (i + k) % 2):
            g = T.round_about(u, j * math.tau / (2 + (i + k) % 2) + i)
            v = W.unit(u + g * 0.40)
            c = goblet(w, b + g * (r1 + 9) + u * 5, v, 112, 34, dom, k + i + j)
            if np.linalg.norm(c) < 1120:
                w.part = "fruit"                                # the last cups carry the bright knobs on their rims
                for z in range(3):
                    q = T.round_about(v, z * math.tau / 3 + j)
                    knob(w, c + q * 40 + v * 17, v, 14, bright)
    w.part = "scale"
    for i in range(16):                                         # leafy scales at the foot, where the farm began
        o = T.round_about(d, i * 2.39996)
        x = 30 + 11 * math.sqrt(i) * 1.9
        w.plate(T.ground(d, o, x, 18), W.unit(d - o * 0.55), o, (30, 5, 34), dom)


def knob(w, c, d, r, dom):
    for i in range(4):
        o = T.round_about(d, i * math.tau / 4)
        w.plate(c + o * r * 0.62, o, d, (r * 1.1, r * 0.55, r * 1.7), dom)
    w.plate(c + d * r * 1.15, d, T.round_about(d, 0.7), (r * 1.2, r * 0.6, r * 1.2), dom)


def soldiers(w, d, k, dom):
    """Stalks that fork and fork, and end every one in a cap of red."""
    bright = T.after(dom)
    for i in range(4):
        o = T.round_about(d, i * math.tau / 4 + k)
        p = T.ground(d, o, 34 + 26 * (i % 2), 4)
        todo = [(p, W.unit(d + o * 0.28), 0, 26.0)]
        while todo:
            c, g, n, r = todo.pop()
            L = (150, 128, 100, 74)[n] * (1 + 0.14 * math.sin(i * 3 + n + k))
            e = c + g * L
            w.part = "stalk"
            T.stem(w, [c + g * L * t for t in np.linspace(0, 1, 6)], lambda t: r * (0.92 - 0.22 * t), 5, 46, dom, thick=5, stagger=0.5)
            if n == 3 or (n == 2 and (i + k) % 3 == 0):
                w.part = "fruit"
                knob(w, e + g * 14, g, 21, bright)
                continue
            s = W.unit(np.cross(g, T.round_about(d, n * 1.9 + i + k)))
            for q in (-1, 1):
                todo.append((e, W.unit(g + s * q * 0.42 + d * 0.12), n + 1, r * 0.76))
    b = T.ground(d, T.round_about(d, k), 118, 2)
    w.sow(b, b, W.BED)


def build(w):
    for k, d in enumerate(STANDS):
        (stack if KIND[k] == "cup" else soldiers)(w, d, k, DOMS[k])
        for i in range(2):
            b = T.ground(d, T.round_about(d, i * math.pi + k + 0.8), 156, 2)
            w.sow(b, b, W.BED)
    # one team to a kind of thing, not to a plant: bark, leaf and fruit tell themselves apart from across the cell
    detail.paint(w, cup=W.TEAMS[0], stalk=W.TEAMS[0], fruit=W.TEAMS[2], lip=W.TEAMS[1], scale=W.TEAMS[1])


D0 = STANDS[5]
O0 = T.round_about(D0, 1.0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "stack": {"pos": (D0 * 760 + O0 * 430).tolist(), "target": (D0 * 740).tolist(), "fov": 88},
    "into": {"pos": (D0 * 1080 + O0 * 40).tolist(), "target": (D0 * 560).tolist(), "fov": 88},
    "foot": {"pos": (W.unit(D0 + O0 * 0.6) * 540).tolist(), "target": (D0 * 640).tolist(), "fov": 92},
}
PARTS = {"nucleus": "Teacups", "membrane": "Cupfinal", "cytoplasm": ("Toadwood", "streams"), "sky": "Fairyring"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 22, "cap": 30, "sites": W.BED, "scale": 1.0},
    {"species": "Edelweiss", "element": "Mass", "count": 14, "cap": 20, "sites": W.BED, "scale": 0.9},
    {"species": "Gentian", "element": "Charge", "count": 12, "cap": 18, "sites": W.BED, "scale": 0.9},
    {"species": "FrostFlower", "element": "Space", "count": 8, "cap": 12, "sites": W.BASKET, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("TreeFrog", "Time"), ("TreeFrog", "Charge"), ("PeacockSpider", "Time"), ("PeacockSpider", "Mass"), ("Ant", "Time"), ("Silkmoth", "Space"), ("Firefly", "Time"))]
HIVES = [("Bee Hive", "Time")]
