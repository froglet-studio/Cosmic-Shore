"""Pillars of dust, seen from inside: the young stars in the middle blow the cloud away, and what is left is the shadow behind each hard lump.

So every pillar grows from the wall and points at the core, with its lump for a head. The head is the oldest part and the reason for the rest.
"""
import math

import numpy as np

import land
import world as W

KEY = "starbirth"
SEED = 947
NAME = "Where Stars Begin"
DESCRIPTION = "Pillars of dust as tall as the sky lean in toward the light that is wearing them away. Fly down a pillar to its glowing head, and look for the new stars that have already lit themselves, each with two jets."
ORIGIN = {
    "maker": "the light of the core, which clears away everything that is not hiding behind something harder",
    "today": "the core's light touches nothing (ECOSYSTEM 12)",
    "needs": "a cell that is worn into shape from the middle outward",
}
H = W.frame([0.38, 0.57, 0.73], [0.9, -0.3, 0.1])
WALL = 1118.0
ROOTS = [W.unit(H @ W.unit(d + 0.12 * np.array([math.sin(4 * i), math.cos(5 * i), math.sin(3 * i)]))) for i, d in enumerate(W.fibonacci(13))]
TIP = [560, 640, 700, 590, 760, 620, 680, 570, 730, 610, 660, 780, 600]
LUMP, HOLE, GNARL = land.noise(71, 0.024), land.noise(72, 0.030), land.noise(74, 0.0105)        # of places in the cell, not of directions


def spine(k, n=60):
    d = ROOTS[k]
    a, b = W.tangent_pair(d)
    lean = a * math.cos(1.7 * k) + b * math.sin(1.7 * k)
    q = np.linspace(0, 1, n)
    r = WALL + (TIP[k] - WALL) * q
    return np.array([W.unit(d + lean * 0.16 * math.sin(2.2 * x) + np.cross(d, lean) * 0.05 * math.sin(5 * x + k)) * y for x, y in zip(q, r)])


def pillar(w, k):
    """q runs from the root at the wall (0) to the head (1)."""
    line = W.resample(spine(k), 8)
    cut = [0.0]
    while cut[-1] < 1:                                           # long courses down the pillar, short ones round the head
        cut.append(cut[-1] + (41 if cut[-1] < 0.78 else 25) / (8 * (len(line) - 1)))
    cut[-1] = 1.0
    p = np.column_stack([np.interp(cut, np.linspace(0, 1, len(line)), line[:, i]) for i in range(3)])
    cut = np.array(cut)
    n = len(p) - 1
    go = W.unit(np.diff(p, axis=0))
    x = W.tangent_pair(go[0])[0]
    big = 0.8 + 0.35 * ((k * 0.618) % 1)
    team = W.TEAMS[k % 3]
    for j in range(n):
        q = (cut[j] + cut[j + 1]) / 2
        x = W.unit(x - go[j] * (x @ go[j]))
        y = np.cross(go[j], x)
        c = (p[j] + p[j + 1]) / 2
        neck = 138 * (1 - q) ** 1.4 + 44
        if q > 0.76:
            neck = max(neck * (q < 0.84), 80 * math.sqrt(max(0.03, 1 - ((q - 0.88) / 0.125) ** 2)))
        R = big * neck
        m = max(5, round(math.tau * R / (40 if q < 0.78 else 29)))
        for i in range(m):
            e = math.tau * (i + 0.5 * (j % 2)) / m
            o = x * math.cos(e) + y * math.sin(e)
            at = c + o * R
            v = float(LUMP(at[None])[0])
            if HOLE(at[None])[0] > 1.05 and q < 0.8:
                continue
            at = c + o * (R * (1 + 0.05 * v + 0.21 * float(np.clip(GNARL(at[None])[0], -1.7, 1.7))))
            lit = v > 2.5 - 3.7 * q - 1.5 * (q > 0.82)                           # what sticks out of the shadow is lit from the middle
            w.part = "head" if q > 0.80 else "pillar"
            w.plate(at, o + go[j] * (max(-0.9, min(2.2, 7.5 * (q - 0.88))) if q > 0.78 else 0), go[j], (math.tau * R / m * 0.90, 8, 38 if q < 0.78 else 25), team if lit else W.BLUE)
    tip = p[-1]
    g = go[-1]
    w.part = "head"
    w.plate(tip + g * 4, g, x, (24 * big, 9, 24 * big), team)
    for i in range(6):                                           # the skin of the cloud boiling off, blown back toward the wall
        e = math.tau * i / 6 + k
        o = x * math.cos(e) + y * math.sin(e)
        s = int(np.searchsorted(cut, 0.76 - 0.05 * (i % 3)))
        line = [p[max(0, s - t)] + o * (big * 98 + 9 * t + 1.1 * t * t) + np.cross(go[j], o) * 9 * math.sin(0.8 * t + i) for t in range(min(s, 9 + 2 * (i % 3)))]
        w.part = "wisp"
        w.rod(line, 13, 6, 40, team if i % 2 else W.BLUE, normal=lambda _c, o=o: o, fill=0.8, taper=lambda t: 1.1 - 0.6 * t)
    w.sow(tip + g * 22, g, (W.BASKET, W.LEDGE)[k % 2])
    # smaller fingers off the side, each hiding behind its own lump
    for i in range(4):
        j = int(np.searchsorted(cut, 0.22 + 0.15 * i))
        e = 2.1 * k + 1.9 * i
        x2 = W.tangent_pair(go[j])[0]
        o = x2 * math.cos(e) + np.cross(go[j], x2) * math.sin(e)
        rb = big * (138 * (1 - cut[j]) ** 1.4 + 44)
        pts = [p[j] + o * (rb * 0.8 + (74 + 14 * (i % 2)) * t ** 0.8) + W.unit(-p[j]) * (130 + 35 * (i * 2 % 3)) * t ** 1.3 for t in np.linspace(0, 1, 14)]
        w.part = "finger"
        land.tube(w, pts, lambda f: 34 - 22 * f + 9 * math.exp(-((f - 0.86) / 0.12) ** 2), 6, 33, lambda a, b, c, t=team: t if a >= 3 else W.BLUE, 7, 0.92, 0.93)
        w.plate(pts[-1] + W.unit(-p[j]) * 9, p[j], o, (17, 12, 17), team)


def newborn(w, c, axis, team, trim, k):
    """A star just lit: a ball of spikes, the disc it came out of, and a jet from each pole that ends in a splash."""
    a, b = W.tangent_pair(axis)
    w.part = "star"
    for o in W.fibonacci(14):
        w.plate(c + o * 24, W.tangent_pair(o)[0], o, (13, 13, 27), team)
    w.part = "ring"
    for r, m in ((58, 12), (86, 16)):
        for i in range(m):
            e = math.tau * (i + 0.5) / m
            o = a * math.cos(e) + b * math.sin(e)
            w.plate(c + o * r, axis + o * 0.16, np.cross(axis, o), (23, 6, math.tau * r / m * 0.88), trim if r > 60 else W.BLUE)
    w.part = "jet"
    far = 185 + 40 * math.sin(2 * k)
    for g in (-1, 1):
        for s in range(2):
            w.rod([c + axis * g * (40 + (far - 40) * t) + (a * math.cos(9 * t + math.pi * s) + b * math.sin(9 * t + math.pi * s)) * (5 + 9 * t) for t in np.linspace(0, 1, 22)], 9, 6, 28, team if s else W.BLUE, normal=lambda _c: a, fill=0.85)
        for i in range(8):
            e = math.tau * i / 8
            o = a * math.cos(e) + b * math.sin(e)
            w.plate(c + axis * g * (far + 4) + o * 26, axis * g + o * 0.9, axis * -g + o, (18, 6, 34), trim)


def nursery(w):
    """The stars themselves, scattered between the pillars, and the lumps too small to cast a pillar."""
    k = 0
    for i, d in enumerate(W.fibonacci(40)):
        d = W.unit(H @ W.unit(d + 0.1 * np.array([math.sin(7 * i), math.cos(4 * i), math.sin(5 * i + 1)])))
        r = 690 + 270 * ((i * 0.618) % 1)
        gap = min(float(np.linalg.norm(spine(j, 24) - d * r, axis=1).min()) for j in range(len(ROOTS)))
        if gap < 265:
            continue
        if k < 9:
            a, b = W.tangent_pair(d)
            newborn(w, d * r, W.unit(a * math.cos(2.3 * k) + b * math.sin(2.3 * k) + 0.35 * d), W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3], k)
        k += 1
    for i, d in enumerate(W.fibonacci(46)):                      # dark lumps, each with a lit face and a short tail
        d = W.unit(d + 0.2 * np.array([math.sin(3 * i), math.cos(8 * i), math.sin(2 * i)]))
        c = d * (610 + 420 * ((i * 0.618 + 0.3) % 1))
        a, b = W.tangent_pair(d)
        w.part = "lump"
        w.plate(c - d * 14, d, a, (17, 9, 17), W.TEAMS[i % 3])
        for j in range(3):
            e = math.tau * j / 3
            o = a * math.cos(e) + b * math.sin(e)
            w.rod([c + o * 11 - d * 6, c + o * 15 + d * 26, c + o * 9 + d * 72], 10, 6, 34, W.BLUE, normal=lambda _c, o=o: o, fill=0.9)


def light(w):
    """The middle: a floor of light, all rays, with the hollows it has blown."""
    v = land.noise(73, 3.6)
    G = np.array(W.fibonacci(900))
    f = v(G)
    for i, p in enumerate(G):
        g = W.unit(np.cross(p, H[:, 1]) + 1e-6)
        ray = i % 13 == 0
        w.part = "ray" if ray else "floor"
        if ray:
            tall = 34 + 26 * max(0, f[i])
            w.plate(p * (460 + tall / 2), g, p, (13, 13, tall), W.TEAMS[i // 13 % 3])
        else:
            w.plate(p * (452 - 10 * (f[i] > 0.7)), p, g, (34, 6, 40), W.TEAMS[int(abs(f[i]) * 9) % 3] if abs(f[i] - 0.7) < 0.17 else W.BLUE)
        if i % 26 == 5:
            w.sow(p * 457, p, (W.BED, W.CLIMB, W.WATER)[i // 26 % 3])


def build(w):
    for k in range(len(ROOTS)):
        pillar(w, k)
    nursery(w)
    light(w)
    land.first(w, "star", "head", "ring", "jet", "pillar", "finger", "ray", "lump", "wisp")


def by(k, p, q, r, tr, fov=88):
    d = ROOTS[k]
    a, b = W.tangent_pair(d)
    return {"pos": (d * r + a * p + b * q).tolist(), "target": (d * tr).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 24, "radius": 900, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "pillar": by(3, 300, 230, 620, 830, 92),
    "head": by(7, 210, -170, 520, 680, 90),
    "wall": by(9, -330, 160, 900, 800, 92),
    "star": by(5, 330, 300, 760, 800, 92),
}
PARTS = {"nucleus": "Smallworld", "membrane": "Planets", "cytoplasm": ("Tether", "streams"), "sky": "Mindyourheads"}
FLORA = [
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Allium", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
    {"species": "Blowball", "element": "Time", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 7), ("Ray", "Mass", 5), ("Silkmoth", "Space", 5), ("Dragonfly", "Time", 5), ("Beetle", "Mass", 4))]
HIVES = []
