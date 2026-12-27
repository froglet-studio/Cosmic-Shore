"""One bitter melon gone over, warty all down its back, split from the tip into three and curled right open round the core, with red seeds.

It said it was bitter. It was the first thing it said.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "bittermelon"
SEED = 2861
NAME = "It Did Warn You"
DESCRIPTION = "It is called bitter melon. It is not called slightly surprising melon. It is covered in warts from one end to the other, it is the colour of a pond, and it hangs there on its string looking like something with a grievance. And still people bite it, and still they make that face. Well, wait. Leave it alone for a week. It goes orange, all at once, overnight. It splits in three and curls itself back like somebody taking off a very heavy coat, and inside it is full of seeds as red as sweets, and they are sweet. It never mentioned that. Fly in between the three curls, past the red seeds, round the core, and out over the warts."
ORIGIN = {
    "maker": "a hot wall, a piece of string, and a cook with a strong opinion",
    "today": "a flora that ends its life withers from the tip",
    "needs": "a flora that ends its life by opening, with everything worth having inside it and only then",
}
U = W.unit(np.array([-0.05, 0.99, -0.02]))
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


def build(w):
    leaf_, red, rind = W.TEAMS
    up = W.unit(U * 0.96 + S * 0.16 - G * 0.22)
    x = W.unit(G - up * (G @ up)); y = np.cross(x, up)
    ok = lambda p: 446 < np.linalg.norm(p) < 1108 and clear(p, 200)
    for q in range(3):                                          # three flaps, one to each side and one behind, and nothing in front
        a = math.pi / 3 + math.tau * q / 3
        o = x * math.cos(a) + y * math.sin(a)
        s = np.cross(up, o)
        def mid(t):                                             # hangs from the top, comes down round the core, and curls out and back
            if t < 0.58:
                b = 0.16 + 2.05 * t / 0.58
                return (up * math.cos(b) * 640 + o * math.sin(b) * 620), up * math.cos(b) + o * math.sin(b)
            z = (t - 0.58) / 0.42
            c = up * math.cos(2.21) * 810 + o * math.sin(2.21) * 790
            e = 2.21 + math.pi - 0.02 - 3.3 * z
            r = 170 * (1 - 0.35 * z)
            n = up * math.cos(e) + o * math.sin(e)
            return c + n * r, -n
        wide = lambda t: 330 * math.sin(math.pi * (0.06 + 0.86 * t)) ** 0.7
        def f(v, t, lift=0.0):
            m, n = mid(t)
            return m + s * wide(t) * v + n * (lift + (-0.20 * wide(t) * v * v if t < 0.58 else 0))
        w.part = "great flaps"
        us, vs = np.linspace(-1, 1, 11), np.linspace(0, 1, 34)
        c_ = lambda i, j, f=f: f((us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2)
        T.sheet(w, f, us, vs, rind, thick=13, skip=lambda i, j, c_=c_: not ok(c_(i, j)))
        w.part = "warts"                                        # in rows, big then small
        for i in range(-2, 3):
            for j in range(2, 25):
                t = (j + 0.5 * (i % 2)) / 34 + 0.01
                if t > 0.60:
                    continue
                p, p2 = f(i / 2.6, t, 24), f(i / 2.6, t, 24 + (62 if i % 2 == 0 else 40))
                if ok(p) and ok(p2):
                    T.turned(w, p, W.unit(p2 - p), lambda v, i=i: ((34 if i % 2 == 0 else 23) * (1 - 0.72 * v), (56 if i % 2 == 0 else 36) * v), 6, 2, rind, thick=11)
        w.part = "seeds"                                        # stuck to the inside, as red as sweets
        for m in range(9):
            t = 0.16 + 0.082 * m
            c = f(0.42 * (1 if m % 2 else -1), t, -62 if t < 0.58 else 58)
            nn = mid(t)[1]
            if 478 < np.linalg.norm(c) < 1080 and clear(c, 230):
                T.turned(w, c - s * 40, s, lambda v: (44 * math.sin(math.pi * (0.10 + 0.80 * v)) ** 0.7, 84 * v), 8, 4, red, thick=12)
        w.part = "rims"
        for v in (-1, 1):
            line = [f(v * 1.0, t) + s * v * 22 for t in np.linspace(0.04, 0.98, 60)]
            run = []
            for p in list(W.resample(line, 36)) + [None]:
                if p is not None and ok(p):
                    run.append(p)
                else:
                    if len(run) > 3:
                        w.rod(run, 26, 18, 35, red)
                    run = []
    w.part = "string"
    line = [up * 700, up * 800 + S * 20, up * 900 + S * 70, up * 990 + S * 150, up * 1040 + S * 250]
    T.stem(w, [p for p in W.resample(line, 34) if np.linalg.norm(p) < 1100], lambda t: 26, 6, 33, leaf_, thick=12)
    w.part = "vine"                                             # along the wire, with a tendril at every leaf
    for z in (-1, 1):
        pts = [P(z * (150 + 100 * i), 900 - 62 * i + 30 * math.sin(2.1 * i), -300 - 18 * i) for i in range(9)]
        pts = [p for p in W.resample(pts, 36) if 460 < np.linalg.norm(p) < 1090 and clear(p, 260)]
        if len(pts) < 4:
            continue
        w.rod(pts, 24, 22, 35, leaf_)
        for i in range(2, len(pts), 3):
            d = W.unit(-U + 0.5 * S * math.sin(3 * i) + 0.4 * G)
            for k in (-0.8, 0, 0.8):
                e = W.unit(d + k * W.unit(np.cross(d, G)))
                if np.linalg.norm(pts[i] + e * 200) > 470 and clear(pts[i] + e * 100, 260):
                    T.leaf(w, pts[i] + e * 24, e, G, 165, 60, leaf_, fold=0.15, thick=11)
    w.part = "others"                                           # green still, and hanging about with their warts on
    for q, (s_, u, g) in enumerate(((-640, 250, -480), (660, 210, -470), (-860, 130, 60), (880, 120, 40), (-300, 330, -820), (320, 300, -830), (-620, -90, 480), (640, -110, 470))):
        c = P(s_, u, g)
        if not clear(c, 340) or np.linalg.norm(c) > 990:
            continue
        L = 250 + 40 * (q % 3)
        T.turned(w, c + U * L / 2, -U, lambda v: (68 * math.sin(math.pi * (0.07 + 0.87 * v)) ** 0.75, L * v), 9, 8, rind, thick=11, flute=lambda a: 1 + 0.10 * math.cos(9 * a))
        for j in range(5):
            for m in range(5):
                a = math.tau * (m + 0.5 * (j % 2)) / 5
                o = S * math.cos(a) + G * math.sin(a)
                r = 68 * math.sin(math.pi * (0.07 + 0.87 * (0.18 + 0.16 * j))) ** 0.75
                p = c + U * (L / 2 - L * (0.18 + 0.16 * j)) + o * (r + 14)
                w.rod([p, p + o * 26], 22, 20, 24, red if q in (2, 5) else rind)
        top = c + U * (L / 2 + 10)
        end = top + U * 330
        if np.linalg.norm(end) < 1090:
            w.rod([top, top + U * 160 + S * 12, end], 11, 11, 80, leaf_)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, red, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(-60, 160, 1110).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-1040, 240, 440).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "above": {"pos": P(430, 930, 480).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "low": {"pos": P(430, -420, 950).tolist(), "target": P(0, 30, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Greenhouse", "membrane": "Slices", "cytoplasm": ("Helix", "layers"), "sky": "Sunflowers"}
FLORA = [
    {"species": "StarMoss", "element": "Charge", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "Haircap", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Ant", "Charge"), ("Wisp", "Space"), ("Butterfly", "Time"), ("Ant", "Space"), ("Beetle", "Charge"))]
HIVES = []
