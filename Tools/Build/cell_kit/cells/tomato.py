"""Half a tomato, five wet chambers full of hanging seeds between thick walls, with the core for the middle of the star.

Strictly speaking it is a fruit. It would like to speak strictly.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "tomato"
SEED = 2801
NAME = "Strictly Speaking"
DESCRIPTION = "Strictly speaking it is a fruit. It will tell you so. It has told the lettuce, and it has told the cucumber, who is also a fruit and has the manners not to go on about it, and it has been to court. The judge said that it was a vegetable. The judge said that nobody has ever had it with custard. It has taken this very well. It is sitting here cut in half on the board, in the salad, being right. Fly in at any one of the five wet rooms, in between the seeds that hang there, through the wall into the next, and round the core."
ORIGIN = {
    "maker": "a sunny wall, a bread knife, and a court of law",
    "today": "a prism hangs still in empty space until someone takes it",
    "needs": "a flora fruit with chambers of thick clear jelly, where a pilot goes slowly and the seeds are pushed aside and drift back",
}
U = W.unit(np.array([-0.03, 0.99, 0.05]))
G = W.unit(np.array([-0.72, 0.05, -0.69]) - U * (np.array([-0.72, 0.05, -0.69]) @ U))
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


N0 = W.unit(G * 0.96 + U * 0.22 - S * 0.17)
N1 = W.unit(U - N0 * (U @ N0))
N2 = np.cross(N1, N0)
ROOMS = 5


def half(w, c, k, n, x, y, skin, seed, green, big=True):
    ok = (lambda p: 442 < np.linalg.norm(p) < 1112) if big else (lambda p: 545 < np.linalg.norm(p) < 1112)
    d = lambda a: x * math.cos(a) + y * math.sin(a)
    rim = lambda a: 960 * (1 + 0.035 * math.cos(ROOMS * a) + 0.015 * math.sin(3 * a))
    part = w.part
    na, nb = (40, 12) if big else (12, 5)
    AA = np.linspace(0, math.tau, na); TT = np.linspace(0, 1, nb)
    bowl = lambda a, t, s=1.0: c + (d(a) * rim(a) * s * max(0.02, math.cos(1.50 * t)) ** 0.66 - n * 780 * s * math.sin(1.50 * t)) * k
    w.part = part + " skin"
    T.sheet(w, bowl, AA, TT, skin, thick=10 if big else 9, skip=lambda i, j: not ok(bowl(AA[i], (TT[j] + TT[j + 1]) / 2)) or not clear(bowl(AA[i], (TT[j] + TT[j + 1]) / 2), 160))
    # the cut face of the outside wall
    w.part = part + " wall"
    m = 60 if big else 14
    for r in ((925, 865, 805) if big else (840,)):
        for q in range(m):
            a = math.tau * q / m
            p = c + d(a) * r * rim(a) / 960 * k
            if ok(p) and clear(p, 160):
                w.plate(p, n, d(a), (math.tau * r / m * 0.88 * k, 12 if big else 11, (52 if big else 170) * k), skin)
    w.part = part + " partitions"                               # thick at the wall, thin in the middle, and as deep as the room
    for q in range(ROOMS):
        a = math.tau * (q + 0.5) / ROOMS
        if big:
            for z in (-1, 1):
                sd = np.cross(n, d(a)) * z
                g = lambda u, h, sd=sd, a=a: c + d(a) * (470 + 330 * u) + sd * (26 + 34 * (2 * u - 1) ** 2) - n * (560 * h * (1 - 0.35 * u))
                UU = np.linspace(0, 1, 6); HH = np.linspace(0, 1, 8)
                T.sheet(w, g, UU, HH, skin, thick=8, skip=lambda i, j, g=g: not ok(g((UU[i] + UU[i + 1]) / 2, (HH[j] + HH[j + 1]) / 2)) or not clear(g(UU[i], HH[j]), 160))
            for r in np.linspace(490, 770, 6):
                p = c + d(a) * r + n * 14
                w.plate(p, n, d(a), (56 + 60 * ((r - 630) / 140) ** 2 * 0.6, 11, 48), skin)
        else:
            p = c + d(a) * 560 * k
            w.plate(p, n, d(a), (max(12, 110 * k), 11, 380 * k), skin)
    w.part = part + " seeds"                                    # each one in its own small cloud
    if big:
        for q in range(ROOMS):
            a0 = math.tau * q / ROOMS
            for i in range(26):
                u = (i + 0.5) / 26
                a = a0 + 0.42 * math.sin(2.39996 * i * 1.7)
                r = 545 + 220 * ((i * 0.618) % 1)
                h = 40 + 430 * ((i * 0.382 + 0.13 * q) % 1)
                p = c + d(a) * r - n * h
                if np.linalg.norm(p) < 480 or not clear(p, 180):
                    continue
                o = W.unit(d(a) + 0.5 * n * math.sin(i) + 0.4 * np.cross(n, d(a)) * math.cos(2 * i))
                w.rod([p - o * 27, p, p + o * 27], 32, 16, 26, seed, taper=lambda t: 0.45 + 0.75 * math.sin(math.pi * (0.2 + 0.7 * t)))
                e = p - o * 40
                b = c + d(a0) * 480 - n * h
                if i % 2 == 0 and np.linalg.norm(b) > 446:      # and on its own string
                    st = [x for x in W.resample([e, (e + b) / 2 - U * 14, b], 34) if np.linalg.norm(x) > 450]
                    if len(st) > 1:
                        w.rod(st, 9, 9, 33, seed)
    else:
        for q in range(ROOMS):
            a = math.tau * q / ROOMS
            for z in (-0.25, 0.25):
                w.plate(c + (d(a + z) * 560 + n * 0) * k, n, d(a), (15, 12, 24), seed)
    w.part = part


def build(w):
    leaf_, seed, skin = W.TEAMS
    w.part = "great"
    half(w, U * 0, 1.0, N0, N1, N2, skin, seed, leaf_)
    w.part = "star"                                             # the hat it came in, still on, round the back
    b = -N0 * 850
    for q in range(6):
        a = math.tau * q / 6
        o = W.unit(N1 * math.cos(a) + N2 * math.sin(a))
        pts = [b + o * 20, b + o * 150 - N0 * 30, b + o * 270 + N0 * 10, b + o * 350 - N0 * 70]
        pts = [p for p in W.resample(pts, 32) if np.linalg.norm(p) < 1108 and clear(p, 170)]
        if len(pts) > 1:
            w.rod(pts, 58, 14, 31, leaf_, normal=N0, taper=lambda t: 1 - 0.75 * t)
    pts = [p for p in W.resample([b, b - N0 * 120 + U * 20, b - N0 * 200 + U * 110], 30) if np.linalg.norm(p) < 1108]
    if len(pts) > 1:
        w.rod(pts, 44, 40, 29, leaf_)
    w.part = "truss"                                            # the rest of the family, who agree with it
    pts = [P(-930, 200, -400), P(-620, 700, -460), P(-60, 980, -330), P(540, 830, -400), P(920, 330, -410)]
    line = [p for p in W.resample(pts, 38) if 640 < np.linalg.norm(p) < 1098]
    T.stem(w, line, lambda t: 34, 6, 37, leaf_, thick=12)
    for q in range(9):
        c = line[int((0.06 + 0.11 * q) * (len(line) - 1))]
        r = 74 + 16 * ((q * 0.618) % 1)
        o = c + G * 40 * (-1) ** q - U * (r + 74)
        if not clear(o, 280) or np.linalg.norm(o) < 640:
            continue
        w.rod([c - U * 20, c - U * 66], 14, 14, 44, leaf_)
        T.turned(w, o + U * r, U, lambda t, r=r: (r * 1.12 * math.sin(math.pi * (0.05 + 0.90 * t)), -1.75 * r * t), 11, 8, skin, thick=12)
        for m in range(5):
            a = math.tau * m / 5
            e = W.unit(S * math.cos(a) + G * math.sin(a) + 0.12 * U)
            w.rod([o + U * (r + 16) + e * 14, o + U * (r + 22) + e * 56], 18, 11, 40, leaf_)
    for q in range(10):
        c = line[int((0.10 + 0.09 * q) * (len(line) - 1))]
        o = W.unit(U * 0.6 + S * 0.7 * math.sin(2 * q) - G * 0.5)
        if clear(c + o * 150, 230) and np.linalg.norm(c + o * 190) < 1108:
            T.leaf(w, c + o * 40, o, W.unit(U + 0.2 * G), 160, 70, leaf_, fold=0.14, thick=11)
    w.part = "board"                                            # and the salad
    for q, (s, g) in enumerate(((-540, 540), (570, 530), (-760, 60), (780, 40), (430, -660), (-420, -660))):
        c = P(s, land(s, g) + 104, g)
        if not clear(c, 290):
            continue
        n = W.unit(U * 0.8 + G * 0.45 + 0.4 * S * math.sin(2 * q))
        x = T.round_about(n, q)
        half(w, c, 0.13, n, x, np.cross(n, x), skin, seed, leaf_, big=False)
    w.part = "lettuce"                                          # has heard about it
    for q in range(12):
        a = 2.39996 * q
        r = 300 + 330 * math.sqrt((q + 0.5) / 12)
        s, g = r * math.cos(a), r * math.sin(a)
        c = P(s, land(s, g) + 30, g)
        if clear(c, 240):
            fr = lambda v, t: c + S * 90 * v + G * 90 * (2 * t - 1) + U * (26 * math.sin(5 * v + 4 * t + q) + 34 * (v * v + (2 * t - 1) ** 2))
            T.sheet(w, fr, np.linspace(-1, 1, 5), np.linspace(0, 1, 5), leaf_, thick=11)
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

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(-150, 280, 1100).tolist(), "target": P(0, 10, 0).tolist(), "fov": 122},
    "side": {"pos": P(1000, 220, 520).tolist(), "target": P(0, 10, 0).tolist(), "fov": 120},
    "above": {"pos": P(-420, 880, 590).tolist(), "target": P(0, 10, 0).tolist(), "fov": 120},
    "low": {"pos": P(430, -360, 980).tolist(), "target": P(0, 30, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Probablysour", "membrane": "Flames", "cytoplasm": ("Slicing", "layers"), "sky": "Glasshouse"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gecko", "Mass"), ("Wisp", "Charge"), ("Butterfly", "Time"), ("Ant", "Mass"), ("Butterfly", "Space"), ("Beetle", "Mass"))]
HIVES = []
