"""One great leaf hung up like a map, with a pale winding gallery eaten through the middle of it, narrow at one end and wide at the other, and the core in the last room.

Whoever it was has never once been outside.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "leafminer"
SEED = 3559
NAME = "He Has Never Been Outside"
DESCRIPTION = "There is a leaf on the bramble with writing on it. White writing, all loops. And I could not read it, so I asked, and it is not writing, it is a person. It is somebody who lives inside a leaf. Inside it, between the front and the back. It is as thin as paper, and he has got a whole house in there. He starts at that end, when he is about as big as a full stop, and he eats, and he goes along, and he gets bigger, and the corridor gets bigger. You can see where he was on Tuesday. You can see where he turned round. And he never bumps into where he has been, he goes round it, and nobody has shown him a plan. And at the end there is a slightly bigger room, and a little door. And it is open. And I looked for him, but he had gone out. Fly in at the narrow end, along every loop, round the light in the last room, and out by the little door. Leave it on the latch."
ORIGIN = {
    "maker": "a bramble in September, a very thin house, and one steady appetite",
    "today": "a flora is eaten from the outside in",
    "needs": "a flora with somebody living between its front and its back",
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
    leaf_, second, subject = W.TEAMS
    ok = lambda p: 446 < np.linalg.norm(p) < 1104 and clear(p, 190)
    mid = lambda B, i: (B[i] + B[i + 1]) / 2
    N = W.unit(G * 0.93 + U * 0.20 - S * 0.30); X = W.unit(np.cross(U, N)); Y = np.cross(N, X)
    dish = lambda x, y: -60 - 0.00012 * (x * x + 0.6 * y * y)
    at = lambda x, y, k=0.0: X * x + Y * y + N * (dish(x, y) + k)
    halfw = lambda y: 1010 * math.sin(math.pi * min(1, max(0, (y + 1010) / 2060))) ** 0.55 * (1 - 0.12 * max(0, y / 960))
    # the corridor, from Tuesday to the end
    path = []
    for t in np.linspace(0, 1, 420):
        a = -2.05 + 6.05 * t; r = 830 - 60 * t + 150 * math.sin(math.tau * 8.5 * t) * (1 - 0.25 * t)
        if t > 0.965:
            r = 760 - 200 * (t - 0.965) / 0.035
        path.append((r * math.cos(a), r * math.sin(a)))
    path = np.array(path); wide = np.linspace(20, 50, len(path))
    near = lambda x, y: np.min(np.hypot(path[:, 0] - x, path[:, 1] - y) - wide)
    w.part = "great leaf"
    step = 62
    for i in range(-14, 15):
        for j in range(-16, 17):
            x, y = i * step, j * step
            hw = halfw(y)
            if abs(x) > hw or math.hypot(x, y) < 520 or near(x, y) < 30 or abs(x) < 34:
                continue
            p = at(x, y)
            if ok(p):
                w.plate(p, W.unit(N + 0.0004 * (X * x + Y * y)), Y, (58, 13, 58), leaf_)
    w.part = "great teeth"
    for y in np.linspace(-930, 960, 60):
        for z in (-1, 1):
            hw = halfw(y); h = W.unit(X * z + Y * 0.5); p = at(z * (hw + 34), y)
            if ok(p) and hw > 120:
                w.plate(p, N, h, (34, 13, 66), leaf_)
    w.part = "great veins"
    run = [p for p in W.resample([at(0, y, -44) for y in np.linspace(-1050, 960, 60)], 42) if ok(p) and np.linalg.norm(p) > 540]
    for x, y in zip(run, run[1:]):
        if np.linalg.norm(y - x) < 80:
            w.plate((x + y) / 2, N, W.unit(y - x), (46, 40, 40), leaf_)
    for q in range(9):
        for z in (-1, 1):
            y0 = -860 + 190 * q
            run = [at(z * (40 + 960 * t), y0 + 330 * t, -38) for t in np.linspace(0, 1, 18) if 40 + 960 * t < halfw(y0 + 330 * t) and math.hypot(40 + 960 * t, y0 + 330 * t) > 520]
            run = [p for p in run if ok(p)]
            for x, y in zip(run, run[1:]):
                if np.linalg.norm(y - x) < 70:
                    w.plate((x + y) / 2, N, W.unit(y - x), (22, 24, 40), leaf_)
    w.part = "great gallery"                                    # you can see where he turned round
    pts = W.resample([at(x, y, 26) for x, y in path], 40)
    n = len(pts)
    for k, (a, b) in enumerate(zip(pts, pts[1:])):
        c = (a + b) / 2; t = W.unit(b - a); sd = np.cross(N, t); r = 22 + 32 * k / n
        if not ok(c) or np.linalg.norm(b - a) > 80:
            continue
        for q in range(5):
            an = math.pi * (q + 0.5) / 5; h = sd * math.cos(an) + N * math.sin(an)
            w.plate(c + h * r, h, t, (r * 0.58, 11, 37), subject)
        w.part = "great floor"
        if k % 2:                                               # and what he has left behind him
            w.plate(c - N * 12, N, t, (r * 0.5, 14, 24), second)
        w.part = "great gallery"
    w.part = "great room"                                       # a slightly bigger one
    for ring, (r, k_) in enumerate(((500, 30), (548, 62), (590, 26))):
        m = int(math.tau * r / 54)
        for i in range(m):
            a = math.tau * (i + 0.5 * (ring % 2)) / m
            if abs((a - 0.35 + math.pi) % math.tau - math.pi) < 0.16:
                continue                                        # and a little door
            p = at(r * math.cos(a), r * math.sin(a), k_); h = W.unit(X * math.cos(a) + Y * math.sin(a))
            if ok(p):
                w.plate(p, W.unit(N + h * (ring - 1) * 0.9), np.cross(N, h), (44, 13, 50), subject if ring != 1 else second)
    for j in range(3):
        for i in range(34):
            a = math.tau * i / 34; h = W.unit(X * math.cos(a) + Y * math.sin(a)); p = h * (474 - 34 * j) - N * (150 + 105 * j)
            if ok(p):
                w.plate(p, W.unit(h - N * 0.4 * (j + 1)), np.cross(N, h), (70, 12, 74), second)
    w.part = "great door"
    p = at(610, 224, 96)
    w.plate(p, W.unit(N + 0.9 * X), Y, (90, 12, 80), subject)
    # and he had gone out
    c = P(-560, 420, 640)
    d = W.unit(P(-0.4, 0.55, 0.3)); up = W.unit(P(0.2, 0.4, 0.9)); up = W.unit(up - d * (up @ d)); sd = np.cross(up, d)
    w.part = "moth"
    T.stem(w, [c + d * 150 * (t - 0.5) for t in np.linspace(0, 1, 6)], lambda t: 26 * math.sin(math.pi * (0.15 + 0.7 * t)), 7, 28, second, thick=9)
    for z in (-1, 1):
        for m in range(4):
            h = W.unit(sd * z - d * (0.1 + 0.42 * m))
            w.plate(c + h * 100 + d * (40 - 16 * m), up, h, (26, 9, 130 - 16 * m), subject if m % 2 else second)
    w.part = "canes"                                            # mind your sleeves
    for q in range(6):
        a = -math.pi / 2 + (q - 2.5) * 0.62; o = P(math.cos(a), 0, math.sin(a)); sd = np.cross(U, o)
        run = [o * (990 - 190 * math.sin(math.pi * t)) + U * (-560 + 1050 * math.sin(math.pi * 0.62 * t)) + sd * (620 * (t - 0.4)) for t in np.linspace(0, 1, 30)]
        run = [p for p in W.resample(run, 46) if ok(p) and clear(p, 330) and p @ N < -330]
        if len(run) < 6:
            continue
        T.stem(w, run, lambda t: 40 - 12 * t, 7, 46, second, thick=11)
        for k in range(1, len(run) - 1, 2):
            h = W.unit(T.round_about(W.unit(run[k + 1] - run[k]), 1.9 * k) - 0.3 * U); p = run[k] + h * 62
            if ok(p):
                w.plate(p, W.unit(np.cross(h, U + 0.1 * S)), h, (18, 14, 44), subject)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "moth", "great door", "great floor", "great gallery")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-60, 90, 1103).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-720, 240, 820).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-420, 900, 440).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(330, -330, 1000).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Magnifier", "membrane": "Treasuremap", "cytoplasm": ("Nibbling", "even"), "sky": "Edge"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Time"), ("Ladybird", "Charge"), ("Midge", "Space"), ("Beetle", "Mass"), ("Wisp", "Charge"), ("Mouse", "Mass"))]
HIVES = []
