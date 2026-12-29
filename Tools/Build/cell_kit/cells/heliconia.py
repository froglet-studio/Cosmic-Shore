"""A heliconia, a zigzag of great red claws full of rain, with the core lying in the biggest one.

It is not a lobster. It has had to say so before.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "heliconia"
SEED = 2539
NAME = "It Has Been Called a Lobster"
DESCRIPTION = "Also a parrot, and a crab, and a false bird of something. It is a sort of banana. It keeps its flowers down inside the claws where hardly anybody sees them, and it keeps the rain in there as well, and in each claw there is a pond, and in each pond there is somebody who was born there, and has never been anywhere else, and thinks that it is all there is. It is quite deep. Fly in over the edge of the biggest one, along the water, round the core, out at the pointed end, and up the zigzag from claw to claw."
ORIGIN = {
    "maker": "rain every afternoon at three, and hummingbirds",
    "today": "every creature in a cell can go anywhere in it",
    "needs": "a flora with a small pond in each claw, and in each pond a creature that never leaves",
}
U = W.unit(np.array([-0.05, 0.99, 0.03]))
G = W.unit(np.array([0.7, 0.05, 0.71]) - U * (np.array([0.7, 0.05, 0.71]) @ U))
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



def claw(w, root, x, up, L, H, wide, skin, edge, water=None, n=30, m=17, thick=12, full=True):
    """A folded boat from root along x, open along the top, deep at the root and pointed at the far end."""
    z = np.cross(x, up)
    ok = lambda p: 424 < np.linalg.norm(p) < 1122
    part = w.part
    def f(t, v):
        h = H * np.interp(t, [0, 0.10, 0.30, 0.55, 0.80, 1], [0.55, 0.86, 1.0, 0.86, 0.46, 0.03])
        wd = wide * np.interp(t, [0, 0.10, 0.30, 0.55, 0.80, 1], [0.30, 0.74, 1.0, 0.80, 0.36, 0.02])
        lift = H * (0.10 * math.sin(math.pi * t) + 0.62 * max(0, t - 0.55) ** 1.5)
        s = abs(v)
        return root + x * L * t + up * (lift - h * (1 - s ** 1.8)) + z * (1 if v > 0 else -1) * wd * math.sin(0.5 * math.pi * min(1, s * 1.15)) ** 0.75 * (1 + 0.06 * s)
    w.part = part + " claw"
    T.sheet(w, f, np.linspace(0, 1, n), np.linspace(-1, 1, m), skin, thick=thick,
            skip=lambda i, j: not ok(f((i + 0.5) / (n - 1), -1 + 2 * (j + 0.5) / (m - 1))) or not clear(f((i + 0.5) / (n - 1), -1 + 2 * (j + 0.5) / (m - 1)), 160))
    w.part = part + " edge"                                     # a bright lip all the way round
    for e in (-1, 1):
        pts = [f(t, e) + up * 34 for t in np.linspace(0.0, 0.98, 50)]
        w.rod([p for p in W.resample(pts, 42 if full else 32) if ok(p) and clear(p, 180)], 34 if full else 20, 30 if full else 18, 41 if full else 31, edge)
    if water:
        w.part = part + " water"
        def g(t, v):
            p = f(t, 0.62)
            q = f(t, -0.62)
            return (p + q) / 2 + (p - q) * 0.46 * v + up * 5 * math.sin(9 * t + 4 * v)
        T.sheet(w, g, np.linspace(0.06, 0.80, n - 8), np.linspace(-1, 1, 9), water, thick=10,
                skip=lambda i, j: not 470 < np.linalg.norm(g(0.06 + 0.74 * (i + 0.5) / (n - 9), -1 + 2 * (j + 0.5) / 8)) < 1100)
    w.part = part


def build(w):
    leaf_, edge, skin = W.TEAMS
    w.part = "great"
    x = W.unit(S * 0.985 + U * 0.14 + G * 0.10)
    up = W.unit(U * 0.90 + G * 0.42)
    up = W.unit(up - x * (up @ x))
    claw(w, -x * 640 + up * 60, x, up, 1720, 640, 600, skin, edge, water=leaf_)
    w.part = "zigzag"                                           # one this way and one that
    spine = [P(-560, 940, -190), P(-700, 640, -330), P(-560, 380, -540), P(-760, 60, -480), P(-600, -260, -620), P(-690, -560, -560), P(-560, land(-560, -620), -620)]
    line = [p * min(1, 1080 / np.linalg.norm(p)) for p in W.resample(spine, 40)]
    T.stem(w, [p for p in line if np.linalg.norm(p) < 1112], lambda t: 40 + 14 * t, 8, 40, edge, thick=12)
    for q, (at, d, L, H) in enumerate(((P(-560, 380, -560), (0.95, 0.24, 0.05), 1080, 250), (P(-690, 640, -350), (-0.40, 0.35, 0.85), 420, 170), (P(-540, 860, -250), (0.95, 0.12, 0.10), 700, 170), (P(-640, -400, -560), (0.92, -0.12, -0.30), 900, 210), (P(-760, 90, -460), (-0.30, 0.10, 0.95), 560, 200))):
        xx = W.unit(P(*d))
        uu = W.unit(U * 0.9 + 0.4 * G - xx * ((U * 0.9 + 0.4 * G) @ xx))
        claw(w, at, xx, uu, L, H, H * 0.72, skin, edge, n=17, m=9, thick=11, full=False)
        for i in range(4):                                      # its real flowers, keeping their heads down
            p = at + xx * L * (0.20 + 0.14 * i) + uu * 10
            if 480 < np.linalg.norm(p) < 1030 and clear(p, 230):
                w.rod([p, p + uu * 50 + xx * 12, p + uu * 88 + xx * 34], 19, 17, 40, leaf_, taper=lambda t: 1 - 0.4 * t)
    w.part = "flowers"
    for i in range(8):
        p = -x * 640 + up * 60 + x * 1720 * (0.10 + 0.085 * i) + np.cross(x, up) * (330 if i % 2 else -330) * math.sin(math.pi * (0.2 + 0.075 * i)) - up * 60
        if 500 < np.linalg.norm(p) < 1020 and clear(p, 260):
            w.rod([p, p + up * 90 + x * 14, p + up * 170 + x * 60], 30, 26, 44, leaf_, taper=lambda t: 1 - 0.5 * t)
    w.part = "leaves"                                           # a banana's, more or less, and torn
    for q, (s, g, lean, H) in enumerate(((-300, -800, 0.10, 1500), (260, -830, 0.30, 1450), (760, -520, 0.35, 1250), (-880, -200, -0.10, 1050))):
        def blade(v, t, s=s, g=g, lean=lean, H=H):
            wd = 215 * np.interp(t, [0, 0.16, 0.28, 0.55, 0.85, 1], [0.05, 0.07, 0.75, 1.0, 0.72, 0.05])
            p = P(s, land(s, g), g) + U * H * (t - 0.12 * t ** 3) + S * lean * H * t * t + S * wd * v - G * (50 * t - 46 * v * v) + G * 190 * t ** 3 - U * 60 * abs(v) * t
            return p * min(1, 1095 / np.linalg.norm(p))
        T.sheet(w, blade, np.linspace(-1, 1, 11), np.linspace(0, 1, 31), leaf_, thick=11,
                skip=lambda i, j, f=blade: (abs(i - 4.5) > 1.6 and (j * 7 + (i > 4) * 3 + q) % 5 == 0) or not 720 < np.linalg.norm(f(-1 + 0.2 * (i + 0.5), (j + 0.5) / 30)) < 1118 or not clear(f(0, (j + 0.5) / 30), 240))
        w.rod([p for p in W.resample([blade(0, t) + G * 22 for t in np.linspace(0.04, 0.95, 40)], 42) if 720 < np.linalg.norm(p) < 1112 and clear(p, 240)], 22, 18, 41, edge)
    w.part = "small"                                            # more of it, coming up through the moss
    for q, (s, g) in enumerate(((620, 420), (-560, 470), (820, 60), (-840, 200), (300, 690))):
        b = P(s, land(s, g), g)
        t0 = b + U * 330
        if not clear(t0, 330) or np.linalg.norm(t0) < 700:
            continue
        w.rod([p for p in W.resample([b, b + U * 160 + S * 18, t0], 36)], 20, 18, 35, edge)
        for i in range(4):
            xx = W.unit(S * (1 if i % 2 else -1) + 0.25 * U + 0.2 * G)
            uu = W.unit(U - xx * (U @ xx))
            claw(w, b + U * (130 + 60 * i), xx, uu, 190 - 22 * i, 54, 36, skin, edge, n=6, m=5, thick=11, full=False)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 940 or foot @ G > 250):
            tree(w, foot, 980, 48, edge, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 940 or p @ G > 250):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(130, 560, 980).tolist(), "target": P(80, 0, 0).tolist(), "fov": 122},
    "front": {"pos": P(-130, 80, 1120).tolist(), "target": P(60, 0, 0).tolist(), "fov": 122},
    "above": {"pos": P(330, 1010, 360).tolist(), "target": P(80, 0, 0).tolist(), "fov": 120},
    "below": {"pos": P(560, -520, 860).tolist(), "target": P(60, 0, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Grindstone", "membrane": "Slices", "cytoplasm": ("Butterfly", "layers"), "sky": "Croakers"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hummingbird", "Time"), ("Wisp", "Charge"), ("TreeFrog", "Mass"), ("Butterfly", "Space"), ("Hornet", "Charge"), ("Gecko", "Time"))]
HIVES = []
