"""Three pine boughs wound round the core, hung with cones as big as a vessel's turn.

The cones are plants (Conifer, Tools/Build/author_drawn_flora_assets.py). The world is the boughs they hang from: bark
in long scales, twigs, brushes of needles, and a cone's winged seeds blowing off along the way.
"""
import math

import numpy as np

import world as W

KEY = "cones"
SEED = 11
NAME = "Cones"
DESCRIPTION = "Pine boughs wind round the core, hung with great cones. Follow a cone's scales up one spiral and down the other, then thread the needles to the next. The smallest cones sting."
ORIGIN = {
    "maker": "a living plant (Garrett, 2026-12-23): every scale is a shoot, set the golden angle from the last",
    "today": "the Conifer species grows the cones at this cell's PlantScale; boughs, needles and loose seeds are laid by the world",
    "needs": "a plant that grows on a plant, so a cone roots in a bough's own limb and falls when the bough is eaten",
}


def bough(turn):
    """One bough: it leaves the core's shore, climbs as it winds, and ends near the membrane at the far side."""
    tilt = W.unit([math.cos(turn), 0.55, math.sin(turn)])
    u, v = W.tangent_pair(tilt)

    def at(t):
        a = turn + t * 1.42 * math.pi
        r = 430 + 420 * math.sin(min(1.0, t * 1.15) * math.pi / 2)
        return (u * math.cos(a) + v * math.sin(a)) * r + tilt * (230 * math.sin(t * 5.0) * t)
    return at


def brush(w, at, go, dom, n, L):
    """A shoot's tip: needles in a cone round it, every third one blue at the root."""
    u, v = W.tangent_pair(go)
    w.part = "needle"
    for k in range(n):
        a, lean = k * W.GOLDEN, 0.45 + 0.75 * ((k * 0.618) % 1)
        o = W.unit(go + (u * math.cos(a) + v * math.sin(a)) * lean)
        root = at + go * (k * 1.5) + o * 9
        w.rod([root, root + o * L * (0.8 + 0.2 * (k % 3))], 2.6, 2.6, 22, dom, taper=lambda t: 1.3 - 0.6 * t)


def seed(w, at, go, spin, dom):
    """A pine seed: the grain, and the one long wing it spins on."""
    u, v = W.tangent_pair(go)
    o = u * math.cos(spin) + v * math.sin(spin)
    side = np.cross(go, o)
    w.part = "seed"
    w.add(at, W.frame(o, go), (9, 7, 14), W.BLUE)
    for j in range(5):
        wide = 20 * math.sin(math.pi * (0.22 + 0.72 * j / 4)) + 4
        w.plate(at + o * (17 + 13 * j) + side * wide * 0.3, W.unit(go + side * 0.25), o, (wide, 2, 11), dom)


def build(w):
    for i in range(3):
        turn = i * math.tau / 3
        dom, other = W.TEAMS[i], W.TEAMS[(i + 1) % 3]
        at = bough(turn)
        w.part = "bough"
        pts = [at(t) for t in np.linspace(0, 1, 160)]
        thick = lambda t: 24 * (1.15 - 0.85 * t)
        w.rod(pts, 24, 24, 22, W.BLUE, normal=lambda p: p, taper=lambda t: 1.15 - 0.85 * t)
        w.part = "bark"
        for k in range(210):
            t = 0.01 + 0.95 * k / 210
            p, go = at(t), W.unit(at(t + 0.004) - at(t - 0.004))
            u, v = W.tangent_pair(go)
            a = k * W.GOLDEN
            o = u * math.cos(a) + v * math.sin(a)
            r = thick(t)
            w.plate(p + o * (r * 0.72 + 5), W.unit(o - go * 0.25), W.unit(go + o * 0.25), (r * 0.7, 3, 24), dom)
        for k in range(15):                     # twigs: three with cones, the rest with brushes
            t = 0.12 + 0.86 * k / 14
            p, go = at(t), W.unit(at(min(1, t + 0.004)) - at(t - 0.004))
            u, v = W.tangent_pair(go)
            up = W.unit(p)
            a = k * W.GOLDEN + i
            o = W.unit(u * math.cos(a) + v * math.sin(a))
            if k in (2, 5, 8, 11):
                hang = up if k != 8 else -up
                o = W.unit(hang - go * np.dot(hang, go))
                w.part = "twig"
                tip = p + o * 58 + go * 8
                w.rod([p + o * 20, p + o * 40, tip], 13, 13, 14, W.BLUE)
                w.sow(tip + W.unit(o + go * 0.2) * 122, W.unit(o + go * 0.2), W.WATER)
                continue
            w.part = "twig"
            tip = p + o * 92 + go * 70
            w.rod([p + o * 18, p + o * 58 + go * 24, tip], 8, 8, 14, W.BLUE, taper=lambda t: 1.2 - 0.5 * t)
            brush(w, tip, W.unit(o + go * 0.8), dom if k % 2 else other, 30, 74)
            if k % 3 == 1:
                w.sow(p - o * 30, -o, W.BED)
            w.sow(p + o * 40 + go * 40, W.unit(go - o * 0.4), W.LEDGE if k % 2 else W.BASKET)
        brush(w, at(1.0), W.unit(at(1.0) - at(0.99)), dom, 54, 96)
        for k in range(16):                     # what has blown off: a line of seeds from this bough to the next
            t = (k + 0.5) / 16
            a, b = at(0.98), bough(turn + math.tau / 3)(0.42)
            d = W.unit(W.unit(a) * (1 - t) + W.unit(b) * t)
            p = d * (np.linalg.norm(a) * (1 - t) + np.linalg.norm(b) * t + 90 * math.sin(math.pi * t))
            q = W.unit(np.cross(d, W.unit(b - a)))
            seed(w, p + q * 46 * math.sin(k * 2.4) + d * 40 * math.cos(k * 2.4), W.unit(b - a + d * 60 * math.sin(k)), k * 1.1, W.TEAMS[(i + k) % 3])


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 24, "radius": 1010, "distance": 0.76, "centreOrigin": True, "fov": 48},
    "bough": {"azimuth": 150, "elevation": 8, "radius": 1010, "distance": 0.60, "centreOrigin": True, "fov": 50},
    "cone": {"pos": [0, 0, 0], "target": [0, 0, 0], "fov": 66},
    "along": {"pos": [0, 0, 0], "target": [0, 0, 0], "fov": 80},
}
_at = bough(0.0)
_p, _q = _at(0.12 + 0.86 * 5 / 14), _at(0.12 + 0.86 * 3 / 14)
SHOTS["cone"].update(pos=[float(x) for x in _p * 1.42 + np.array([150, 210, 60])], target=[float(x) for x in _p * 1.17])
SHOTS["along"].update(pos=[float(x) for x in _q * 1.22 + np.array([0, 60, 0])], target=[float(x) for x in _p * 1.08])
FLORA = [
    {"species": "Conifer", "element": "Time", "count": 12, "cap": 12, "sites": W.WATER, "scale": 6.0},
    {"species": "Conifer", "element": "Charge", "count": 8, "cap": 10, "sites": W.BASKET, "scale": 2.0},
    {"species": "StarMoss", "element": "Time", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.8},
    {"species": "BeardLichen", "element": "Space", "count": 10, "cap": 14, "sites": W.LEDGE, "scale": 1.6},
    {"species": "Haircap", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 1.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Beetle", "Time"), ("Swift", "Time"), ("Swift", "Space"), ("Rootvole", "Time"), ("Heron", "Space"))]
HIVES = [("Bee Hive", "Time")]
