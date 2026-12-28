"""A light bulb hung in a wood on its own bit of flex, with the core for what is glowing in it.

There is no switch. People have looked.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "lightbulb"
SEED = 1979
NAME = "Who Left That On"
DESCRIPTION = "It has been burning in the wood since before anybody can remember, and every one of them has said the same thing, and gone to find the switch. The flex goes up into the tree and that is the last of it. Fly in through the broken pane, round the core, which is hot, up between the two wires that hold it, and out by the neck. The moths think that it is wonderful. It is only sixty watts."
ORIGIN = {
    "maker": "somebody who only went out for a minute",
    "today": "the core is the light of a cell, and nobody can put it out",
    "needs": "a dead flora of glass and wire that dims when every pilot has gone, and never quite goes out",
}
U = W.unit(np.array([0.05, 0.99, -0.05]))
G = W.unit(np.array([0.69, 0.02, 0.72]) - U * (np.array([0.69, 0.02, 0.72]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 900.0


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
    leaf_, glass, brass = W.TEAMS
    ring_ = lambda a: S * math.cos(a) + G * math.sin(a)
    # the envelope: a ball at the bottom, drawn in to a neck at the top
    prof = [(660 * math.sin(b), -660 * math.cos(b)) for b in np.linspace(0.06, 2.02, 17)]
    prof += [(556, 372), (490, 462), (420, 548), (356, 630), (306, 704), (272, 770), (256, 830)]
    n = 48
    A = [math.tau * i / n for i in range(n + 1)]
    hole = lambda i, j: math.hypot(((i - 11 + 24) % 48) - 24, (j - 10) * 1.1) < 5.2 + 1.3 * math.sin(2.2 * i + j)
    w.part = "glass"                                            # drawn as its shine, so that you can see in
    f = lambda a, j: ring_(a) * prof[int(j)][0] + U * prof[int(j)][1]
    shine = lambda i, j: i % 6 == 0 or j in (3, 16) or (31 <= i < 36 and 7 <= j < 12 and i != 33 and j != 9)
    T.sheet(w, f, A, list(range(len(prof))), glass, skip=lambda i, j: hole(i, j) or not shine(i, j), thick=14)
    w.part = "edge"                                             # the broken pane, picked out, and the bits of it
    for i in range(48):
        for j in range(3, 18):
            if hole(i, j):
                for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if not hole(i + di, j + dj):
                        c = f((A[i] + A[i + 1]) / 2, j)
                        c2 = f((A[i] + A[i + 1]) / 2 + di * math.tau / 48, j + dj)
                        p = c * 0.5 + c2 * 0.5
                        o = W.unit(p)
                        w.plate(p, o, W.unit(np.cross(o, c2 - c)), (15, 17, 62), glass)
    for k in range(16):
        a = 1.44 + 0.55 * math.sin(2.4 * k)
        r = 640 + 230 * ((k * 0.37) % 1)
        p = ring_(a) * r
        p = p + U * (land(p @ S, p @ G) + 26)
        if np.linalg.norm(p) < 1140:
            w.plate(p, W.unit(U + 0.6 * T.round_about(U, k)), T.round_about(U, 2 * k), (44, 9, 70), glass)
    w.part = "cap"                                              # brass, with the thread rolled in it
    for q in range(150):
        t = q / 150
        a = math.tau * 5 * t
        w.plate(ring_(a) * 262 + U * (846 + 180 * t), W.unit(ring_(a) + U * 0.25), np.cross(U, ring_(a)), (33, 24, 52), brass)
    T.turned(w, U * 1030, U, lambda t: (250 - 190 * t, 62 * t), 22, 4, brass, thick=14)
    w.ring(U * 836, U, 272, 22, 24, 36, brass)
    w.part = "stem"                                             # the glass foot inside, and the two wires out of it
    T.turned(w, U * 800, -U, lambda t: (110 - 62 * t + 20 * (t > 0.85), 250 * t), 12, 6, glass, thick=13)
    T.turned(w, U * 552, -U, lambda t: (62 * math.sin(math.pi * (0.1 + 0.8 * t)), 60 * t), 12, 4, glass, thick=13)
    for z in (-1, 1):
        w.rod(W.resample([P(z * 34, 560, 0), P(z * 190, 520, 0), P(z * 400, 330, 0), P(z * 500, 60, 0)], 34), 24, 24, 32, brass)
        T.turned(w, P(z * 500, 70, 0), -U, lambda t: (30, 46 * t), 8, 2, brass, thick=13)
    w.part = "filament"                                         # one long coil, slung between the wires
    def fil(t):
        a = math.pi * t
        c = P(500 * math.cos(a), 36 - 90 * math.sin(3 * a) ** 2, 492 * math.sin(a))
        o = W.unit(P(math.cos(a), 0, math.sin(a)))
        v = math.tau * 34 * t
        return c + (o * math.cos(v) + U * math.sin(v)) * 34 + o * 14
    for z in (1, -1):
        pts = [fil(t) for t in np.linspace(0, 1, 440)]
        pts = [p if z > 0 else p - G * 2 * (p @ G) for p in pts]
        w.rod(pts, 15, 15, 23, brass)
    for a in (0.9, 1.57, 2.24, -0.9, -1.57, -2.24):             # the little hooks that hold it up
        o = P(math.cos(a), 0, math.sin(a))
        w.rod(W.resample([U * 566 + o * 50, U * 520 + o * 260, U * 330 + o * 440, U * 110 + o * 545], 40), 13, 13, 38, brass)
    w.part = "flex"                                             # twisted, the way it used to be
    for z in (0, math.pi):
        w.rod([U * (1094 + 66 * t) + ring_(5 * t + z) * 19 for t in np.linspace(0, 1, 4)], 20, 20, 21, leaf_)
    w.part = "moths"
    for k in range(13):
        a, b = 2.4 * k + 0.5, 0.75 * math.sin(1.7 * k)
        c = (ring_(a) * math.cos(b) + U * math.sin(b)) * (760 + 60 * math.sin(3 * k))
        if not clear(c, 220):
            continue
        o = W.unit(c)
        d = W.unit(T.round_about(o, k))
        x = np.cross(o, d)
        T.turned(w, c - d * 34, d, lambda t: (13 * math.sin(math.pi * (0.1 + 0.8 * t)), 68 * t), 6, 3, brass, thick=11)
        for z in (-1, 1):
            for l, L in ((0.45, 100), (-0.55, 72)):
                T.leaf(w, c + x * z * 13 + d * 14 * np.sign(l), W.unit(x * z + d * l + o * 0.45), o, L, 74, glass if k % 3 else leaf_, fold=0.1, thick=11)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not False:
            tree(w, foot, 980, 48, glass, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not False:
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(260, 150, 1110).tolist(), "target": P(0, 90, 0).tolist(), "fov": 116},
    "pane": {"pos": P(-830, 60, 760).tolist(), "target": P(0, 40, 0).tolist(), "fov": 112},
    "under": {"pos": P(-380, -560, -900).tolist(), "target": P(0, 90, 0).tolist(), "fov": 112},
    "neck": {"pos": P(720, 830, 290).tolist(), "target": P(0, 160, 0).tolist(), "fov": 112},
}
PARTS = {"nucleus": "Whoturnsthemoff", "membrane": "Heisstandingin", "cytoplasm": ("Lamplight", "layers"), "sky": "Coal"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Butterfly", "Charge"), ("Beetle", "Mass"), ("Gecko", "Time"))]
HIVES = []
