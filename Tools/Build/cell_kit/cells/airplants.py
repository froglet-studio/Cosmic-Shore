"""A forest that never touched the ground: air plants, holding on to each other and nothing else.

Each is a burst of curling blades round a heart, bare where its roots would be, and from that bare end hang silver
strands that catch the next plant down. They have drifted into loose ropes that wind round the core, small ones budding
from the sides of large.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "airplants"
SEED = 221
NAME = "Air Plants"
DESCRIPTION = "Great curling air plants float in chains with no ground under them. Ride the inside of a curl, let it throw you to the next plant, and follow the chain round the core."
ORIGIN = {
    "maker": "living plants that drink from the air, budding at the side and drifting apart until only a strand joins them",
    "today": "every flora is planted on a site and stays there; its crystal is its heart and its leaves grow outward from it",
    "needs": "a plant with no site, whose heart drifts with the cell's slow current and tethers to the nearest of its kind",
}
CHAIN = 27


def way(t):
    """The chain: a slow winding round the core that rises and dips."""
    a = t * math.tau
    r = 800 + 165 * math.sin(3 * a + 0.6) + 45 * math.sin(7 * a)
    z = 0.78 * math.sin(2 * a + 0.4)
    return W.unit([math.cos(a * 3) * math.sqrt(1 - z * z), z, math.sin(a * 3) * math.sqrt(1 - z * z)]) * r


def blade(w, c, out, axis, L, curl, wide, dom, k):
    """One leaf: channelled at the base, tapering to a thread, curling back past its own root."""
    side = np.cross(axis, out)
    n = max(5, int(L / 27))
    p, g = c + W.unit(out * 0.5 + axis) * 12, W.unit(out * 0.75 + axis * 0.55)
    turn = curl / n
    for j in range(n):
        t = (j + 0.5) / n
        b = turn * (0.35 + 1.3 * t)
        g = W.unit(g * math.cos(b) + np.cross(side, g) * math.sin(b) + side * 0.045 * math.sin(3 * t + k))
        up = np.cross(g, side)
        s = L / n
        f = wide * (1.05 - t) ** 0.75
        if t < 0.55:
            for m in (-1, 1):
                w.plate(p + g * s / 2 + side * m * f * 0.27, W.unit(up + side * m * -0.42), g, (f * 0.52, 2.8, s * 0.93), dom if (j + m + k) % 6 else W.BLUE)
        else:
            w.plate(p + g * s / 2, up, g, (max(2.6, f * 0.8), 2.8, s * 0.93), dom if t < 0.86 else W.BLUE)
        p = p + g * s
    return p, g


def plant(w, c, axis, size, dom, k, leaves=16):
    x, y = W.tangent_pair(axis)
    w.part = "blade"
    for i in range(leaves):
        tier = i / leaves
        a = i * W.GOLDEN + k
        o = x * math.cos(a) + y * math.sin(a)
        L = size * (1.15 - 0.45 * tier) * (1 + 0.12 * math.sin(i * 1.7))
        blade(w, c + axis * size * 0.05 * tier * 4, W.unit(o + axis * (0.1 + 1.3 * tier)), axis, L, (1.2 + 1.7 * (1 - tier) + 0.5 * math.sin(k + i)), size * 0.125, dom, i + k)
    w.part = "flower"                                                 # the spike it makes once, tubes in a row
    for j in range(5):
        a = j * 2.4
        o = x * math.cos(a) + y * math.sin(a)
        g = W.unit(axis + o * 0.45)
        w.plate(c + axis * size * (0.34 + 0.085 * j) + o * 7, o, g, (8, 6, size * 0.13), W.BLUE if j % 2 else W.TEAMS[(W.TEAMS.index(dom) + 1) % 3])
    w.part = "heel"
    for i in range(6):
        o = x * math.cos(i * math.tau / 6) + y * math.sin(i * math.tau / 6)
        w.plate(c - axis * 13 + o * 18, W.unit(o - axis * 0.8), W.unit(axis + o * 0.8), (11, 5, 20), W.BLUE)


def build(w):
    at = [way(k / CHAIN) for k in range(CHAIN)]
    axes = []
    for k, c in enumerate(at):
        go = W.unit(way((k + 0.3) / CHAIN) - way((k - 0.3) / CHAIN))
        axes.append(W.unit(W.unit(c) * (0.9 if k % 2 else -0.3) + go * 0.5 + W.unit(np.cross(c, go)) * 0.7 * math.sin(k * 1.9)))
    for k, (c, ax) in enumerate(zip(at, axes)):
        size = (270, 205, 235)[(k // 3) % 3]
        dom = W.TEAMS[k % 3]
        plant(w, c, ax, size, dom, k, 17 if size > 200 else 14)
        x, y = W.tangent_pair(ax)
        for m in range(2):                                            # pups at the heel
            o = x * math.cos(k + m * 2.8) + y * math.sin(k + m * 2.8)
            q = c - ax * 58 + o * 92
            plant(w, q, W.unit(o * 0.9 - ax * 0.7), 84, dom, k + m + 5, 9)
            w.part = "strand"
            w.rod([c - ax * 20 + (q - c + ax * 20) * t + W.unit(c) * -12 * math.sin(math.pi * t) for t in np.linspace(0, 0.86, 5)], 4.5, 4.5, 24, W.BLUE)
        w.sow(c - ax * 24, -W.unit(c), W.WATER)
    w.part = "strand"                                                 # silver threads from plant to plant
    for k in range(CHAIN):
        a, b = at[k] - axes[k] * 24, at[(k + 1) % CHAIN]
        for m in range(3):
            lo, hi = 0.0, 0.80 - 0.05 * m
            side = W.unit(np.cross(a, b))
            f = lambda t: W.unit(a + (b - a) * t) * (np.linalg.norm(a) * (1 - t) + np.linalg.norm(b) * t) + side * (m - 1) * 34 * math.sin(math.pi * t) + W.unit(a + b) * 15 * math.sin(5 * t + 2 * m)
            w.rod([f(t) for t in np.linspace(lo, hi, 30)], 5, 4, 27, W.BLUE if m == 1 else W.TEAMS[(k + (m > 1)) % 3], normal=W.unit, fill=0.84, taper=lambda t: 1.25 - 0.6 * t)
        c = f(0.45)
        w.sow(c + W.unit(c) * 8, W.unit(c), W.LEDGE)
    w.part = "seed"                                                   # what they let go settles on the core, tufts up
    for k, d in enumerate(T.spread(74, 91, jitter=0.9)):
        dom = W.TEAMS[k % 3]
        w.plate(d * (T.FLOOR + 16), T.round_about(d, k), d, (5, 5, 28), dom)
        for j in range(6):
            o = T.round_about(d, j * math.tau / 6 + k)
            w.plate(d * (T.FLOOR + 40) + W.unit(o + d * 0.7) * 17, W.unit(d - o * 0.7), W.unit(o + d * 0.7), (3, 2, 27), W.BLUE if j % 3 == 0 else dom)
        if k % 2:
            b = T.ground(d, T.round_about(d, k + 1), 44, 3)
            w.sow(b, b, W.BED)


C = way(4 / CHAIN)
N = way(5 / CHAIN)
G = W.unit(N - C)
S = W.unit(np.cross(C, G))
SHOTS = {
    "whole": {"azimuth": 34, "elevation": 20, "radius": 1130, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "burst": {"pos": (C + S * 330 + W.unit(C) * 60).tolist(), "target": C.tolist(), "fov": 80},
    "chain": {"pos": (way(3.4 / CHAIN) + S * 130).tolist(), "target": N.tolist(), "fov": 86},
    "seeds": {"pos": (W.unit(C + S * 300) * 540).tolist(), "target": (W.unit(C - S * 200) * 620).tolist(), "fov": 88},
}
PARTS = {"nucleus": "Clawmachine", "membrane": "Geckos", "cytoplasm": ("Rutting", "streams"), "sky": "Stagline"}
FLORA = [
    {"species": "BeardLichen", "element": "Time", "count": 18, "cap": 26, "sites": W.WATER, "scale": 0.9},
    {"species": "Rosette", "element": "Time", "count": 14, "cap": 20, "sites": W.LEDGE, "scale": 1.4},
    {"species": "Thistledown", "element": "Time", "count": 12, "cap": 16, "sites": W.BED, "scale": 1.0},
    {"species": "Thistledown", "element": "Space", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 0.8},
    {"species": "StarMoss", "element": "Space", "count": 14, "cap": 20, "sites": W.BED, "scale": 1.6},
    {"species": "Saxifrage", "element": "Charge", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 1.2},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hummingbird", "Time"), ("Hummingbird", "Mass"), ("TreeFrog", "Space"), ("Silkmoth", "Space"), ("Dragonfly", "Charge"), ("Wisp", "Time"))]
HIVES = []
