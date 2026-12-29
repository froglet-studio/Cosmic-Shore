"""One mandrake just pulled up, a root the shape of a fat small person, in the middle of a scream, with the core in its open mouth.

Put it back. Put it back.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "mandrake"
SEED = 3191
NAME = "Put It Back"
DESCRIPTION = "It was asleep. It was nice and warm, it was the right way up, it had soil up to here. It had been down there for seven years and was thinking about nothing at all, and somebody took hold of it by the hair. Well, you would. It has two arms and two legs and a stomach, and no clothes on, and it is out in the air, in the light, in front of people, and it has opened its mouth. In the old days they used to tie it to a dog, and stand a long way off, and call the dog. It is not that it means you any harm. It is cold, that is all, and it is telling everybody. Fly in at the mouth, round the light, and out under one arm. And then put it back, and pat it down, and say sorry, and it will be asleep again before you have found your gloves."
ORIGIN = {
    "maker": "seven years in the dark, and somebody who did not knock",
    "today": "a flora says nothing when it is pulled up",
    "needs": "a flora that is quiet until its root is touched, and then drives every fauna in the cell away from it at once",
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


def root(w, pts, r0, r1, n, step, skin, part, thick=13, far=190):
    pts = [p for p in W.resample(pts, step) if 446 < np.linalg.norm(p) < 1104 and clear(p, far)]
    if len(pts) > 3:
        w.part = part
        T.stem(w, pts, lambda t: (r0 + (r1 - r0) * t) * (1 + 0.07 * math.sin(19 * t)), n, step - 1, skin, thick=thick)
    return pts


def build(w):
    leaf_, leafdark, skin = W.TEAMS
    mid = lambda B, i: (B[i] + B[i + 1]) / 2
    f_ = W.unit(G + 0.06 * U)
    na, nv = 50, 34
    A, V = np.linspace(0, math.tau, na + 1), np.linspace(0.02, 0.985, nv + 1)
    def f(a, v, m=1.0):                                         # head on top, a waist, and a stomach
        y = -800 + 1470 * v
        belly = 600 * math.exp(-((y + 330) / 420) ** 4)
        skull = 625 * math.sqrt(max(0, 1 - ((y - 60) / 640) ** 2))
        r = max(belly * math.sin(math.pi / 2 * min(1, v / 0.10)) ** 0.6, skull) * (1 + 0.022 * math.sin(31 * v) + 0.03 * math.sin(5 * a + 9 * v)) * m
        return P(r * math.sin(a), y, r * math.cos(a) * 0.96)
    def hole(p):
        if p @ G < 0:
            return False
        x, y = p @ S, p @ U
        return (x / 330) ** 2 + ((y + 60) / (330 if y < -60 else 250)) ** 2 < 1 or ((abs(x) - 235) / 100) ** 2 + ((y - 330 + 0.35 * (abs(x) - 235)) / 62) ** 2 < 1
    w.part = "great body"
    T.sheet(w, f, A, V, lambda i, j: leafdark if j % 6 == 0 and (i + j) % 4 else skin, thick=15,
            skip=lambda i, j: hole(f(mid(A, i), mid(V, j))) or (math.cos(mid(A, i)) < -0.2 and 0.22 < mid(V, j) < 0.86 and i % 6 > 1) or not (446 < np.linalg.norm(f(mid(A, i), mid(V, j))) < 1104 and clear(f(mid(A, i), mid(V, j)), 190)))
    w.part = "great brows"                                      # how it feels about it
    for m in (-1, 1):
        run = [P(m * x, 470 - 0.55 * abs(x - 190) - (30 if x < 150 else 0) + 0.32 * (250 - x), 0) for x in range(100, 400, 24)]
        run = [p + G * (math.sqrt(max(0, 640 ** 2 - (p @ S) ** 2 - 0.9 * (p @ U) ** 2)) + 34) for p in run]
        w.rod(W.resample(run, 34), 46, 26, 32, leafdark, normal=G)
    w.part = "great lips"
    n = 30
    for i in range(n):
        a = math.tau * i / n
        x, y = 352 * math.cos(a), -60 + (352 if math.sin(a) < 0 else 272) * math.sin(a)
        z = 0.96 * math.sqrt(max(140 ** 2, 640 ** 2 - x * x - 0.8 * y * y)) + 26
        o = W.unit(S * math.cos(a) + U * math.sin(a) + 0.5 * G)
        w.plate(P(x, y, z), W.unit(G - o * (G @ o)), o, (74, 22, 54), leafdark)
    for m in (-1, 1):                                           # arms up, naturally
        root(w, [P(m * 560, -200, 60), P(m * 720, -60, 120), P(m * 830, 160, 130), P(m * 800, 380, 120), P(m * 850, 560, 90)], 108, 46, 11, 34, skin, "arms")
        for q, (s, u, g) in enumerate(((940, 480, 160), (830, 690, 60), (720, 640, 190))):
            root(w, [P(m * 835, 500, 95), P(m * s, u, g), P(m * (s * 1.02 + 10), u + 40, g)], 24, 9, 6, 28, skin, "fingers", thick=11)
        root(w, [P(m * 260, -700, 40), P(m * 400, -830, 130), P(m * 470, -900, 260), P(m * 600, -850, 340)], 132, 40, 11, 34, skin, "legs")
        root(w, [P(m * 600, -850, 340), P(m * 700, -780, 330)], 22, 9, 6, 28, skin, "toes", thick=11)
    first(w, "great lips", "great brows")
    w.part = "hair"                                             # all it has, and what it was picked up by
    for i in range(17):
        a = i * W.GOLDEN
        o = T.round_about(U, a)
        ln = 380 + 80 * math.sin(2.3 * i)
        b = P(0, 690, 0) + o * (60 + 7 * i)
        run = [b + U * ln * (t - 0.62 * t * t * (0.5 + i / 17)) + o * ln * (0.25 + 0.06 * i) * t for t in np.linspace(0, 1, 7)]
        us, vs = np.linspace(-1, 1, 4), np.linspace(0, 1, 8)
        side = np.cross(U, o)
        g = lambda v, t, run=run, side=side, o=o: run[min(6, int(round(t * 6)))] + side * v * 74 * math.sin(math.pi * (0.12 + 0.84 * t)) ** 0.8 - U * 16 * v * v
        if clear(run[-1], 200):
            T.sheet(w, g, us, np.linspace(0, 1, 7), leaf_ if i % 3 else leafdark, thick=12, skip=lambda i_, j, g=g: np.linalg.norm(g(0, (j + 1) / 6)) > 1104)
    w.part = "soil"                                             # still coming off it
    for i in range(70):
        a = i * W.GOLDEN
        p = P(0, -560 - 380 * ((i * 0.7549) % 1), 0) + T.round_about(U, a) * (420 + 360 * ((i * 0.377) % 1))
        if 640 < np.linalg.norm(p) < 1080 and clear(p, 220) and p @ U > land(p @ S, p @ G) + 30:
            w.plate(p, T.round_about(U, i), W.unit(U + 0.3 * T.round_about(U, 2 * i)), (26, 20, 34), leafdark)
    w.part = "bed"                                              # the rest of the row, asleep, only their hair showing
    for q in range(26):
        a = q * W.GOLDEN + 0.3
        r = 620 + 380 * ((q * 0.7549) % 1)
        s, g = r * math.cos(a), r * math.sin(a)
        p = P(s, land(s, g) + 24, g)
        if np.linalg.norm(p) > 1080 or not clear(p, 320):
            continue
        for j in range(7):
            o = T.round_about(U, math.tau * j / 7 + q)
            T.leaf(w, p + o * 22, W.unit(o + U * 0.55), U, 160 + 30 * (j % 3), 50, leaf_, fold=0.2, thick=11)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, leafdark, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(50, 20, 1116).tolist(), "target": P(0, -10, 0).tolist(), "fov": 122},
    "side": {"pos": P(820, 40, 770).tolist(), "target": P(0, -20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-430, 760, 720).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "low": {"pos": P(-300, -420, 1000).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Skullgarden", "membrane": "Mangrove", "cytoplasm": ("Dust", "clumps"), "sky": "Upwelling"}
FLORA = [
    {"species": "StarMoss", "element": "Mass", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "Haircap", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Tarsier", "Time"), ("Ant", "Space"), ("Wisp", "Charge"), ("Kabuto", "Charge"), ("Nightjar", "Space"))]
HIVES = []
