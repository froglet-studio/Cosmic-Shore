"""A hop garden the week before picking: green ropes climbing strings to a net of wire as high as a church.

Four strings go up from every root, leaning out to the wires, so the rows make long tents with a path down the middle and
another between. Hops climb by turning, always the same way as the sun. At the top they spill over and hang down in swags
of soft cones. Whoever stands in the alley sees nothing but verticals and a slot of sky.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "hopgarden"
SEED = 757
NAME = "Hop Garden"
DESCRIPTION = "Rows of hops climbing their strings to a high net of wire, making long green tents that run right round the core. Race the alleys flat out, and cut across where the strings part."
ORIGIN = {
    "maker": "people with stilts and a great deal of string, and a plant that will climb anything",
    "today": "plants grow where they like",
    "needs": "a plant that follows a line somebody has strung, so that a pilot can plan a wood",
}
LANES = 3
AXIS = W.unit(np.array([-0.38, 0.86, 0.34]))
UA, VA = W.tangent_pair(AXIS)
HIGH = 900.0


def at(a, b, r):
    """a round the axis, b the latitude of the row."""
    return ((UA * math.cos(a) + VA * math.sin(a)) * math.cos(b) + AXIS * math.sin(b)) * r


def cone(w, p, d, S, dom, k):
    """A hop: soft scales round a thread, pointing down."""
    w.part = "cone"
    x, y = W.tangent_pair(d)
    for r in range(3):
        for i in range(4):
            a = i * math.tau / 4 + r * 0.79 + k
            o = x * math.cos(a) + y * math.sin(a)
            t = S * 0.42 * math.sin(math.pi * (0.30 + 0.24 * r))
            w.plate(p - d * S * (0.22 + 0.40 * r) + o * t, W.unit(o + d * 0.35), W.unit(-d - o * 0.12 * (r - 1)), (S * 0.46, 5, S * 0.52), dom)


def build(w):
    rows = [(-1 + i) * 0.62 for i in range(LANES)]
    k = 0
    for r, b in enumerate(rows):
        n = max(6, int(round(math.cos(b) * math.tau * T.FLOOR / 150)))
        for i in range(n):
            a = i * math.tau / n + r * 0.3
            foot = at(a, b, T.FLOOR + 8)
            d = W.unit(foot)
            dom = W.TEAMS[r]
            w.part = "hill"                                     # the mound at the root
            for z in range(5):
                o = T.round_about(d, z * math.tau / 5 + i)
                w.plate(T.ground(d, o, 21, 9), W.unit(d + o * 0.4), o, (17, 9, 21), dom)
            for q, v in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
                top = at(a + v * 0.25 * math.tau / n, b + q * 0.20, HIGH)
                if (i * 3 + r + (q > 0) * 2 + (v > 0)) % 9 == 0:
                    continue                                    # a string that broke
                s = np.cross(W.unit(top - foot), d)
                s = W.unit(s)
                t_ = np.cross(W.unit(top - foot), s)
                line = lambda t: foot + (top - foot) * t
                m = 21
                w.part = "string"
                w.rod([line(t) for t in np.linspace(0.02, 1, 5)], 4.5, 4.5, 110, dom, normal=d)
                grown = 0.86 if (i + q) % 5 == 0 else 1.0
                hx = lambda t: line(t) + (s * math.cos(24 * t + k) + t_ * math.sin(24 * t + k)) * 10.5
                w.part = "bine"
                w.rod([hx(t) for t in np.linspace(0.02, grown, 60)], 9, 8, 26, dom, normal=d)
                w.part = "leaf"
                for j in range(3, m):
                    t = j / m
                    if t > grown:
                        break
                    for z in (0, 1):
                        g = W.unit(s * math.cos(j * 1.57 + z * math.pi) + t_ * math.sin(j * 1.57 + z * math.pi) + d * 0.1)
                        S = 21 + 13 * t
                        if (j + z) % 2 == 0:
                            w.plate(line(t) + g * (14 + S * 0.5), W.unit(d - g * 0.3), g, (S * 0.95, 4, S), dom)
                k += 1
            if i % 2 == 0:                                      # swags let down from the wire
                for q in (-1, 1):
                    e = at(a + 0.2 * math.tau / n, b + q * 0.20, HIGH - 12)
                    u = W.unit(e)
                    L = 130 + 60 * math.sin(k * 1.7 + q)
                    side = np.cross(u, T.round_about(u, k))
                    pts = [e - u * L * t + side * 12 * math.sin(5 * t + k) for t in np.linspace(0, 1, 9)]
                    w.part = "bine"
                    w.rod(pts, 7, 7, 26, dom, normal=side)
                    for j in range(1, 8, 2):
                        cone(w, np.array(pts[j]) + side * 17 * (1 if j % 4 == 1 else -1), u, 27, T.after(dom), j)
            if i % 2:
                g = T.ground(d, np.cross(AXIS, d) / np.linalg.norm(np.cross(AXIS, d)), 60, 2)
                w.sow(g, g, W.BED)
        for q in (-1, 1):                                       # wires along the rows
            w.part = "wire"
            m = max(24, int(math.cos(b + q * 0.20) * math.tau * HIGH / 60))
            w.rod([at(j * math.tau / m, b + q * 0.20, HIGH + 9) for j in range(m)], 7, 6, 58, W.TEAMS[r], normal=W.unit, closed=True)
    for i in range(9):                                          # poles and cross wires
        a = i * math.tau / 9 + 0.13
        dom = W.TEAMS[i % 3]
        w.part = "wire"
        w.rod([at(a, b, HIGH + 26) for b in np.linspace(rows[0] - 0.31, rows[-1] + 0.31, 34)], 7, 6, 58, dom, normal=W.unit)
        for r, b in enumerate(rows):                            # in the rows, so the alleys stay clear
            d = W.unit(at(a, b, 1.0))
            w.part = "pole"
            T.stem(w, [d * h for h in np.linspace(T.FLOOR + 6, HIGH + 40, 12)], lambda t: 11 - 3 * t, 5, 48, W.TEAMS[r], thick=7, stagger=0.5)
            if r in (0, LANES - 1) and i % 2:                       # stays at the ends of the rows
                e = W.unit(at(a, b + (0.40 if r else -0.40), 1.0)) * (T.FLOOR + 14)
                w.part = "wire"
                w.rod([d * (HIGH + 20) + (e - d * (HIGH + 20)) * t for t in np.linspace(0.02, 1, 8)], 6, 6, 58, dom, normal=np.cross(d, e))
            if i % 3 == 0:
                w.sow(d * 800 + T.round_about(d, 0.5) * 22, T.round_about(d, 0.5), W.LEDGE)
    for q in (-1, 1):                                           # an oast house over each pole: round, with a crooked white cowl
        d = AXIS * q
        dom = W.TEAMS[(q + 1) // 2]
        w.part = "oast"
        R = 92
        us, x, y = np.linspace(0, math.tau, 17), *W.tangent_pair(d)
        o_ = lambda a: x * math.cos(a) + y * math.sin(a)
        T.sheet(w, lambda a, v: d * (T.FLOOR + 14 + 150 * v) + o_(a) * R, us, np.linspace(0, 1, 6), dom, skip=lambda i, j: (i in (3, 4) and j < 3) or (i in (11, 12) and j < 3) or (i % 8 == 0 and j == 3), thick=9)
        w.part = "roof"
        T.sheet(w, lambda a, v: d * (T.FLOOR + 170 + 210 * v) + o_(a) * (R + 12) * (1 - 0.80 * v), us, np.linspace(0, 1, 8), T.after(dom), thick=8)
        w.part = "cowl"
        T.sheet(w, lambda a, v: d * (T.FLOOR + 384 + 96 * v) + o_(a) * 22 * (1 - 0.72 * v) + x * 22 * v * v, np.linspace(0.7, math.tau - 0.7, 8), (0, 0.33, 0.66, 1), T.after(dom, 2), thick=6)
        for z in range(4):
            g = T.ground(d, T.round_about(d, z * math.pi / 2 + 0.6), 138, 2)
            w.sow(g, g, W.BED)
    leaf, flower, wood = W.TEAMS
    detail.paint(w, leaf=leaf, bine=flower, cone=flower, pole=wood, string=wood, wire=wood, oast=wood, roof=wood, cowl=wood, hill=wood)


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "alley": {"pos": at(0.0, 0.31, 640).tolist(), "target": at(0.6, 0.31, 690).tolist(), "fov": 96},
    "tent": {"pos": at(1.0, 0.0, 800).tolist(), "target": at(1.6, 0.0, 820).tolist(), "fov": 96},
    "oast": {"pos": (AXIS * 700 + UA * 420).tolist(), "target": (AXIS * 640).tolist(), "fov": 88},
}
PARTS = {"nucleus": "Thisisnottheallotment", "membrane": "Middleoftheroad", "cytoplasm": ("Bee", "beads"), "sky": "Longears"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 12, "cap": 18, "sites": W.BED, "scale": 0.8},
    {"species": "Clover", "element": "Charge", "count": 12, "cap": 18, "sites": W.BED, "scale": 1.0},
    {"species": "Marram", "element": "Mass", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "Ivy", "element": "Space", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ladybird", "Time"), ("Ladybird", "Charge"), ("Swallow", "Time"), ("Swallow", "Space"), ("Owl", "Mass"), ("Hare", "Time"), ("Butterfly", "Mass"))]
HIVES = [("Bee Hive", "Time")]
