"""An oak that got rather warm, looked both ways, and undid its bark down the front. It is holding it open like a coat, the whole height of the trunk, to let the air in, and the core is inside. Two people have just come round the corner with their hats on.

Nobody knows where to look.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "unbuttoned"
SEED = 5147
NAME = "It Got Rather Warm"
DESCRIPTION = "It has been wearing it since it was two. It is a very good one, it is about as thick as your arm, and it has got moss on the shoulders, and it does not come off, that is the whole idea of it. And then we had that Wednesday. There was not a breath. The cows had all gone and stood in the pond. The oak had a look down the lane, and it had a look up the lane, and there was nobody, there was only a wasp. So it undid the top one. And that was so nice that it undid the next one. And then it thought, oh, well, and it went all the way down and took hold of both sides and just stood there with it open, flapping it a bit, with its eyes shut. It is orange inside. Nobody had known that. And that is when they came round the corner, two of them, out for a walk, and all three of them have been stood there ever since, and one of them has said, lovely weather. Fly in at the front, where it is nice and cool, once round the light, up by the collar, and out through the leaves. Look straight ahead. Say that you are only passing."
ORIGIN = {
    "maker": "one Wednesday, when there was not a breath",
    "today": "a flora is fanning itself with a dock leaf",
    "needs": "a flora has seen it, and is never going to be able to unsee it",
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
    X = -S; at = lambda x, y, z=0: X * x + U * y + G * z
    o = lambda a: X * math.cos(a) + G * math.sin(a); wide = 1.02; lo, hi = -590, 390
    Rb = lambda a, y: 530 + 26 * math.sin(3 * a + 0.6) + 90 * max(0, (-y - 300) / 290) ** 2 - 30 * max(0, y / 390)
    ny, na = 17, 27
    for j in range(ny):                                         # it is orange underneath
        y = lo + (hi - lo) * (j + 0.5) / ny
        for i in range(na):
            a = math.pi / 2 + wide + (math.tau - 2 * wide) * (i + 0.5 * (j % 2) + 0.25) / na; p = at(0, y) + o(a) * Rb(a, y); w.part = "great trunk"; w.plate(p, o(a), U, (56, 13, 50), subject)
    for e in (-1, 1):                                           # opened like a coat
        a_h = math.pi / 2 + e * wide; T0 = np.cross(U, o(a_h)) * -e; T0 = T0 if T0 @ G > 0 else -T0
        def flap(u, y, lift=0):                                 # u goes from the hinge out to the edge, curling back like a page
            r = 330; turn = 0.10 + 1.55 * u; q0 = at(0, y) + o(a_h) * (Rb(a_h, y) + 8); d0 = W.unit(T0 * 0.55 + o(a_h) * 0.85); d1 = W.unit(np.cross(U, d0)); d1 = d1 if d1 @ (X * e) < 0 else -d1; return q0 + d0 * r * math.sin(turn) * 1.25 + d1 * -r * (1 - math.cos(turn)) * 0.8
        if e < 0:
            flapl = lambda u, y, F=flap: (F(u, y) + W.unit(F(1.0, y) - F(0.9, y)) * 34, W.unit(F(1.0, y) - F(0.9, y)))
        for j in range(16):
            y = lo + 40 + (hi - lo - 60) * (j + 0.5) / 16
            for i in range(9):
                u = (i + 0.5 * (j % 2) + 0.25) / 9; p = flap(u, y); a_ = W.unit(flap(u + 0.01, y) - p); nn = W.unit(np.cross(a_, U)); nn = nn if nn @ (p - at(0, y)) > 0 else -nn
                if np.linalg.norm(p) < 1085:
                    w.part = "great lining"; w.plate(p, nn, U, (50, 10, 52), subject); k = math.sin(5.1 * i + 2.3 * j) * 14; w.part = "great coat"
                    for m in (-1, 1):                           # the outside is another matter
                        q1 = p + nn * (34 + k * m * 0.6) + a_ * 14 * m * 1.0 + U * 10 * m
                        if np.linalg.norm(q1) < 1118:
                            w.plate(q1, W.unit(nn + a_ * 0.45 * m), W.unit(U + 0.2 * m * a_), (20, 17, 56), second)
    for j in range(5):                                          # up by the collar it is still wearing the rest
        y = hi + 34 + 44 * j
        for i in range(30):
            a = math.tau * (i + 0.5 * (j % 2)) / 30; R = 500 - 34 * j
            for m in (0,):
                w.part = "great collar"; w.plate(at(0, y) + o(a) * (R + 14 * math.sin(5 * i + 3 * j)), W.unit(o(a) + 0.35 * U + 0.4 * math.sin(7 * i + j) * np.cross(U, o(a))), U, (46, 22, 46), second)
    for k in range(9):                                          # and it has never stopped being a tree
        a = math.tau * (k + 0.5) / 9; b = 0.25 * math.sin(2 * k); s0 = [at(0, 540) + o(a) * 330, at(0, 640) + o(a) * 430, at(0, 690 + 40 * math.sin(3 * k)) + o(a + b) * 600, at(0, 660 + 60 * math.sin(3 * k)) + o(a + b) * 760]; w.part = "great boughs"; T.stem(w, W.resample(s0, 29), lambda s: 46 - 28 * s, 7, 29, second, thick=13)
        for c, R in ((s0[-1] + U * 30, 150), (s0[2] + U * 76, 120), (at(0, 830) + o(a) * 330, 110)):
            for j in range(34):
                f = np.asarray(W.fibonacci(34)[j]); f = W.unit(X * f[0] + U * f[1] + G * f[2]); p = c + f * R - U * (f @ U) * R * 0.42
                if 480 < np.linalg.norm(p) < 1120:
                    w.part = "great leaves"; w.plate(p, W.unit(f + 0.5 * U), T.round_about(f, 2.1 * j + k), (R * 0.40, 13, R * 0.44), leaf_)
    for k in range(20):                                         # roots
        a = math.tau * (k + 0.5) / 20
        rod_([at(0, -580) + o(a) * 600, at(0, -610) + o(a) * 690, at(0, -650) + o(a) * (770 + 40 * math.sin(3 * k))], 44, 24, subject, "great roots", 40)
    for i in range(170):
        a = i * W.GOLDEN; r = 940 * math.sqrt((i + 0.5) / 170); p = at(0, -690 - 0.00012 * r * r) + o(a) * r
        if np.linalg.norm(p) < 1115:
            w.part = "great ground"; w.plate(p, W.unit(U + 0.05 * math.sin(i) * X), T.round_about(U, a), (84, 11, 84), leaf_ if i % 3 else second)
    for k, (x, z) in enumerate(((-250, 800), (-130, 850))):     # out for a walk
        c = at(x, -560, z); f = W.unit(-G * 0.9 + X * (0.2 if k else 0.9)); sd = np.cross(U, f); solid(c, (sd, U, f), (34, 56, 28), 28, (22, 12, 24), lambda e: (leaf_, subject)[k], "small people"); h = c + U * 90; solid(h, (sd, U, f), (27, 29, 28), 18, (19, 11, 20), lambda e: (subject, leaf_)[k], "small people"); w.part = "small hats"; w.plate(h + U * 28, U, sd, (76, 12, 76), leaf_); w.plate(h + U * 46, U, sd, (40, 22, 40), leaf_)
        for e in (-1, 1):
            rod_([c - U * 46 + sd * e * 15, c - U * 112 + sd * e * 18], 22, 22, second, "small people", 36); rod_([c + U * 28 + sd * e * 34, c - U * 20 + sd * e * 50, c - U * 50 + sd * e * 42 + f * 30], 15, 15, (leaf_, subject)[k], "small people", 30)
    for j in range(9):                                          # it undid the top one, and then the next one
        y = hi - 40 - 100 * j; p = flapl(1.0, y); w.part = "small buttons"; w.plate(p[0], p[1], U, (40, 26, 40), leaf_)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1130, d, W.BED)
    first(w, "small people", "small hats", "small buttons")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(30, -20, 1115).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-560, 120, 960).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(320, 560, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(160, -430, 1000).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Smallbucket", "membrane": "Racecourse", "cytoplasm": ("Wardrobe", "even"), "sky": "Nutgatherers"}
FLORA = [
    {"species": "Lavender", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hedgehog", "Time"), ("Swallow", "Space"), ("Fox", "Mass"), ("Bee", "Charge"), ("Siskin", "Space"), ("Butterfly", "Time"))]
HIVES = []
