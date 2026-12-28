"""Whistling thorns: acacias that arm every joint with two long spines, and rent the swollen ones to ants.

Where a pair of spines grows fat at the foot it makes a hollow globe with a door, and the wind across a thousand doors is
where the name comes from. The branches go in zigzags, one joint left, one joint right, so the spines point every way,
and over all of it lie thin flat roofs of leaf.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "thorns"
SEED = 491
NAME = "Whistling Thorns"
DESCRIPTION = "Acacias with spines as long as a ship on every joint, and hollow globes the ants have moved into. Thread the zigzag branches, and peer through the doors as you pass."
ORIGIN = {
    "maker": "living trees and the ants they house, each the other's bodyguard",
    "today": "hives hang where a cell puts them; no plant offers one a room",
    "needs": "a plant that grows a hollow when it is grazed, and a swarm that moves in and guards that plant",
}
TREES = T.spread(12, 139, jitter=0.35)
DOMS = T.share([1 + 0.002 * k for k in range(12)])


def spine(w, c, g, L, dom, face):
    w.part = "spine"
    for j, (t, r) in enumerate(((0.25, 9.0), (0.75, 5.0))):
        w.plate(c + g * L * t, face, g, (r, r * 0.8, L * 0.48), dom)


def gall(w, c, g, r, dom, k):
    """A hollow globe round the joint, with a round door each side."""
    w.part = "gall"
    n = 7
    path = [c + g * r * 1.12 * t for t in np.linspace(-1, 1, 7)]
    T.stem(w, path, lambda t: r * max(0.30, math.sin(math.pi * (0.08 + 0.84 * t))) ** 0.8, n, r * 0.60, dom, thick=6, stagger=0.5, long=0.90,
           skip=lambda t, a, j, i: 0.3 < t < 0.7 and i in (k % n, (k + 3) % n))


def tree(w, d, k, dom):
    rng = np.random.default_rng(1200 + k)
    wood, arms = T.after(dom), T.after(dom, 2)
    H = 560 + 60 * math.sin(k * 1.9)
    lean = T.round_about(d, k * 2.2)
    trunk = [d * (T.FLOOR + 4 + H * 0.36 * t) + lean * (22 * math.sin(t * 3) + 24 * t) for t in np.linspace(0, 1, 7)]
    w.part = "trunk"
    T.stem(w, trunk, lambda t: 23 - 6 * t + 13 * math.exp(-t * 8), 7, 28, wood, thick=7, stagger=0.5)
    ends = []
    for i in range(5):                                          # five main boughs, zigzag, forking once
        o = T.round_about(d, i * math.tau / 5 + k)
        todo = [(trunk[-1 - (i % 2)], W.unit(o * 0.95 + d * 0.62), 0, 15.0, 6)]
        while todo:
            c, g, n, r, m = todo.pop()
            for j in range(m):
                s = W.unit(np.cross(g, d) + rng.normal(size=3) * 0.15)
                z = 1 if (j + n) % 2 else -1
                h = W.unit(g + s * z * 0.46)
                L = 58 - 6 * n
                e = c + h * L
                if e @ d > T.FLOOR + H - 26 or np.linalg.norm(e) > 1090:
                    h = W.unit(h - d * np.dot(h, d) + d * 0.05)
                    e = c + h * L
                w.part = "branch"
                w.add((c + e) / 2, W.frame(h, d), (r, r, L * 0.90), wood)
                fat = (j * 2 + n + i + k) % 6 == 1 and r < 14
                sp = W.unit(np.cross(h, s))
                for q in (-1, 1):
                    v = W.unit(sp * q + s * z * 0.75 + h * 0.1)
                    spine(w, e + v * (30 if fat else 6), v, 66 + 26 * rng.random(), wood, h)
                if fat:
                    gall(w, e, h, 37, arms, i + j)
                if j % 2 == 0 and n:
                    w.sow(e + d * 11, d, W.LEDGE)
                c, r = e, r * 0.93
                g = W.unit(g + d * 0.05)
            if n < 1:
                s = W.unit(np.cross(g, d))
                todo += [(c, W.unit(g + s * z * 0.62 + d * 0.18), n + 1, r * 0.8, 4) for z in (-1, 1)]
            else:
                ends.append(c)
    w.part = "leaf"
    for i, c in enumerate(ends):                                # flat roofs of leaflets, feathered from the twig
        o = W.unit(c - d * np.dot(c, d))
        for z in range(4):
            g = W.unit(T.round_about(d, z * math.tau / 4 + i))
            x = np.cross(d, g)
            for j in range(3):
                p = c + d * 16 + g * (18 + 31 * j)
                for q in (-1, 1):
                    l = 41 * (1.05 - 0.17 * j)
                    w.plate(p + (x * q + g * 0.5) * l * 0.52, d + x * q * 0.12, x * q + g * 0.5, (25, 6, l), W.BLUE if (i * 5 + z * 3 + j + q) % 41 == 0 else dom)
    w.part = "root"
    for j in range(5):
        o = T.round_about(d, j * math.tau / 5 + k)
        w.rod([T.ground(d, o, 24 + 78 * t, 4 + 14 * (1 - t) ** 2) for t in np.linspace(0, 1, 5)], 11, 8, 24, wood, normal=W.unit, taper=lambda t: 1.2 - 0.8 * t)
    for j in range(3):                                          # fallen spines, and ground to plant
        o = T.round_about(d, j * math.tau / 3 + k + 0.6)
        b = T.ground(d, o, 150, 5)
        spine(w, b + W.unit(b) * 12, np.cross(d, o), 84, wood, W.unit(b))
        b = T.ground(d, o, 200, 2)
        w.sow(b, b, W.BED)


def mounds(w):
    """Between the trees, the ants' own towers: chimneys leaning together."""
    dirs = [d for d in T.spread(70, 41, jitter=0.5) if (TREES @ d).max() < math.cos(0.36)][:12]
    for k, d in enumerate(dirs):
        w.part = "mound"
        for i in range(3):
            o = T.round_about(d, i * math.tau / 3 + k)
            h = 150 + 70 * math.sin(i * 2.2 + k)
            p = T.ground(d, o, 34, 3)
            T.stem(w, [p + d * h * t - o * 26 * t for t in np.linspace(0, 1, 7)], lambda t: 31 * (1 - 0.66 * t), 6, 28, W.TEAMS[k % 3], thick=6, stagger=0.5,
                   skip=lambda t, a, j, m: (j * 5 + m * 3 + i) % 13 == 0)


def build(w):
    for k, d in enumerate(TREES):
        tree(w, d, k, DOMS[k])
    mounds(w)
    wood, ants, leaf = W.GOLD, W.RUBY, W.JADE                    # one colour to a kind of thing: the tree, its lodgers and its roof
    detail.paint(w, trunk=wood, branch=wood, spine=wood, root=wood, gall=ants, mound=ants, leaf=leaf)


D0 = TREES[2]
O0 = T.round_about(D0, 0.9)
SHOTS = {
    "whole": {"azimuth": 58, "elevation": 34, "radius": 1080, "distance": 0.90, "centreOrigin": True, "fov": 48},
    "tree": {"pos": (D0 * 700 + O0 * 470).tolist(), "target": (D0 * 730).tolist(), "fov": 86},
    "spines": {"pos": (D0 * 800 + O0 * 210).tolist(), "target": (D0 * 790 - O0 * 40).tolist(), "fov": 90},
    "roof": {"pos": (D0 * 1130 + O0 * 260).tolist(), "target": (D0 * 780).tolist(), "fov": 86},
}
PARTS = {"nucleus": "Pincushion", "membrane": "Plains", "cytoplasm": ("Treetops", "streams"), "sky": "Giraffes"}
FLORA = [
    {"species": "Protea", "element": "Mass", "count": 12, "cap": 18, "sites": W.BED, "scale": 0.9},
    {"species": "Groundsel", "element": "Space", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "Allium", "element": "Charge", "count": 12, "cap": 18, "sites": W.BED, "scale": 0.9},
    {"species": "Haircap", "element": "Time", "count": 14, "cap": 20, "sites": W.BED, "scale": 0.9},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ant", "Time"), ("Ant", "Charge"), ("Ant", "Mass"), ("WeaverBird", "Time"), ("WeaverBird", "Space"), ("Armadillo", "Mass"), ("Gecko", "Time"))]
HIVES = [("Bee Hive", "Time")]
