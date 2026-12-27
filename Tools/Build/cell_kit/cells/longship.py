"""A longship on rollers in the middle of a wood, being taken over the hill the short way, with the core amidships.

They said it was only a mile to the other river. The oars are still out.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "longship"
SEED = 1997
NAME = "The Short Way Round"
DESCRIPTION = "Somebody had looked at the map and said that if they went over the hill, instead of round by the sea, they would be there by supper. So out they all got and pushed. Fly in over the shields, round the core, under the sail that they had slung for the night, and out along the neck of the dragon. The rollers have put out leaves. The dragon is still looking where it is going, and it can see the river from here."
ORIGIN = {
    "maker": "thirty men with a very good idea",
    "today": "a cell stays where it was made",
    "needs": "a dead flora with ribs and planks that lies on living trunks, and is moved along a little each time they grow",
}
U = W.unit(np.array([0.05, 0.99, 0.07]))
G = W.unit(np.array([0.7, -0.05, 0.71]) - U * (np.array([0.7, -0.05, 0.71]) @ U))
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
    leaf_, cloth, oak = W.TEAMS
    beam = lambda t: 372 * max(0.0, 1 - abs(t) ** 2.6) + 10
    gun = lambda t: -318 + 640 * abs(t) ** 3.0
    keel = lambda t: -700 + 960 * abs(t) ** 5.2
    def skin(t, v, z):
        return P(930 * t, keel(t) + (gun(t) - keel(t)) * v ** 1.25, z * beam(t) * math.sin(min(1, v * 1.02) * math.pi / 2) ** 0.75)
    w.part = "hull"                                             # overlapping planks, each lapped over the one below
    ts = np.linspace(-0.985, 0.985, 41)
    for z in (-1, 1):
        for r in range(8):
            lap = lambda t, v, r=r: skin(t, v, z) + P(0, 0, z * (5 + 7 * (r % 2)))
            T.sheet(w, lambda v, t: lap(t, v), [r / 8, (r + 1) / 8], ts, cloth if r == 7 else oak, thick=13)
    w.part = "ribs"
    for t in np.linspace(-0.62, 0.62, 9):
        for z in (-1, 1):
            w.rod([p for p in (skin(t, v, z) * 1.0 - P(0, 0, z * 26) + U * 14 for v in np.linspace(0.12, 0.92, 9)) if np.linalg.norm(p) > 432], 24, 20, 44, oak)
    for t in (-0.80, -0.70, 0.70, 0.80):                        # the thwarts fore and aft, that the core leaves room for
        b = beam(t) * 0.86
        w.rod([P(930 * t, gun(t) - 60, g) for g in np.linspace(-b, b, 9)], 54, 15, b / 4.2, oak)
    w.part = "keel"
    for t0, t1 in zip(ts, ts[1:]):
        a, b = P(930 * t0, keel(t0) - 22, 0), P(930 * t1, keel(t1) - 22, 0)
        w.plate((a + b) / 2, G, b - a, (38, 44, np.linalg.norm(b - a) * 0.94), cloth)
    w.part = "dragon"                                           # the stem at one end, and the tail at the other
    neck = W.resample([P(905, 250, 0), P(950, 400, 0), P(930, 530, 0), P(850, 620, 0), P(800, 690, 0), P(830, 752, 0)], 34)
    T.stem(w, neck, lambda t: 60 - 14 * t, 11, 34, oak, thick=14)
    for i in range(1, len(neck) - 1, 1):                        # its crest
        d = W.unit(neck[i + 1] - neck[i - 1])
        o = W.unit(np.cross(d, G))
        o = o if o @ U + 0.4 * (o @ -S) > 0 else -o
        w.plate(neck[i] + o * 84, G, W.unit(o - d * 0.5), (26, 13, 62), cloth)
    h = neck[-1] + U * 6
    for z, tilt, L in ((1, 0.10, 190), (-1, -0.44, 160)):       # two jaws, and teeth between them
        d = W.unit(P(1, tilt - 0.12, 0))
        for i in range(6):
            t = (i + 0.5) / 6
            wd = 84 * (1 - 0.55 * t)
            p = h + d * L * t + U * z * 14
            if np.linalg.norm(p) < 1140:
                w.plate(p, U, d, (wd, 26, L / 6 * 0.94), oak)
                if i > 0:
                    for q in (-1, 1):
                        w.plate(p + G * q * wd * 0.42 - U * z * 26, G, U, (13, 11, 30), cloth)
    for q in (-1, 1):
        T.turned(w, h + S * 30 + U * 34 + G * q * 34, W.unit(G * q + U * 0.4), lambda t: (24 * math.cos(1.45 * t), 24 * math.sin(1.45 * t)), 8, 3, cloth, thick=12)
        w.rod([h + P(-20 - 60 * t, 40 + 80 * t - 40 * t * t, q * (34 + 40 * t)) for t in np.linspace(0, 1, 5)], 22, 17, 25, cloth, taper=lambda t: 1.2 - 0.8 * t)
    tail = W.resample([P(-905, 250, 0), P(-950, 400, 0), P(-920, 540, 0), P(-820, 620, 0), P(-720, 590, 0), P(-700, 490, 0), P(-770, 440, 0), P(-830, 490, 0)], 34)
    T.stem(w, tail, lambda t: 58 - 30 * t, 11, 34, oak, thick=14)
    w.part = "shields"
    for z in (-1, 1):
        for k in range(9):
            t = -0.60 + 0.15 * k
            c = skin(t, 0.97, z) + P(0, 6, z * 46)
            nn = W.unit(P(0, 0.22, z))
            a_ = W.unit(np.cross(nn, U))
            b_ = np.cross(nn, a_)
            for r, m in ((24, 6), (52, 12), (76, 18)):
                for q in range(m):
                    a = math.tau * (q + 0.5) / m
                    o = a_ * math.cos(a) + b_ * math.sin(a)
                    dom = leaf_ if r > 70 else (cloth if (int(a / (math.tau / 4)) + k) % 2 else oak)
                    w.plate(c + o * r, nn, np.cross(nn, o), (25, 13, math.tau * r / m * 0.92), dom)
            T.turned(w, c + nn * 10, nn, lambda v: (17 * math.cos(1.4 * v), 24 * math.sin(1.4 * v)), 7, 2, leaf_, thick=11)
    w.part = "oars"                                             # shipped in a hurry, some of them down to the ground
    for z in (-1, 1):
        for k in range(8):
            t = -0.525 + 0.15 * k
            a = skin(t, 0.80, z) + G * z * 24
            d = W.unit(P(0.24 * math.sin(2 * k), -0.44, z))
            L = 400
            for i in range(9):
                p = a + d * L * (i + 0.5) / 9
                if p @ U > land(p @ S, p @ G) + 16 and np.linalg.norm(p) < 1140:
                    w.plate(p, W.unit(np.cross(d, S)), d, (22 if i < 6 else 58, 17 if i < 6 else 12, L / 9 * 0.94), oak if i < 6 else cloth)
    w.part = "sail"                                             # slung from the yard, on the weather side, for a roof
    top, foot = P(0, 850, -60), P(0, -230, -690)
    f = lambda s, v: S * 560 * s * (1 - 0.06 * v) + top + (foot - top) * v + W.unit(P(0, 0.52, -0.85)) * (120 * math.sin(math.pi * v) * (1 - 0.4 * s * s) + 26 * math.cos(5 * s) * v)
    T.sheet(w, f, np.linspace(-1, 1, 19), np.linspace(0, 1, 21), lambda i, j: cloth if (i // 3) % 2 == 0 else leaf_, thick=13)
    w.rod([top + S * s + U * 22 for s in np.linspace(-640, 640, 28)], 36, 36, 45, oak)
    for z in (-1, 1):                                           # two crossed spars hold up each end of it
        for q in (-1, 1):
            a, b = P(z * 600, 940, -60 + q * -50), P(z * 640, gun(0.68) - 40, q * 250)
            w.rod([p for p in W.resample([a, b], 46) if np.linalg.norm(p) < 1140], 30, 30, 43, oak)
    for s in np.linspace(-1, 1, 7):
        a = f(s, 1.0)
        b = P(a @ S * 1.05, land(a @ S, -800) + 12, -800)
        if np.linalg.norm(b) < 1150:
            w.rod(W.resample([a, b], 34), 12, 12, 30, oak)
    w.part = "rollers"                                          # which have taken root
    for k in range(7):
        s = -600 + 200 * k
        c = P(s, -766 + 40 * abs(k - 3) ** 0 - 34, 0)
        T.stem(w, [c + G * v for v in np.linspace(-430, 430, 14)], lambda t: 40, 10, 62, cloth, thick=13)
        for z in (-1, 1):
            e = c + G * z * 440
            for q in range(3):
                T.leaf(w, e + U * 24 + S * 22 * (q - 1), W.unit(U + S * 0.6 * (q - 1) + G * z * 0.5), U, 120, 62, leaf_, fold=0.2, thick=11)
    w.part = "rope"
    for z in (-1, 1):
        pts = [P(900, 180, z * 40), P(960, -200, z * 150), P(900, -560, z * 330), P(760, -700, z * 520)]
        w.rod([p for p in W.resample(pts, 32) if np.linalg.norm(p) < 1140 and p @ U > land(p @ S, p @ G) + 10], 19, 19, 29, leaf_)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (abs(foot @ G) < 520):
            tree(w, foot, 980, 48, cloth, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (abs(p @ G) < 520):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(260, 250, 1080).tolist(), "target": P(0, 0, 0).tolist(), "fov": 118},
    "bow": {"pos": P(960, 120, 560).tolist(), "target": P(0, 0, 0).tolist(), "fov": 114},
    "stern": {"pos": P(-880, 420, 600).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
    "sail": {"pos": P(420, 330, -1000).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
}
PARTS = {"nucleus": "Flotilla", "membrane": "Longships", "cytoplasm": ("Boat", "layers"), "sky": "Frost"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Heron", "Time"), ("Hummingbird", "Mass"))]
HIVES = []
