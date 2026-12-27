"""A bell pepper with one side cut out, a great empty hall with pale ribs up its walls and a chandelier of seeds, and the core in the middle of the air.

There is a great deal of room in there. Nobody has ever said what for.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "bellpepper"
SEED = 2797
NAME = "Mostly Room"
DESCRIPTION = "It is a very handsome building. It has a polished front and a green front door with a brass sort of handle on the top. You would think that there was a family in it at least, and perhaps a piano. And then you get in and there is just the one enormous room, with nice white pillars, and a chandelier, and nobody. Knock on the wall. It goes on ringing for some time. There was a smaller one inside it once, sitting in a corner. It was doing exactly the same thing. Fly in where the side has been cut, up between the ribs, round the core, and under the chandelier."
ORIGIN = {
    "maker": "a warm greenhouse, and an architect who never got round to the furniture",
    "today": "the inside of a living flora is solid, or it is not there",
    "needs": "a flora fruit with a sealed hollow in it, where the air is different, which a pilot has to break the wall to find",
}
U = W.unit(np.array([0.03, 0.99, 0.04]))
G = W.unit(np.array([0.69, 0.02, -0.72]) - U * (np.array([0.69, 0.02, -0.72]) @ U))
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


UP = W.unit(U * 0.985 + S * 0.17)
P1 = W.unit(np.cross(UP, S)); P1 = P1 if P1 @ G > 0 else -P1
P2 = np.cross(P1, UP)


def lobe(a):                                                    # four shoulders
    return 1 - 0.17 * (1 - abs(math.sin(2 * a)) ** 0.7)


def wall(c, k, up, x, y, a, t, s=1.0):
    """From the dimple at the top, over the shoulder, down the side, and in to four feet."""
    if t < 0.16:
        u = t / 0.16
        r, h = 210 + 430 * math.sin(math.pi / 2 * u), 610 + 170 * math.sin(math.pi * 0.62 * u)
    else:
        u = (t - 0.16) / 0.84
        r = 640 + 90 * math.sin(math.pi * min(1, u * 1.7)) if u < 0.55 else 640 + 90 * math.sin(math.pi * 0.935) - 560 * ((u - 0.55) / 0.45) ** 1.9
        h = 768 - 1560 * u - 90 * max(0, u - 0.8) * abs(math.sin(2 * a))
    L = lobe(a)
    return c + ((x * math.cos(a) + y * math.sin(a)) * r * L * s + up * h * (s if s < 1 else 1)) * k


def build(w):
    leaf_, pale, skin = W.TEAMS
    ok = lambda p: 440 < np.linalg.norm(p) < 1112
    front = 0.0                                                 # P1 looks at the pilot
    off = lambda a: abs((a + math.pi) % math.tau - math.pi)
    gone = lambda a, t: 0.24 + 0.03 * math.sin(7 * a) < t < 0.80 + 0.03 * math.cos(5 * a) and off(a) < 0.80
    f = lambda a, t: wall(U * 0, 1.0, UP, P1, P2, a, t)
    w.part = "skin"
    AA = np.linspace(0, math.tau, 41); TT = np.linspace(0, 1, 28)
    m2 = lambda A, i: (A[i] + A[i + 1]) / 2
    T.sheet(w, f, AA, TT, skin, thick=9, skip=lambda i, j: not ok(f(m2(AA, i), m2(TT, j))) or gone(m2(AA, i), m2(TT, j)) or not clear(f(m2(AA, i), m2(TT, j)), 160))
    w.part = "lining"
    BB = np.linspace(0, math.tau, 33); ZZ = np.linspace(0.17, 0.97, 18)
    g = lambda a, t: wall(U * 0, 1.0, UP, P1, P2, a, t, 0.90)
    T.sheet(w, g, BB, ZZ, skin, thick=9, skip=lambda i, j: not ok(g(m2(BB, i), m2(ZZ, j))) or gone(m2(BB, i), m2(ZZ, j)))
    w.part = "cut edge"
    e = []
    for i in range(60):
        th = math.tau * i / 59
        a, t = 0.80 * math.sin(th), 0.52 + 0.28 * math.cos(th)
        e.append(wall(U * 0, 1.0, UP, P1, P2, a, t, 0.955))
    e = [p for p in W.resample(e, 44) if ok(p) and clear(p, 170)]
    w.rod(e, 40, 20, 43, pale)
    w.part = "ribs"                                             # nice white pillars
    for q in range(4):
        a = math.pi / 2 * q + 0.0
        if off(a) < 0.9:
            a = 0.86 if q == 0 else a
        for r in range(17):
            t0, t1 = 0.20 + 0.74 * r / 17, 0.20 + 0.74 * (r + 1) / 17
            p0, p1 = wall(U * 0, 1.0, UP, P1, P2, a, t0, 0.80), wall(U * 0, 1.0, UP, P1, P2, a, t1, 0.80)
            c = (p0 + p1) / 2
            if ok(c) and np.linalg.norm(c) > 470 and clear(c, 180):
                o = W.unit(c - UP * (c @ UP))
                w.plate(c, np.cross(o, W.unit(p1 - p0)), W.unit(p1 - p0), (84, 14, np.linalg.norm(p1 - p0) * 0.94), pale)
    w.part = "chandelier"                                       # all the seeds there are, up in the roof
    for q in range(120):
        u = (q + 0.5) / 120
        a = 2.39996 * q
        b = math.acos(1 - 1.05 * u)
        o = UP * -math.cos(b) + (P1 * math.cos(a) + P2 * math.sin(a)) * math.sin(b)
        p = UP * 690 + o * np.array([1, 1, 1]) * 175
        if np.linalg.norm(p) > 470 and clear(p, 180):
            w.plate(p, o, T.round_about(o, q), (40, 13, 46), pale)
            if q % 3 == 0:
                w.rod([p - o * 26, p - o * 60, p - o * 96], 9, 9, 33, pale)
    w.part = "front door"
    AA2 = np.linspace(0, math.tau, 19)
    cap = lambda a, t: UP * (760 - 60 * t + 60 * (t - 0.6) ** 2) + (P1 * math.cos(a) + P2 * math.sin(a)) * (50 + 330 * t) * (1 + 0.16 * math.cos(6 * a) * t)
    TT2 = np.linspace(0, 1, 7)
    T.sheet(w, lambda a, t: cap(a, t) + UP * 50, AA2, TT2, leaf_, thick=13, skip=lambda i, j: not clear(cap(AA2[i], TT2[j]), 180))
    line = [p for p in W.resample([UP * 800, UP * 900 + S * 10, UP * 1010 + S * 70 - G * 40, UP * 1040 + S * 160 - G * 80], 30) if np.linalg.norm(p) < 1104]
    T.stem(w, line, lambda t: 56 + 22 * t, 6, 29, leaf_, thick=13)
    w.part = "neighbours"                                       # same firm, different front doors
    for q, (s, u, g, k) in enumerate(((-760, 260, -420, 0.17), (770, 230, -430, 0.17), (-860, -160, 170, 0.15), (880, -170, 140, 0.15), (-420, 720, -520, 0.15), (460, 720, -500, 0.15))):
        c = P(s, u, g)
        if not clear(c, 300) or not 720 < np.linalg.norm(c) < 975:
            continue
        up = W.unit(U + 0.2 * S * math.sin(2 * q))
        x = T.round_about(up, q); y = np.cross(x, up)
        CC = np.linspace(0, math.tau, 13); DD = np.linspace(0, 1, 9)
        T.sheet(w, lambda a, t: wall(c, k, up, x, y, a, t), CC, DD, skin, thick=11)
        T.turned(w, c + up * 640 * k, up, lambda t: ((70 + 0 * t) * (1 - 0.6 * t), 60 * t + 10), 6, 4, leaf_, thick=11)
        w.rod([p for p in W.resample([c + up * 800 * k, c + U * 190, c + U * 250 - G * 60], 30) if np.linalg.norm(p) < 1108], 15, 14, 29, leaf_)
        for m in range(2):
            o = W.unit(S * math.cos(3 * m + q) + G * math.sin(3 * m + q) + 0.4 * U)
            if np.linalg.norm(c + U * 170 + o * 170) < 1105:
                T.leaf(w, c + U * 170 + o * 20, o, U, 150, 64, leaf_, fold=0.12, thick=11)
    w.part = "smaller one"                                      # it was in the corner the whole time
    c = P(250, land(250, 640) + 96, 640)
    if clear(c, 260):
        up = W.unit(U * 0.4 + S * 0.9); x = T.round_about(up, 1); y = np.cross(x, up)
        T.sheet(w, lambda a, t: wall(c, 0.11, up, x, y, a, t), np.linspace(0, math.tau, 11), np.linspace(0, 1, 7), leaf_, thick=11)
    w.part = "cut piece"
    b = P(-380, land(-380, 640) + 60, 640)
    if clear(b, 260):
        pc = lambda v, t: b + S * 130 * v + G * 240 * (t - 0.5) + U * (50 * v * v + 60 * (2 * t - 1) ** 2)
        T.sheet(w, pc, np.linspace(-1, 1, 6), np.linspace(0, 1, 6), skin, thick=12)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, pale, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(110, 130, 1130).tolist(), "target": P(0, 30, 0).tolist(), "fov": 122},
    "side": {"pos": P(1030, 260, 460).tolist(), "target": P(0, 30, 0).tolist(), "fov": 120},
    "above": {"pos": P(-460, 860, 640).tolist(), "target": P(0, 30, 0).tolist(), "fov": 120},
    "low": {"pos": P(-400, -420, 980).tolist(), "target": P(0, 70, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Husk", "membrane": "Butterflies", "cytoplasm": ("Slicing", "layers"), "sky": "Frost"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Wisp", "Charge"), ("Butterfly", "Time"), ("Ant", "Mass"), ("Butterfly", "Space"), ("Gecko", "Mass"))]
HIVES = []
