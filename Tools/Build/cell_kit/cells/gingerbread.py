"""A house in a wood, baked, and stuck together with sugar.

The oven is still warm. Two children were here, and they ate the windowsill, and then a great deal happened quite quickly.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

from cells.cuckoo import bird
from cells.stavechurch import fir

KEY = "gingerbread"
SEED = 1601
NAME = "Mind the Oven"
DESCRIPTION = "Walls of gingerbread, a roof of sugared almonds, and candy canes to hold it all up. The core is in the oven, and the whole house is the oven. Go in by the door, since it is always open, round behind the core and out where somebody has bitten through the wall. Then up over the icing, once round the chimney, and home by the breadcrumbs, if there are any left."
ORIGIN = {
    "maker": "an old woman who was fond of children, in a way",
    "today": "a cell feeds what lives in it, and asks nothing",
    "needs": "a dead flora that is good to eat and grows back overnight, so that whoever took a bite will come again",
}
U = W.unit(np.array([0.05, 0.99, 0.08]))
G = W.unit(np.array([0.76, 0.0, 0.65]) - U * (np.array([0.76, 0.0, 0.65]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 640.0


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


L, D, LOW, EAVE, RIDGE = 560.0, 482.0, -590.0, 250.0, 800.0


def build(w):
    icing, sweet, bread = W.TEAMS
    slope = W.unit(U * (RIDGE - EAVE) - G * D)                  # up the front of the roof
    bites = [(1, P(-330, 110, D), 185), (0, P(-L, -220, 180), 190), (0, P(L, 330, -90), 130), (1, P(-60, -70, -D), 210)]
    eaten = lambda p, pad=0: any(np.linalg.norm(p - c) < r + pad for _, c, r in bites)
    door = lambda s, v: abs(s + 130) < 172 and v < -190 + (172 ** 2 - min(172, abs(s + 130)) ** 2) ** 0.5
    pane = lambda s, v: math.hypot(s - 330, v + 210) < 118
    # the walls
    w.part = "walls"
    for z in (-1, 1):
        for j in range(12):
            for i in range(16):
                s, v = -L + 70 * (i + 0.5), LOW + 70 * (j + 0.5)
                p = P(s, v, z * D)
                if z > 0 and (door(s, v) or pane(s, v)) or eaten(p):
                    continue
                w.plate(p, G, S, (66, 26, 66), bread)
        for j in range(20):
            for i in range(14):
                g, v = -D + 69 * (i + 0.5), LOW + 70 * (j + 0.5)
                if v > EAVE and abs(g) > D * (RIDGE - v - 30) / (RIDGE - EAVE):
                    continue
                p = P(z * L, v, g)
                if eaten(p) or math.hypot(g, v - 400) < 96:
                    continue
                w.plate(p, S, G, (66, 26, 65), bread)
    w.part = "edging"                                           # icing piped round the door, the windows and the bites
    for k in range(17):
        a = math.pi * k / 16
        w.plate(P(-130 + 190 * math.cos(a), -190 + 190 * math.sin(a), D + 26), G, W.unit(-S * math.sin(a) + U * math.cos(a)), (34, 30, 36), icing if k % 2 else sweet)
    for z in (-1, 1):
        for k in range(7):
            w.plate(P(-130 + 190 * z, -230 - 56 * k, D + 26), G, U, (34, 30, 52), icing if k % 2 else sweet)
    for c, r, n in ((P(330, -210, D + 26), 134, G), (P(L + 26, 400, 0), 112, S), (P(-L - 26, 400, 0), 112, S)):
        for k in range(18):
            h = T.round_about(n, math.tau * k / 18)
            w.plate(c + h * r, n, np.cross(n, h), (34, 28, r * 0.34), sweet if k % 2 else icing)
        for h in (T.round_about(n, 0.3), T.round_about(n, 0.3 + math.pi / 2)):
            w.rod([c + h * t for t in np.linspace(-r + 14, r - 14, 5)], 18, 18, r * 0.44, icing, normal=lambda p: n)
    w.part = "drops"                                            # sweets pressed into the wall while it was soft
    for k, (s, v) in enumerate(((-470, 120), (-380, -30), (-470, -180), (-380, -340), (-470, -490), (150, 150), (30, 90), (-90, 150), (150, -420), (260, -500), (380, -440), (490, -500), (480, 40), (330, 60))):
        c = P(s, v, D + 14)
        if not eaten(c, 60):
            T.turned(w, c, G, lambda t: (40 * math.cos(t * 1.45), 36 * math.sin(t * 1.45)), 7, 2, (sweet, icing)[k % 2], thick=14)
    # candy canes at the corners
    w.part = "canes"
    for x in (-1, 1):
        for z in (-1, 1):
            c = P(x * (L + 46), 0, z * (D + 46))
            n = 26
            for j in range(n):
                v = LOW - 10 + (EAVE - LOW + 10) * (j + 0.5) / n
                for k in range(8):
                    o = T.round_about(U, math.tau * k / 8 + 0.39)
                    w.plate(c + o * 40 + U * v, o, U, (31, 14, (EAVE - LOW + 10) / n * 0.95), sweet if (k + j) % 8 < 4 else icing)
    # the roof: almonds in rows, icing along the ridge, and what ran over the edge before it set
    w.part = "roof"
    rl = np.linalg.norm(P(0, RIDGE - EAVE, D))
    for z in (-1, 1):
        up = W.unit(U * (RIDGE - EAVE) - G * z * D)
        n = W.unit(np.cross(S, up))
        n = n if n @ U > 0 else -n
        base = P(0, EAVE, z * D) - up * 210 + n * 34
        for j in range(13):
            for i in range(17):
                s = -640 + 80 * (i + 0.5 * (j % 2))
                p = base + S * s + up * (74 * (j + 0.4)) + n * 6
                if 74 * j > rl + 200 or z > 0 and math.hypot(s + 520, 74 * j - 60) < 190 or z < 0 and math.hypot(s - 260, 74 * j - 420) < 130:
                    continue
                w.plate(p, W.unit(n + up * -0.16), up, (74, 24, 86), sweet if (i + 2 * j) % 5 else icing)
        w.part = "icing"
        for i in range(34):
            s = -660 + 40 * i
            if z > 0 and s < -330:
                continue
            q = 44 + 74 * abs(math.sin(1.9 * i) * math.sin(0.7 * i + 1))
            e = base + S * s - up * 16 + n * 20
            w.plate(e, n, up, (37, 22, 62), icing)
            w.plate(e - up * 34 - U * q / 2, W.unit(G * z), U, (35, 26, q), icing)
        w.part = "roof"
    w.part = "ridge"
    for i in range(18):
        s = -650 + 76.5 * i
        T.turned(w, P(s, RIDGE + 50, 0), U, lambda t: (44 * math.cos(t * 1.4), 62 * math.sin(t * 1.4)), 7, 3, (bread, icing)[i % 2], thick=14)
    # the chimney, a stick of liquorice allsorts, and what comes out of it
    w.part = "chimney"
    c = P(330, 640, -230)
    for j in range(6):
        for q in range(4):
            o = T.round_about(U, q * math.pi / 2)
            w.plate(c + o * 62 + U * (30 + 48 * j), o, np.cross(U, o), (45, 24, 100), (sweet, icing, bread)[j % 3])
    w.rod([c + U * (330 + 100 * t) + S * (70 * math.sin(5 * t) - 130 * t) + G * 120 * t for t in np.linspace(0, 1, 9)], 46, 26, 30, icing)
    # lollipops for trees, and firs behind them that have seen it all before
    w.part = "crumbs"
    for k in range(8):
        t = k / 7
        s, g = -130 + 330 * math.sin(3.1 * t) * t, 600 + 440 * t
        n = W.unit(U + T.round_about(U, k) * 0.4)
        w.plate(P(s, land(s, g) + 44, g), n, T.round_about(n, k), (44, 30, 50), bread)
    w.part = "ground"
    floor(w, icing, 520, 0.2)
    w.part = "lollies"
    for k, (a, r, H, R) in enumerate(((0.35, 900, 470, 130), (2.55, 900, 560, 150), (0.02, 990, 300, 95), (2.95, 980, 330, 100), (2.2, 1010, 250, 80), (0.75, 1010, 230, 76))):
        s, g = r * math.cos(a), r * math.sin(a)
        f = P(s, land(s, g), g)
        up = W.unit(U - P(s, 0, g) / 5000)
        n = W.unit(G + S * 0.4 * (-1) ** k)
        if not clear(f + up * H, 300):
            continue
        T.stem(w, [f + up * H * t for t in np.linspace(0, 1, 7)], lambda t: 15, 5, 52, bread, thick=11)
        c = f + up * (H + R)
        e, b = T.round_about(n, 0), None
        for i in range(int(math.tau * 2.6 * R * 0.5 / 26)):
            t = (i + 0.5) / int(math.tau * 2.6 * R * 0.5 / 26)
            h = T.round_about(n, math.tau * 2.6 * t ** 0.62)
            q = R * (0.10 + 0.90 * t ** 0.62)
            w.plate(c + h * q, n, np.cross(n, h), (R * 0.31, 34, 40), sweet if i % 6 < 3 else icing)
    w.part = "firs"
    for a, r, H, R in ((-0.55, 930, 900, 240), (-1.1, 960, 980, 250), (-1.65, 950, 900, 240), (-2.2, 960, 1000, 250), (-2.75, 930, 860, 230), (-0.15, 1010, 560, 170), (3.35, 1010, 540, 170)):
        s, g = r * math.cos(a), r * math.sin(a)
        f = P(s, land(s, g), g)
        if clear(f + U * H * 0.5, 330):
            fir(w, f, min(H, math.sqrt(1130 ** 2 - r * r) - land(s, g) - 20), R, icing, tiers=9, n=10, snow=bread)
    w.part = "birds"
    for k, (s, g) in enumerate(((60, 900), (190, 830), (-20, 1000))):
        bird(w, P(s + 70, land(s, g) + 74, g), W.unit(-S + G * (0.6 * k - 0.5) - U * 0.2), U, 140, sweet, icing, -0.7)
    w.part = "fence"
    for k in range(20):
        a = 0.62 + 1.95 * k / 19
        s, g = 830 * math.cos(a), 830 * math.sin(a)
        if abs(s + 60) < 190:
            continue
        f = P(s, land(s, g), g)
        w.plate(f + U * 70, W.unit(f - U * (f @ U)), U, (44, 24, 140), bread)
        T.turned(w, f + U * 142, U, lambda t: (30 * math.cos(t * 1.4), 44 * math.sin(t * 1.4)), 6, 2, sweet, thick=12)
    for d in T.spread(14, 239, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(-420, 160, 1040).tolist(), "target": P(0, 30, 0).tolist(), "fov": 112},
    "door": {"pos": P(-60, -330, 1010).tolist(), "target": P(-60, -60, 0).tolist(), "fov": 106},
    "roof": {"pos": P(780, 640, 520).tolist(), "target": P(0, 120, 0).tolist(), "fov": 108},
    "bite": {"pos": P(-1010, -60, 330).tolist(), "target": P(0, -40, 0).tolist(), "fov": 108},
}
PARTS = {"nucleus": "Teacups", "membrane": "Shallibemother", "cytoplasm": ("Bakery", "layers"), "sky": "Cupcakes"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ant", "Time"), ("Ant", "Charge"), ("Beetle", "Mass"), ("Butterfly", "Space"), ("Butterfly", "Charge"), ("Hornet", "Mass"))]
HIVES = []
