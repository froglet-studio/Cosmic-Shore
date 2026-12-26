"""A durian split along its seams, a spiked ball with cream pillows in it, and the core in the middle of the smell.

It has a seat to itself. It has a carriage to itself.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "durian"
SEED = 2713
NAME = "Not Allowed on the Train"
DESCRIPTION = "There is a sign with a picture of it and a red line through the picture. It is the same at the hotel. It has never understood this, because everybody who gets as far as the inside goes quiet and shuts their eyes, and says that it is like custard that has been told a secret. It is only the coming in. An orang-utan can smell one from the far side of a valley and will be there by lunch time, and so will a tiger, and they do not even like each other. Do not stand under the tree. Fly in at the open seam, between the pillows, round the core, and hold your breath."
ORIGIN = {
    "maker": "a very tall tree, a long drop, and an orang-utan with an appointment",
    "today": "the creatures in a cell find what is ripe by looking at it",
    "needs": "a flora fruit that calls every creature in the cell at once, from as far off as the smell goes, on the day that it splits",
}
U = W.unit(np.array([0.05, 0.99, 0.01]))
G = W.unit(np.array([0.68, -0.05, 0.73]) - U * (np.array([0.68, -0.05, 0.73]) @ U))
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


AXI = W.unit(U * 0.90 - G * 0.40 + S * 0.16)                    # stalk to nose
A1 = W.unit(np.cross(AXI, S)); A1 = A1 if A1 @ G > 0 else -A1
A2 = np.cross(AXI, A1)


def durian(w, c, k, up, x, y, hull, cream, spike, gape, big=True):
    fl = 438 if big else 560
    ok = lambda p: fl < np.linalg.norm(p) < 1118
    part = w.part
    for q in range(5):                                          # five sides, each one a boat, and they have begun to come apart
        a0 = math.tau * q / 5 + math.pi / 5
        out = x * math.cos(a0) + y * math.sin(a0)
        front = max(0.0, out @ x)
        push = out * (70 + 120 * front) * gape + up * 0
        half = math.pi / 5 * (0.99 - 0.20 * gape * (0.4 + front))
        def side(v, t, s=1.0):
            b = 0.10 + (math.pi - 0.20) * t
            a = a0 + half * v
            r = 700 * (1 + 0.06 * (1 - v * v)) * s
            return c + (up * math.cos(b) * r * 1.10 + (x * math.cos(a) + y * math.sin(a)) * math.sin(b) * r + push * math.sin(b)) * k
        nv, nt = (11, 24) if big else (4, 9)
        w.part = part + " hull"
        T.sheet(w, side, np.linspace(-1, 1, nv), np.linspace(0, 1, nt), hull, thick=13 if big else 11,
                skip=lambda i, j: not ok(side(-1 + 2 * (i + 0.5) / (nv - 1), (j + 0.5) / (nt - 1))) or not clear(side(0, (j + 0.5) / (nt - 1)), 160))
        if big:
            w.part = part + " lining"
            ins = lambda v, t: side(0.93 * v, 0.03 + 0.94 * t, 0.89)
            T.sheet(w, ins, np.linspace(-1, 1, 9), np.linspace(0, 1, 18), cream, thick=11, skip=lambda i, j: not ok(ins(-1 + (i + 0.5) / 4, (j + 0.5) / 17)))
        w.part = part + " spikes"
        rows = 13 if big else 5
        for r in range(rows):
            t = (r + 0.5) / rows
            m = max(1, int((5.6 if big else 2.4) * math.sin(math.pi * (0.06 + 0.88 * t)) + 0.4))
            for i in range(m):
                v = -0.88 + 1.76 * (i + 0.5) / m + 0.06 * (-1) ** r
                p = side(v, t)
                n = W.unit(p - side(v, t, 0.9))
                L = (150 if big else 230) * k * (0.9 + 0.2 * math.sin(3.1 * i + 2 * r + q))
                if clear(p, 190) and ok(p + n * (L + 26 * k)):
                    z = 78 * k if big else 100 * k
                    if big:
                        w.rod([p + n * 24, p + n * (24 + L * 0.5), p + n * (24 + L)], z, z, L * 0.48, spike, taper=lambda t: 1 - 0.80 * t)
                    else:
                        w.plate(p + n * L * 0.55, np.cross(n, T.round_about(n, i)), n, (max(11, z * 0.7), 11, L * 0.8), spike)
        if big:                                                 # three pillows to a side
            w.part = part + " pillows"
            for m, t in enumerate((0.27, 0.50, 0.73)):
                p = side(0, t, 0.80)
                if np.linalg.norm(p) < 545:
                    p = p * (545 / np.linalg.norm(p))
                n = W.unit(p - c)
                lng = W.unit(up - n * (up @ n))
                sd = np.cross(n, lng)
                def pil(u, tt, p=p, n=n, lng=lng, sd=sd, m=m):
                    b = math.pi * (0.04 + 0.92 * tt)
                    r = math.sin(b) ** 0.8 * (1 + 0.05 * math.sin(3 * u + m))
                    return p + lng * math.cos(b) * 142 + sd * math.cos(u) * r * 118 + n * math.sin(u) * r * 74
                UU = np.linspace(0, math.tau, 13)
                T.sheet(w, pil, UU, np.linspace(0, 1, 8), cream, thick=12, skip=lambda i, j, pil=pil: np.linalg.norm(pil(UU[i], (j + 0.5) / 7)) < 446)
    w.part = part


def build(w):
    leaf_, cream, hull = W.TEAMS
    w.part = "great"
    durian(w, U * 0, 1.0, AXI, A1, A2, hull, cream, hull, 1.0)
    w.part = "stalk"
    top = AXI * 800
    pts = [p for p in W.resample([top, AXI * 900, AXI * 1010 + S * 60], 30) if np.linalg.norm(p) < 1105]
    w.rod(pts, 84, 78, 29, leaf_)
    w.part = "still up there"                                   # do not stand under the tree
    for q, (s, u, g, k) in enumerate(((-640, 640, -190, 0.17), (700, 560, -250, 0.17), (-300, 760, -500, 0.16), (330, 700, -560, 0.16), (-860, 260, -200, 0.15), (870, 170, -160, 0.15))):
        c = P(s, u, g)
        if not 720 < np.linalg.norm(c) < 960 or not clear(c, 310):
            continue
        u2 = W.unit(U + 0.15 * S * math.sin(q))
        x2 = T.round_about(u2, q)
        durian(w, c, k, u2, x2, np.cross(u2, x2), hull, cream, leaf_ if q % 3 == 2 else hull, 0.0, big=False)
        pts = [p for p in W.resample([c + u2 * 800 * k, c + U * (800 * k + 90), c + U * (800 * k + 190) - G * 60], 28) if np.linalg.norm(p) < 1110]
        if len(pts) > 1:
            w.rod(pts, 17, 16, 27, leaf_)
    w.part = "down here"
    for q, (s, g) in enumerate(((-470, 560), (540, 520), (-730, -60), (760, -90), (0, -700))):
        c = P(s, land(s, g) + 116, g)
        if not clear(c, 290):
            continue
        u2 = W.unit(U * 0.4 + S * math.cos(2 * q) + G * math.sin(2 * q))
        x2 = T.round_about(u2, q)
        durian(w, c, 0.14, u2, x2, np.cross(u2, x2), hull, cream, hull, 0.0, big=False)
    w.part = "smell"                                            # it goes a long way
    for q in range(9):
        a = math.tau * q / 9
        o = A1 * (0.75 + 0.2 * math.cos(3 * a)) + A2 * 0.8 * math.sin(a) + U * 0.5 * math.cos(a)
        o = W.unit(o)
        s = T.round_about(o, q)
        pts = [o * r + s * 34 * math.sin(r / 45.0 + q) for r in np.linspace(830, 1080, 14)]
        pts = [p for p in W.resample(pts, 30) if clear(p, 250) and np.linalg.norm(p) < 1108]
        if len(pts) > 3:
            w.rod(pts, 18, 13, 29, cream, taper=lambda t: 1 - 0.5 * t)
    w.part = "sign"
    s, g = -330, 700
    b = P(s, land(s, g), g)
    if clear(b + U * 120, 290):
        w.rod([b, b + U * 60, b + U * 110], 16, 16, 52, leaf_)
        c = b + U * 176
        n = W.unit(G + 0.25 * S)
        x = W.unit(np.cross(U, n)); y = np.cross(n, x)
        for i in range(18):
            a = math.tau * (i + 0.5) / 18
            w.plate(c + (x * math.cos(a) + y * math.sin(a)) * 60, n, W.unit(-x * math.sin(a) + y * math.cos(a)), (16, 12, 19), hull)
        w.plate(c + n * 16, n, W.unit(x + y), (13, 11, 104), hull)
        w.plate(c - n * 16, n, y, (74, 11, 74), cream)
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
    "whole": {"pos": P(130, 260, 1110).tolist(), "target": P(0, 10, 0).tolist(), "fov": 122},
    "side": {"pos": P(1080, 170, 380).tolist(), "target": P(0, 10, 0).tolist(), "fov": 120},
    "above": {"pos": P(-360, 930, 520).tolist(), "target": P(0, 10, 0).tolist(), "fov": 120},
    "low": {"pos": P(-470, -350, 970).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Pomegranate", "membrane": "Filings", "cytoplasm": ("Barb", "layers"), "sky": "Gauze"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Wisp", "Charge"), ("Butterfly", "Time"), ("Hornet", "Charge"), ("Butterfly", "Space"), ("Gecko", "Mass"))]
HIVES = []
