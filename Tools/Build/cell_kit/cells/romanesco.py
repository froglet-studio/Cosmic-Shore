"""A romanesco, spires wound out of smaller spires wound out of smaller ones, standing round the core like a town on a hill.

Look closer. It is the same again. Look closer.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "romanesco"
SEED = 2803
NAME = "Look Closer"
DESCRIPTION = "It is a cabbage, if you ask it quickly. If you ask it slowly it is a spire. The spire is made of spires, going round and up in a very good order, and each of those is made of spires, going round and up in the same good order, and somebody was once asked to count them and went in with a sandwich and a pencil. He is understood to be making progress. You can boil it for eight minutes. Most people have not got the nerve. Fly in at the open side, down the streets between the spires, round the core, and out over the top of the tallest."
ORIGIN = {
    "maker": "one rule about where to put the next one, and nobody to say stop",
    "today": "a flora's branches are smaller than its trunk, and there it ends",
    "needs": "a flora that grows a whole small copy of itself wherever it would have grown a leaf, down to the last single prism",
}
U = W.unit(np.array([0.05, 0.99, 0.03]))
G = W.unit(np.array([0.67, 0.05, 0.74]) - U * (np.array([0.67, 0.05, 0.74]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 930.0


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


MAIN = W.unit(U * 0.86 - G * 0.50 + S * 0.10)                   # where the whole thing points
WAY = W.unit(G * 0.94 + U * 0.30)                               # where it has been left open


def spire(w, b, o, r, h, body, buds, big):
    """A cone, and on it a spiral of cones."""
    x = T.round_about(o, 0.3); y = np.cross(o, x)
    f = lambda t: (r * (1 - t) ** 0.85 + 4, h * t)
    T.turned(w, b, o, f, 9 if big else 6, 6 if big else 3, body, thick=11)
    m = 40 if big else 12
    for i in range(m):
        t = 1 - ((i + 1.0) / (m + 0.5)) ** 0.62
        a = 2.39996 * i
        d = x * math.cos(a) + y * math.sin(a)
        rr = r * (1 - t) ** 0.85 + 4
        z = r * (0.20 + 0.24 * (1 - t))
        n = W.unit(d * 0.86 + o * 0.62)
        p = b + o * h * t + d * (rr + 10)
        if not clear(p, 190) or np.linalg.norm(p + n * z * 1.7) > 1108 or np.linalg.norm(p) < 450:
            continue
        if big and z > 34:
            w.rod([p + n * 4, p + n * z * 0.75, p + n * z * 1.6], z * 0.92, z * 0.92, z * 0.72, buds, taper=lambda t: 1 - 0.78 * t)
        else:
            z = max(z, 15)
            w.plate(p + n * z * 0.6, d, n, (z * 0.85, z * 0.6, z * 1.3), buds)


def build(w):
    leaf_, body, buds = W.TEAMS
    x = T.round_about(MAIN, 0.0); y = np.cross(MAIN, x)
    w.part = "spires"
    n = 0
    for i in range(48):                                         # the good order
        b = math.acos(1 - 1.78 * (i + 0.5) / 48)
        a = 2.39996 * i
        d = MAIN * math.cos(b) + (x * math.cos(a) + y * math.sin(a)) * math.sin(b)
        if math.acos(np.clip(d @ WAY, -1, 1)) < 0.80:
            continue
        r = 116 + 58 * (b / 2.45) ** 0.8
        h = 390 + 90 * math.cos(b) ** 2 if b < 1.57 else 350
        o = W.unit(d + 0.22 * MAIN)
        base = d * 590
        if not clear(base + o * h * 0.6, 260):
            continue
        spire(w, base, o, r, min(h, 1085 - 590), body, buds, True)
        n += 1
    w.part = "inside"                                           # where they all come from
    AA = np.linspace(0, math.tau, 31); BB = np.linspace(0.05, 2.45, 16)
    f = lambda a, b: (MAIN * math.cos(b) + (x * math.cos(a) + y * math.sin(a)) * math.sin(b)) * 540
    T.sheet(w, f, AA, BB, body, thick=11, skip=lambda i, j: math.acos(np.clip(W.unit(f((AA[i] + AA[i + 1]) / 2, (BB[j] + BB[j + 1]) / 2)) @ WAY, -1, 1)) < 0.70)
    w.part = "leaves"                                           # it is a cabbage, if you ask it quickly
    for q in range(9):
        a = math.tau * q / 9
        o = W.unit(x * math.cos(a) + y * math.sin(a) - 0.42 * MAIN)
        if o @ WAY > 0.62:
            continue
        s = W.unit(np.cross(MAIN, o))
        lf = lambda v, t: -MAIN * 470 + o * (330 + 520 * t) + MAIN * (330 * t ** 1.6 + 40 * v * v) + s * v * 190 * math.sin(math.pi * (0.16 + 0.70 * t)) ** 0.7 + MAIN * 18 * math.sin(9 * v + 11 * t)
        T.sheet(w, lf, np.linspace(-1, 1, 8), np.linspace(0, 1, 11), leaf_, thick=12,
                skip=lambda i, j, lf=lf: not 470 < np.linalg.norm(lf(-1 + 2 * (i + 0.5) / 7, (j + 0.5) / 10)) < 1108 or not clear(lf(0, (j + 0.5) / 10), 180))
    w.part = "stalk"
    line = [p for p in W.resample([-MAIN * 580, -MAIN * 760 - U * 30, -MAIN * 860 - U * 110], 32) if np.linalg.norm(p) < 1090]
    if len(line) > 2:
        T.stem(w, line, lambda t: 110, 9, 31, leaf_, thick=13)
    w.part = "town"                                             # look closer
    for q in range(26):
        a = 2.39996 * q
        r = 260 + 540 * math.sqrt((q + 0.5) / 26)
        s, g = r * math.cos(a), r * math.sin(a)
        b = P(s, land(s, g) + 6, g)
        h = 120 + 70 * ((q * 0.618) % 1)
        if clear(b + U * h * 0.6, 260):
            spire(w, b, W.unit(U + 0.1 * S * math.sin(q)), 52, h, body, buds, False)
    w.part = "pencil"                                           # he is understood to be making progress
    c = P(140, land(140, 660) + 120, 660)
    if clear(c, 240):
        o = W.unit(U * 0.9 + S * 0.42)
        w.rod([c - o * 70, c, c + o * 70, c + o * 140], 20, 20, 66, leaf_)
        w.plate(c - o * 116, S, o, (13, 13, 22), body)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, leaf_, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 960 or p @ G > 200):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(-330, 300, 1050).tolist(), "target": P(0, 30, 0).tolist(), "fov": 122},
    "side": {"pos": P(1060, 330, 260).tolist(), "target": P(0, 30, 0).tolist(), "fov": 120},
    "above": {"pos": P(380, 980, 400).tolist(), "target": P(0, 30, 0).tolist(), "fov": 120},
    "low": {"pos": P(430, -340, 990).tolist(), "target": P(0, 50, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Helterskelter", "membrane": "Snails", "cytoplasm": ("Spore", "layers"), "sky": "Spiral"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Wisp", "Charge"), ("Butterfly", "Time"), ("Ant", "Mass"), ("Butterfly", "Space"), ("Beetle", "Time"))]
HIVES = []
