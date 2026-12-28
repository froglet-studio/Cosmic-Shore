"""The feet of the rainforest's tallest trees: plank roots like sails, higher than anything that walks between them.

A kapok stands on thin soil, so it braces itself with walls of its own wood that run out from the trunk, thin as a sail
and wandering a little as they go. Between two walls is a room; over all of them the boughs go out level in whorls, and
each leaf is a hand of seven fingers.
"""
import math

import numpy as np

import detail
import land
import world as W
import wood as T

KEY = "kapok"
SEED = 421
NAME = "Kapok Fins"
DESCRIPTION = "Giant trees braced by walls of root, thin as sails and taller than towers. Dive into the rooms between the fins, skim a crest up to the trunk, and climb to the light."
ORIGIN = {
    "maker": "living trees on thin soil, bracing against a wind that has not come yet",
    "today": "a plant's prisms do not know which way they are being pushed",
    "needs": "a plant that thickens on the side that is hit, so a tree in a busy lane grows its own walls",
}
TREES = T.spread(11, 71, jitter=0.35)
SIZE = [1.0, 0.92, 1.05, 0.88, 1.0, 0.95, 1.08, 0.9, 0.98, 0.94, 1.02]
DOMS = T.share(SIZE)


def fin(w, d, a, s, k, dom):
    """A wall in staves that follow its crest, so the grain sweeps up from the ground into the trunk."""
    o = T.round_about(d, a)
    side = np.cross(d, o)
    L = (262 + 46 * math.sin(k * 2.3)) * s
    H = (330 + 60 * math.sin(k * 1.7 + 1)) * s
    crest = lambda x: H * (1 - x) ** 2.1 + 13
    away = lambda x: 30 * s * math.sin(2.6 * x * 1.6 + k * 1.9) * x
    rows = 6

    def at(x, v):
        g = T.ground(d, o + side * away(x) / 200, 34 * s + L * x)
        return g + W.unit(g * (1 - (1 - x) * 0.6) + d * T.FLOOR * (1 - x) * 0.6) * (4 + crest(x) * v)

    n = 8
    xs = np.linspace(0, 1, n + 1) ** 1.12
    w.part = "fin"
    for r in range(rows):
        v = (r + 0.5) / rows
        for j in range(n):
            x0, x1 = xs[j], xs[j + 1]
            tall = crest((x0 + x1) / 2) / rows
            if tall < 7 and r % 2 == 0 and r < rows - 1:
                continue
            tall = tall if tall >= 7 else 9
            p, q = at(x0, v), at(x1, v)
            up = W.unit(at((x0 + x1) / 2, min(1, v + 0.1)) - at((x0 + x1) / 2, v - 0.05))
            face = np.cross(q - p, up)
            w.add((p + q) / 2, W.frame(q - p, face), (tall * 0.90, 8, np.linalg.norm(q - p) * 0.95), W.BLUE if (r == rows - 1 and j % 4 == 1) else dom)
    w.part = "crest"
    top = [at(x, 1.0) + d * 7 for x in np.linspace(0.02, 1, 14)]
    w.rod(top, 13, 13, 40, dom, normal=side, taper=lambda t: 1.1 - 0.5 * t)
    c = at(0.42, 0.40)
    face = W.unit(np.cross(at(0.5, 0.4) - at(0.34, 0.4), d))
    w.sow(c + face * 9, face, W.CLIMB)


def hand(w, c, out, up, s, dom, k):
    """A leaf of seven fingers, held flat to the light."""
    side = np.cross(up, out)
    for i in range(7):
        a = (i - 3) * 0.62
        g = W.unit(out * math.cos(a) + side * math.sin(a) - up * 0.22)
        L = 58 * s * (1 - 0.055 * abs(i - 3) ** 1.3)
        w.plate(c + g * (9 + L / 2), up + g * 0.22, g, (19 * s, 3.5, L), W.BLUE if i == 3 and k % 6 == 0 else dom)


def tree(w, d, k, s, dom):
    bark, H = T.after(dom), 640 * min(1, s)
    lean = T.round_about(d, k * 1.7)
    axis = lambda t: d * (T.FLOOR + 4 + H * t) + lean * 16 * math.sin(math.pi * t)
    n = 6 if k % 2 else 7
    w.part = "trunk"
    T.stem(w, [axis(t) for t in np.linspace(0, 1, 16)], lambda t: s * (37 * (1 - 0.55 * t) + 10 * math.exp(-t * 6)), 8, 40, bark, thick=8, stagger=0.5)
    for i in range(n):
        fin(w, d, i * math.tau / n + k + 0.14 * math.sin(i * 3.3), s, k * 7 + i, bark)
    w.part = "spine"                                            # blunt thorns up the trunk, in spirals
    for i in range(26):
        t = 0.52 + 0.40 * i / 26
        o = T.round_about(d, i * 2.4)
        w.plate(axis(t) + o * (s * 37 * (1 - 0.55 * t) + 13), T.round_about(d, i * 2.4 + 1.57), o, (11, 8, 17), T.after(dom, 2))
    for i, t in enumerate((0.66, 0.80, 0.93)):                  # three whorls of level boughs, and their leaves
        m = 5
        for j in range(m):
            o = T.round_about(d, j * math.tau / m + i * 0.63 + k)
            q = np.cross(d, o)
            L = (222 - 34 * i) * s
            path = [axis(t) + o * (20 + L * x) + d * 26 * x * x + q * 14 * math.sin(3 * x + j) for x in np.linspace(0, 1, 7)]
            w.part = "bough"
            w.rod(path, 15, 13, 36, bark, normal=d, taper=lambda x: 1.2 - 0.65 * x)
            w.part = "hand"
            for h, (x, z) in enumerate(((1.0, 0), (0.80, 1), (0.80, -1), (0.52, 1), (0.52, -1))):
                p = axis(t) + o * (20 + L * x) + d * 26 * x * x + q * z * 13
                g = W.unit(o + q * z * 1.25)
                w.rod([p, p + g * 26 + d * 9], 5, 5, 26, dom, normal=d)
                hand(w, p + g * 30 + d * 10, g, d, s, dom, h + j + i)
            if j % 2 == 0:
                w.sow(path[3] - d * 10, -d, W.LEDGE)
            if (i + j) % 3 == 0:                                # a pod, split, with its floss coming out
                w.part = "pod"
                c = path[4] - d * 34
                for z in range(4):
                    g = T.round_about(d, z * math.tau / 4 + j)
                    w.plate(c + g * 11, g, d, (13, 4, 42), T.after(dom, 2))
    hand(w, axis(1.0) + d * 12, lean, d, s, dom, k)
    for i in range(n):
        b = T.ground(d, T.round_about(d, (i + 0.5) * math.tau / n + k), 196 * s, 2)
        w.sow(b, b, W.BED)


def build(w):
    for k, d in enumerate(TREES):
        tree(w, d, k, SIZE[k], DOMS[k])
    # one team to a kind of thing, not to a plant: bark, leaf and fruit tell themselves apart from across the cell
    detail.paint(w, fin=W.TEAMS[1], spine=W.TEAMS[1], hand=W.TEAMS[0], trunk=W.TEAMS[2], bough=W.TEAMS[2], pod=W.TEAMS[2], crest=W.TEAMS[2])
    land.first(w, "crest")


D0 = TREES[2]
O0 = T.round_about(D0, 2 + math.pi / 7)
Q0 = np.cross(D0, O0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "room": {"pos": T.ground(D0, O0, 330, 90).tolist(), "target": (D0 * 640).tolist(), "fov": 92},
    "crest": {"pos": (D0 * 790 + O0 * 300 + Q0 * 160).tolist(), "target": (D0 * 560).tolist(), "fov": 88},
    "crown": {"pos": (D0 * 720 + O0 * 210).tolist(), "target": (D0 * 1010 - O0 * 90).tolist(), "fov": 92},
}
PARTS = {"nucleus": "Wheelitin", "membrane": "Monkeys", "cytoplasm": ("Tropics", "streams"), "sky": "Nextcounty"}
FLORA = [
    {"species": "Heliconia", "element": "Charge", "count": 12, "cap": 18, "sites": W.BED, "scale": 0.9},
    {"species": "TreeFern", "element": "Space", "count": 10, "cap": 15, "sites": W.BED, "scale": 0.6},
    {"species": "Monstera", "element": "Mass", "count": 12, "cap": 18, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Rafflesia", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "BeardLichen", "element": "Time", "count": 14, "cap": 20, "sites": W.LEDGE, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Toucan", "Time"), ("Toucan", "Charge"), ("Draco", "Space"), ("Draco", "Time"), ("Flittermouse", "Time"), ("Armadillo", "Mass"), ("TreeFrog", "Time"))]
HIVES = [("Bee Hive", "Time")]
