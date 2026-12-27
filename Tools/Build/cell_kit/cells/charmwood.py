"""A charm bracelet as big as a mountain, laid out in a ring round the core, with a whole wood hanging off it in pieces. A pine, an acorn, an owl, a leaf, and the cottage.

There is one link with nothing on it yet.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "charmwood"
SEED = 4463
NAME = "He Gives Her Another One Every Birthday"
DESCRIPTION = "The first one was the pine. She was one, she tried to eat it. Then it was the acorn, and then the toadstool, and he has never once told her what it is all for, he only says, you wait. And she has worn it in the bath. She has worn it up a drainpipe. She got the owl when she was six and it looks just like him. And this year it was a key, a very small one, and he said, that is the last one, that is all of it now, you can go in whenever you like. And she looked at it. She laid it out flat on the bed and she looked at the whole lot together. It was a wood. It had got a cottage in it. There was somebody in there with the kettle on. Fly in through the links, round the light, out along the key, and see if you can find the door that it goes to. She has put her shoes on."
ORIGIN = {
    "maker": "a grandfather who is good with a small file",
    "today": "a flora has been round twice and wants a go of the owl",
    "needs": "a flora thinks the empty link is for it",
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
    X = -S; F = W.unit(G + 0.30 * U + 0.22 * X); A = W.unit(np.cross(U, F)); A = A if A @ X > 0 else -A; B = np.cross(F, A); B = B if B @ U > 0 else -B; at = lambda a: A * math.cos(a) + B * math.sin(a)
    N = 20; R = 640
    for i in range(N):                                          # the links go in and out of one another
        v = math.tau * i / N - 0.5 * math.pi; d = at(v); t = -A * math.sin(v) + B * math.cos(v); o = d if i % 2 == 0 else F
        pts = [d * R + t * 128 * math.copysign(abs(math.cos(q)) ** 0.75, math.cos(q)) + o * 50 * math.copysign(abs(math.sin(q)) ** 0.75, math.sin(q)) for q in np.linspace(0, math.tau, 25)]
        rod_(pts, 25, 21, subject, "great links", 38)
    kinds = ("pine", "acorn", "toadstool", "hut", "leaf", "owl", "log", "heart", "key")
    for m, kind in enumerate(kinds):                            # one for every birthday, and one link with nothing on it
        v = -0.5 * math.pi + math.tau * 2 * (m - 4) / N; d = at(v); u = -d; x = -A * math.sin(v) + B * math.cos(v); b = d * 1130
        rod_([d * 712 + x * 26 * math.cos(q) + d * 30 * math.sin(q) for q in np.linspace(0, math.tau, 9)], 17, 15, subject, "great rings", 24)
        if kind == "pine":
            w.part = "great trunk"; T.stem(w, W.resample([b, b + u * 90], 30), lambda s: 24, 6, 30, second, thick=12)
            for k, (y, r) in enumerate(((90, 150), (165, 122), (240, 92), (306, 60))):
                w.part = "great pine"; T.sheet(w, lambda q, z: b + u * (y + 96 * (1 - z)) + (x * math.cos(q) + F * math.sin(q)) * r * (0.16 + 0.84 * z) * (1 + 0.07 * z * math.cos(8 * q)), np.linspace(0, math.tau, 17), np.linspace(0, 1, 4), leaf_, thick=12)
        elif kind == "acorn":
            c = d * 930; solid(c, (x, u, F), (116, 160, 116), 130, (32, 13, 32), lambda e: leaf_, "great acorn", keep=lambda e: e[1] < 0.18); solid(c + u * 34, (x, u, F), (142, 132, 142), 100, (34, 15, 34), lambda e: second, "great cups", keep=lambda e: e[1] > 0.05)
        elif kind == "toadstool":
            w.part = "great toadstool"; T.stem(w, W.resample([b, b + u * 100, b + u * 200], 32), lambda s: 44 - 12 * s, 8, 32, leaf_, thick=12)
            solid(b + u * 190, (x, u, F), (205, 165, 205), 190, (34, 15, 34), lambda e: second, "great cap", keep=lambda e: e[1] > -0.06)
            for k in range(9):
                e = np.array(W.unit(P(math.cos(k * W.GOLDEN) * 0.8, 0, math.sin(k * W.GOLDEN) * 0.8))); q = 0.35 + 0.08 * k; n = W.unit(x * math.cos(k * W.GOLDEN) * q + F * math.sin(k * W.GOLDEN) * q + u * 0.8); w.part = "great spots"; w.plate(b + u * 190 + (x * (n @ x) * 205 + F * (n @ F) * 205 + u * (n @ u) * 165) * 1.0 + n * 24, n, x, (36, 14, 36), subject)
        elif kind == "hut":
            hut(b + u * 20, u, x, 190)
        elif kind == "leaf":
            wd = lambda s: 160 * math.sin(math.pi * s ** 0.8) * (1 + 0.22 * math.cos(8 * math.pi * s)); w.part = "great leaf"
            T.sheet(w, lambda s, z: d * (770 + 350 * s) + x * z * wd(s) + F * (26 * z * z - 12), np.linspace(0.03, 0.97, 13), np.linspace(-1, 1, 9), leaf_, thick=12)
            rod_([d * (740 + 370 * s) - F * 30 for s in np.linspace(0, 1, 9)], 19, 15, second, "great vein", 34); rod_([d * (770 + 340 * s) + F * 20 for s in np.linspace(0, 1, 9)], 19, 15, second, "great vein", 34)
        elif kind == "owl":
            c = d * 945; solid(c, (x, u, F), (134, 172, 112), 190, (33, 14, 33), lambda e: leaf_, "great owl")
            for s in (-1, 1):
                p = c + u * 74 + x * s * 54 + F * 112; w.part = "great eyes"
                for k in range(8):
                    q = math.tau * k / 8; w.plate(p + (x * math.cos(q) + u * math.sin(q)) * 38, F, -x * math.sin(q) + u * math.cos(q), (15, 15, 27), second)
                w.plate(p + F * 8, F, u, (30, 15, 30), subject); w.part = "great owl"; w.plate(c + u * 184 + x * s * 86, F, W.unit(u + x * s * 0.5), (30, 22, 62), leaf_)
            w.part = "great eyes"; w.plate(c + u * 36 + F * 132, W.unit(F + 0.4 * u), u, (24, 18, 46), subject)
        elif kind == "log":
            c = d * 930
            for r in (34, 74, 114):
                rod_([c + (x * math.cos(q) + d * math.sin(q)) * r * (1 + 0.05 * math.sin(3 * q)) for q in np.linspace(0, math.tau, 7 + r // 6)], 24, 40, second, "great log", 32)
            rod_([c + (x * math.cos(q) + d * math.sin(q)) * 156 for q in np.linspace(0, math.tau, 33)], 30, 66, leaf_, "great log bark", 33)
        elif kind == "heart":
            c = d * 925; hp = lambda q, r: c + x * r * 9.6 * 16 * math.sin(q) ** 3 / 16 * 1.0 + u * r * 9.6 * (13 * math.cos(q) - 5 * math.cos(2 * q) - 2 * math.cos(3 * q) - math.cos(4 * q)) / 16
            for r, tm in ((17.5, subject), (11.0, second), (5.2, subject)):
                rod_([hp(q, r) for q in np.linspace(0, math.tau, 41)], 27, 34, tm, "great heart", 32)
        else:
            c = d * 830; rod_([c + (x * math.cos(q) + d * math.sin(q)) * 72 for q in np.linspace(0, math.tau, 25)], 32, 30, second, "great key", 34); rod_([d * 924, d * 1140], 34, 30, second, "great key", 36)
            for q, l in ((1040, 76), (1084, 54), (1126, 82)):
                w.part = "great key"; w.plate(d * q + x * (20 + l / 2), F, x, (26, 28, l), second)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 900, d, W.BED)
    first(w, "great spots")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-40, 20, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-760, 240, 760).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 960, 460).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(640, -420, 780).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Beekeeper", "membrane": "Squirrels", "cytoplasm": ("Wheredidiputit", "even"), "sky": "Snowfirs"}
FLORA = [
    {"species": "Gentian", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Kingfisher", "Time"), ("Firefly", "Space"), ("Scarab", "Mass"),
    ("Moth", "Charge"), ("Cicada", "Space"), ("Wisp", "Time"))]
HIVES = []
