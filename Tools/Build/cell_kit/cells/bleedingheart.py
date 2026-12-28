"""One flower of a bleeding heart, hung over a wood, with the core where a heart would have it.

It is a whole row of hearts on one stalk, and it has never been embarrassed.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "bleedingheart"
SEED = 2269
NAME = "On Its Sleeve"
DESCRIPTION = "Some plants are careful. This one hangs its heart out over the path, where anybody can see it, and then hangs out another, and another, all the way along to the end where they are still quite small. Fly in at the front, round the core, up under the two shoulders where it is warm, and out at the bottom past the little white drop. If you turn one over and open it there is a lady in a bath. That is another story, and she would rather you knocked."
ORIGIN = {
    "maker": "a shady corner, in May",
    "today": "flowers in a cell are open or they are shut",
    "needs": "a flora that hangs a row of flowers from one stalk, the oldest and largest nearest to the root",
}
U = W.unit(np.array([-0.04, 0.99, 0.05]))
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



HT = [0, 0.13, 0.32, 0.58, 1.0, 1.5, 2.1, 2.6, 2.95, math.pi]
HR = [500, 610, 745, 815, 790, 700, 630, 640, 690, 740]


def heart(w, c, k, x, y, z, skin_, white, na=26, nv=16, front=0.72, back=-1.25, thick=11):
    """A hanging heart: k its size, x across it, y up, z out of its face. Two petals, left and right."""
    part = w.part
    w.part = part + " petals"
    for m in (-1, 1):
        def f(th, v):
            r = np.interp(th, HT, HR)
            pinch = 1 - 0.35 * (th / math.pi) ** 4
            return c + ((x * m * math.sin(th) + y * math.cos(th)) * r * math.cos(v) + z * 570 * pinch * math.sin(v)) * k
        T.sheet(w, f, np.linspace(0.02, 3.05, na), np.linspace(back, front, nv), skin_, thick=thick)
        if k > 0.5:                                             # a pale lining, for the big one
            T.sheet(w, lambda th, v: c + (f(th, v) - c) * 0.925, np.linspace(0.05, 2.9, na - 4), np.linspace(back + 0.1, front - 0.06, nv - 3), white, thick=12)
        def tip(u, t):                                          # and a little kick at the bottom
            return c + (x * m * (60 + 40 * t + 150 * t * t) + y * (-690 - 140 * t + 120 * t * t) + z * u * 84 * (1 - 0.7 * t)) * k
        T.sheet(w, tip, np.linspace(-1, 1, max(3, nv // 3)), np.linspace(0, 1, max(4, na // 4)), skin_, thick=thick)
    w.part = part + " drop"
    pr = lambda t: (np.interp(t, [0, 0.2, 0.55, 0.8, 1], [30, 54, 76, 60, 12]) * k * 1.1, 330 * t * k)
    T.turned(w, c - y * 660 * k, -y, pr, max(7, int(14 * k ** 0.4)), max(4, int(9 * k ** 0.4)), white, thick=thick)
    w.part = part


def build(w):
    leaf_, white, skin_ = W.TEAMS
    w.part = "heart"
    heart(w, U * 0, 1.0, S, U, G, skin_, white, na=40, nv=26)
    w.part = "rim"                                              # pale lips where it opens
    for m in (-1, 1):
        pts = []
        for th in np.linspace(0.06, 3.0, 40):
            r = np.interp(th, HT, HR)
            pts.append((S * m * math.sin(th) + U * math.cos(th)) * r * math.cos(0.76) + G * 570 * (1 - 0.35 * (th / math.pi) ** 4) * math.sin(0.76))
        w.rod(list(W.resample(pts, 38)), 34, 26, 37, white)
    w.part = "stalk"
    arch = [P(-880, -520, -330), P(-900, 60, -420), P(-690, 620, -400), P(-300, 900, -230), P(0, 960, -60), P(380, 880, -130), P(690, 690, -260), P(890, 430, -330)]
    line = [p for p in W.resample(arch, 40) if np.linalg.norm(p) < 1115]
    T.stem(w, line, lambda t: 40 - 22 * t, 8, 40, leaf_, thick=12)
    w.rod([U * v for v in np.arange(540, 950, 36)], 24, 22, 35, leaf_)
    w.part = "row"                                              # each one a bit younger than the last
    for q, (t, k) in enumerate(((0.60, 0.235), (0.71, 0.20), (0.81, 0.165), (0.90, 0.13), (0.985, 0.095), (0.37, 0.235))):
        p = line[int(t * (len(line) - 1))]
        c = p - U * (130 + 640 * k)
        if np.linalg.norm(c) < 640:
            c = c - G * 180
        yaw = 0.35 * math.sin(2 * q)
        x = W.unit(S * math.cos(yaw) + G * math.sin(yaw))
        heart(w, c, k, x, U, W.unit(np.cross(x, U)), skin_, white, na=13, nv=9, front=1.35, back=-1.35, thick=11)
        w.rod([p - U * 12, (p + c + U * 500 * k) / 2, c + U * 520 * k], 16, 14, 30, leaf_)
    w.part = "leaves"                                           # cut like a fern's, and very fresh
    for q in range(16):
        a = 2.39996 * q + 0.4
        r = 560 + 330 * ((q * 0.618) % 1)
        s, g = r * math.cos(a), r * math.sin(a)
        c = P(s, land(s, g) + 60 + 170 * ((q * 0.37) % 1), g)
        if not 620 < np.linalg.norm(c) < 1040 or not clear(c, 330):
            continue
        d = W.unit(P(math.cos(a), 0.55, math.sin(a)))
        side = W.unit(np.cross(U, d))
        nn = W.unit(np.cross(d, side))
        for b, L in ((0, 250), (0.75, 190), (-0.75, 190), (1.35, 130), (-1.35, 130)):
            T.leaf(w, c, W.unit(d * math.cos(b) + side * math.sin(b)), nn if nn @ U > 0 else -nn, L, 84, leaf_, fold=0.2, thick=11)
    w.part = "drops"
    for q in range(5):                                          # some have let go already
        s, g = -300 + 150 * q, 470 + 90 * math.sin(3 * q)
        c = P(s, land(s, g) + 54, g)
        x = W.unit(S * math.cos(q) + G * math.sin(q))
        heart(w, c, 0.10, x, W.unit(np.cross(U, x) + 0.3 * U), W.unit(U - 0.2 * np.cross(U, x)), skin_, white, na=10, nv=6, front=1.35, back=-0.2, thick=10)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 860 or foot @ G > 340):
            tree(w, foot, 980, 48, white, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 860 or p @ G > 340):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(150, 60, 1120).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(860, -160, 700).tolist(), "target": P(0, 20, 0).tolist(), "fov": 118},
    "below": {"pos": P(-430, -560, 860).tolist(), "target": P(0, 20, 0).tolist(), "fov": 118},
    "above": {"pos": P(330, 760, 760).tolist(), "target": P(0, 20, 0).tolist(), "fov": 116},
}
PARTS = {"nucleus": "Pomegranate", "membrane": "Bodyworks", "cytoplasm": ("Bloodstream", "layers"), "sky": "Donotlookround"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Hummingbird", "Time"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Hornet", "Charge"))]
HIVES = []
