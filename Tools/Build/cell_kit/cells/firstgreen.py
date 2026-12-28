"""The first morning of a wood: seeds as big as houses have split, and every sprout is standing up.

A bean pulls itself out of the ground backward, bent double like a hoop so as not to break its tip, then straightens and
opens its two fat first leaves. All of it is here at once: seeds just cracked, hoops still bowed, and sprouts already
open with the empty coat hanging from one leaf.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "firstgreen"
SEED = 331
NAME = "First Green"
DESCRIPTION = "House sized seeds have split and the sprouts are standing up. Shoot through the bowed hoops, pass between a pair of opening leaves, and dive into a cracked seed."
ORIGIN = {
    "maker": "living seeds, all woken by the same warm day",
    "today": "flora reproduce by a drifting seed crystal, which becomes a plant without ever being a sprout",
    "needs": "a seed with a sprouting phase of its own: a coat that opens, a hoop that straightens, and first leaves that fall",
}
SPOTS = T.spread(33, 111, jitter=0.35)


def shell(w, c, axis, open_to, R, dom, k, gape):
    """Two halves of a seed coat, hinged at one end, ribbed from tip to tip."""
    a = W.unit(axis)
    x = W.unit(open_to - a * np.dot(open_to, a))
    y = np.cross(a, x)
    w.part = "coat"
    n, rows = 7, 7
    for m in (-1, 1):
        ca, sa = math.cos(gape * m), math.sin(gape * m)
        hinge = c - a * R * 1.45
        turn = lambda v: a * (np.dot(v, a) * ca - np.dot(v, y) * sa) + y * (np.dot(v, a) * sa + np.dot(v, y) * ca) + x * np.dot(v, x)
        def pt(u, q):
            r = R * math.sin(math.pi * (0.06 + 0.88 * u)) ** 0.62
            return hinge + turn(a * R * 2.9 * u + (y * m * math.cos(q) + x * math.sin(q)) * r)
        for j in range(rows):
            for i in range(n):
                q0, q1 = -1.40 + 2.8 * i / n, -1.40 + 2.8 * (i + 1) / n
                u0, u1 = j / rows, (j + 1) / rows
                p00, p10, p01, p11 = pt(u0, q0), pt(u1, q0), pt(u0, q1), pt(u1, q1)
                mid = (p00 + p10 + p01 + p11) / 4
                along, across = (p10 + p11 - p00 - p01) / 2, (p01 + p11 - p00 - p10) / 2
                w.plate(mid, np.cross(along, across), along, (np.linalg.norm(across) * 0.86, 6, np.linalg.norm(along) * 0.90), W.BLUE if i == 3 and j % 2 else dom)


def seedleaf(w, at, go, face, L, dom, k):
    """A first leaf: thick, blunt, and veined the simple way."""
    s = np.cross(face, go)
    p = lambda t: at + go * L * t - face * L * 0.30 * t * t
    w.part = "seed leaf"
    n = 6
    for j in range(n):
        t = (j + 0.5) / n
        g = W.unit(p(t + 0.05) - p(t - 0.05))
        f = np.cross(g, s)
        f = f if np.dot(f, face) > 0 else -f
        half = L * 0.40 * math.sin(math.pi * (0.13 + 0.76 * t)) ** 0.55
        w.plate(p(t), f, g, (7, 9, L / n * 0.88), W.BLUE)
        for m in (-1, 1):
            for c, wide in ((0.30, 0.44), (0.76, 0.40)):
                h = W.unit(s * m + g * 0.22 + f * (0.10 + 0.26 * c))
                w.plate(p(t) + h * (5 + half * c), W.unit(f - h * np.dot(f, h)), h, (L / n * 0.84, 6.5 - 2.5 * c, half * wide * 1.02), dom)


def hair(w, d, foot, R, dom, k):
    """The root goes down first: over the shore it spreads in a brush of fine hairs."""
    w.part = "root"
    for i in range(5):
        a = i * math.tau / 5 + k
        q = lambda t: T.ground(d, T.round_about(d, a + 0.35 * math.sin(2.6 * t + i)), R + 104 * t, 4)
        w.rod([q(t) for t in np.linspace(0, 1, 8)], 9, 7, 22, dom, normal=W.unit, taper=lambda t: 1.2 - 0.8 * t)
        for j in range(5):
            c = q(0.2 + 0.17 * j)
            g = W.unit(q(0.25 + 0.17 * j) - c)
            h = W.unit(np.cross(W.unit(c), g) * (1 if j % 2 else -1) + g * 0.5)
            w.plate(c + h * 15 + W.unit(c) * 2, c, h, (2.6, 2.2, 21), W.BLUE if j == 2 else dom)


def build(w):
    for k, d in enumerate(SPOTS):
        dom, coat = W.TEAMS[(k // 3 + k) % 3], W.TEAMS[(k // 3 + k + 1) % 3]
        o = T.round_about(d, k * 2.4)
        s = np.cross(d, o)
        stage = k % 3
        if stage == 0:                                          # just cracked: the coat gapes and a white root tip looks out
            R = 66
            c = d * (T.FLOOR + 92 + 30 * ((k // 3) % 3)) + o * 12
            shell(w, c, W.unit(o + d * 0.55), d, R, coat, k, 0.42)
            w.part = "sprout"
            pts = [c - o * 40 + o * 150 * t + d * (18 + 110 * math.sin(1.9 * t)) for t in np.linspace(0, 1, 12)]
            w.rod(pts, 25, 23, 25, dom, taper=lambda t: 1.1 - 0.75 * t)
            hair(w, d, c, 50, dom, k)
            w.sow(pts[-1] + d * 14, d, W.LEDGE)
        elif stage == 1:                                        # the hoop
            H = 330 + 60 * ((k // 3) % 3)
            wide = 105 + 12 * ((k // 3) % 3)
            p = lambda t: d * (T.FLOOR + 8 + H * math.sin(math.pi * min(t, 0.90)) ** 0.75) - o * wide * math.cos(math.pi * t) + s * 24 * math.sin(math.tau * t)
            path = [p(t) for t in np.linspace(0.02, 0.88, 40)]
            w.part = "hoop"
            T.stem(w, path, lambda t: 23 - 5 * t, 7, 24, lambda j, i: W.BLUE if (i * 3 + j) % 17 == 0 else dom, thick=6, twist=0.8, stagger=0.5)
            e, g = path[-1], W.unit(path[-1] - path[-3])
            for m in (-1, 1):                                   # the folded leaves, still pressed together like hands
                seedleaf(w, e + s * m * 11 + g * 8, W.unit(g + s * m * 0.10), s * m, 150, dom, k)
            for i in range(9):
                b = path[4 + 3 * i]
                h = W.unit(b - d * (T.FLOOR + H * 0.4))
                w.plate(b + h * 36, W.unit(path[5 + 3 * i] - b), h, (3, 2.6, 22), W.BLUE)
            hair(w, d, path[0], 128, dom, k)
            w.sow(path[20] + d * 30, d, W.LEDGE)
        else:                                                   # standing, both leaves open
            H = 330 + 95 * ((k // 3) % 3)
            axis = lambda t: d * (T.FLOOR + 5 + H * t) + o * 46 * math.sin(2.7 * t) + s * 20 * math.sin(5 * t)
            w.part = "stem"
            T.stem(w, [axis(t) for t in np.linspace(0, 1, 16)], lambda t: 21 - 6 * t, 7, 25, lambda j, i: W.BLUE if (i * 3 + j) % 17 == 0 else dom, thick=6, twist=0.9, stagger=0.5)
            top = axis(1.0)
            for m in (-1, 1):
                seedleaf(w, top + s * m * 16, W.unit(s * m + d * 0.42), W.unit(d - s * m * 0.42), 215, dom, k)
            w.part = "true leaf"
            for i in range(18):                                 # the first true leaves, still a bud of overlapping points
                q = T.round_about(d, i * W.GOLDEN + k)
                g = W.unit(q * (0.30 + 0.045 * i) + d)
                T.leaf(w, top + d * (44 - 1.7 * i) + q * (3 + 1.1 * i), g, q, 34 + 1.8 * i, 22, dom, fold=0.45, thick=2.6, rib=W.BLUE if i % 5 == 0 else None)
            if (k // 3) % 2:
                shell(w, top + s * 205 + d * 20, W.unit(s + d * 0.2), -d, 40, coat, k, 0.30)
            hair(w, d, axis(0), 24, dom, k)
            w.sow(axis(0.5) + s * 30, s, W.CLIMB)
        for i in range(4):
            b = T.ground(d, T.round_about(d, i * math.tau / 4 + k + 0.4), 150, 2)
            w.sow(b, b, W.BED if i else W.WATER)
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    detail.paint(w, coat=W.TEAMS[2], root=W.TEAMS[2], hoop=W.TEAMS[1], stem=W.TEAMS[1], sprout=W.TEAMS[1], **{"seed leaf": W.TEAMS[0], "true leaf": W.TEAMS[0]})


D0 = SPOTS[4]
O0 = T.round_about(D0, 4 * 2.4)
D1 = SPOTS[8]
S1 = np.cross(D1, T.round_about(D1, 8 * 2.4))
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1000, "distance": 0.80, "centreOrigin": True, "fov": 48},
    "hoop": {"pos": (D0 * 590 + np.cross(D0, O0) * 340).tolist(), "target": (D0 * 610).tolist(), "fov": 84},
    "leaves": {"pos": (D1 * 1090 + S1 * 60 + O0 * 210).tolist(), "target": (D1 * 900).tolist(), "fov": 86},
    "floor": {"pos": (W.unit(D0 + np.cross(D0, O0) * 0.36) * 640).tolist(), "target": (W.unit(D0 - O0 * 0.2) * 600).tolist(), "fov": 92},
}
PARTS = {"nucleus": "Threeyearsrunning", "membrane": "Airship", "cytoplasm": ("Shelling", "even"), "sky": "Woodland"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 20, "cap": 28, "sites": W.BED, "scale": 1.0},
    {"species": "Thistledown", "element": "Time", "count": 12, "cap": 16, "sites": W.BED, "scale": 0.7},
    {"species": "Saxifrage", "element": "Mass", "count": 10, "cap": 14, "sites": W.BED, "scale": 1.0},
    {"species": "Lotus", "element": "Time", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.8},
    {"species": "Ivy", "element": "Time", "count": 8, "cap": 9, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Rosette", "element": "Charge", "count": 10, "cap": 14, "sites": W.LEDGE, "scale": 0.9},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ant", "Time"), ("Ant", "Mass"), ("Beetle", "Space"), ("Butterfly", "Time"), ("LeafInsect", "Charge"), ("Rootvole", "Time"), ("TreeFrog", "Time"))]
HIVES = [("Bee Hive", "Mass")]
