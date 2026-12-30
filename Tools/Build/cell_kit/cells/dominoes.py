"""A line of dominoes winding twice round the core on a wooden track in a wood, and half of it has gone.

It took all of one summer to stand them up. Nobody saw who started it.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "dominoes"
SEED = 1999
NAME = "Nobody Breathe"
DESCRIPTION = "It took him the whole of the summer, twice round and up as far as the treetops, and he had one left in his hand when a leaf came down. Fly in between the two turns of the track, round the core, and up along the line to where it has got to, which is about half way. It is falling very slowly. It has been falling very slowly for years. If you are careful how you go past, the rest of them may still be all right."
ORIGIN = {
    "maker": "somebody with a steady hand and no sisters",
    "today": "a prism that is taken makes no difference to the one beside it",
    "needs": "a dead flora in a row, where each piece that is taken leans on the next one, all the way up",
}
U = W.unit(np.array([0.04, 0.99, -0.06]))
G = W.unit(np.array([0.7, 0.01, 0.71]) - U * (np.array([0.7, 0.01, 0.71]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 880.0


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
    leaf_, pip, tile = W.TEAMS
    TURNS, R0 = 1.80, 700.0
    A0 = 1.9
    def line(t):
        a = A0 + math.tau * TURNS * t
        r = R0 + 70 * (1 - t)
        return P(r * math.cos(a), -640 + 1010 * t, r * math.sin(a))
    w.part = "track"                                            # a plank road, on legs
    q_ = 150
    for k in range(q_):
        p, d = line((k + 0.5) / q_), W.unit(line((k + 0.9) / q_) - line((k + 0.1) / q_))
        o = W.unit(P(p @ S, 0, p @ G))
        L = np.linalg.norm(line((k + 1) / q_) - line(k / q_))
        w.plate(p - U * 14, W.unit(np.cross(d, o)), o, (L * 0.86, 15, 250), leaf_)
        for z in (-1, 1):
            w.plate(p + o * z * 112 - U * 40, o, d, (30, 17, L * 0.95), pip)
    w.part = "legs"
    for k in range(11):
        t = 0.10 + 0.088 * k
        p = line(t)
        o = W.unit(P(p @ S, 0, p @ G))
        for z in (-1, 1):
            a = p + o * z * 95 - U * 62
            b = a + o * z * 24
            low = land(b @ S, b @ G)
            # a leg stops where the turn below begins
            under = [line(t2) @ U for t2 in (t - 1 / TURNS,) if t2 > 0]
            end = max([low] + [u + 6 for u in under])
            if a @ U - end > 60:
                w.rod(W.resample([a, P(b @ S, end + 8, b @ G)], 48), 27, 27, 45, pip)
        if not under and p @ U - land(p @ S, p @ G) > 260:
            w.rod(W.resample([p - o * 100 - U * 90, p + o * 108 - U * 230], 44), 20, 20, 41, pip)
    w.part = "dominoes"
    N_, H_, B_, TH = 31, 285.0, 158.0, 44.0
    gone = 15
    spot = {0: [], 1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, 1), (-1, 1), (1, -1)],
            5: [(-1, -1), (1, 1), (-1, 1), (1, -1), (0, 0)], 6: [(-1, -1), (1, 1), (-1, 1), (1, -1), (-1, 0), (1, 0)]}
    for k in range(N_):
        t = 0.025 + 0.95 * k / (N_ - 1)
        p, d = line(t), line(t + 0.004) - line(t - 0.004)
        d = W.unit(d - U * (d @ U))
        o = np.cross(U, d)
        lean = 0.0 if k > gone + 1 else {gone + 1: 0.17, gone: 0.42, gone - 1: 0.60}.get(k, 0.74)
        up = W.unit(U * math.cos(lean) + d * math.sin(lean))    # turned about its front foot
        nn = np.cross(o, up)
        nn = nn if nn @ d > 0 else -nn
        foot = p + d * TH / 2
        c = foot + up * (H_ / 2 + 4) - nn * TH / 2
        for z in (-1, 1):
            for i in range(2):
                for j in range(4):
                    w.plate(c + nn * z * (TH / 2 - 6) + o * B_ * (i - 0.5) / 2 + up * H_ * ((j + 0.5) / 4 - 0.5), nn, up, (B_ / 2 * 0.95, 12, H_ / 4 * 0.95), tile)
            for j in range(4):
                w.plate(c + o * z * (B_ / 2 - 3) + up * H_ * ((j + 0.5) / 4 - 0.5), o, up, (TH * 0.50, 12, H_ / 4 * 0.95), tile)
            w.plate(c + up * z * (H_ / 2 - 3), up, o, (TH * 0.50, 12, B_ * 0.84), tile)
            for half, n_ in ((-1, (3 * k + 1) % 7), (1, (5 * k + 4) % 7)):
                for x, y in spot[n_]:
                    w.plate(c + nn * z * (TH / 2 + 9) + o * 46 * x + up * (half * H_ / 4 + 42 * y), nn, W.unit(up + o), (25, 13, 25), pip)
            w.plate(c + nn * z * (TH / 2 + 8), nn, o, (9, 12, B_ * 0.8), pip)
    w.part = "leaf"                                             # the one that did it, still in the air
    c = line(0.0) + P(-60, 170, 60)
    T.leaf(w, c, W.unit(P(0.5, -0.5, 0.6)), U, 210, 150, leaf_, fold=0.35, thick=12)
    w.part = "spare"                                            # and the box, with the lid off
    c = P(150, land(150, 640) + 14, 640)
    x = W.unit(P(1, 0, 0.25))
    y = np.cross(U, x)
    for i in range(6):
        for j in range(3):
            w.plate(c + x * 58 * (i - 2.5) + y * 58 * (j - 1), U, x, (55, 13, 55), pip)
    for z in (-1, 1):
        for i in range(6):
            w.plate(c + x * 58 * (i - 2.5) + y * z * 88 + U * 42, y, x, (66, 13, 55), pip)
        for j in range(3):
            w.plate(c + y * 58 * (j - 1) + x * z * 176 + U * 42, x, y, (66, 13, 55), pip)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 900):
            tree(w, foot, 980, 48, pip, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 900):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(-990, 190, 470).tolist(), "target": P(0, 0, 0).tolist(), "fov": 114},
    "start": {"pos": P(300, 330, 1060).tolist(), "target": P(0, -20, 0).tolist(), "fov": 118},
    "standing": {"pos": P(700, 620, -640).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
    "low": {"pos": P(420, -330, 980).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
}
PARTS = {"nucleus": "Allthetens", "membrane": "Stilldrawingit", "cytoplasm": ("Joinery", "layers"), "sky": "Nodangeratall"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Gecko", "Time"), ("Ant", "Charge"))]
HIVES = []
