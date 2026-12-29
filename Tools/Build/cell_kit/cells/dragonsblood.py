"""Umbrella trees: each forks in two, over and over, until its twigs lie side by side in one flat roof.

The roof is spikes; the wonder is underneath, where the whole history of the forking can be seen at once. They stand in
three sizes, so the roofs overlap like stepping stones and a flight runs over one and under the next.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "dragonsblood"
SEED = 51
NAME = "Dragon Trees"
DESCRIPTION = "Eighteen umbrella trees with spiked roofs and veined undersides. Skim over one roof, dip under the next, and look up at the forks as you pass."
ORIGIN = {
    "maker": "living plants that fork in two each time they flower, and drink the mist through the spikes of the roof",
    "today": "branching flora fork as they grow, and a tip yields where a prism already stands, which is what keeps the roof one layer deep",
    "needs": "a plant whose tips all stop at one height above its own root, so forking makes a roof and not a ball",
}
TREES = T.spread(18, 3, jitter=0.45)
SIZE = [(400, 285), (150, 175), (270, 225)]                  # stem to the fork, roof radius
LEVELS = (4, 9, 20, 40, 66)


def tree(w, d, k, dom):
    stem, R = SIZE[k % 3]
    u, v = W.tangent_pair(d)
    lean = T.round_about(d, k * 1.9)
    fork = d * (T.FLOOR + stem) + lean * 22
    rise = R * 0.62

    def roof(rho, a):
        return fork + (u * math.cos(a) + v * math.sin(a)) * R * rho + d * (rise * (1 - 0.42 * rho * rho))
    w.part = "trunk"
    foot = d * (T.FLOOR + 8)
    r0 = 15 + R * 0.055
    T.stem(w, [foot + (fork - foot) * t + T.round_about(d, k) * 12 * math.sin(math.pi * t) for t in np.linspace(0, 1, 12)],
           lambda t: r0 * (1 - 0.12 * t + 0.75 * math.exp(-t / 0.12) + 0.35 * math.exp((t - 1) / 0.12)), 8, 34, lambda q, i: W.BLUE if (i + q) % 8 == 0 else dom, thick=6, twist=0.9, stagger=0.5)
    P, parent, last = [fork], [-1], [0]
    for lv, n in enumerate(LEVELS):
        f = (lv + 1) / len(LEVELS)
        new = []
        for i in range(n):
            rho = math.sqrt((i + 0.5) / n) * (0.30 + 0.70 * f)
            a = i * W.GOLDEN + lv * 0.7 + k
            p = fork + (roof(rho, a) - fork) * (1 - (1 - f) ** 1.55)
            up = min(last, key=lambda q: np.linalg.norm(P[q] + (p - P[q]) * 0 - p))
            P.append(p)
            parent.append(up)
            new.append(len(P) - 1)
        last = new
    g = T.weigh(np.array(P), parent)
    w.part = "fork"
    for n in np.argsort(-g.load[1:], kind="stable") + 1:
        a, b = g.P[parent[n]], g.P[n]
        t = (3.4 + 2.5 * g.load[n] ** 0.52) * R / 230
        L = np.linalg.norm(b - a)
        s = np.cross(W.unit(b - a), d)
        bow = d * L * 0.10
        w.rod([a + (b - a) * 0.05, (a + b) / 2 + bow, b], t, t * 0.85, L if n >= last[0] else max(18, L / 2), dom, normal=d, fill=0.9, taper=lambda x: 1.18 - 0.3 * x)
    w.part = "spike"
    for j, n in enumerate(last):
        p = g.P[n]
        o = p - fork
        o = W.unit(o - d * np.dot(o, d))
        rho = np.linalg.norm(p - fork - d * np.dot(p - fork, d)) / R
        for i in range(5):
            q = T.round_about(d, i * math.tau / 5 + j)
            go = W.unit(d * 0.95 + q * 0.8 + o * 0.7 * rho * rho)
            L = 0.17 * R
            w.plate(p + go * (L / 2 + 5) + q * 3, np.cross(go, np.cross(d, q)), go, (0.034 * R + 1, 2.2, L), W.BLUE if i == j % 5 and rho > 0.82 else dom)
        if j % 13 == 5:
            w.sow(p + d * (0.17 * R + 6), d, W.LEDGE)
        if j % 26 == 9:
            w.sow(p - d * 16, d, W.WATER)
    w.part = "root"
    for j in range(8):
        a = j * math.tau / 8 + k
        w.rod([T.ground(d, T.round_about(d, a + 0.2 * math.sin(3 * x + j)), r0 * 1.75 + (40 + 0.33 * R) * x, 4 + 16 * (1 - x) ** 2) for x in np.linspace(0, 1, 7)], 0.055 * R, 7, 18, dom, normal=W.unit, taper=lambda x: 1.2 - 0.8 * x)
        if j % 3 == 0:
            q = T.ground(d, T.round_about(d, a + 0.4), r0 * 1.8 + 64, 2)
            w.sow(q, q, W.BED)


def build(w):
    order = sorted(range(18), key=lambda k: k % 3)
    for k in order:
        tree(w, TREES[k], k, W.TEAMS[(k // 3 + k) % 3])
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    detail.paint(w, trunk=W.TEAMS[1], root=W.TEAMS[1], fork=W.TEAMS[2], spike=W.TEAMS[0])


D0 = TREES[0]
U0, V0 = W.tangent_pair(D0)
SHOTS = {
    "whole": {"azimuth": 24, "elevation": 22, "radius": 1130, "distance": 0.80, "centreOrigin": True, "fov": 48},
    "under": {"pos": (D0 * 640 + U0 * 120).tolist(), "target": (D0 * 950 + U0 * 70).tolist(), "fov": 88},
    "over": {"pos": (D0 * 1110 + U0 * 440).tolist(), "target": (D0 * 900 - U0 * 300).tolist(), "fov": 76},
    "floor": {"pos": (W.unit(D0 + U0) * 560).tolist(), "target": (W.unit(D0 + V0 * .4) * 690).tolist(), "fov": 88},
}
PARTS = {"nucleus": "Mindtheback", "membrane": "Goldenallover", "cytoplasm": ("Barb", "even"), "sky": "Parasol"}
FLORA = [
    {"species": "Rosette", "element": "Time", "count": 26, "cap": 38, "sites": W.BED, "scale": 1.7},
    {"species": "Saxifrage", "element": "Space", "count": 16, "cap": 24, "sites": W.BED, "scale": 1.7},
    {"species": "Thistledown", "element": "Time", "count": 22, "cap": 32, "sites": W.LEDGE, "scale": 1.5},
    {"species": "RockJasmine", "element": "Space", "count": 18, "cap": 26, "sites": W.LEDGE, "scale": 1.6},
    {"species": "BeardLichen", "element": "Time", "count": 18, "cap": 26, "sites": W.WATER, "scale": 2.0},
    {"species": "Lotus", "element": "Mass", "count": 6, "cap": 10, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Charge", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.3},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gecko", "Time"), ("Tern", "Time"), ("Tern", "Space"), ("Swift", "Charge"), ("Glasscud", "Mass"), ("Silkmoth", "Time"))]
HIVES = [("Bee Hive", "Time")]
