"""A referee's whistle set down on a stump in a wood, with the core for the pea.

There has been a decision, and the trees have been arguing with it.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "whistle"
SEED = 1987
NAME = "Play On"
DESCRIPTION = "He put it down on a stump to write a name in his book, and then the whole wood was round him, all talking at once, and saying that they had not moved. Fly in at the mouthpiece, along the slot, round the core, which is the pea, and out through the side. It would only take one good blow to stop it. They are all still standing exactly where they were, and every one of them is offside."
ORIGIN = {
    "maker": "a man in black, who knows what he saw",
    "today": "the core of a cell rolls about in it and makes no sound",
    "needs": "a dead flora with a slot in it, that sounds when a pilot goes through at speed",
}
U = W.unit(np.array([0.04, 0.99, 0.07]))
G = W.unit(np.array([0.7, -0.03, 0.71]) - U * (np.array([0.7, -0.03, 0.71]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 850.0


def land(s, g):
    r = math.hypot(s, g)
    return -min(DEEP + 14 * math.sin(s / 105) * math.cos(g / 95), math.sqrt(max(1.0, 1135 ** 2 - r * r)))


def fern(w, p, up, m, L, dom):
    """A shuttlecock of fronds, each with its pinnae in pairs."""
    for q in range(6):
        h = T.round_about(up, 1.047 * q + m)
        b = [p + up * L * 0.8 * math.sin(1.9 * t) + h * L * t for t in np.linspace(0.05, 1, 6)]
        if max(np.linalg.norm(x) for x in b) > 1140 or min(np.linalg.norm(x) for x in b) < 450:
            continue
        w.rod(b, 11, 11, L * 0.25, dom)
        for k, (x, y) in enumerate(zip(b[1:], b)):
            for z in (-1, 1):
                d = W.unit(np.cross(up, h) * z + W.unit(x - y) * 0.5)
                e = L * 0.21 * (1 - 0.13 * k)
                w.plate(x + d * e, W.unit(np.cross(d, x - y)), d, (L * 0.075, 11, e), dom)


def floor(w, turf, n=560, seed=0.0, skip=0.0):
    for m in range(n):
        a, r = m * W.GOLDEN + seed, 1105 * math.sqrt((m + 0.5) / n)
        s, g = r * math.cos(a), r * math.sin(a)
        if r < skip:
            continue
        up = W.unit(U - P(s, 0, g) / 1140 * (0.9 if r > 780 else 0.1))
        p = P(s, land(s, g), g)
        w.plate(p, up, T.round_about(U, 1.3 * m), (62, 6, 66), turf)
        if m % 50 == 0:
            w.sow(p + up * 14, up, W.BED)


def tree(w, foot, H, girth, bark, leaves, k, low=0.45, n=22, L=230):
    """A broad tree of the wood's edge: a trunk, boughs, and leaves in sprays."""
    lean = T.round_about(U, k * 2.1) * 0.10
    f = lambda t: foot + (U + lean * t) * H * t + T.round_about(U, k) * 18 * math.sin(5 * t)
    path = [p for p in (f(t) for t in np.linspace(0, 1, 13)) if np.linalg.norm(p) < 1120]
    T.stem(w, path, lambda t: girth * (1 - 0.62 * t), 8, 64, bark, thick=15, furrow=0.10)
    m = len(path) - 1
    for q in range(n):
        x = low + (0.99 - low) * q / (n - 1)
        p = path[int(m * x)]
        o = T.round_about(U, q * W.GOLDEN + k)
        d = W.unit(o + U * 0.55)
        e = L * (1.15 - 0.6 * abs(x - 0.72) / 0.3)
        b = [p + d * e * t - U * e * 0.22 * t * t for t in np.linspace(0, 1, 5)]
        if any(not 640 < np.linalg.norm(y) < 1135 or not clear(y, 280) for y in b):
            continue
        w.rod(b, 15, 13, e / 4.2, bark)
        for j, y in enumerate(b[1:]):
            for z in (-1, 1):
                h = W.unit(np.cross(U, o) * z + d * 0.6)
                T.leaf(w, y + h * 12, h, W.unit(U + o * 0.4), 92, 62, leaves, fold=0.3, thick=8)



def build(w):
    leaf_, cord, metal = W.TEAMS
    R_, H_ = 610.0, 452.0
    w.part = "barrel"                                           # a drum lying on its side, open where the slot is
    n = 58
    at = lambda a: S * math.cos(a) * R_ + U * math.sin(a) * R_
    slot = lambda a: 1.62 < a % math.tau < 2.20
    for i in range(n):
        a = math.tau * (i + 0.5) / n
        if slot(a):
            continue
        o = W.unit(at(a))
        for j in range(8):
            w.plate(at(a) + G * H_ * (2 * (j + 0.5) / 8 - 1), o, np.cross(G, o), (2 * H_ / 8 * 0.94, 8, math.tau * R_ / n * 0.95), cord if j in (2, 5) else metal)
    w.part = "cheeks"                                           # its two sides, with the middle cut away
    rs = np.linspace(R_ - 12, 372, 6)
    for z in (-1, 1):
        A = [math.tau * i / n for i in range(n + 1)]
        T.sheet(w, lambda a, r: (S * math.cos(a) + U * math.sin(a)) * r + G * z * (H_ + 10 + 26 * math.sin(math.pi * (R_ - r) / 250)), A, rs, metal, thick=8)
        for k in range(46):
            a = math.tau * k / 46
            o = S * math.cos(a) + U * math.sin(a)
            w.plate(o * 366 + G * z * (H_ + 24), W.unit(o + G * z), np.cross(G, o), (26, 24, math.tau * 366 / 46 * 0.94), cord)
        for k in range(17):                                     # the maker's name, stamped round it
            a = -0.45 - 2.2 * k / 16
            o = S * math.cos(a) + U * math.sin(a)
            w.plate(o * 488 + G * z * (H_ + 56), G * z, W.unit(o + np.cross(G, o) * 0.5 * (-1) ** k), (13, 14, 52 if k % 4 else 74), cord)
    w.part = "mouthpiece"                                       # a flat box, running out from the top
    a0, a1 = P(-300, 520, 0), P(-985, 452, 0)
    d = W.unit(a1 - a0)
    up = W.unit(np.cross(d, G))
    up = up if up @ U > 0 else -up
    L = np.linalg.norm(a1 - a0)
    k_ = 13
    for i in range(k_):
        t = (i + 0.5) / k_
        hw, hh = 330 - 95 * t, 112 - 30 * t
        c = a0 + d * L * t
        for z in (-1, 1):
            for q in range(6):
                p = c + up * z * hh + G * hw * (2 * (q + 0.5) / 6 - 1)
                if np.linalg.norm(p) < 1150:
                    w.plate(p, up, d, (2 * hw / 6 * 0.94, 8, L / k_ * 0.95), metal)
            for q in range(2):
                p = c + G * z * hw + up * hh * (q - 0.5)
                w.plate(p, G, d, (hh * 0.92, 8, L / k_ * 0.95), metal)
    e = a1 + d * 8                                              # the lip you bite on
    for z in (-1, 1):
        w.rod([p for p in (e + up * z * 88 + G * v for v in np.linspace(-232, 232, 11)) if np.linalg.norm(p) < 1155], 28, 28, 44, cord)
        w.rod([e + G * z * 240 + up * v for v in np.linspace(-80, 80, 5)], 28, 28, 38, cord)
    w.part = "blade"                                            # the edge that does the whistling
    for i in range(11):
        p = at(1.60) + G * H_ * (2 * (i + 0.5) / 11 - 1)
        w.plate(p + U * 24 - S * 20, W.unit(U + S * 0.45), W.unit(-S + U * 0.45), (76, 14, 86), metal)
    w.part = "ring"                                             # and the cord, which goes three times round a tree root
    c = P(R_ + 74, 60, 0)
    w.ring(c, G, 72, 26, 26, 16, metal)
    T.turned(w, P(R_ + 6, 60, 0) - S * 4, S, lambda t: (44 - 16 * t, 34 * t), 10, 2, metal, thick=13)
    pts = [c + P(60, -40, 0), P(780, -120, 60), P(810, -330, 150), P(760, -560, 260), P(620, -720, 380), P(400, -790, 500), P(120, -800, 560), P(-160, -800, 500), P(-330, -790, 610), P(-200, -780, 740), P(60, -770, 760)]
    line = W.resample(pts, 30)
    for z in (-1, 1):
        cc = []
        for i, p in enumerate(line):
            g = land(p @ S, p @ G) + 24
            q = p if p @ U > g else P(p @ S, g, p @ G)
            dd = W.unit(line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)])
            cc.append(q + W.unit(np.cross(dd, U)) * 15 * z)
        w.rod([p for p in cc if np.linalg.norm(p) < 1150], 25, 20, 29, cord if z > 0 else leaf_)
    w.part = "stump"
    T.stem(w, [P(0, u, 0) for u in np.linspace(-880, -640, 6)], lambda t: 330 - 50 * t, 26, 46, cord, thick=15, furrow=0.10)
    for r in (110, 180, 250):
        w.ring(P(0, -634, 0), U, r, 24, 14, int(r / 8), cord)
    for k in range(7):
        a = math.tau * k / 7 + 0.3
        o = S * math.cos(a) + G * math.sin(a)
        pts = [o * 280 - U * 770, o * 430 - U * 835, o * 610 + U * (land(610 * math.cos(a), 610 * math.sin(a)) + 6)]
        T.stem(w, W.resample(pts, 44), lambda t: 58 - 36 * t, 9, 44, cord, thick=13)
    w.part = "book"                                             # his notebook, open at the page, and the pencil
    c = P(-560, land(-560, -330) + 40, 470)
    c = P(-590, land(-590, 420) + 44, 420)
    for z in (-1, 1):
        for i in range(4):
            for j in range(6):
                p = c + S * z * (24 + 38 * i) + U * (22 * math.sin(0.8 * i)) + G * 38 * (j - 2.5)
                w.plate(p, W.unit(U - S * z * 0.3 * math.cos(0.8 * i)), G, (36, 13, 36), metal)
        for j in range(5):
            w.plate(c + S * z * 82 + U * 42 + G * 38 * (j - 2), U, S, (10, 11, 92 - 16 * (j % 3)), cord)
    w.rod([c + P(40, 62, -70) + W.unit(P(0.5, 0.08, 0.85)) * v for v in np.linspace(0, 190, 7)], 21, 21, 30, cord)
    for q, (s, g, dom) in enumerate(((430, 640, cord), (560, 580, metal))):   # the two cards, stuck in the moss
        c = P(s, land(s, g) + 84, g)
        dd = W.unit(P(0.12 - 0.3 * q, 1, 0.1))
        x = W.unit(np.cross(dd, P(0.35, 0, 1)))
        for i in range(3):
            for j in range(4):
                w.plate(c + x * 40 * (i - 1) + dd * 42 * (j - 1.5), np.cross(dd, x), dd, (38, 13, 40), dom)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (foot @ S < -500 and abs(foot @ G) < 420):
            tree(w, foot, 980, 48, cord, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (p @ S < -500 and abs(p @ G) < 420):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(-400, 400, 980).tolist(), "target": P(-50, 10, 0).tolist(), "fov": 116},
    "mouth": {"pos": P(-960, 560, 560).tolist(), "target": P(0, 20, 0).tolist(), "fov": 112},
    "cord": {"pos": P(990, 90, 520).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
    "behind": {"pos": P(-520, 420, -930).tolist(), "target": P(0, 10, 0).tolist(), "fov": 112},
}
PARTS = {"nucleus": "Band", "membrane": "Rigging", "cytoplasm": ("Note", "layers"), "sky": "Nearlythrough"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Ant", "Charge"), ("Hummingbird", "Mass"))]
HIVES = []
