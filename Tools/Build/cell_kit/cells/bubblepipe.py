"""A bubble pipe as big as a town, carved out of one great burr of wood, with the core sitting in the bowl. The biggest bubble is only half out, and the rest of them are going up, and every one of them has a tree in it.

There is somebody in one of them, looking pleased.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "bubblepipe"
SEED = 4783
NAME = "Do Not Breathe In"
DESCRIPTION = "You have to breathe out. He was told that. It is the one thing you have to remember, and he forgot it twice, and everything tasted of washing up until Friday. But he has got the way of it now. You go slowly. You think of something nice. He thought of a tree, and a tree came out, in a bubble, with its roots on and everything. So he thought of another one. There is a pear. There is a very small poplar. He sneezed and there was a monkey puzzle. They go up and they turn round, and where they come down and go pop, there it is, planted. That is how they did the hill. And he thought of his aunt, and there she goes, look, over the chimney. She has got her knitting. She seems all right. Fly up the stem, down round the bowl, over the lip and in under the big one, round the light, and out through the side of it without a sound. Do not touch the sides."
ORIGIN = {
    "maker": "somebody with a bubble pipe who was thinking about a tree",
    "today": "a flora is in the small one and has never been so high up",
    "needs": "a flora came down on the hill and went pop",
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
    def pine(b, n, x, H, Wd, k, dom, trunk):                    # one small pine, standing whichever way `n` is
        z = np.cross(n, x); w.part = "pine trunks"
        for i in range(2):
            w.plate(b + n * (H * 0.10 + H * 0.17 * i), x, n, (15, 15, H * 0.16), trunk)
        for i in range(3):
            c = b + n * H * (0.36 + 0.22 * i); q = Wd * (1 - 0.27 * i)
            for j in range(5):
                v = math.tau * (j + 0.5 * (i % 2)) / 5 + k; o = x * math.cos(v) + z * math.sin(v); w.part = "pines"; w.plate(c + o * q * 0.52, W.unit(n * 0.8 + o * 0.6), W.unit(o * 0.8 - n * 0.6), (math.tau * q / 5 * 0.62, 9, q * 0.86), dom)
        w.part = "pines"; w.plate(b + n * H * 0.97, x, n, (15, 15, H * 0.15), dom)
    def hut(b, n, x, L):                                        # and one cottage, with the lamp lit
        z = np.cross(n, x); w.part = "cottage"
        for s in (-1, 1):
            for i in range(2):
                w.plate(b + x * s * L * 0.42 + z * L * 0.36 * (i - 0.5) * 2 * 0.62 + n * L * 0.26, x, n, (L * 0.42, 11, L * 0.46), leaf_); w.plate(b + z * s * L * 0.46 + x * L * 0.40 * (i - 0.5) + n * L * 0.26, z, n, (L * 0.36, 11, L * 0.46), leaf_)
            w.part = "cottage roof"
            for i in range(3):
                w.plate(b + z * s * L * 0.30 + x * L * 0.36 * (i - 1) + n * L * 0.70, W.unit(z * s * 0.7 + n * 0.72), W.unit(n * 0.7 - z * s * 0.72), (L * 0.34, 12, L * 0.80), second)
            w.part = "cottage"
        w.part = "cottage roof"; w.plate(b + x * L * 0.3 + n * L * 1.10, x, n, (L * 0.16, L * 0.16, L * 0.4), second)
    X = -S; nn = W.unit(U + 0.24 * G - 0.10 * X); a_ = W.unit(X - nn * (X @ nn)); b_ = np.cross(nn, a_); b_ = b_ if b_ @ G > 0 else -b_; at = lambda a: a_ * math.cos(a) + b_ * math.sin(a)
    prof = [(-690, 120), (-660, 260), (-590, 390), (-470, 500), (-320, 568), (-150, 592), (20, 580), (150, 560)]; ys = np.array([p[0] for p in prof], float); rs_ = np.array([p[1] for p in prof], float); tt = np.linspace(0, 1, len(prof))
    BW = lambda a, v, k=0.0: nn * float(np.interp(v, tt, ys)) + at(a) * (float(np.interp(v, tt, rs_)) + 14 * math.sin(3 * a + 5 * v) * math.sin(math.pi * v) + k)
    w.part = "great bowl"; T.sheet(w, lambda a, v: BW(a, v), np.linspace(0, math.tau, 61), np.linspace(0, 1, 23), subject, thick=10)
    for k in range(9):                                          # burrs in the wood, ring inside ring
        a0 = 0.35 + math.tau * k / 9 + 0.2 * math.sin(3 * k); v0 = 0.62 + 0.14 * math.sin(2.3 * k)
        for r in (0.05, 0.12, 0.19, 0.27)[: 3 + k % 2]:
            rod_([BW(a0 + r * 1.15 * math.cos(z), v0 + r * 0.72 * math.sin(z), 26) for z in np.linspace(0, math.tau, 9 + int(60 * r))], 20, 17, second, "great burrs", 34)
    for dv, k, wd in ((1.0, 6, 46), (1.0, -40, 40)):            # the lip
        rod_([BW(a, dv, k) + nn * 18 for a in np.linspace(0, math.tau, 90)], wd, 40, second, "great lip", 42)
    st = [nn * -560 + a_ * 330, nn * -720 + a_ * 480, nn * -690 + a_ * 700, nn * -480 + a_ * 880, nn * -200 + a_ * 965, nn * 90 + a_ * 975, nn * 330 + a_ * 930]
    w.part = "great stem"; T.stem(w, W.resample(st, 30), lambda s: 112 - 72 * s ** 0.7, 13, 30, subject, thick=11)
    for s, kk in ((1.35, 134), (3.2, 100)):                      # a silver band on it, or two
        i = int(s); p = st[i] * (1 - s % 1) + st[i + 1] * (s % 1); t = W.unit(st[i + 1] - st[i]); g = W.unit(np.cross(t, b_)); h = np.cross(t, g)
        for z in (-1, 0, 1):
            rod_([p + t * z * 30 + (g * math.cos(a) + h * math.sin(a)) * kk for a in np.linspace(0, math.tau, 21)], 28, 18, second, "great band", 32)
    w.part = "great bit"; T.stem(w, W.resample([st[-1], st[-1] + W.unit(st[-1] - st[-2]) * 50, st[-1] + W.unit(st[-1] - st[-2]) * 96], 24), lambda s: 46 + 14 * s, 11, 24, second, thick=12)
    def bubble(c, R, n, k0=0.0, half=False):                    # only the shine on it
        for k in range(n):
            a = math.pi * k / n + k0; g = at(a); rng = np.linspace(0.12, math.pi - 0.12, max(9, int(R / 10))) if half else np.linspace(0, math.tau, max(13, int(R / 6)))
            rod_([c + g * math.cos(v) * R + nn * math.sin(v) * R for v in rng], 15, 13, leaf_, "great bubbles", 38 if half else 32)
        for y in ((0.34, 0.66, 0.9) if half else (0.0, 0.62, -0.62)):
            r = R * math.sqrt(1 - y * y); rod_([c + nn * R * y + at(a) * r for a in np.linspace(0, math.tau, max(9, int(r / 6)))], 15, 13, leaf_, "great bubbles", 34)
    bubble(nn * 170, 545, 7, 0.2, True)                         # the biggest is only half out
    def tree(c, R, kd):                                         # every one of them has a tree in it
        up = W.unit(nn + 0.16 * math.sin(kd * 2.1) * a_); g = W.unit(np.cross(up, b_)); h = np.cross(up, g); b = c - up * R * 0.50
        rod_([b, b + up * R * 0.30, b + up * R * 0.62], R * 0.15, R * 0.13, second, "tree trunks", max(24, R * 0.3))
        for k in range(5):
            a = math.tau * k / 5; o = g * math.cos(a) + h * math.sin(a); w.part = "tree roots"; w.plate(b - up * R * 0.10 + o * R * 0.17, up, W.unit(o - 0.7 * up), (R * 0.07, R * 0.06, R * 0.26), second)
        if kd % 3 == 0:                                         # a pine
            for y, z in ((0.34, 0.46), (0.68, 0.34), (0.98, 0.20)):
                w.part = "tree tops"; T.sheet(w, lambda a, k: b + up * R * (y + 0.38 - 0.40 * k) + (g * math.cos(a) + h * math.sin(a)) * R * z * (0.10 + 0.9 * k), np.linspace(0, math.tau, 11), np.linspace(0, 1, 4), subject, thick=11)
        elif kd % 3 == 1:                                       # a pear
            solid(b + up * R * 0.92, (g, h, up), (R * 0.46, R * 0.46, R * 0.42), 44, (R * 0.20, 11, R * 0.21), lambda e: subject, "tree tops")
        else:                                                   # a very small poplar
            solid(b + up * R * 0.86, (g, h, up), (R * 0.22, R * 0.22, R * 0.56), 40, (R * 0.13, 11, R * 0.22), lambda e: subject, "tree tops")
    BS = ((-330, 850, 60, 138), (120, 930, -60, 128), (-640, 640, 60, 150), (-840, 330, 180, 122), (420, 860, 120, 112), (620, 660, -120, 132), (-90, 830, 420, 104), (-520, 700, -390, 128), (260, 780, -480, 122), (-930, 40, -80, 96), (-420, 560, 660, 100), (-880, 60, 420, 84), (640, 400, 560, 104))
    for n, (x, y, z, R) in enumerate(BS):
        c = a_ * x + nn * y + b_ * z
        if np.linalg.norm(c) + R > 1160 or np.linalg.norm(c - nn * 170) < 560 + R:
            c = W.unit(c) * min(1155 - R, max(np.linalg.norm(c), 745 + R))
        bubble(c, R, 3, 0.4 * n)
        if n == 3:                                              # and there she goes, with her knitting
            Q = 0.62; person(c - nn * 6, nn, W.unit(b_ + 0.3 * a_), Q, (((-60, 60, 60), (-24, 50, 96)), ((60, 60, 60), (24, 50, 96))), (((-24, -30, 74), (-26, -100, 90)), ((24, -30, 74), (26, -100, 90))), second, True, second, subject, second, "small aunt"); continue
        tree(c, R, n)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1130, d, W.BED)
    first(w, "small aunt", "tree tops")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, 200, 1070).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-760, 340, 720).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 1040, 300).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(620, -420, 820).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Bathtime", "membrane": "Blowintothisend", "cytoplasm": ("Bubbles", "even"), "sky": "Frost"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "StarMoss", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hummingbird", "Time"), ("Butterfly", "Space"), ("Ladybird", "Mass"), ("Firefly", "Charge"), ("Alucita", "Space"), ("Mayfly", "Time"))]
HIVES = []
