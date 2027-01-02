"""A hanging basket for outside a front door, as big as a lake, with a wood in it. The core is in the middle, and there are trees round the edge, and ivy coming down on every side, and it is all on four chains from the one hook.

A wren has moved in at the back.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "hangbasket"
SEED = 4567
NAME = "It Wants Watering Twice a Day"
DESCRIPTION = "It was a present. It had got a label in it that said trailing. And she put it up by the door, and it was very nice, there was some pink, and she did it in the morning, and she did it at night, on a chair, with the little can. Nobody had said when to stop. It has got oaks in it now. The chair will not do, it has to be the long ladder, and the postman has to go round. And there is something living in the back. She has seen it going in with a worm. So you cannot water it at the back, you have to go very steady and do it all from the one side, and it has started to lean, and she does not dare to go away. Fly in over the edge between the trunks, round the light, down through where the moss has gone, and out along the ivy. She only went in for a pint of milk. She has not been on a holiday for nine years."
ORIGIN = {
    "maker": "a lady on a chair with a little can",
    "today": "a flora was the pink",
    "needs": "a flora has got out over the side and is nearly at the step",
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
    X = -S; tilt = W.unit(U + 0.13 * X + 0.05 * G); a_ = W.unit(np.cross(tilt, G)); a_ = a_ if a_ @ X > 0 else -a_; b_ = np.cross(a_, tilt); b_ = b_ if b_ @ G > 0 else -b_; at = lambda a: a_ * math.cos(a) + b_ * math.sin(a)
    R = 690; bowl = lambda a, v, k=0: at(a) * (R + k) * math.cos(1.45 * v) + tilt * (-70 - (560 + k) * math.sin(1.45 * v))
    for n in range(30):                                         # wires, one way and the other way
        for s in (-1, 1):
            a = math.tau * n / 30; rod_([bowl(a + s * 0.9 * v, v, 22 + 9 * s) for v in np.linspace(0, 0.97, 21)], 15, 11, second, "great wires", 46)
    for v, wd in ((0, 46), (0.30, 26), (0.60, 26), (0.86, 24)):
        rod_([bowl(a, v, 58) for a in np.linspace(0, math.tau, 91)], wd, 20, second, "great rim", 44)
    qa = np.linspace(0, math.tau, 53); qv = np.linspace(0.03, 0.96, 13)      # through where the moss has gone
    w.part = "great moss"; T.sheet(w, lambda a, v: bowl(a, v, -34), qa, qv, leaf_, skip=lambda i, j: (math.sin(3 * qa[i] + 0.7) + math.sin(5.3 * qv[j] + 2 * qa[i])) > 1.05, thick=6)
    HK = tilt * 1100
    for k in range(4):                                          # on four chains from the one hook
        a = math.tau * (k + 0.5) / 4; run = W.resample([at(a) * (R + 20) - tilt * 30, HK - tilt * 50], 44)
        for m in range(len(run) - 1):
            d = W.unit(run[m + 1] - run[m]); e = W.unit(np.cross(d, at(a + 1.2))); e2 = np.cross(d, e); o = e if m % 2 else e2; c = (run[m] + run[m + 1]) / 2; w.part = "great chains"
            for s in (-1, 1):
                w.plate(c + o * 17 * s, np.cross(d, o), d, (20, 18, 40), subject)
            w.plate(c, np.cross(d, o), o, (13, 13, 22), subject)
    rod_([HK - tilt * 30 + a_ * 46 * math.sin(q) + tilt * 46 * (1 - math.cos(q)) for q in np.linspace(-0.3, 4.6, 17)], 27, 24, subject, "great hook", 30)
    for i in range(18):                                         # it has got oaks in it now
        a = math.tau * (i + 0.3 * math.sin(4 * i)) / 18; o = at(a); b = o * (R - 96) - tilt * 60; H = 250 + 110 * math.sin(2.6 * i); n = W.unit(tilt + 0.55 * o)
        if (o @ G) > 0.72:
            H *= 0.42; n = W.unit(tilt * 0.35 + o)
        if i % 3 == 0:
            c = b + n * (H * 0.70 + 40); T_ = 0.40 * H + 40; T.stem(w, W.resample([b, b + n * (H * 0.45)], 28), lambda s: 24, 6, 28, second, thick=11); solid(c, (a_, n, np.cross(a_, n)), (T_, T_ * 0.82, T_), int(26 + T_ * T_ / 190), (35, 8, 35), lambda e: leaf_, "great oaks")
        elif i % 3 == 1:
            for y, r in ((0.10, 0.40), (0.42, 0.31), (0.72, 0.21)):
                w.part = "great firs"; T.sheet(w, lambda q, s: b + n * (H + 90) * (y + 0.40 * (1 - s)) + (W.unit(np.cross(n, o)) * math.cos(q) + np.cross(n, W.unit(np.cross(n, o))) * math.sin(q)) * (H + 90) * r * (0.10 + 0.90 * s) * (1 + 0.08 * s * math.cos(7 * q)), np.linspace(0, math.tau, 16), np.linspace(0, 1, 4), leaf_, thick=7)
        else:                                                   # there was some pink
            for m in range(5):
                q = m * math.tau / 5; h = b + n * (120 + 40 * (m % 2)) + (o * math.cos(q) + np.cross(n, o) * math.sin(q)) * 66; e = W.unit(h - b); T.stem(w, W.resample([b + e * 20, h], 40), lambda s: 11, 4, 40, second, thick=9)
                for z in range(6):
                    y = math.tau * z / 6; r1 = W.unit(np.cross(e, U + 0.3 * X)); r2 = np.cross(e, r1); g = r1 * math.cos(y) + r2 * math.sin(y); w.part = "great pink"; w.plate(h + g * 34 + e * 12, W.unit(e - 0.5 * g), W.unit(g + 0.5 * e), (38, 17, 54), subject)
    for i in range(30):                                         # and out along the ivy
        a = math.tau * (i + 0.35 * math.sin(3 * i)) / 30; o = at(a); t = np.cross(tilt, o); L = 380 + 260 * math.sin(2.1 * i) ** 2
        cv = lambda s: o * (R + 62 + 56 * math.sin(2.2 * s)) - tilt * (20 + L * s) + t * 40 * math.sin(6 * s + i) * s - o * 120 * s * s; pts = [cv(s) for s in np.linspace(0, 1, 13)]
        rod_(pts, 13, 11, second, "great ivy stems", 40); nn = int(L // 58)
        for m in range(nn):
            s = (m + 0.6) / nn; c = cv(s); g = W.unit(t * (1 if m % 2 else -1) - 0.55 * tilt + 0.15 * o); z = np.cross(o, g); sz = 1.12 - 0.5 * s; w.part = "great ivy"
            w.plate(c + g * 46 * sz + o * 24, W.unit(o + 0.12 * g), g, (28 * sz, 9, 60 * sz), leaf_)
            for e in (-1, 1):
                w.plate(c + g * 34 * sz + z * e * 34 * sz + o * 24, W.unit(o + 0.12 * g), W.unit(g + e * z * 0.7), (24 * sz, 9, 40 * sz), leaf_)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1060, d, W.BED)
    first(w, "great pink")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, 120, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-840, 260, 680).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 980, 500).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(640, -420, 820).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Moths", "membrane": "Swans", "cytoplasm": ("Meadow", "even"), "sky": "Justcameinformilk"}
FLORA = [
    {"species": "Trumpet", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hummingbird", "Time"), ("Macroglossum", "Space"), ("Bee", "Mass"),
    ("Earwig", "Charge"), ("Ladybird", "Space"), ("Butterfly", "Time"))]
HIVES = []
