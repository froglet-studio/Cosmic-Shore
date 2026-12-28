"""A man sitting on the end of a branch and sawing through it, with a great deal of confidence, between himself and the tree.

He is about three quarters of the way.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "wrongbit"
SEED = 3931
NAME = "I Have Done This Before"
DESCRIPTION = "She only said that it was a bit near the window. And he has got his own saw. He got the ladder out, and he went up, and he went along, and he sat down, and he got himself nice and comfortable, and he spat on his hands. And she came out with a cup of tea. And she stood there. And she looked at the saw, and she looked at the tree, and she looked at him, and she said, Gerald. And he said, I have done this before, thank you. And it is going very well, it is a lovely saw, it is like butter. And there are two pigeons who had been going to say something, and they have got a day off for it now, and they have brought the children. And there was a sort of a creak. And he said, that is only the wood. Fly in under the branch, round the light, up through the sawdust, and out past his boots. She has gone in to get the mattress."
ORIGIN = {
    "maker": "a very good saw, a branch, and a man who does not need any help",
    "today": "a flora has branches",
    "needs": "a flora that has branches, and is prepared to let people find out for themselves",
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
    def rod_(pts, wd, th, dom, tag, st=30):
        w.part = tag; run = W.resample([np.asarray(p, float) for p in pts], st)
        for a, b in zip(run, run[1:]):
            m = (a + b) / 2
            if ok(m):
                t = W.unit(b - a); nm = W.unit(m - t * (m @ t)); w.plate(m, nm, t, (wd, th, np.linalg.norm(b - a) * 0.93), dom)
    def person(hip, up, f, Q, arms, legs, hat, mouth, body, skin, trous, tag, hatkind=0):
        """arms, legs: pairs of (across, up, along) from the hip, in the person's own frame, before Q."""
        up = W.unit(up); f = W.unit(f - up * (f @ up)); x = np.cross(up, f); at = lambda v: hip + (x * v[0] + up * v[1] + f * v[2]) * Q
        solid(at((0, 66, 0)), (x, up, f), (54 * Q, 86 * Q, 42 * Q), 44, (31 * Q, 26, 33 * Q), body, tag + " body")
        c = at((0, 198, 8)); solid(c, (x, up, f), (46 * Q, 50 * Q, 46 * Q), 44, (26 * Q, 15, 27 * Q), skin, tag + " head")
        w.part = tag + " hat"
        if hatkind == 0:
            solid(c + up * 14 * Q, (x, up, f), (57 * Q, 60 * Q, 57 * Q), 44, (33 * Q, 16, 33 * Q), hat, tag + " hat", keep=lambda e: e[1] > 0.32)
        else:
            for m in range(12):
                b = math.tau * m / 12; o = x * math.cos(b) + f * math.sin(b); w.part = tag + " hat"; w.plate(c + up * 40 * Q + o * 74 * Q, up, o, (34 * Q, 15, 50 * Q), hat); w.plate(c + up * 72 * Q + o * 42 * Q, o, up, (20 * Q, 15, 46 * Q), hat)
        w.part = tag + " face"
        for s in (-1, 1):
            w.plate(c + f * 54 * Q + x * s * 17 * Q + up * 6 * Q, f, up, (15 * Q, 14, 18 * Q), hat)
        w.plate(c + f * 54 * Q - up * 20 * Q, f, up, (24 * Q, 14, (24 if mouth else 9) * Q), hat)
        for s, (el, hd) in zip((-1, 1), arms):
            rod_([at((52 * s, 122, 0)), at(el), at(hd)], 27 * Q, 25 * Q, body, tag + " arms", 40); w.part = tag + " hands"; w.plate(at(hd) + W.unit(at(hd) - at(el)) * 22 * Q, f, up, (32 * Q, 30, 34 * Q), skin)
        for s, (kn, ft) in zip((-1, 1), legs):
            rod_([at((30 * s, -4, 0)), at(kn), at(ft)], 34 * Q, 31 * Q, trous, tag + " legs", 42); d = W.unit(at(ft) - at(kn)); w.part = tag + " boots"; w.plate(at(ft) + d * 16 + f * 22 * Q, d, f, (34 * Q, 30, 66 * Q), hat)
        return at
    T_ = P(690, 0, -40); gy = land(T_ @ S, T_ @ G); pts = [T_ + U * y + S * 26 * math.sin(y / 260) for y in np.arange(gy + 24, 860, 44)]; pts = [p for p in pts if ok(p) and np.linalg.norm(p) < 1080]; w.part = "great trunk"
    T.stem(w, pts, lambda t: 150 - 62 * t + 70 * max(0, 0.16 - t) * 6, 16, 44, second, thick=4)
    for m in range(6):
        b = math.tau * m / 6 + 0.3; e = P(math.cos(b), 0, math.sin(b)); q = [T_ + U * (gy + 130) + e * 120, T_ + U * (gy + 50) + e * 210, T_ + U * (gy + 28) + e * 300]; rod_(q, 60, 40, second, "great roots", 42)
    bough = lambda t: P(640 - 1330 * t, 300 + 60 * math.sin(math.pi * t) - 120 * max(0, t - 0.2) , 60 + 480 * math.sin(math.pi * min(1, t * 0.9)))      # nice and comfortable
    cut = 0.27; w.part = "great bough"
    for a, b in ((0.0, cut - 0.012), (cut + 0.012, 1.0)):
        r_ = W.resample([bough(t) for t in np.linspace(a, b, 40)], 40); T.stem(w, [p for p in r_ if ok(p) and np.linalg.norm(p) < 1100], lambda t, a=a, b=b: 76 - 40 * (a + (b - a) * t), 11, 40, second, thick=5)
    for t, side in ((0.52, 1), (0.66, -1), (0.80, 1), (0.93, -1), (0.99, 1)):
        c = bough(t); d = W.unit(bough(min(1, t + 0.02)) - bough(t - 0.02)); e = W.unit(d + U * (0.5 + 0.4 * side) + np.cross(U, d) * 0.5 * side); q = c + e * 190
        rod_([c + e * 44, c + e * 110, q], 24, 22, second, "twigs", 34)
        for k in range(17):
            a = k * W.GOLDEN; g_ = 40 + 100 * ((k * 0.7549) % 1); p = q + T.round_about(e, a) * g_ + e * (60 * ((k * 0.5698) % 1) - 10)
            if ok(p) and np.linalg.norm(p) < 1098:
                w.part = "leaves"; w.plate(p, W.unit(T.round_about(e, a) + e), T.round_about(e, a + 1), (52, 14, 70), leaf_)
    for k in range(120):
        a = k * W.GOLDEN; h = (k + 0.5) / 120; q = math.sqrt(1 - h * h); p = T_ + U * 660 + P(q * math.cos(a) * 330, h * 260 - 20, q * math.sin(a) * 330)
        if ok(p) and np.linalg.norm(p) < 1098:
            w.part = "leaves"; w.plate(p, W.unit(P(q * math.cos(a), h, q * math.sin(a))), T.round_about(U, 2.2 * k), (84, 8, 104), leaf_)
    t0 = 0.46; c = bough(t0); d = W.unit(bough(t0 + 0.02) - bough(t0 - 0.02)); d = W.unit(d - U * (d @ U)); f = W.unit(-d + 0.62 * G - 0.3 * U); Q = 1.55   # it is like butter
    cc = bough(cut); hip = c + U * 92; ff = W.unit(-d + 0.55 * (np.cross(U, d) if np.cross(U, d) @ G > 0 else -np.cross(U, d))); xx = np.cross(U, ff); loc = lambda p: ((p - hip) @ xx / Q, (p - hip) @ U / Q, (p - hip) @ ff / Q)
    sawd = W.unit(np.cross(U, d) + 0.35 * U); sawd = sawd if sawd @ G > 0 else -sawd; h0 = cc + sawd * 150 + U * 60; hl = loc(h0)
    at = person(hip, U, ff, Q, (((-92, 92, 60), (-84, 30, 112)), ((hl[0] * 0.5 + 44, 84, hl[2] * 0.46), hl)), (((-78, -40, 52), (-92, -168, 60)), ((78, -40, 52), (92, -160, 88))), leaf_, False, subject, subject, leaf_, "great man", 1)
    w.part = "great saw"
    for m in range(9):                                          # it is a lovely saw
        q = cc + U * 34 + sawd * (112 - 46 * m); ww = 78 - 5 * m
        if m > 0:
            w.plate(q + U * (ww / 2 - 30), d, sawd, (ww, 12, 43), subject); w.plate(q - U * 42, d, W.unit(U + sawd), (17, 12, 17), subject)
    for v in range(7):
        b = math.tau * v / 7; w.part = "great saw handle"; w.plate(h0 + (sawd * math.cos(b) + U * math.sin(b)) * 46, d, W.unit(-sawd * math.sin(b) + U * math.cos(b)), (22, 26, 36), leaf_)
    for i in range(90):                                         # up through the sawdust
        q = (i * 0.7549) % 1; a = i * W.GOLDEN; p = cc - U * (90 + 800 * q) + (P(1, 0, 0) * math.cos(a) + P(0, 0, 1) * math.sin(a)) * (16 + 110 * q)
        if ok(p) and p @ U > land(p @ S, p @ G) + 26:
            w.part = "sawdust"; w.plate(p, T.round_about(U, i), W.unit(U + T.round_about(U, 2 * i)), (22, 20, 26), subject)
    c = P(cc @ S, 0, cc @ G); g0 = land(c @ S, c @ G)
    for i in range(40):
        a, r = i * W.GOLDEN, 170 * math.sqrt((i * 0.7549) % 1); p = c + P(r * math.cos(a), g0 + 26 + 96 * (1 - r / 150), r * math.sin(a))
        if ok(p):
            w.part = "sawdust heap"; w.plate(p, W.unit(U + 0.5 * T.round_about(U, i)), T.round_about(U, 2 * i), (36, 22, 40), subject)
    lx = P(170, 0, 760); g0 = land(170, 760)                    # Gerald
    person(P(-420, land(-420, 690) + 250, 690), U, P(0.75, 0, -0.35), 1.25, (((-84, 60, 30), (-60, 0, 40)), ((96, 90, 50), (60, 96, 120))), (((-28, -88, 6), (-30, -172, 0)), ((28, -88, 6), (30, -172, 0))), leaf_, False, second, subject, second, "great wife")
    for s in (-1, 1):                                           # he got the ladder out
        rod_([P(560 + 50 * s, land(560, 330) + 30, 330), P(585 + 40 * s, 240, 150)], 20, 20, second, "great ladder", 44)
    for m in range(11):
        q = (m + 0.7) / 11.6; a = P(560, land(560, 330) + 30, 330) * (1 - q) + P(585, 240, 150) * q; rod_([a - S * 38, a + S * 38], 15, 15, second, "great ladder", 78)
    for m, k in enumerate((1.5, 1.4, 0.8, 0.8)):                # they have brought the children
        c = bough((0.60, 0.68, 0.74, 0.785)[m]) + U * (74 + 30 * k); f = W.unit(P(0.6, 0.1, 0.8)); x = np.cross(U, f); solid(c, (x, W.unit(U + 0.35 * f), W.unit(f - 0.35 * U)), (30 * k, 34 * k, 46 * k), 26, (22 * k, 14, 24 * k), subject, "great pigeons"); solid(c + U * 48 * k + f * 34 * k, (x, U, f), (19 * k, 20 * k, 20 * k), 14, (17 * k, 13, 17 * k), subject, "great pigeons"); w.part = "great pigeons"; w.plate(c + U * 46 * k + f * 66 * k, U, f, (10 * k, 10, 24 * k), leaf_)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great saw", "great saw handle", "great man face", "great man hat", "great man hands", "great man boots", "great wife face", "great wife hat", "great man arms", "great man legs", "great pigeons", "great ladder", "great wife arms")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-330, 130, 1035).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-820, 420, 560).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(330, 930, 440).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-160, -330, 1010).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Tyreswing", "membrane": "Elevenofthem", "cytoplasm": ("Wheredidiputit", "streams"), "sky": "Treehouses"}
FLORA = [
    {"species": "Haircap", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Moth", "Time"), ("Wisp", "Space"))]
HIVES = []
