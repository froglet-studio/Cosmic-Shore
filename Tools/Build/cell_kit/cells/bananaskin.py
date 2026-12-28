"""A banana skin, standing up on its own in the middle of the path, with the core where the banana was.

Everybody knows how this ends.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "bananaskin"
SEED = 2657
NAME = "Everybody Knows How This Ends"
DESCRIPTION = "Somebody has eaten the banana and left the skin in the middle of the path, standing up, with its four arms out, looking innocent. There is nobody about. Then a very important man in a tall hat comes round the corner with his nose in the air. There is one long mark in the leaves where the last one went, and his hat is still up there in the branches, and one shoe. The banana has nothing against anybody. It is only a matter of where you put your feet. Fly in under one of the arms, up the inside of it, round the core, and look for the shoe."
ORIGIN = {
    "maker": "a monkey with no manners, and somebody in a hurry",
    "today": "the ground in a cell holds everybody the same",
    "needs": "a flora whose dropped skin takes away a pilot's grip for a second or two, and that a pilot can lay on purpose",
}
U = W.unit(np.array([0.03, 0.99, 0.05]))
G = W.unit(np.array([0.73, 0.04, -0.68]) - U * (np.array([0.73, 0.04, -0.68]) @ U))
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


def build(w):
    leaf_, inside, skin = W.TEAMS
    ok = lambda p: 432 < np.linalg.norm(p) < 1114
    # the skin stands on its stalk end, and the four strips go up past the core, over, and down to the ground
    w.part = "strips"
    keys = [0, 0.10, 0.24, 0.40, 0.54, 0.68, 0.84, 1]
    hh = [-560, -420, -80, 330, 600, 560, 190, -330]
    rr = [60, 320, 520, 540, 640, 860, 985, 900]
    ts = np.linspace(0, 1, 81)
    sm = lambda v: np.convolve(np.pad(np.interp(ts, keys, v), 7, mode="edge"), np.ones(15) / 15, "valid")
    HH, RR = sm(hh), sm(rr)
    at = lambda v, t: float(np.interp(t, ts, v))
    AZ = (0.35, 0.35 + 1.72, 0.35 + 3.20, 0.35 + 4.70)
    for q, a0 in enumerate(AZ):
        end = (1.0, 0.94, 0.90, 0.98)[q]
        lift = (0, 60, -40, 30)[q]
        def f(v, t, s=0.0, a0=a0, end=end, lift=lift, q=q):
            tt = t * end
            r, h = at(RR, tt), at(HH, tt) + lift * t
            half = float(np.interp(tt, [0, 0.12, 0.3, 0.5, 0.8, 1], [90, 300, 400, 330, 230, 40]))
            a = a0 + 0.10 * math.sin(3 * t + q)
            o = S * math.cos(a) + G * math.sin(a)
            sd = -S * math.sin(a) + G * math.cos(a)
            t2 = max(0, min(1, tt + 0.02))
            dr, dh = at(RR, t2) - at(RR, t2 - 0.03), at(HH, t2) - at(HH, t2 - 0.03)
            m = math.hypot(dr, dh) + 1e-6
            n = o * (dh / m) - U * (dr / m)                     # outwards, the yellow side
            curl = 95 * v * v * (1 - 0.35 * tt)
            return o * r + U * h + sd * v * half - n * (curl - s)
        nu, nt = 11, 40
        skip = lambda i, j, f=f: not ok(f(-1 + 2 * (i + 0.5) / (nu - 1), (j + 0.5) / (nt - 1))) or not clear(f(0, (j + 0.5) / (nt - 1)), 150)
        w.part = "strips outside"
        T.sheet(w, f, np.linspace(-1, 1, nu), np.linspace(0, 1, nt), skin, thick=13, skip=skip)
        w.part = "strips inside"
        g = lambda v, t, f=f: f(0.88 * v, 0.02 + 0.95 * t, s=-34)
        T.sheet(w, g, np.linspace(-1, 1, nu - 2), np.linspace(0, 1, nt - 3), inside, thick=11,
                skip=lambda i, j, g=g: not ok(g(-1 + 2 * (i + 0.5) / (nu - 3), (j + 0.5) / (nt - 4))))
        w.part = "strings"                                      # nobody likes those
        for e in (-0.45, 0.2, 0.62):
            pts = [f(e, 0.12 + 0.74 * t, s=-66) + U * 12 * math.sin(16 * t + 5 * e) for t in np.linspace(0, 1, 40)]
            pts = [p for p in W.resample(pts, 38) if np.linalg.norm(p) > 455 and ok(p) and clear(p, 160)]
            if len(pts) > 2:
                w.rod(pts, 14, 11, 37, skin)
        w.part = "spots"                                        # just right, then
        for i in range(11):
            p = f(0.72 * math.sin(4.1 * i + q), 0.20 + 0.068 * i, s=26)
            n = W.unit(p - f(0.72 * math.sin(4.1 * i + q), 0.20 + 0.068 * i, s=0))
            if ok(p) and clear(p, 170):
                z = 26 + 16 * ((i * 0.618) % 1)
                w.plate(p, n, T.round_about(n, i), (z, 11, z * 1.5), leaf_)
    w.part = "stalk"
    b = P(-30, land(-30, 30), 30)
    T.stem(w, list(W.resample([-U * 575, (-U * 575 + b) / 2 + S * 30, b], 34)), lambda t: 74 - 14 * t, 8, 33, skin, thick=13)
    w.part = "skid"                                             # where the last one went
    for e in (-1, 1):
        pts = []
        for t in np.linspace(0, 1, 40):
            s, g = 300 + 560 * t, 470 - 330 * t ** 1.4 + e * 40
            pts.append(P(s, land(s, g) + 25, g))
        for p in W.resample(pts, 44):
            if clear(p, 220) and np.linalg.norm(p) < 1105:
                w.plate(p, U, W.unit(S - 0.7 * G), (48, 12, 40), inside)
    w.part = "hat"                                              # up in the branches
    c = P(-520, 780, -250)
    ax = W.unit(U * 0.8 + S * 0.5 + G * 0.35)
    T.turned(w, c, ax, lambda t: (np.interp(t, [0, 0.04, 0.08, 1], [165, 165, 92, 104]), 190 * max(0, t - 0.04) + 4), 18, 8, inside, thick=11)
    T.turned(w, c + ax * 186, ax, lambda t: (100 * (1 - t) + 4, 5 * t), 14, 4, inside, thick=11)
    x = W.unit(np.cross(ax, G)); y = np.cross(ax, x)
    ring = [c + ax * 30 + (x * math.cos(a) + y * math.sin(a)) * 112 for a in np.linspace(0, math.tau, 18)]
    for i in range(17):
        d = W.unit(ring[i + 1] - ring[i])
        w.plate((ring[i] + ring[i + 1]) / 2, W.unit((ring[i] + ring[i + 1]) / 2 - c - ax * 30), d, (28, 12, 36), skin)
    w.part = "shoe"
    s, g = 700, 60
    c = P(s, land(s, g) + 40, g)
    d = W.unit(S * 0.7 - G * 0.6 + U * 0.2)
    sd = W.unit(np.cross(U, d))
    up = np.cross(d, sd)
    def shoe(a, t):
        wd = np.interp(t, [0, 0.2, 0.5, 0.8, 1], [34, 52, 44, 60, 22])
        ht = np.interp(t, [0, 0.12, 0.4, 0.55, 0.8, 1], [96, 118, 112, 66, 50, 18])
        return c + d * (-120 + 270 * t) + sd * math.cos(a) * wd + up * (math.sin(a) * ht * 0.5 + ht * 0.5 - 8)
    if clear(c, 240):
        T.sheet(w, shoe, np.linspace(-0.35, math.pi + 0.35, 10), np.linspace(0, 1, 11), inside, thick=11, skip=lambda i, j: 3 <= i <= 5 and j in (1, 2))
        for t in (0.42, 0.52, 0.62):
            w.rod([shoe(1.1, t) + up * 18, shoe(2.0, t) + up * 18], 10, 10, 44, skin)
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
    "whole": {"pos": P(230, 260, 1090).tolist(), "target": P(0, 40, 0).tolist(), "fov": 122},
    "above": {"pos": P(-330, 980, 420).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
    "side": {"pos": P(970, 330, -440).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
    "low": {"pos": P(-420, -340, 1000).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Segments", "membrane": "Templesteps", "cytoplasm": ("Bakery", "layers"), "sky": "Itisagoodslide"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Wisp", "Charge"), ("Butterfly", "Time"), ("Beetle", "Time"), ("Butterfly", "Space"), ("Hornet", "Charge"))]
HIVES = []
