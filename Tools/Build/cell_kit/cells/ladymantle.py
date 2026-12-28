"""A leaf of lady's mantle, pleated like a fan, with the core for the drop of dew in the middle of it.

The word alchemist is in its proper name. That is on account of the dew.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "ladymantle"
SEED = 2447
NAME = "The Alchemists Tried It"
DESCRIPTION = "Early in the morning they went out with a very small spoon. They had tried lead, and mercury, and a good many things that you would not want in the house, and none of it had turned into gold. So now they were trying dew, off this one leaf, because it sat up so round and so bright and would not lie down flat like any other water. It did not turn into gold either. They wrote down that it was very beautiful, and went in to breakfast. Fly in over the pleats, under the drop, round the core, and out along the bright beads on the edge."
ORIGIN = {
    "maker": "a cold clear night, and people in long gowns with a spoon",
    "today": "water in a cell is something a flora drinks",
    "needs": "a flora that holds its drink up in the open on a pleated leaf, where a pilot can come and take it",
}
U = W.unit(np.array([0.05, 0.99, 0.03]))
G = W.unit(np.array([0.69, 0.04, 0.72]) - U * (np.array([0.69, 0.04, 0.72]) @ U))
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


AXIS = W.unit(U * 0.74 + G * 0.66)


def fan(w, c, k, ax, leaf_, bead, vein, lobes=9, per=10, nt=16, shut=0.0, thick=8, teeth=True, turn=0.0):
    """A pleated round leaf about c, k its size, looking along ax; `shut` folds it up like an umbrella."""
    x = W.unit(np.cross(ax, G + 0.02 * S))
    y = np.cross(ax, x)
    ok = lambda p: 424 < np.linalg.norm(p) < 1122
    part = w.part
    span = math.tau * 0.955
    n = lobes * per
    def f(i, t):
        a = turn + 1.5708 + (math.tau - span) / 2 + span * i / n
        lobe = abs(math.sin(math.pi * i / per))
        r = np.interp(t, [0, 0.2, 0.45, 0.75, 1], [60, 420, 640, 860, 1010]) * (1 - 0.16 * t ** 3 * (1 - lobe ** 0.6)) * (1 - 0.62 * shut * t)
        z = np.interp(t, [0, 0.2, 0.45, 0.75, 1], [-520, -470, -330, -40, 230]) + 620 * shut * t
        pleat = (46 + 30 * shut) * t * (abs(((i / per) % 1) * 2 - 1) * 2 - 1)
        return c + ((x * math.cos(a) + y * math.sin(a)) * r + ax * (z - pleat)) * k
    w.part = part + " leaf"
    T.sheet(w, f, range(n + 1), np.linspace(0, 1, nt), leaf_, thick=thick,
            skip=lambda i, j: not ok(f(i + 0.5, (j + 0.5) / (nt - 1))) or not clear(f(i + 0.5, (j + 0.5) / (nt - 1)), 150))
    if teeth:
        w.part = part + " ribs"
        for m in range(lobes):                                  # one rib up the middle of each lobe, standing clear
            pts = [f((m + 0.5) * per, t) + ax * 30 * k for t in np.linspace(0.16, 0.90, 26)]
            w.rod([p for p in W.resample(pts, 40) if ok(p) and clear(p, 190)], 20, 14, 38, vein)
        w.part = part + " beads"                                # water comes out of every tooth of it, all night
        for i in range(0, n + 1, 2):
            p = f(i, 1.0)
            d = W.unit(f(i, 1.0) - f(i, 0.9))
            r = (26 + 9 * math.sin(2.1 * i)) * (1.25 if (i // 2) % 5 == 2 else 1)
            c2 = p + d * (r + 12) + ax * 8
            if ok(c2 + d * r) and clear(c2, 210):
                T.turned(w, c2 - d * r, d, lambda t: (r * math.sin(math.pi * (0.08 + 0.84 * t)), r * (1 - math.cos(math.pi * (0.08 + 0.84 * t)))), 7, 5, bead, thick=11)
    w.part = part


def build(w):
    vein, bead, leaf_ = W.TEAMS
    w.part = "mantle"
    fan(w, U * 0, 1.0, AXIS, leaf_, bead, vein)
    x = W.unit(np.cross(AXIS, G))
    y = np.cross(AXIS, x)
    w.part = "ring"                                             # where the drop touches the leaf
    for m, (r, z) in enumerate(((300, -412), (372, -352), (430, -282))):
        w.ring(AXIS * z + U * 0, AXIS, r, 24, 15, 26 + 6 * m, bead)
    w.part = "drops"                                            # smaller ones that have not run down yet
    for q in range(17):
        a = 2.39996 * q + 0.5
        t = 0.56 + 0.30 * ((q * 0.7549) % 1)
        r = np.interp(t, [0, 0.2, 0.45, 0.75, 1], [60, 420, 640, 860, 1010])
        z = np.interp(t, [0, 0.2, 0.45, 0.75, 1], [-520, -470, -330, -40, 230])
        b = 26 + 20 * ((q * 0.37) % 1)
        c = (x * math.cos(a) + y * math.sin(a)) * r + AXIS * (z + 62 + b)
        if not 460 < np.linalg.norm(c) < 1070 or not clear(c, 260):
            continue
        T.turned(w, c - AXIS * b, AXIS, lambda t: (b * math.sin(math.pi * (0.06 + 0.88 * t)), b * (1 - math.cos(math.pi * (0.06 + 0.88 * t)))), 9, 6, bead, thick=11)
    w.part = "stalk"
    line = [p for p in W.resample([-AXIS * 540, -AXIS * 700, P(0, -780, -480), P(0, land(0, -520), -520)], 38) if 440 < np.linalg.norm(p) < 1112]
    T.stem(w, line, lambda t: 40, 8, 38, vein, thick=12)
    w.part = "others"
    for q, (s, g, u, k, sh) in enumerate(((-700, 330, -330, 0.22, 0.0), (720, 300, -350, 0.22, 0.0), (-760, -330, 280, 0.23, 0.25), (740, -380, 330, 0.22, 0.45), (60, -860, 420, 0.23, 0.7), (-420, -780, 480, 0.20, 0.95), (430, -760, 560, 0.18, 0.95))):
        c = P(s, u, g)
        if np.linalg.norm(c) > 960:
            c = c * 960 / np.linalg.norm(c)
        ax = W.unit(U + 0.5 * G - 0.2 * S * (s / 700))
        fan(w, c, k, ax, leaf_, bead, vein, lobes=7, per=4, nt=7, shut=sh, thick=11, teeth=False, turn=q)
        d = c - ax * 330 * k
        T.turned(w, d - ax * 40, ax, lambda t: (50 * math.sin(math.pi * (0.06 + 0.88 * t)), 100 * t), 9, 6, bead, thick=11)
        b = P(s * 0.92, land(s * 0.92, g * 0.92), g * 0.92)
        e = c - ax * 560 * k
        pts = [p for p in W.resample([e, (e + b) / 2 - G * 26, b], 36) if 440 < np.linalg.norm(p) < 1112]
        if len(pts) > 1:
            w.rod(pts, 24, 22, 35, vein)
    w.part = "froth"                                            # its flowers, which are green, and which nobody notices
    for q in range(5):
        a = 0.9 + 0.95 * q
        b = P(560 * math.cos(a), 330, -560 - 60 * (q % 2))
        top = P(620 * math.cos(a), 760 - 40 * (q % 2), -430)
        g0 = P(480 * math.cos(a), land(480 * math.cos(a), -640), -640)
        w.rod([p for p in W.resample([g0, b, top], 38) if 440 < np.linalg.norm(p) < 1100], 20, 18, 37, vein)
        for i in range(22):
            d = W.unit(T.round_about(U, W.GOLDEN * i) + U * (0.2 + 0.7 * ((i * 0.37) % 1)))
            L = 60 + 100 * ((i * 0.7549) % 1)
            p = b + (top - b) * (0.35 + 0.65 * (i / 22)) + d * L
            if np.linalg.norm(p) > 1080:
                continue
            w.rod([p - d * (L - 14), p - d * 16], 11, 11, 40, vein)
            z = T.round_about(d, i)
            for m in range(4):
                o = z * math.cos(1.5708 * m) + np.cross(d, z) * math.sin(1.5708 * m)
                w.plate(p + o * 14, W.unit(d - 0.3 * o), o, (15, 11, 24), leaf_)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 940 or foot @ G > 250):
            tree(w, foot, 980, 48, bead, vein, q, n=16, L=185)
    w.part = "ground"
    floor(w, vein, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 940 or p @ G > 250):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, vein)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(150, 740, 850).tolist(), "target": P(0, 0, 0).tolist(), "fov": 122},
    "low": {"pos": P(-420, 130, 1040).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "above": {"pos": P(-430, 1010, 260).tolist(), "target": P(0, 0, 0).tolist(), "fov": 118},
    "side": {"pos": P(1080, 330, 180).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Greenhouse", "membrane": "Fans", "cytoplasm": ("Butterfly", "layers"), "sky": "Leafcarriers"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Wisp", "Charge"), ("Butterfly", "Time"), ("TreeFrog", "Mass"), ("Butterfly", "Space"), ("Hornet", "Charge"))]
HIVES = []
