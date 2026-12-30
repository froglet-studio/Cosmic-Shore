"""A wooden boy who has told a very small lie, and his nose has gone right round the core. It got bark on it after the first bit, and then twigs, and then it came out in leaf. It comes round behind him and goes up over his own hat.

There is a bird sitting on four eggs, about halfway.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "longnose"
SEED = 4691
NAME = "It Was Like That Before"
DESCRIPTION = "He was asked who had the jam. It was only a small jam. And he said that he did not know, and it went out as far as a carrot. So he said that there was not any jam. And then he said that there had been a goose. You have to feel for him, because it was the goose that did it. He got as far as what the goose was wearing. It went past the window and over the pond and round the light, and by then it was spring, and it did what they do. There is a wren in it. There is a man who came to have a look at it with a saw, and he has sat down and got his sandwiches out, because it is a nice bit of shade. Did you eat the jam. He is thinking about it. Everybody has gone very quiet. Fly along the front of it from the end of his face, round the light, in and out of the twigs, past the nest, and up behind him and over his hat. Say it was you. Go on."
ORIGIN = {
    "maker": "a boy, a pot of jam and a goose that was never there",
    "today": "a flora has moved into the nose at the far end and thinks it is a tree",
    "needs": "a flora saw the goose too, it says, if anybody asks",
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
    X = -S; nn = W.unit(U + 0.50 * G + 0.10 * X); a_ = W.unit(X - nn * (X @ nn)); b_ = np.cross(nn, a_); b_ = b_ if b_ @ G > 0 else -b_; at = lambda a: a_ * math.cos(a) + b_ * math.sin(a)
    A0 = 2.62; HC = at(A0) * 800 + U * 90; fw = at(A0 - math.pi / 2) + 0.30 * G; fw = W.unit(fw - U * (fw @ U)); sd = np.cross(U, fw); SZ = (196, 236, 200)
    def face(a, e, k=1.0):                                      # a across from his nose, e up
        c = math.cos(e); ck = 1 + 0.07 * math.exp(-((e + 0.28) / 0.3) ** 2) * math.cos(a) ** 2
        return HC + (sd * math.sin(a) * c * SZ[0] * ck + U * math.sin(e) * SZ[1] + fw * math.cos(a) * c * SZ[2] * ck) * k
    w.part = "great head"; T.sheet(w, lambda a, e: face(a, e), np.linspace(-math.pi, math.pi, 37), np.linspace(-1.42, 0.86, 17), subject, thick=10)
    CUP = lambda a, e: face(a, e, 1.13 + 0.03 * math.cos(9 * a) * math.sin(9 * e)); w.part = "great acorn cup"; T.sheet(w, CUP, np.linspace(-math.pi, math.pi, 33), np.linspace(0.66, 1.50, 9), second, thick=14)
    rod_([face(a, 0.62, 1.17) for a in np.linspace(-math.pi, math.pi, 41)], 40, 34, second, "great cup rim", 34)
    rod_([HC + U * 262, HC + U * 316 + sd * 10, HC + U * 356 + sd * 40], 34, 34, second, "great cup stalk", 32)
    for i in range(22):                                         # hair, sticking out from under it
        a = 0.75 + (math.tau - 1.5) * i / 21; w.part = "great hair"
        for j in range(2):
            p = face(a, 0.44 - 0.24 * j, 1.09 + 0.05 * j); o = W.unit(p - HC); w.plate(p, o, W.unit(-U + 0.3 * math.sin(3 * i) * np.cross(U, o) + 0.35 * o), (46, 12, 66), leaf_)
    for e in (-1, 1):
        c = face(e * 0.50, 0.20, 1.03); o = W.unit(c - HC); x = W.unit(np.cross(U, o)); y = np.cross(o, x); w.part = "great eyes"
        for i in range(-2, 3):
            for j in range(-2, 3):
                if i * i + j * j < 7:
                    w.plate(c + x * i * 21 + y * j * 24 + o * (12 - 1.2 * (i * i + j * j)), o, y, (20, 12, 23), leaf_)
        rod_([c + (x * math.cos(a) * 72 + y * math.sin(a) * 82) + o * 34 for a in np.linspace(0, math.tau, 19)], 15, 18, second, "great eye rims", 24)
        w.part = "great pupils"; w.plate(c + x * 16 + y * 10 + o * 30, o, y, (34, 14, 40), second)
        rod_([c + x * z * 62 + y * (122 - 0.006 * (z * 62) ** 2 - z * e * 14) + o * 44 for z in np.linspace(-1, 1, 6)], 24, 18, second, "great brows", 28)
        w.part = "great cheeks"; w.plate(face(e * 0.86, -0.22, 1.05), W.unit(face(e * 0.86, -0.22) - HC), U, (56, 12, 56), leaf_)
        rod_([face(e * 0.52, v, 1.045) for v in np.linspace(-0.50, -1.15, 6)], 13, 14, second, "great jaw", 26)      # the hinge in his chin
        c = face(e * 1.62, 0.0, 1.06); rod_([c + (fw * math.cos(a) * 34 + U * math.sin(a) * 50) for a in np.linspace(0, math.tau, 12)], 26, 26, subject, "great ears", 26)
    rod_([face(a, -0.50 + 0.05 * math.sin(6 * a), 1.05) for a in np.linspace(-0.52, 0.52, 9)], 22, 16, second, "great mouth", 26)
    NK = HC - U * 236                                           # his ruff, and his best jacket
    w.part = "great ruff"; T.sheet(w, lambda a, r: NK - U * (8 + 26 * math.cos(11 * a) * r - 20 * r) + (sd * math.cos(a) + fw * math.sin(a)) * (92 + 138 * r), np.linspace(0, math.tau, 67), np.linspace(0, 1, 4), leaf_, thick=10)
    w.part = "great jacket"; T.stem(w, W.resample([NK - U * 34, NK - U * 130 + at(A0) * -4, NK - U * 260 - at(A0) * 20, NK - U * 390 - at(A0) * 60], 28), lambda s: 104 + 52 * s, 17, 28, second, thick=13)
    for k in range(4):
        p = NK - U * (84 + 78 * k) + fw * (128 + 14 * k); w.part = "great buttons"; w.plate(p, fw, U, (38, 14, 38), leaf_)
    q0, q1 = A0 - 0.21, A0 - math.tau + 0.36                              # and his nose has gone right round
    NC = lambda s: at(q0 + (q1 - q0) * s) * (806 + 26 * math.sin(9 * s) + 60 * max(0, s - 0.86) / 0.14) + U * (72 - 58 * math.sin(math.pi * min(1, 3 * s) / 2) * (1 if s < 0.34 else max(0, 1 - (s - 0.34) * 3)) + 22 * math.sin(13 * s) + 620 * max(0, (s - 0.80) / 0.20) ** 1.5)
    nr = lambda s: 60 - 34 * s - 6 * max(0, 0.03 - s) / 0.03
    ns = [NC(s) for s in np.linspace(0, 1, 121)]
    w.part = "great nose"; T.stem(w, W.resample(ns, 32), lambda s: nr(s), 12, 32, subject, thick=12)
    for k in range(5):                                          # rings in it, like a carrot has
        s = 0.018 + 0.05 * k; c = NC(s); t = W.unit(NC(s + 0.01) - c); x = W.unit(np.cross(U, t)); y = np.cross(t, x); rod_([c + (x * math.cos(a) + y * math.sin(a)) * (nr(s) + 13) for a in np.linspace(0, math.tau, 17)], 16, 14, second, "great nose rings", 24)
    for k in range(46):                                         # and then twigs, and then it came out in leaf
        s = 0.17 + 0.82 * (k / 45) ** 0.92; c = NC(s); t = W.unit(NC(min(1, s + 0.01)) - NC(s - 0.01)); x = W.unit(np.cross(U, t)); y = np.cross(t, x); a = 1.57 + 1.35 * math.sin(2.4 * k) if k % 5 else -1.2; d = W.unit(x * math.cos(a) + y * math.sin(a) + 0.7 * t); L = (90 + 190 * min(1, 1.6 * (s - 0.12))) * (0.8 + 0.25 * math.sin(3.7 * k))
        b = c + (x * math.cos(a) + y * math.sin(a)) * nr(s); pts = [b + d * L * v + U * L * 0.35 * v * v for v in np.linspace(0, 1, 6)]
        rod_(pts, 20 - 6 * (k % 2), 18, second, "great twigs", 34)
        for j in range(int(3 + 6 * min(1, 1.5 * (s - 0.15)))):
            v = 0.35 + 0.65 * (j + 1) / 9 if L > 150 else 0.4 + 0.2 * j; p = b + d * L * v + U * L * 0.35 * v * v; z = 2.4 * j + k; e_ = W.unit(np.cross(d, y + 0.2 * x)) * math.cos(z) + W.unit(np.cross(d, x + 0.1 * y)) * math.sin(z); g = W.unit(e_ + 0.6 * d); m = W.unit(np.cross(g, np.cross(U + 0.3 * e_, g)))
            for h in range(2):
                w.part = "great leaves"; w.plate(p + g * (30 + 42 * h), m, g, ((50, 34)[h], 11, 42), leaf_)
    s = 0.40; c = NC(s); t = W.unit(NC(s + 0.01) - c); x = W.unit(np.cross(U, t)); nb = c + U * (nr(s) + 34)      # four eggs, about halfway
    for r, h in ((66, 0), (82, 22), (90, 46)):
        rod_([nb + (x * math.cos(a) + t * math.sin(a)) * (r + 5 * math.sin(5 * a)) + U * h for a in np.linspace(0, math.tau, 19)], 26, 24, second, "great nest", 28)
    for k in range(4):
        solid(nb + (x * math.cos(1.57 * k) + t * math.sin(1.57 * k)) * 30 + U * 40, (x, t, U), (18, 18, 25), 8, (15, 11, 15), lambda e: leaf_, "great eggs")
    w.part = "great bird"; bird(w, nb + U * 104, W.unit(-t + 0.2 * x), U, 150, second, subject)
    s = 0.27; c = NC(s); t = W.unit(NC(s + 0.01) - c); x = W.unit(np.cross(U, t)); x = x if x @ G > 0 else -x; Q = 0.92; person(c + U * (nr(s) + 34), U, W.unit(x - 0.1 * t), Q, (((-70, 60, 60), (-26, 60, 104)), ((70, 60, 60), (26, 60, 104))), (((-26, -14, 88), (-28, -96, 96)), ((26, -14, 88), (28, -96, 96))), leaf_, True, second, leaf_, second, "great man")
    sw = c + t * 190 + U * (nr(s) + 30)
    for k in range(6):
        w.part = "great saw"; w.plate(sw + t * 34 * k + U * (10 - 4 * k), x, t, (54 - 5 * k, 11, 33), leaf_)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1130, d, W.BED)
    first(w, "great pupils", "great eyes", "great eye rims", "great cup rim", "great mouth", "great man")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, 430, 1010).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-500, 330, 980).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 1000, 360).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(700, 160, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Youmissedabit", "membrane": "Withastraw", "cytoplasm": ("Joinery", "even"), "sky": "Notwhereitwasput"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Upupa", "Time"), ("Alucita", "Space"), ("Longhorn", "Mass"),
    ("Midge", "Charge"), ("GiraffeWeevil", "Space"), ("Mouse", "Time"))]
HIVES = []
