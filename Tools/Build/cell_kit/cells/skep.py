"""One rope of straw, wound round and round and sewn to itself with split bramble.

It is the oldest house anybody built for somebody else. The bees were not asked, but they have done it up beautifully.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "skep"
SEED = 1289
NAME = "The Skep"
DESCRIPTION = "A beehive of the old kind, one rope of straw wound into a dome and stitched with bramble. The core is where the honey ought to be. Fly in at the bees' door, up between the hanging combs, and out through the side a badger opened last winter. Every bee you meet is busy, and none of them has noticed."
ORIGIN = {
    "maker": "a beekeeper with a field of rye, and then the bees",
    "today": "a hive is a thing a fauna carries the parts of",
    "needs": "a dead flora wound by hand into a house, and a fauna that finishes the inside of it",
}
U = W.unit(np.array([-0.14, 0.98, 0.12]))
G = W.unit(np.array([0.45, 0.02, 0.89]) - U * (np.array([0.45, 0.02, 0.89]) @ U))
S = np.cross(U, G)
LOW, TOP = -590.0, 800.0


def P(s, v, g):
    return S * s + U * v + G * g


def out(a):
    return G * math.cos(a) + S * math.sin(a)


def skin(a, t, r=0.0):
    """A point of the dome: t 0 at the board, 1 at the crown, evenly along the slope."""
    q = t * 1.06
    if q < 0.31:
        k, v = 700 - 26 * (q / 0.31) ** 2, LOW + 505 * q / 0.31
    else:
        b = (q - 0.31) / 0.75 * math.pi / 2
        k, v = 674 * math.cos(b) ** 0.92 if b < math.pi / 2 else 0.0, LOW + 505 + (TOP - LOW - 505) * math.sin(b)
    k = max(8, k + r)
    return out(a) * k + U * v


HOLE = (2.45, 0.42)                                             # where the badger was


def gone(a, t):
    d = abs((a + math.pi) % math.tau - math.pi)
    if t < 0.165 and d < 0.30 * (1 - (t / 0.165) ** 3):         # the door
        return True
    e = abs((a - HOLE[0] + math.pi) % math.tau - math.pi) * max(0.35, 1 - 0.5 * t)
    return (e / 0.50) ** 2 + ((t - HOLE[1]) / 0.19) ** 2 < 1 + 0.20 * math.sin(9 * a) + 0.14 * math.sin(40 * t)


def bee(w, c, go, up, L, dark, gold, wing):
    s = np.cross(up, go)
    prof = lambda v: (L * 0.20 * math.sin(math.pi * (0.05 + 0.90 * v)) ** 0.65, L * (v - 0.62))
    T.turned(w, c, go, prof, 8, 7, lambda i, j: gold if j % 2 else dark, thick=8)
    T.turned(w, c + go * L * 0.50, go, lambda v: (L * 0.13 * math.sin(math.pi * (0.10 + 0.80 * v)), L * 0.2 * (v - 0.5)), 6, 3, dark, thick=8)
    for z in (-1, 1):
        for k, (b, l) in enumerate(((0.12, 0.66), (0.62, 0.46))):
            d = W.unit(s * z * math.cos(b) - go * math.sin(b) + up * 0.42)
            n = np.cross(d, go) * z
            w.plate(c + up * L * 0.17 + s * z * L * 0.07 + go * L * (0.10 - 0.16 * k) + d * L * l * 0.5, n, d, (L * 0.21 * (1 - 0.25 * k), 5, L * l), wing)
        h = W.unit(go + up * 0.8 + s * z * 0.4)
        w.plate(c + go * L * 0.60 + up * L * 0.08 + h * L * 0.10, up, h, (L * 0.03, L * 0.03, L * 0.18), dark)


def build(w):
    leafy, bramble, straw = W.TEAMS
    turns = 23
    w.part = "straw"                                            # one rope, from the board to the crown
    k = 0
    a = 0.0
    pos = 0.0
    while pos < turns - 0.15:
        t = (pos + 0.5) / turns
        r = np.linalg.norm(skin(a, t) - U * (skin(a, t) @ U))
        da = min(0.55, 66 / max(60, r))
        t2 = (pos + da / math.tau + 0.5) / turns
        if not gone(a + da / 2, (t + t2) / 2):
            p, q = skin(a, t), skin(a + da, t2)
            up = skin(a + da / 2, min(1, t + 0.012)) - skin(a + da / 2, t - 0.012)
            n = np.cross(up, q - p)
            n = n if n @ (p - U * (LOW + 300)) > 0 else -n
            w.plate((p + q) / 2, W.unit(n), q - p, (57, 14, np.linalg.norm(q - p) * 0.95), bramble if k % 7 == int(pos) * 3 % 7 else straw)
        a += da
        pos += da / math.tau
        k += 1
    w.part = "lip"                                              # a plait round the door
    pts = [skin(z * 0.34 * (1 - (abs(t) / 0.185) ** 3) ** 1.0, abs(t), 34) for z, t in [(-1, t) for t in np.linspace(0.0, 0.184, 12)] + [(1, t) for t in np.linspace(0.184, 0.0, 12)]]
    w.rod(W.resample(pts, 46), 50, 44, 46, bramble, normal=lambda p: W.unit(p - U * (p @ U)))
    w.part = "crown"
    w.ring(U * (TOP + 62), G, 62, 32, 30, 16, bramble)
    # the combs, hung from the roof, bending round the core
    w.part = "comb"
    for m in range(9):
        a0 = m * math.tau / 9 + 0.2
        o, x = out(a0), np.cross(U, out(a0))
        for i in range(-3, 4):
            for j in range(13):
                rr = 330 + 46 * j + (23 if i % 2 else 0)        # outwards from the middle, in a sheet that stands on edge
                v = 640 - 54 * (i + 3) - 0.00075 * rr * rr
                c = o * rr + U * v + x * 22 * math.sin(rr / 90 + m)
                wall = 674 * math.cos(math.asin(min(0.999, max(0, (v + 85) / 885)))) ** 0.92 if v > -85 else 680
                if rr > wall - 70 or np.linalg.norm(c) < 446:
                    continue
                kind = leafy if i > 0 and (j + m) % 3 == 0 else straw if (i + j) % 4 else bramble
                w.ring(c, x, 24, 26, 7, 6, kind)
    # the board, the stool it stands on, and the grass
    w.part = "board"
    fan = [i * math.tau / 44 for i in range(45)]
    T.sheet(w, lambda a_, r: out(a_) * r + U * (LOW - 46), fan, [90, 230, 370, 510, 650, 790], lambda i, j: straw if (i // 4) % 2 else bramble, thick=12, skip=lambda i, j: j == 0 and i % 2)
    T.sheet(w, lambda a_, v: out(a_) * 806 + U * v, fan, [LOW - 74, LOW - 22], bramble, thick=22)
    w.part = "leg"
    for q in range(3):
        o = out(0.6 + q * math.tau / 3)
        T.stem(w, [o * (430 + 130 * t) + U * (LOW - 66 - 270 * t) for t in np.linspace(0, 1, 6)], lambda t: 58 - 14 * t, 8, 52, bramble, thick=16)
    w.part = "stalk"                                            # borage and foxgloves leaning on it
    for m in range(26):
        a = 0.52 + m * (math.tau - 1.04) / 25 + 0.06 * math.sin(m * 2.4)
        foot = out(a) * (850 + 30 * math.sin(m * 1.7)) + U * (LOW - 30)
        H = 470 + 230 * math.sin(m * 2.9)
        lean = out(a) * 40 * math.sin(m * 1.3) + np.cross(U, out(a)) * 90 * math.sin(m * 1.9)
        at = lambda t: foot * (1 - 0.06 * t) + U * H * t + lean * t * t
        w.part = "stalk"
        w.rod([at(t) for t in np.linspace(0, 1, max(5, int(H / 52)))], 19, 19, 50, leafy, taper=lambda t: 1.2 - 0.5 * t)
        w.part = "leaf"
        for q in range(9):
            o = T.round_about(U, q * W.GOLDEN + m)
            g = W.unit(o + U * 0.65)
            T.leaf(w, at(0.04 + 0.055 * q) + g * 9, g, W.unit(U - g * (U @ g)), 108 - 6 * q, 46, leafy, fold=0.35, thick=17)
        w.part = "bloom"
        for q in range(11):
            t = 0.55 + 0.042 * q
            o = T.round_about(U, q * W.GOLDEN + m)
            c = at(t) + o * (30 - 1.5 * q)
            if m % 2:                                           # a star of five
                for e in range(5):
                    b = W.unit(T.round_about(o, e * math.tau / 5) + o * 0.45)
                    w.plate(c + b * 17, W.unit(o - b * (o @ b)), b, (15, 6, 27), bramble)
            else:
                T.turned(w, c, W.unit(o - U * 0.7), lambda v: (9 + 13 * v, 52 * v), 5, 2, bramble, thick=6)
        w.sow(foot + U * 4, U, W.BED)
    # the bees
    w.part = "bee"
    for m in range(17):
        a = 0.15 + m * 0.42 + 0.2 * math.sin(m * 2.2)
        r = 830 + 70 * math.sin(m * 1.9)
        v = -330 + (m * 0.618 % 1) * 1000
        c = out(a) * r + U * v
        if np.linalg.norm(c) > 1040:
            c = W.unit(c) * 1040
        if any(np.linalg.norm(c - np.array(s["pos"])) < 420 for s in SHOTS.values()):   # not in front of a camera
            continue
        aim = P(0, LOW + 120, 880) - c if m % 3 == 0 else np.cross(U, out(a)) * (1 if m % 2 else -1) + U * 0.3 * math.sin(m)
        go = W.unit(W.unit(aim) + out(a) * 0.1)
        up = W.unit(U - go * (U @ go))
        bee(w, c, go, up, 128, bramble, straw, leafy)
    for i in range(16):
        a, t = i * W.GOLDEN, 0.25 + 0.6 * (i / 16)
        if not gone(a, t):
            w.sow(skin(a, t, 30), W.unit(skin(a, t, 30) - skin(a, t)), W.WATER)
    for d in T.spread(14, 84, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(-150, 130, 1130).tolist(), "target": P(0, 0, 0).tolist(), "fov": 108},
    "door": {"pos": P(130, -500, 1060).tolist(), "target": P(-10, -330, 500).tolist(), "fov": 92},
    "combs": {"pos": (out(0.6) * 480 + U * 60).tolist(), "target": (out(1.5) * 430 + U * 480).tolist(), "fov": 104},
    "badger": {"pos": (out(2.35) * 1080 + U * 230).tolist(), "target": (out(2.5) * 330 + U * 60).tolist(), "fov": 98},
}
PARTS = {"nucleus": "Snailhouse", "membrane": "Brambles", "cytoplasm": ("Harvest", "layers"), "sky": "Skeps"}
FLORA = [
    {"species": "Haircap", "element": "Charge", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Time", "count": 5, "cap": 7, "sites": W.BED, "scale": 0.6},
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Space"), ("Butterfly", "Charge"), ("Hummingbird", "Time"), ("Beetle", "Mass"), ("Ant", "Time"), ("Wisp", "Space"))]
HIVES = []
