"""A pocket knife stood on its back in the moss with everything out, and the core in the middle of it.

It has a thing for getting stones out of the feet of horses. There has never been a horse.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

from cells.stavechurch import fir

KEY = "pocketknife"
SEED = 1901
NAME = "Something for Every Occasion"
DESCRIPTION = "He opened every one of them, to show how it was done, and then could not get any of them back in, and it would not go in the pocket like that. Fly in between the saw and the big blade, round the core, through the ring on the corkscrew, and out under the scissors. There is a tool here for whatever you need. It is the other one."
ORIGIN = {
    "maker": "a cutler, and then a committee",
    "today": "every plant in a cell has one form for each element",
    "needs": "a dead flora that folds, with one blade for each element, and opens the one that a pilot is carrying",
}
U = W.unit(np.array([0.04, 0.99, 0.11]))
G = W.unit(np.array([0.71, -0.1, 0.69]) - U * (np.array([0.71, -0.1, 0.69]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 860.0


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
    leaf_, scale, steel = W.TEAMS
    w.part = "handle"                                           # a long oval lying along S, open at the top
    HL, HB, HT, Y = 700, 205, 270, -665
    def side(x, u, z):
        return P(x, Y + u, z * (HB * math.sqrt(max(0.0, 1 - (max(0, abs(x) - 480) / 250) ** 2)) * 0.35 + HB * 0.65))
    n, m = 26, 5
    for z in (-1, 1):
        for i in range(n):
            for j in range(m):
                x, u = HL * (2 * (i + 0.5) / n - 1), HT * (j + 0.5) / m - HT / 2
                e = math.sqrt(max(0, 1 - (abs(x) / (HL + 25)) ** 6))
                if abs(u) > HT / 2 * e:
                    continue
                w.plate(side(x, u, z), W.unit(G * z + S * np.sign(x) * 0.5 * max(0, abs(x) - 480) / 220), S, (HT / m * 0.95, 15, 2 * HL / n * 0.95), scale)
    for k in range(4):                                          # the liners between the tools, and the pins
        g = -105 + 70 * k
        w.rod([P(x, Y + 122, g) for x in np.linspace(-640, 640, 24)], 30, 13, 53, steel)
        w.rod([P(x, Y - 140, g) for x in np.linspace(-640, 640, 24)], 24, 24, 53, steel)
    for x in (-560, 0, 560):
        for z in (-1, 1):
            T.turned(w, side(x, 0, z) + G * z * 9, G * z, lambda t: (32 * math.cos(1.4 * t), 16 * math.sin(1.4 * t)), 9, 3, steel, thick=14)
    c = side(-250, 6, 1) + G * 24                               # a badge, so that you know it is a good one
    for i in range(-2, 3):
        for j in range(-1, 2):
            w.plate(c + S * 27 * i + U * 27 * j, G, U, (25, 15, 25), steel if i == 0 or j == 0 else leaf_)

    def tool(root, d, L, wide, dom=steel, g=0.0, back=0.0, point=0.35, teeth=0, thick=12):
        """A flat blade: `wide` at the root, coming to a point over the last part, in rows of plates."""
        d = W.unit(d)
        x = W.unit(np.cross(G, d))
        k_ = max(4, int(L / 50))
        for i in range(k_):
            t = (i + 0.5) / k_
            h = wide * (1 if t < 1 - point else math.sqrt(max(0.02, 1 - ((t - 1 + point) / point) ** 2)))
            q = max(1, round(h / 40))
            for j in range(q):
                off = -wide / 2 + h * (j + 0.5) / q + back * t * t
                w.plate(root + d * L * t + x * off + G * g, G, d, (h / q * 0.94, thick, L / k_ * 0.95), dom)
            if teeth and t < 0.95:
                for z in (0, 1):
                    y = root + d * L * (t + (z - 0.5) * 0.5 / k_) + x * (-wide / 2 + h + back * t * t + 13) + G * g
                    w.plate(y, G, W.unit(x + d * 0.5), (11, thick, 27), dom)
        return root + d * L, d, x
    w.part = "blades"
    L_, R_ = P(-600, Y + 130, 0), P(600, Y + 130, 0)
    tool(L_, P(-0.06, 1, 0), 1360, 200, g=70, back=50, point=0.32)         # the big one
    nail, d = L_ + W.unit(P(-0.06, 1, 0)) * 860 + G * 86, W.unit(P(-0.06, 1, 0))
    w.rod([nail + d * v for v in (-50, 0, 50)], 14, 12, 48, leaf_)
    tool(R_, P(0.08, 1, 0), 1290, 160, g=70, point=0.08, teeth=1)          # the saw
    tool(L_, P(-0.36, 0.93, 0), 1010, 150, g=0, back=-20, point=0.40)      # the small one
    tool(R_, P(0.36, 0.93, 0), 960, 130, g=0, point=0.05)                 # a file
    for k in range(17):
        w.plate(R_ + W.unit(P(0.36, 0.93, 0)) * (110 + 50 * k) + G * 19, G, W.unit(P(1, 0.1, 0)), (13, 12, 104), leaf_)
    tool(L_, P(-0.80, 0.60, 0), 560, 110, g=-60, point=0.5)               # one that nobody has a name for
    a, d, x = tool(R_, P(0.80, 0.60, 0), 430, 92, g=-60, point=0.02)        # a tin opener
    w.rod([a + x * 52 * math.cos(v) + d * (16 + 52 * math.sin(v)) for v in np.linspace(-0.3, 3.4, 8)], 22, 14, 24, steel)
    w.part = "scissors"
    for z in (-1, 1):
        root = P(330, Y + 140, -90)
        dd = W.unit(P(0.18 + 0.13 * z, 1, -0.62))
        k_ = 19
        for i in range(k_):
            t = (i + 0.5) / k_
            p = root + dd * 1000 * t + G * 12 * z
            if np.linalg.norm(p) > 440:
                w.plate(p, np.cross(dd, S), dd, (96 * (1 - 0.65 * t), 13, 1000 / k_ * 0.95), steel)
    T.turned(w, P(330, Y + 110, -70) + W.unit(P(0.18, 1, -0.62)) * 230, W.unit(np.cross(P(0.18, 1, -0.62), S)), lambda t: (24, 40 * t - 20), 8, 1, leaf_, thick=13)
    w.part = "screw"                                            # out of the back, towards you, with a cork still on it
    root, d = P(-60, Y - 30, 190), W.unit(P(-0.16, 0.10, 1))
    x, y = W.tangent_pair(d)
    f = lambda t: root + d * (40 + 520 * t) + (x * math.cos(math.tau * 4.5 * t) + y * math.sin(math.tau * 4.5 * t)) * 46 * min(1, 6 * t, 9 * (1 - t) + 0.1)
    w.rod([f(t) for t in np.linspace(0, 1, 80)], 21, 21, 23, steel)
    T.turned(w, root + d * 330, d, lambda t: (92 - 8 * t, 170 * t), 16, 4, leaf_, thick=13)
    w.part = "small"                                            # toothpick, tweezers, a file, and the one for horses
    tool(P(-330, Y + 140, -100), P(-0.24, 0.92, -0.66), 1000, 96, g=0, point=0.5)
    a, d, x = tool(P(40, Y + 112, -110), P(0.02, 0.62, -0.86), 560, 84, g=0, point=0.1)
    for k in range(8):
        w.plate(P(40, Y + 112, -110) + W.unit(P(0.02, 0.62, -0.86)) * (90 + 55 * k) + W.unit(np.cross(S, P(0.02, 0.62, -0.86))) * -17, W.unit(np.cross(S, P(0.02, 0.62, -0.86))), S, (13, 12, 74), leaf_)
    hook = [P(-120, Y + 90, 130), P(-250, Y + 240, 420), P(-330, Y + 420, 620), P(-300, Y + 560, 690), P(-190, Y + 600, 680), P(-140, Y + 520, 660)]
    w.rod(W.resample(hook, 38), 34, 18, 35, steel, taper=lambda t: 1.2 - 0.7 * t)
    w.part = "ring"
    c = P(HL + 66, Y + 20, 0)
    w.ring(c, W.unit(G + S * 0.3), 66, 22, 22, 15, steel)
    line = [c + S * 60 + P(40 * t, -90 * t + 50 * math.sin(3 * t), 300 * t - 90 * math.sin(4 * t)) for t in np.linspace(0, 1, 11)]
    w.rod([p for p in line if np.linalg.norm(p) < 1140], 17, 17, 32, scale)
    w.part = "wood"
    for q in range(17):
        a = math.tau * q / 17 + 0.12 * math.sin(3 * q)
        foot = P(1005 * math.cos(a), 0, 1005 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 430) for v in (0, 250, 500)) and abs(foot @ G) > 330:
            fir(w, foot, 560 + 130 * math.sin(2 * q), 135, leaf_, 7, 9, None)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(26):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and abs(g) > 380:
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(120, 210, 1100).tolist(), "target": P(0, -20, 0).tolist(), "fov": 116},
    "blades": {"pos": P(-880, 300, 660).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
    "saw": {"pos": P(960, 160, 560).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
    "behind": {"pos": P(-240, 520, -970).tolist(), "target": P(0, -40, 0).tolist(), "fov": 112},
}
PARTS = {"nucleus": "Hummingtop", "membrane": "Lostproperty", "cytoplasm": ("Reared", "layers"), "sky": "Tipis"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Ant", "Charge"), ("Gecko", "Time"))]
HIVES = []
