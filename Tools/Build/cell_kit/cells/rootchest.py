"""A sea chest a long way from the sea, with a tree sitting on it.

It was buried in a clearing with a cross on the map. The tree has dug it up again, slowly, to see what the fuss was about.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

from cells.cuckoo import bird

KEY = "rootchest"
SEED = 1709
NAME = "X Marks the Spot"
DESCRIPTION = "Nobody came back for it. The tree they buried it beside grew over it, and then under it, and has got the lid up as far as it will go. Inside there is some gold, which the tree did not want, and the core, which it did. Fly in under the lid between two roots, round the core, and out where a plank has rotted. The parrot knows the whole story and tells it badly."
ORIGIN = {
    "maker": "a ship's carpenter, for a captain who did not trust him either",
    "today": "whatever is left in a cell long enough is grown over",
    "needs": "a living flora that closes round a treasure and will not be hurried",
}
U = W.unit(np.array([0.1, 0.98, 0.14]))
G = W.unit(np.array([0.71, -0.02, 0.7]) - U * (np.array([0.71, -0.02, 0.7]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 760.0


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
        w.plate(p, up, T.round_about(U, 1.3 * m), (62, 14, 66), turf)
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
                T.leaf(w, y + h * 12, h, W.unit(U + o * 0.4), 92, 62, leaves, fold=0.3, thick=12)


A, B, FOOT, LIP = 700.0, 500.0, -600.0, 150.0                   # half its length, half its depth, its floor and its lip
OPEN = 0.62                                                     # how far the lid is up


def build(w):
    root, plank, gold = W.TEAMS
    hinge = P(0, LIP + 30, -B)
    fwd, top = W.unit(G * math.cos(OPEN) + U * math.sin(OPEN)), W.unit(U * math.cos(OPEN) - G * math.sin(OPEN))
    lid = lambda x, a, r=0.0: hinge + S * x + fwd * (B + 20 - (B + 20 + r) * math.cos(a)) + top * (B * 0.72 + r) * math.sin(a)
    rot = lambda x, v: math.hypot((x + 330) / 190, (v + 210) / 120) < 1 + 0.2 * math.sin(x / 40)
    # the box: long planks, iron at the corners
    w.part = "box"
    rows = 9
    for i in range(rows):
        v = FOOT + (LIP - FOOT) * (i + 0.5) / rows
        for z in (-1, 1):
            n = 15
            for k in range(n):
                x = -A + 2 * A * (k + 0.5 * (i % 2) + 0.25) / n
                if abs(x) < A - 26 and not (z > 0 and rot(x, v)):
                    w.plate(P(x, v, z * B), G, S, ((LIP - FOOT) / rows * 0.94, 9, 2 * A / n * 0.95), plank)
            for k in range(10):
                g = -B + 2 * B * (k + 0.5) / 10
                w.plate(P(z * A, v, g), S, G, ((LIP - FOOT) / rows * 0.94, 9, 2 * B / 10 * 0.95), plank)
    for i in range(10):
        for k in range(14):
            w.plate(P(-A + 2 * A * (k + 0.5) / 14, FOOT, -B + 2 * B * (i + 0.5) / 10), U, S, (94, 9, 94), plank)
    w.part = "lid"
    m = 15
    for i in range(m):
        a = math.pi * (i + 0.5) / m
        p0, p1 = lid(0, math.pi * i / m), lid(0, math.pi * (i + 1) / m)
        nn = W.unit(np.cross(S, p1 - p0))
        for k in range(15):
            x = -A + 2 * A * (k + 0.5 * (i % 2) + 0.25) / 15
            if abs(x) < A - 20:
                w.plate(lid(x, a), nn, S, (np.linalg.norm(p1 - p0) * 0.93, 9, 88), plank)
    for z in (-1, 1):                                           # its two ends
        c = hinge + S * z * A + fwd * (B + 20)
        for j in range(4):
            y = B * 0.72 * (j + 0.5) / 4
            half = (B + 20) * math.sqrt(1 - ((j + 0.5) / 4) ** 2)
            for i in range(9):
                w.plate(c + top * y + fwd * half * ((i + 0.5) / 4.5 - 1), S, fwd, (B * 0.18 * 0.93, 9, half / 4.5 * 0.95), plank)
    w.part = "iron"
    for x in (-A + 40, -260, 260, A - 40):
        for z in (-1, 1):
            w.rod([P(x, v, z * (B + 22)) for v in np.linspace(FOOT, LIP, 14)], 62, 30, 54, gold, normal=G)
        w.rod([lid(x, a, 24) for a in np.linspace(0.04, math.pi - 0.04, 24)], 62, 30, 62, gold)
        for v in np.linspace(FOOT + 40, LIP - 40, 7):
            w.plate(P(x, v, B + 40), G, U, (22, 18, 22), root)
    for v in (LIP - 6, FOOT + 14):
        w.rod([P(x, v, B + 24) for x in np.linspace(-A, A, 23)], 40, 22, 60, gold, normal=G)
    w.part = "lock"
    c = P(0, LIP - 90, B + 46)
    T.turned(w, c, G, lambda t: (92 - 10 * t, 34 * t), 16, 2, gold, thick=14)
    w.ring(c + G * 44 + U * 14, G, 26, 16, 18, 9, plank)
    w.plate(c + G * 44 - U * 34, G, U, (18, 16, 56), plank)
    hasp = lid(0, math.pi - 0.03, 20)
    w.rod([hasp - top * 0 + W.unit(-U + G * 0.3) * 130 * t for t in np.linspace(0, 1, 4)], 74, 20, 42, gold)
    # what they were so worried about
    w.part = "gold"
    for k in range(210):
        x = (A - 90) * math.sin(2.4 * k * 1.7 + 0.3 * k)
        g = (B - 80) * math.cos(1.9 * k + 0.2)
        h = FOOT + 60 + 210 * math.exp(-(((abs(x) - 470) / 200) ** 2)) + 30 * math.sin(k)
        p = P(x, h, g)
        if np.linalg.norm(p) > 455:
            w.plate(p, W.unit(U + T.round_about(U, k) * 0.7), T.round_about(U, k + 1), (46, 20, 46), gold)
    for k in range(26):                                         # and what has slid out at the hole
        s, g = -330 + 210 * math.sin(2.4 * k), B + 70 + 17 * k * 0.8
        w.plate(P(s, land(s, g) + 24 + 10 * (k % 3), g), W.unit(U + T.round_about(U, k) * 0.4), T.round_about(U, k), (46, 20, 46), gold)
    # the tree: a stem standing behind, and roots over, round and under
    w.part = "roots"
    crown = P(120, 560, -760)
    for q in (0, 1, 2, 4, 7, 9, 10, 11, 12):
        x = -780 + 130 * q
        drop = 90 * math.sin(2.3 * q)
        if q % 3 == 1:                                          # down the back and along the ground, forward
            pts = [crown, P(x * 0.5, 130, -760), P(x, -330, -B - 110), P(x * 1.15, FOOT + 10, -B - 40), P(x * 1.12 + 60, FOOT - 60, 0), P(x * 1.0, FOOT - 80, B + 180), P(x * 0.9, FOOT - 150, 880)]
        else:                                                   # over the lid, and down the front
            y = lid(x * 0.8, 1.6, 52)
            z = lid(x * 0.86, 2.75, 70)
            pts = [crown, crown + (y - crown) * 0.5 + U * 60, y, z, P(x * 0.95, LIP - 60 + drop, B + 120), P(x * 1.02 + drop, -300, B + 90), P(x * 1.05, FOOT - 40, B + 170), P(x * 0.95 + drop, FOOT - 150, 830)]
        line = []
        for i in range(len(pts) - 1):
            p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
            line += [0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3) for t in np.linspace(0, 1, 7)[:-1]]
        line = [p for p in line if 470 < np.linalg.norm(p) < 1130]
        if q == 9:                                      # the ones you fly between stop short
            line = line[:22]
        T.stem(w, line, lambda t: 40 - 20 * t, 6, 60, root, thick=12)
    w.part = "tree"
    path = [P(120 + 40 * math.sin(3 * t), -700 + 1500 * t, -800 + 60 * t) for t in np.linspace(0, 1, 18)]
    path = [p for p in path if np.linalg.norm(p) < 1125]
    T.stem(w, path, lambda t: 96 - 40 * t + 60 * max(0, 0.25 - t) * 4, 11, 66, root, thick=13, furrow=0.14)
    for q in range(20):
        p = path[-1 - q % 6]
        o = T.round_about(U, q * W.GOLDEN)
        d = W.unit(o + U * 0.35)
        e = 330 + 90 * math.sin(q)
        b = [p + d * e * t - U * e * 0.26 * t * t for t in np.linspace(0, 1, 6)]
        b = [y for y in b if np.linalg.norm(y) < 1130 and clear(y, 280)]
        if len(b) < 4:
            continue
        w.rod(b, 20, 18, e / 5.2, root)
        for y in b[1:]:
            for z in (-1, 1):
                h = W.unit(np.cross(U, o) * z + d * 0.6)
                T.leaf(w, y + h * 12, h, W.unit(U + o * 0.4), 100, 66, root, fold=0.3, thick=12)
    w.part = "parrot"
    c = lid(430, 1.9, 60) + U * 40
    bird(w, c, W.unit(G + S * -0.3), U, 180, plank, gold, -0.7)
    w.part = "spade"                                            # they left in a hurry
    a, b = P(760, -760, 560), P(640, -130, 700)
    d = W.unit(b - a)
    w.rod([a + (b - a) * t for t in np.linspace(0.25, 1, 9)], 24, 24, 58, plank)
    T.sheet(w, lambda u, v: a + d * 190 * u + W.unit(np.cross(d, G)) * v * 74 * (0.6 + 0.4 * u), np.linspace(0, 1, 4), np.linspace(-1, 1, 4), gold, thick=14)
    w.plate(b, W.unit(np.cross(d, S)), S, (26, 24, 110), plank)
    w.part = "ground"
    floor(w, root, 520, 0.1)
    w.part = "ferns"
    for k in range(20):
        a_ = 2.4 * k + 0.8
        r = 830 + 80 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1115 and clear(p, 260):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 160, root)
    for d in T.spread(14, 331, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(330, 200, 1070).tolist(), "target": P(0, 0, 0).tolist(), "fov": 114},
    "lid": {"pos": P(-720, 230, 830).tolist(), "target": P(0, 40, 0).tolist(), "fov": 106},
    "hole": {"pos": P(-430, -430, 930).tolist(), "target": P(0, -80, 0).tolist(), "fov": 108},
    "tree": {"pos": P(960, 480, -260).tolist(), "target": P(0, 60, -120).tolist(), "fov": 108},
}
PARTS = {"nucleus": "Itsabottletop", "membrane": "Skulls", "cytoplasm": ("Sprig", "layers"), "sky": "Curlytails"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Gecko", "Time"), ("Hummingbird", "Mass"))]
HIVES = []
