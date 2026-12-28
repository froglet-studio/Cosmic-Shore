"""One old fruit tree with the core in its fork and five boughs, each grafted on from somewhere else, so that apples, pears, plums, cherries and a lemon all hang on the one tree.

Christmas is quite noisy.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "familytree"
SEED = 3677
NAME = "They Are Not All Mine"
DESCRIPTION = "She started with an apple, and there was nothing wrong with the apple. And then next door had a pear that was coming down, and she said, well, bring me a bit. A bit like a pencil. And you make a slanted cut on the one and a slanted cut on the other, and you put them cheek to cheek, and you wrap them round and round and you do not look at it till June. And it took. So then there was a plum that nobody wanted. And a cherry that had been in some trouble. And I said to her, will they not fight? And she said, they do not know. They think they are a tree. And she never told any of them. And it is all the one sap going up. And in August you cannot get round the back of it for people with bowls. She says, that is not mine, and that is not mine, and that is not mine, and you will stay for your tea. Fly in between the boughs, round the light in the fork, out along one, and in along another. They have all got their own labels. It does not make any difference."
ORIGIN = {
    "maker": "a kitchen garden, a sharp knife, a ball of tape, and somebody who could not say no",
    "today": "a flora has the fruit its mother had",
    "needs": "a flora with five families in it and one set of roots",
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
    def solid(at, frame, size, n, plate, dom, tag, keep=lambda e: True):
        """An egg of small tiles. `frame` is across, up, along."""
        w.part = tag; x, y, z = frame
        for i, e in enumerate(W.fibonacci(n)):
            e = np.asarray(e); o = W.unit(x * e[0] / size[0] + y * e[1] / size[1] + z * e[2] / size[2]); p = at + x * e[0] * size[0] + y * e[1] * size[1] + z * e[2] * size[2]
            if ok(p) and keep(e):
                w.plate(p, o, W.unit(z - o * (z @ o) + 0.01 * x), plate, dom(e) if callable(dom) else dom)
    def line(pts, step, wide, thick, dom, tag):
        w.part = tag; run = W.resample([np.asarray(p, float) for p in pts], step)
        for a, b in zip(run, run[1:]):
            m = (a + b) / 2
            if ok(m):
                w.plate(m, W.unit(m), W.unit(b - a), (wide, thick, np.linalg.norm(b - a) * 0.93), dom)
    base = P(0, land(0, 0) + 20, 0)
    for q in range(7):                                          # one set of roots
        a = math.tau * q / 7 + 0.3; run = [P(math.cos(a) * r, max(land(math.cos(a) * r, math.sin(a) * r) + 34, -560) if r < 160 else land(math.cos(a) * r, math.sin(a) * r) + 34, math.sin(a) * r) for r in np.linspace(120, 640, 16)]
        run = [p for p in W.resample(run, 36) if ok(p)]
        w.part = "great roots"
        if len(run) > 3:
            T.stem(w, run, lambda t: 48 - 32 * t, 7, 36, leaf_, thick=6, furrow=0.15)
    ends = []; n = 5
    for q in range(n):
        a = math.pi / 2 + math.tau * (q + 0.5) / n; o = P(math.cos(a), 0, math.sin(a)); sd = np.cross(U, o); wob = 0.16 * math.sin(2.7 * q)
        def bough(t, o=o, sd=sd, wob=wob):                       # out from underneath, and up round it
            b = -1.30 + 2.02 * t; r = 520 + 65 * t + 330 * max(0, t - 0.55) ** 1.3
            return (o * math.cos(b) + U * math.sin(b)) * r + sd * 150 * math.sin(3.0 * t + 2 * wob) * t + sd * wob * 200 * t
        pts = [bough(t) for t in np.linspace(0.02, 1, 60)]; run = [p for p in W.resample(pts, 36) if ok(p)]; L = len(run); g0 = int(L * 0.40)
        w.part = "great trunk"; T.stem(w, run[:g0 + 1], lambda t: 88 - 22 * t, 11, 36, leaf_, thick=8, furrow=0.12)
        w.part = "great boughs"; T.stem(w, run[g0:], lambda t: 60 - 34 * t, 9, 36, leaf_, thick=8, furrow=0.10)
        c = run[g0]; d = W.unit(run[g0 + 1] - run[g0 - 1]); u, v = W.tangent_pair(d); w.part = "great tape"    # round and round
        for m in range(5):
            for i in range(14):
                b = math.tau * i / 14 + 0.2 * m; h = u * math.cos(b) + v * math.sin(b); p = c + d * (m - 2) * 30 + h * 98
                if ok(p):
                    w.plate(p, h, W.unit(np.cross(d, h) + 0.25 * d), (25, 24, 42), second)
        lb = c + W.unit(c) * 118 + sd * 60; w.part = "great labels"
        w.plate(lb, W.unit(c), W.unit(U + 0.3 * sd), (92, 12, 56), subject)
        for z in (-1, 0, 1):
            w.plate(lb + W.unit(c) * 14 + U * 15 * z, W.unit(c), sd, (7, 9, 66 - 18 * (z == -1)), leaf_)
        spots = []
        for m in range(7):                                      # twigs, and what is on them
            i = min(L - 1, g0 + 3 + int((L - g0 - 4) * (m + 0.5) / 7)); p0 = run[i]; r_ = T.round_about(W.unit(run[i] - run[i - 1]), 2.4 * m + q)
            d2 = W.unit(r_ + W.unit(p0) * 0.7 + U * 0.15); tw = [p0 + d2 * (26 + 175 * t) - U * 58 * t * t for t in np.linspace(0, 1, 8)]
            if not all(ok(p) for p in tw):
                continue
            w.part = "twigs"; w.rod(tw, 15, 15, 28, leaf_); spots.append((tw[-1], d2))
            for j in range(5):
                p = tw[2 + j]; e = W.unit(np.cross(d2, U) * (1 if j % 2 else -1) + d2 * 0.6 + U * 0.35); w.part = "leaves"
                if ok(p + e * 40):
                    w.plate(p + e * 42, W.unit(np.cross(e, np.cross(U, e)) + 0.01 * U), e, (30 if q % 2 else 42, 20, 66), second)
        X, Z = S, G
        for m, (p, d2) in enumerate(spots):
            tag = "great fruit"
            if q == 0:                                          # an apple
                solid(p - U * 78, (X, U, Z), (66, 60, 66), 74, (32, 14, 32), subject, tag)
            elif q == 1:                                        # a pear
                solid(p - U * 122, (X, U, Z), (58, 56, 58), 60, (31, 14, 31), subject, tag); solid(p - U * 62, (X, U, Z), (32, 46, 32), 26, (25, 13, 27), subject, tag, keep=lambda e: e[1] > -0.45)
            elif q == 2:                                        # a pair of cherries
                for z in (-1, 1):
                    b = p + sd * z * 46 - U * (118 + 12 * z); w.part = "twigs"; w.rod([p, (p + b) / 2 + sd * z * 12, b + U * 34], 9, 9, 24, leaf_); solid(b, (X, U, Z), (36, 34, 36), 28, (28, 14, 28), subject, tag)
            elif q == 3:                                        # plums, with the bloom on
                solid(p - U * 66, (X, U, Z), (43, 56, 43), 48, (29, 14, 30), lambda e: second if abs(e[0]) < 0.16 and e[2] > 0 else subject, tag)
            elif m in (1, 3, 5):                                # and one lemon, who is only staying
                solid(p - U * 80, (X, U, Z), (50, 66, 50), 56, (30, 14, 31), subject, tag); w.part = tag; w.plate(p - U * 160, X, U, (18, 18, 26), subject)
    w.part = "windfalls"
    for i in range(26):
        a, r = i * W.GOLDEN, 400 + 560 * ((i * 0.7549) % 1); s, g_ = r * math.cos(a), r * math.sin(a); p = P(s, land(s, g_) + 58, g_)
        if ok(p) and clear(p, 260):
            solid(p, (S, U, G), (36, 33, 36), 24, (28, 13, 28), subject, "windfalls")
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great labels", "great tape", "great fruit", "great boughs")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(60, 240, 1078).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-760, 330, 740).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(420, 900, 440).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(300, -380, 985).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Holdverystill", "membrane": "Longspoon", "cytoplasm": ("Cordial", "clumps"), "sky": "Steeples"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "CottonGrass", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Bee", "Charge"), ("Ladybird", "Mass"), ("Butterfly", "Space"), ("Wisp", "Time"), ("Beetle", "Mass"))]
HIVES = []
