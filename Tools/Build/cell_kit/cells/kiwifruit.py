"""Half a kiwi fruit, cut across, a green wheel with pale rays and a ring of black seeds, and the core for the white in the middle.

The outside gives you no warning of any kind.
"""
import math

import numpy as np

import land as order
import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "kiwifruit"
SEED = 2729
NAME = "The Other Half Is Yours"
DESCRIPTION = "From the outside it looks like something that has been asleep behind a sofa. It is small and brown and it needs a shave. You would not think there was anything in there at all, and then somebody cuts it across and there is a stained glass window. It has been like that the whole time, in the dark, on the inside, and never said. Somebody has cut this one and pushed half of it across the table to you, and there is the spoon. Fly at the green, in between the rays and over the ring of seeds, round the core, and out through the fur."
ORIGIN = {
    "maker": "a vine over a gate, a knife, and somebody who always cuts it in two",
    "today": "a cell looks from the outside like what it is on the inside",
    "needs": "a flora fruit that is dull and shut until two pilots fly at it together, and opens into a half for each",
}
U = W.unit(np.array([0.05, 0.99, -0.03]))
G = W.unit(np.array([-0.71, 0.04, 0.7]) - U * (np.array([-0.71, 0.04, 0.7]) @ U))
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


N0 = W.unit(G * 0.97 + U * 0.24)                                # the way the cut looks
N1 = W.unit(U - N0 * (U @ N0))
N2 = np.cross(N1, N0)


def half(w, c, k, n, x, y, green, seed, skin, big=True):
    ok = (lambda p: 440 < np.linalg.norm(p) < 1112) if big else (lambda p: 540 < np.linalg.norm(p) < 1112)
    rim = 960
    part = w.part
    d = lambda a: x * math.cos(a) + y * math.sin(a)
    # the cut face: long wedges with a gap for each pale ray
    m = 30 if big else 9
    w.part = part + " flesh"
    for q in range(m):
        a0 = math.tau * q / m
        for z in (-0.5, 0.5) if big else (0,):
            for r in (np.arange(520, 930, 58) if big else (620, 800)):
                if big and 560 < r < 740:
                    continue                                    # the seeds have this ring
                wd = math.tau * r / m * (0.40 if big else 0.80)
                a = a0 + z * math.tau / m * 0.43
                p = c + (d(a) * r - n * 70 * math.cos(r / rim * 1.5)) * k
                if ok(p) and clear(p, 170):
                    w.plate(p, n, d(a), (max(11, wd * k), 13 if big else 11, (50 if big else 170) * k), green)
    w.part = part + " rays"
    if big:
        for q in range(m):
            a = math.tau * (q + 0.5) / m
            pts = [c + (d(a) * r + n * (10 - 70 * math.cos(r / rim * 1.5))) for r in np.linspace(470, 900, 14)]
            pts = [p for p in pts if ok(p) and clear(p, 170)]
            if len(pts) > 1:
                w.rod(W.resample(pts, 44), 15, 13, 43, seed, taper=lambda t: 1 - 0.4 * t)
    w.part = part + " seeds"                                    # sitting in the green, points to the middle
    for q in range(m):
        a0 = math.tau * q / m
        for r, z in (((588, 0.0), (650, -0.24), (650, 0.24), (712, 0.0)) if big else ((690, 0.0),)):
            a = a0 + z * math.tau / m
            p = c + (d(a) * r - n * (20 if big else 40)) * k
            if ok(p) and clear(p, 180):
                L = 58 * k if big else 130 * k
                if big:
                    w.rod([p - d(a) * L * 0.5, p, p + d(a) * L * 0.5], 34, 26, L * 0.48, seed, taper=lambda t: 0.55 + 0.45 * t)
                else:
                    w.plate(p + n * 14, n, d(a), (14, 12, max(16, L)), seed)
    w.part = part + " skin"                                     # and all of this was inside that
    na, nb = (34, 12) if big else (11, 4)
    AA = np.linspace(0, math.tau, na)
    bowl = lambda a, t: c + (d(a) * rim * math.cos(1.555 * t) ** 0.62 - n * (40 + 860 * math.sin(1.555 * t))) * k
    TT = np.linspace(0, 1, nb)
    T.sheet(w, bowl, AA, TT, skin, thick=13 if big else 11, skip=lambda i, j: not ok(bowl(AA[i], (TT[j] + TT[j + 1]) / 2)) or not clear(bowl(AA[i], (TT[j] + TT[j + 1]) / 2), 170))
    if big:
        w.part = part + " edge"
        ring = [c + d(a) * (rim - 16) + n * 6 for a in np.linspace(0, math.tau, 73)]
        ring = [p for p in ring if ok(p)]
        w.rod(ring, 26, 20, 80, skin)
        w.part = part + " fur"
        for q in range(210):
            t = (q + 0.5) / 210
            a = 2.39996 * q
            p = bowl(a, t ** 0.8 * 0.95)
            o = W.unit(d(a) * math.cos(1.42 * t) - n * math.sin(1.42 * t))
            if ok(p + o * 96) and clear(p, 210):
                w.rod([p + o * 16, p + o * 54 + U * 5, p + o * 92 - U * 6], 11, 9, 37, skin)
    w.part = part


def build(w):
    leaf_, seed, skin = W.TEAMS
    green = leaf_
    w.part = "great"
    half(w, U * 0, 1.0, N0, N1, N2, green, seed, skin)
    w.part = "spoon"
    a = P(560, -470, 720)
    h = W.unit(P(0.50, 0.66, 0.20))
    z = W.unit(np.cross(h, G))
    T.turned(w, a - z * 26, z, lambda t: (96 * math.sin(math.pi * 0.5 * t) + 6, -40 * (1 - t) ** 1.5 + 26), 12, 5, seed, thick=12)
    pts = [p for p in W.resample([a + h * 104, a + h * 230 + z * 26, a + h * 420 + z * 10], 32) if np.linalg.norm(p) < 1105 and clear(p, 150)]
    if len(pts) > 1:
        w.rod(pts, 34, 15, 31, seed)
    w.part = "yours"                                            # and these, for anybody else who comes
    for q, (s, g) in enumerate(((-560, 560), (-760, 60), (780, -40), (420, -680), (-420, -690), (40, 830))):
        c = P(s, land(s, g) + 150, g)
        if not clear(c, 300):
            continue
        n = W.unit(-W.unit(c) * -0.2 + U * 0.75 + G * 0.6 + S * 0.3 * math.sin(2 * q))
        x = T.round_about(n, q)
        half(w, c, 0.15, n, x, np.cross(n, x), green, seed, skin, big=False)
    w.part = "vine"                                             # over the gate
    pts = [P(-900, 330, -430), P(-560, 800, -420), P(0, 1010, -300), P(560, 800, -420), P(900, 330, -430)]
    line = [p for p in W.resample(pts, 40) if 640 < np.linalg.norm(p) < 1098]
    w.rod(line, 40, 36, 39, seed)
    for q in range(16):
        c = line[int((0.03 + 0.06 * q) * (len(line) - 1))]
        o = W.unit(G * 0.7 * (-1) ** q + U * 0.5 + S * 0.4 * math.sin(q))
        if clear(c + o * 160, 240) and np.linalg.norm(c + o * 200) < 1110:
            T.leaf(w, c + o * 40, o, W.unit(U + 0.3 * G), 170, 130, leaf_, fold=0.12, thick=11)
    for q in range(9):                                          # nothing to see here
        c = line[int((0.07 + 0.105 * q) * (len(line) - 1))] - U * 150
        if 560 < np.linalg.norm(c) and clear(c, 260):
            T.turned(w, c + U * 70, U, lambda t: (52 * math.sin(math.pi * (0.06 + 0.88 * t)), -140 * t), 8, 6, skin, thick=12)
            w.rod([c + U * 76, c + U * 144], 11, 11, 60, seed)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, seed, leaf_, q, n=16, L=185)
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

    order.first(w, "great edge")
    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(90, 320, 1090).tolist(), "target": P(0, 10, 0).tolist(), "fov": 122},
    "side": {"pos": P(1080, 200, 330).tolist(), "target": P(0, 10, 0).tolist(), "fov": 120},
    "behind": {"pos": P(-560, 420, -880).tolist(), "target": P(0, 10, 0).tolist(), "fov": 120},
    "low": {"pos": P(-500, -300, 980).tolist(), "target": P(0, 30, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Winepress", "membrane": "Slices", "cytoplasm": ("Shelling", "layers"), "sky": "Sunflowers"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hummingbird", "Time"), ("Wisp", "Charge"), ("Butterfly", "Time"), ("Gecko", "Mass"), ("Butterfly", "Space"), ("Beetle", "Mass"))]
HIVES = []
