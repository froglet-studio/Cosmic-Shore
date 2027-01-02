"""Ten bonsai grown to the size of hills: a trunk that has changed its mind five times, and a cloud of leaf at every change.

Each time a leader was cut, the tree turned and went another way, and the shoot left behind was clipped to a flat-bottomed
cloud. So the trunk winds, the clouds stand clear of one another at every height, and the way to fly is round the trunk
from the roof of one to the underside of the next.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "cloudpruned"
SEED = 419
NAME = "Cloud Pruned"
DESCRIPTION = "Bonsai the size of hills, every bough clipped to a cloud. Climb round a winding trunk from cloud to cloud, or skim the flat undersides where the twigs show."
ORIGIN = {
    "maker": "living trees that were cut back a thousand times and never once gave up",
    "today": "a plant that loses prisms regrows the same ones in the same place",
    "needs": "a plant that turns where it was cut, so a grazed or shot tree ends up shaped by what happened to it",
}
TREES = T.spread(12, 61, jitter=0.35)
SIZE = [1.0, 0.86, 1.06, 0.78, 0.95, 1.08, 0.82, 1.0, 0.9, 0.74, 1.0, 0.88]
DOMS = T.share([s * s for s in SIZE])


def cloud(w, c, up, r, dom, k):
    """A low dome of leaf in rings, each scale over the next, on a wheel of twigs."""
    u, v = W.tangent_pair(up)
    w.part = "cloud"
    rows = max(2, round(r / 25))
    for i in range(rows + 1):
        t = i / rows
        rr = r * math.sin(t * math.pi / 2)
        h = r * 0.46 * math.cos(t * math.pi / 2)
        n = max(1, round(math.tau * rr / 27))
        for j in range(n):
            a = (j + 0.5 * (i % 2)) * math.tau / n + k
            o = u * math.cos(a) + v * math.sin(a)
            lift = W.unit(up * (math.cos(t * 1.35) + 0.12) + o * math.sin(t * 1.35))
            down = W.unit(o - lift * np.dot(o, lift)) if i else u
            w.plate(c + o * rr + up * (h + (3.0 if j % 2 else 0)), lift + down * -0.20, down, (23 if i else 26, 5, 24), W.BLUE if (j * 5 + i * 3 + int(k)) % 29 == 0 else dom)
    w.part = "twig"
    n = 7 if r > 80 else 5
    for j in range(n):
        a = j * math.tau / n + k
        o = u * math.cos(a) + v * math.sin(a)
        w.rod([c - up * 20 + o * r * 0.10, c - up * 12 + o * r * 0.5, c - up * 5 + o * r * 0.92], 6.5, 5, r * 0.42, T.after(dom), normal=up, taper=lambda t: 1.3 - 0.7 * t)


def tree(w, d, k, s, dom):
    rng = np.random.default_rng(900 + k)
    H = 560 * s
    turns = 5
    a0 = k * 2.1
    knots = [np.zeros(3)]
    for i in range(1, turns + 1):
        o = T.round_about(d, a0 + i * 2.35)
        knots.append(d * H * (i / turns) ** 0.88 + o * (92 - 9 * i) * s)
    foot = d * (T.FLOOR + 4)
    ts = np.linspace(0, turns, 44)
    K = np.array(knots)

    def at(t):                                                  # a smooth way through the knots
        i = min(int(t), turns - 1)
        f = t - i
        p0, p1, p2, p3 = K[max(0, i - 1)], K[i], K[i + 1], K[min(turns, i + 2)]
        return foot + 0.5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3)

    bark = T.after(dom)
    w.part = "trunk"
    T.stem(w, [at(t) for t in ts], lambda t: s * (50 * (1 - t) ** 1.15 + 9 + 26 * math.exp(-t * 11)), 9, 30, lambda r, i: W.BLUE if (r * 4 + i * 7) % 41 == 0 else bark,
           thick=7, twist=1.7, furrow=0.13, stagger=0.0)
    cloud(w, at(turns) + d * 14, d, 112 * s, dom, k)
    for i in range(1, turns):
        for q in range(2):                                      # the shoot left at each turn, on the outside of the bend
            t = i + (0.0 if q == 0 else 0.45)
            p = at(t)
            out = W.unit(K[i] - d * np.dot(K[i], d)) if q == 0 else T.round_about(d, a0 + i * 2.35 + 2.6 + rng.uniform(-0.3, 0.3))
            L = (232 - 30 * i - 46 * q) * s
            r = (138 - 14 * i - 24 * q) * s
            path = [p + out * L * x + d * (26 * math.sin(x * math.pi) - 18 * x) for x in np.linspace(0.08, 1, 7)]
            w.part = "bough"
            w.rod(path, 21 * s * (1 - 0.1 * i), 18 * s * (1 - 0.1 * i), 28, bark, normal=d, taper=lambda x: 1.2 - 0.6 * x)
            cloud(w, path[-1] + d * 24, d, r, dom, k + i * 1.7 + q)
            if q == 0:
                w.sow(path[-1] + d * -4 + out * r * 0.5, -d, W.LEDGE)
    w.part = "root"
    for j in range(8):                                          # roots that grip, each forking once
        o = T.round_about(d, j * math.tau / 8 + k)
        side = np.cross(d, o)
        L = (150 + 40 * math.sin(j * 2.2 + k)) * s
        hump = lambda x: 9 + 38 * s * (1 - x) ** 2.4
        w.rod([T.ground(d, o + side * 0.22 * math.sin(3 * x + j), 40 * s + L * x, hump(x)) for x in np.linspace(0, 1, 7)], 20 * s, 15 * s, 27, bark, normal=W.unit, taper=lambda x: 1.2 - 0.85 * x)
    w.part = "stone"
    for j in range(5):                                          # stepping stones round the foot
        o = T.round_about(d, a0 + j * 0.52)
        c = T.ground(d, o, 212 * s + 12 * math.sin(j * 3.1), 1)
        for i in range(3):
            g = T.round_about(W.unit(c), i * math.tau / 3 + j)
            w.plate(c + g * 15.5 + W.unit(c) * 4, W.unit(c), g, (26, 9, 17), T.after(dom, 2))
    for j in range(4):
        b = T.ground(d, T.round_about(d, a0 + 3.0 + j * 0.62), 196 * s, 2)
        w.sow(b, b, W.BED)
    w.sow(at(0.5) + T.round_about(d, a0) * 48 * s, T.round_about(d, a0), W.CLIMB)


def build(w):
    for k, d in enumerate(TREES):
        tree(w, d, k, SIZE[k], DOMS[k])
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    detail.paint(w, cloud=W.TEAMS[0], trunk=W.TEAMS[1], bough=W.TEAMS[1], root=W.TEAMS[2], stone=W.TEAMS[2], twig=W.TEAMS[2])


D0 = TREES[2]
O0 = T.round_about(D0, 0.8)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "tree": {"pos": (D0 * 760 + O0 * 480).tolist(), "target": (D0 * 740).tolist(), "fov": 84},
    "under": {"pos": (D0 * 610 + O0 * 250).tolist(), "target": (D0 * 860 - O0 * 40).tolist(), "fov": 92},
    "over": {"pos": (D0 * 1130 + O0 * 260).tolist(), "target": (D0 * 640 - O0 * 60).tolist(), "fov": 84},
}
PARTS = {"nucleus": "Inthewet", "membrane": "Onestickplease", "cytoplasm": ("Butterfly", "layers"), "sky": "Atouchoffthetop"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 22, "cap": 30, "sites": W.BED, "scale": 1.0},
    {"species": "Gentian", "element": "Charge", "count": 14, "cap": 20, "sites": W.BED, "scale": 1.0},
    {"species": "BeardLichen", "element": "Time", "count": 14, "cap": 20, "sites": W.LEDGE, "scale": 0.7},
    {"species": "ShelfStair", "element": "Mass", "count": 6, "cap": 10, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Peafowl", "Space"), ("Peafowl", "Time"), ("LeafInsect", "Time"), ("LeafInsect", "Mass"), ("Butterfly", "Charge"), ("Silkmoth", "Time"), ("TreeFrog", "Time"))]
HIVES = [("Bee Hive", "Time")]
