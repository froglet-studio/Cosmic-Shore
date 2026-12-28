"""The flower of a cannonball tree, six fat petals and a fringed hood curled right over them like a breaking wave, with the core underneath.

It has two sets of everything. One is for the bee. The other is so that the bee does not find out.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "cannonballflower"
SEED = 2767
NAME = "Mind Your Head, Miss"
DESCRIPTION = "There are two things to know about this tree and they are on two different signs. The first sign says that it has the finest flowers in the garden, and they come straight out of the trunk, and each one is a wave that has been stopped just before it breaks, and you may smell them. The second sign is a good deal nearer the ground. It has been knocked over. It says that the fruit is the size of a cannon ball, and the weight of one, and comes down when it likes. Fly in at the side, under the curl of the hood, through the fringe, round the core, and do not hang about beneath the round ones."
ORIGIN = {
    "maker": "a tree that keeps its flowers on its trunk, and one very large bee",
    "today": "a flora's flower and its fruit are both safe to fly under",
    "needs": "a flora that draws a pilot in close with its flower and then drops something heavy from further up",
}
U = W.unit(np.array([0.02, 0.99, 0.05]))
G = W.unit(np.array([-0.7, 0.03, 0.71]) - U * (np.array([-0.7, 0.03, 0.71]) @ U))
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


FA = W.unit(S * 0.80 + U * 0.46 + G * 0.38)                     # the way that the bowl looks
FY = W.unit(U - FA * (U @ FA))
FX = np.cross(FY, FA)


def bloom(w, c, k, fa, fx, fy, pet, fringe, green, big=True):
    ok = (lambda p: 440 < np.linalg.norm(p) < 1112) if big else (lambda p: 560 < np.linalg.norm(p) < 1112)
    part = w.part
    def lay(f, nv, nt, team, th=8, v0=-1.0, t0=0.0):
        T.sheet(w, f, np.linspace(v0, 1, nv), np.linspace(t0, 1, nt), team, thick=th if big else 11,
                skip=lambda i, j: not ok(f(v0 + (1 - v0) * (i + 0.5) / (nv - 1), t0 + (1 - t0) * (j + 0.5) / (nt - 1))) or not clear(f(0, t0 + (1 - t0) * (j + 0.5) / (nt - 1)), 170))
    w.part = part + " petals"
    for q in range(6):
        a = math.tau * q / 6 + math.pi / 6
        o = fx * math.cos(a) + fy * math.sin(a)
        s = np.cross(fa, o)
        def f(v, t, o=o, s=s, q=q):                             # fat, and cupped, and a little too big for the plate
            b = 2.72 - 1.40 * t
            r = (660 + 300 * t ** 1.5) * (1 + 0.05 * (q % 2))
            g = 0.62 * math.sin(math.pi * (0.16 + 0.74 * t)) ** 0.65 * v
            return c + (fa * (math.cos(b) * r + 60 * v * v * t) + (o * math.cos(g) + s * math.sin(g)) * math.sin(b) * r) * k
        lay(f, 11 if big else 4, 13 if big else 5, pet)
    # the hood: out of the foot of the bowl, up the front, and over
    def mid(t):
        b = math.radians(-128 + 236 * t)
        r = 830 - 90 * t
        return c + (fa * math.cos(b) + fy * math.sin(b)) * r * k
    def tang(t):
        return W.unit(mid(min(1, t + 0.02)) - mid(max(0, t - 0.02)))
    def hood(v, t):
        wd = (150 + 190 * t ** 0.8) * (1 if t < 0.86 else math.cos((t - 0.86) / 0.14 * 1.1) ** 0.6)
        n = np.cross(fx, tang(t))
        n = n if n @ (c - mid(t)) > 0 else -n
        return mid(t) + (fx * wd * v + n * (46 + 60 * t) * v * v) * k
    w.part = part + " hood"
    lay(hood, 11 if big else 4, 25 if big else 8, pet, 9)
    if big:
        w.part = part + " ribs"
        for v in (-0.6, 0.0, 0.6):
            pts = []
            for t in np.linspace(0.04, 0.95, 26):
                p = hood(v, t)
                pts.append(p + W.unit(p - c) * 34)
            pts = [p for p in W.resample(pts, 40) if ok(p) and clear(p, 180)]
            if len(pts) > 2:
                w.rod(pts, 18, 14, 39, green)
        w.part = part + " fringe"                               # hung inside the hood, all of it pointing at you
        for r in range(12):
            t = 0.44 + 0.55 * r / 11
            for i in range(7):
                v = -0.86 + 1.72 * i / 6
                p = hood(v, t)
                n = W.unit(c - p)
                L = 150 + 60 * ((0.618 * (7 * r + i)) % 1)
                q = p + n * 26
                e = p + n * L + tang(t) * 30
                if ok(e) and np.linalg.norm(e) > 470 and clear(q, 190):
                    w.rod([q, q + (e - q) * 0.5, e], 15, 13, np.linalg.norm(e - q) * 0.48, fringe)
                    w.plate(e + n * 16, n, fx, (30, 20, 30), fringe)
        w.part = part + " ring"                                 # and the other set, short, in the bowl
        for r, (b, m, L) in enumerate(((2.02, 30, 70), (2.22, 26, 80), (2.44, 20, 90))):
            for q in range(m):
                a = math.tau * (q + 0.5 * (r % 2)) / m
                o = fa * math.cos(b) + (fx * math.cos(a) + fy * math.sin(a)) * math.sin(b)
                p = c + o * 640 * k
                w.rod([p, p - o * L * 0.5, p - o * L], 16, 14, L * 0.48, fringe)
                w.plate(p - o * (L + 16), o, fx, (28, 18, 28), fringe)
    w.part = part


def build(w):
    leaf_, fringe, pet = W.TEAMS
    w.part = "great"
    bloom(w, U * 0, 1.0, FA, FX, FY, pet, fringe, leaf_)
    w.part = "trunk"                                            # they come straight out of it
    a = P(-560, land(-560, -520), -520)
    line = [p for p in W.resample([a, P(-600, -200, -640), P(-560, 260, -680), P(-430, 760, -560)], 34) if 600 < np.linalg.norm(p) < 1096]
    T.stem(w, line, lambda t: 120 - 40 * t, 11, 33, leaf_, thick=14)
    w.part = "stalk"
    b = -FA * 720
    pts = [p for p in W.resample([b, b - FA * 90 - G * 60, P(-590, 20, -640)], 30) if np.linalg.norm(p) < 1100]
    w.rod(pts, 52, 46, 29, leaf_)
    w.part = "ropes"                                            # the flowers and the balls hang on the same ones
    for q, (s, u, g) in enumerate(((-820, 160, 120), (-300, 700, -640), (80, 860, -420), (420, 780, -400), (-860, 420, -120))):
        base = P(-560, 260, -680)
        e = P(s, u, g)
        pts = [p for p in W.resample([base, (base + e) / 2 + U * 170, e], 36) if 560 < np.linalg.norm(p) < 1104 and clear(p, 170)]
        if len(pts) > 1:
            w.rod(pts, 17, 16, 35, leaf_)
    w.part = "balls"
    for q, (s, u, g, r) in enumerate(((-820, 60, 120, 92), (-330, 590, -650, 96), (90, 800, -470, 90), (430, 690, -450, 98), (-850, 340, -130, 84), (760, 420, -300, 92), (820, -60, -330, 88))):
        c = P(s, u, g)
        if clear(c, 290) and 640 < np.linalg.norm(c) < 1010:
            T.turned(w, c + U * r, U, lambda t, r=r: (r * math.sin(math.pi * (0.03 + 0.94 * t)), -2 * r * t), 11, 8, fringe, thick=13)
            w.rod([c + U * (r + 10), c + U * (r + 40)], 15, 15, 32, leaf_)
    w.part = "landed"                                           # and here is the other sign
    for q, (s, g, r) in enumerate(((520, 560, 92), (-420, 640, 88), (760, 120, 90), (120, 770, 84))):
        c = P(s, land(s, g) + r * 0.6, g)
        if clear(c, 280):
            T.turned(w, c + U * r, W.unit(U + 0.4 * S * math.sin(q)), lambda t, r=r: (r * math.sin(math.pi * (0.03 + 0.94 * t)), -2 * r * t), 11, 8, fringe, thick=13)
    s, g = 330, 640
    c = P(s, land(s, g) + 60, g)
    if clear(c, 260):
        n = W.unit(G + 0.5 * U + 0.3 * S)
        w.plate(c, n, W.unit(S - n * (S @ n) + 0.3 * U), (74, 13, 120), leaf_)
        w.rod([c - U * 20 - G * 30, c - U * 40 - G * 110], 16, 16, 80, leaf_)
    w.part = "small ones"
    for q, (s, u, g) in enumerate(((-760, 560, -330), (640, 640, -250), (-900, -80, -160), (880, 240, -120))):
        c = P(s, u, g)
        if not clear(c, 300) or not 720 < np.linalg.norm(c) < 960:
            continue
        fa = W.unit(P(0, 0, 900) - c * 0.7)
        fy = W.unit(U - fa * (U @ fa))
        bloom(w, c, 0.15, fa, np.cross(fy, fa), fy, pet, fringe, leaf_, big=False)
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
    "whole": {"pos": P(-120, 230, 1110).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(1010, 480, 260).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "front": {"pos": P(740, 120, 860).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(330, -420, 980).tolist(), "target": P(0, 30, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Allthetens", "membrane": "Blossom", "cytoplasm": ("Bulbfield", "layers"), "sky": "Andhowdidthatmakeyoufeel"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hornet", "Mass"), ("Wisp", "Charge"), ("Butterfly", "Time"), ("TreeFrog", "Mass"), ("Butterfly", "Space"), ("Beetle", "Mass"))]
HIVES = []
