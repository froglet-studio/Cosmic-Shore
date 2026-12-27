"""The spore case of a moss, lid off, sixteen teeth round its mouth and the core inside.

The teeth are not for biting. They are for knowing whether it is going to rain.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "mosscapsule"
SEED = 2347
NAME = "Weather Permitting"
DESCRIPTION = "You have sat on this. It was too small to notice, and it did not like to say. It keeps its spores in a jar on the end of a stalk, and the jar has teeth, and the teeth can tell what the weather is doing. On a dry day they lean back and let a few go. If it looks like rain they shut. That is all that they do, and they have never once been wrong. Fly in between two teeth, round the core, down inside the jar, and out before it clouds over."
ORIGIN = {
    "maker": "the wet side of a stone",
    "today": "a flora in a cell lets its young go when it is grown",
    "needs": "a flora with a gate that opens and shuts with the weather of the cell, and lets go only when it is open",
}
U = W.unit(np.array([-0.04, 0.99, 0.04]))
G = W.unit(np.array([-0.7, 0.0, 0.71]) - U * (np.array([-0.7, 0.0, 0.71]) @ U))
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


AXIS = W.unit(G * 0.78 + U * 0.62)


def jar(w, c, k, ax, shell, tooth, na=60, nt=19, teeth=16, open_=1.0, thick=11, lining=True):
    """A moss capsule about c, k its size, its mouth along ax. open_ 1 leans the teeth back, 0 shuts them."""
    x = W.unit(np.cross(U + 0.01 * S, ax))
    y = np.cross(ax, x)
    part = w.part
    A = [math.tau * i / na for i in range(na + 1)]
    o_ = lambda a: x * math.cos(a) + y * math.sin(a)
    zz, rr = [-930, -820, -600, -300, 40, 250, 330], [70, 160, 370, 570, 640, 610, 560]
    w.part = part + " jar"
    T.sheet(w, lambda a, t: c + (o_(a) * np.interp(-930 + 1260 * t, zz, rr) * (1 + 0.018 * math.cos(12 * a)) + ax * (-930 + 1260 * t)) * k, A, np.linspace(0, 1, nt), shell, thick=thick,
            skip=lambda i, j: np.linalg.norm(c + (o_(A[i]) * np.interp(-930 + 1260 * j / (nt - 1), zz, rr) + ax * (-930 + 1260 * j / (nt - 1))) * k) > 1122)
    if lining:
        w.part = part + " lining"
        T.sheet(w, lambda a, t: c + (o_(a) * np.interp(-560 + 840 * t, zz, rr) * 0.90 + ax * (-540 + 830 * t)) * k, A[::1], np.linspace(0, 1, nt - 6), tooth, thick=thick)
    w.part = part + " teeth"
    for q in range(teeth):
        a = math.tau * (q + 0.5) / teeth
        o, s = o_(a), -x * math.sin(a) + y * math.cos(a)
        lean = open_ * (1 + 0.16 * math.sin(3.7 * q))
        def f(u, t):
            th = 0.35 + 0.0 * t
            R = 575 + 260 * lean * math.sin(math.pi * 0.62 * t) - 330 * (1 - 0.55 * lean) * t * t
            Z = 345 + 560 * t - 120 * t * t
            return c + (o * R + ax * Z + s * u * 98 * (1 - 0.86 * t ** 1.2)) * k
        T.sheet(w, f, [-1, 0, 1], np.linspace(0, 1, max(7, nt - 3)), lambda i, j: tooth if j % 3 else shell, thick=thick + 5,
                skip=lambda i, j: not 424 < np.linalg.norm(f(0, (j + 0.5) / max(6, nt - 4))) < 1122)
    w.part = part


def shoot(w, b, H, lean, leaf_, turn=0.0, L=120):
    """One leafy moss stem from b, H tall."""
    n = max(4, int(H / 62))
    for m in range(n):
        t = (m + 0.4) / n
        p = b + U * H * t + lean * H * 0.4 * t * t
        if not 640 < np.linalg.norm(p) < 1090:
            continue
        for q in range(3):
            a = 2.0944 * q + 0.9 * m + turn
            d = W.unit(S * math.cos(a) + G * math.sin(a) + (0.5 + 0.9 * t) * U)
            if np.linalg.norm(p + d * L) < 1112:
                T.leaf(w, p + d * 14, d, W.unit(U - d * (U @ d)), L * (1.15 - 0.45 * t), 46, leaf_, fold=0.25, thick=10)


def build(w):
    leaf_, tooth, shell = W.TEAMS
    w.part = "capsule"
    jar(w, U * 0, 1.0, AXIS, shell, tooth)
    w.part = "stalk"                                            # a hundred times as long as it is wide
    line = [p for p in W.resample([-AXIS * 960, P(0, -560, -900), P(30, -480, -930), P(60, land(60, -700), -700)], 40) if np.linalg.norm(p) < 1115]
    T.stem(w, line, lambda t: 50, 9, 40, tooth, thick=13)
    w.part = "others"
    for q, (s, g, u, k, op) in enumerate(((-720, -330, 380, 0.19, 1.0), (700, -400, 470, 0.18, 0.1), (-330, -640, 690, 0.17, 0.9), (330, -700, 640, 0.15, 0.0), (-830, 130, 150, 0.16, 0.2), (820, 60, 110, 0.17, 1.0))):
        c = P(s, u, g)
        ax = W.unit(0.6 * U + 0.8 * G - 0.25 * S * (s / 700))
        jar(w, c, k, ax, shell, tooth, na=16, nt=9, teeth=8, open_=op, thick=11, lining=False)
        e = c - ax * 930 * k
        pts = [p for p in W.resample([e, e - ax * 60 - U * 60, P(s * 0.98, (u + land(s, g)) / 2 - 60, g - 60), P(s * 0.95, land(s, g), g)], 36) if 440 < np.linalg.norm(p) < 1112]
        w.rod(pts, 24, 22, 35, tooth)
    w.part = "moss"                                             # the forest itself, knee high to the jars
    for q in range(46):
        a = 2.39996 * q
        r = 180 + 640 * math.sqrt((q + 0.5) / 46)
        s, g = r * math.cos(a), r * math.sin(a)
        b = P(s, land(s, g), g)
        H = 150 + 130 * abs(math.sin(1.9 * q))
        if not clear(b + U * H, 330) or np.linalg.norm(b + U * H) < 660:
            continue
        shoot(w, b, H, W.unit(P(math.cos(a), 0, math.sin(a))), leaf_, turn=q)
    w.part = "lid"                                              # it had a beak
    c = P(-430, land(-430, 520) + 40, 520)
    d = W.unit(P(0.55, 0.75, 0.40))
    T.turned(w, c, d, lambda t: (np.interp(t, [0, 0.25, 0.5, 1], [150, 112, 46, 9]), 250 * t), 20, 9, shell, thick=12)
    w.part = "spores"
    for q in range(40):
        a = W.GOLDEN * q
        r = 130 + 330 * ((q * 0.7549) % 1)
        x = W.unit(np.cross(U, AXIS))
        y = np.cross(AXIS, x)
        p = AXIS * (640 + 380 * ((q * 0.37) % 1)) + (x * math.cos(a) + y * math.sin(a)) * r
        if np.linalg.norm(p) < 1090 and clear(p, 460):
            w.plate(p, W.unit(p), x, (26, 24, 26), tooth)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 930 or foot @ G > 300):
            tree(w, foot, 980, 48, tooth, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 930 or p @ G > 300):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(200, 560, 980).tolist(), "target": P(0, 0, 0).tolist(), "fov": 122},
    "side": {"pos": P(1000, 420, 300).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "above": {"pos": P(330, 930, 560).tolist(), "target": P(0, 0, 0).tolist(), "fov": 118},
    "behind": {"pos": P(-740, 420, -720).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Microscope", "membrane": "Bottles", "cytoplasm": ("Understorey", "layers"), "sky": "Drifters"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Wisp", "Charge"), ("TreeFrog", "Space"), ("Beetle", "Time"), ("Butterfly", "Time"), ("Hornet", "Charge"))]
HIVES = []
