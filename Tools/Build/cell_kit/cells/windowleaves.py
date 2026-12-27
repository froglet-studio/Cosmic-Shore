"""Swiss cheese plants, climbing: leaves as wide as a yard, and every one of them full of holes.

No one agrees what the holes are for. Between each pair of ribs the blade was never filled in, close to the middle as an
oval window and at the edge as a slit, so a leaf is a comb, a sieve and a roof in one. The vines wind up poles, throw a
leaf out on a long arm at every turn, and let down ropes of root to drink from the floor.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "windowleaves"
SEED = 601
NAME = "Window Leaves"
DESCRIPTION = "Climbing vines that hold out leaves as wide as a street, each with a row of windows down both sides of its middle rib. Thread the windows, leaf after leaf, among hanging roots."
ORIGIN = {
    "maker": "living vines, which leave out the parts of a leaf they can do without",
    "today": "a leaf is solid or it is gone",
    "needs": "a leaf that grows its windows as it gets bigger, and closes one when a prism is laid in it",
}
N = 11
RIBS = 6


def half(t):
    """Half the width of a heart shaped leaf, t from stalk to tip."""
    return (math.sin(math.pi * min(1.0, 0.13 + 0.87 * t) ** 0.72)) ** 0.8


def blade(w, at, along, normal, S, dom, k):
    """One leaf. Ribs sweep out and forward; the blade is drawn between them in lanes, broad at the middle rib and near
    the edge, narrow between, which leaves the window."""
    along = W.unit(along)
    side = W.unit(np.cross(normal, along))
    up = np.cross(along, side)
    mid = lambda t: at + along * S * math.sin(1.05 * t) * 0.96 - up * S * 0.30 * t ** 2
    w.part = "rib"
    w.rod([mid(t) for t in np.linspace(-0.02, 1, 12)], 13, 11, 40, W.BLUE, normal=up, taper=lambda t: 1.25 - 0.85 * t)
    w.part = "blade"
    wide = S * 0.50
    cols = [0.02]                                               # broad strips of blade along the ribs, windows between
    for j in range(RIBS):
        cols += [cols[-1] + 0.55 / RIBS * 0.95, cols[-1] + 1.0 / RIBS * 0.95]
    rows = (0.05, 0.22, 0.42, 0.63, 0.83, 1.0)

    def sheet(t, u):
        """A point of the blade: t along the middle rib, u from it to the edge, the ribs bending forward as they go."""
        L = wide * half(t)
        v = u * L / S
        s = t + v * (-0.40 + 1.0 * t) + 0.35 * v * v
        return mid(t) + along * (s - t) * S + side * u * L * SIDE[0] + up * S * (0.11 * math.sin(math.pi * u * 0.8) - 0.10 * u * u)
    SIDE = [1]
    for q in (-1, 1):
        SIDE[0] = q
        for i in range(len(cols) - 1):
            gap = i % 2 == 1
            for r in range(5):
                if gap and (r in (1, 2) or r == 4 or (r == 3 and i % 4 == 3)):
                    continue                                    # a window, a notch in the edge, or a slit right through
                t0, t1, u0, u1 = cols[i], cols[i + 1], rows[r], rows[r + 1]
                A, B, C, D = sheet(t0, u0), sheet(t1, u0), sheet(t0, u1), sheet(t1, u1)
                h, g = (C + D - A - B) / 2, (B + D - A - C) / 2
                n = np.cross(h, g)
                if np.linalg.norm(n) < 40:
                    continue
                h1 = W.unit(h)
                w.plate((A + B + C + D) / 4, W.unit(n), h, (abs(np.linalg.norm(g - h1 * (g @ h1))) * 0.93, 5, np.linalg.norm(h) * 0.95), dom)
    return mid


def build(w):
    feet = T.spread(N, 601, jitter=0.35)
    k = 0
    for i, d in enumerate(feet):
        pole = W.TEAMS[i % 3]
        o = T.round_about(d, i * 1.9)
        H = 700
        axis = lambda t: d * (T.FLOOR + 6 + H * t) + o * 46 * math.sin(2.4 * t + i)
        w.part = "pole"
        T.stem(w, [axis(t) for t in np.linspace(0, 1, 24)], lambda t: 25 - 6 * t, 6, 44, pole, thick=7, stagger=0.5)
        vine = T.after(pole)
        x, y = W.tangent_pair(d)
        coil = lambda t: axis(0.03 + 0.94 * t) + (x * math.cos(7.5 * t + i) + y * math.sin(7.5 * t + i)) * 43
        w.part = "vine"
        w.rod([coil(t) for t in np.linspace(0, 1, 70)], 19, 17, 30, vine, normal=W.unit)
        for j in range(6):                                      # a leaf at every turn, larger the higher it is
            t = 0.17 + 0.155 * j
            p = coil(t)
            a = 2.399 * j + i * 1.3
            out = x * math.cos(a) + y * math.sin(a)
            S = 214 + 32 * j + 14 * math.sin(k * 2.1)
            arm = 92 + 13 * j
            e = p + out * arm + d * arm * 0.52
            if np.linalg.norm(e) > 1120:
                e = W.unit(e) * 1120
            dom = W.TEAMS[(k + k // 3) % 3]
            w.part = "stalk"
            w.rod([p + (e - p) * s + d * 24 * math.sin(math.pi * s) for s in np.linspace(0.08, 1, 6)], 10, 10, 30, dom, normal=out)
            blade(w, e + out * 6, W.unit(out - d * 0.22), W.unit(d + out * 0.30), S, dom, k)
            if j % 2 == 0:                                      # ropes of root, let down to the floor
                q = coil(t - 0.03) + out * 26
                s = np.cross(d, out)
                end = W.unit(q) * (T.FLOOR + 8) + s * 30
                w.part = "rope"
                w.rod([q + (end - q) * z + s * 16 * math.sin(6 * z + k) for z in np.linspace(0, 1, 14)], 6.5, 6.5, 30, vine, normal=out)
            if j == 3:                                          # the fruit: a cob in a pale hood
                b = p - out * 30
                g = W.unit(d - out * 0.7)
                w.part = "cob"
                T.stem(w, [b + g * z for z in np.linspace(10, 92, 5)], lambda z: 13 - 5 * z, 6, 14, T.after(dom), thick=6, stagger=0.5)
                w.part = "hood"
                for z in range(5):
                    r = T.round_about(g, z * 0.55 + 1)
                    for v in range(3):
                        w.plate(b + g * (18 + 32 * v) + r * (28 + 5 * math.sin(v * 1.6)), r, g, (17 - 4 * v, 4, 30), W.BLUE)
            k += 1
        for z in range(4):
            b = T.ground(d, T.round_about(d, z * math.pi / 2 + i), 112, 2)
            w.sow(b, b, W.BED)
            if z < 2:
                w.part = "root"
                g = T.round_about(d, z * math.pi + i + 0.7)
                w.rod([T.ground(d, g, 26 + 96 * s, 12 + 12 * math.sin(3 * s)) for s in np.linspace(0, 1, 7)], 13, 11, 28, pole, normal=W.unit, taper=lambda s: 1.2 - 0.6 * s)
        w.sow(axis(0.5) - o * 48, -o, W.LEDGE)
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    detail.paint(w, blade=W.TEAMS[0], pole=W.TEAMS[1], vine=W.TEAMS[2], stalk=W.TEAMS[2], root=W.TEAMS[2], rope=W.TEAMS[2], cob=W.TEAMS[2])


D0 = T.spread(N, 601, jitter=0.35)[2]
X0, Y0 = W.tangent_pair(D0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "leaf": {"pos": (D0 * 640 + X0 * 420).tolist(), "target": (D0 * 850 + X0 * 60).tolist(), "fov": 88},
    "under": {"pos": (D0 * 560 - Y0 * 240).tolist(), "target": (D0 * 960 - Y0 * 60).tolist(), "fov": 92},
    "over": {"pos": (D0 * 1150 + Y0 * 420).tolist(), "target": (D0 * 780 - Y0 * 40).tolist(), "fov": 90},
}
PARTS = {"nucleus": "Greenhouse", "membrane": "Fronds", "cytoplasm": ("Sprig", "even"), "sky": "Treehouses"}
FLORA = [
    {"species": "Heliconia", "element": "Mass", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "Fiddlehead", "element": "Time", "count": 14, "cap": 20, "sites": W.BED, "scale": 0.8},
    {"species": "Trumpet", "element": "Space", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.7},
    {"species": "AirPlant", "element": "Charge", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 0.9},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Toucan", "Mass"), ("Toucan", "Time"), ("Hummingbird", "Charge"), ("LeafInsect", "Space"), ("TreeFrog", "Time"), ("Draco", "Space"), ("Butterfly", "Mass"))]
HIVES = [("Bee Hive", "Time")]
