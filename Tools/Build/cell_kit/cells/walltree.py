"""One sycamore standing by itself in a dip, where an old wall comes down one hill and goes up the next. The core is in the dip, and the tree has got its arms round it.

Everybody has a photograph of it.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "walltree"
SEED = 5239
NAME = "Everybody Knew That Tree"
DESCRIPTION = "There was a hill, and there was another hill, and in between there was a tree. That was all that it was. The Romans did the wall, and they went straight down one side and straight up the other, because they were like that, and about three hundred years ago a seed came down in the bottom, out of the wind. And it was the only one. So people started walking to it. They would say, we will go as far as the tree. They had their sandwiches there. They scattered people there. There were about four hundred people who had been asked to marry somebody under it and most of them had said yes. And one night in a storm there was a noise, and in the morning there were two hills. Well, everybody stood about. And nobody said very much. But you cannot do that to a sycamore, it had thrown seeds everywhere, there are forty-nine of them in pots. And there are green bits, coming up, all round the edge. So this is how it was, and it is how it is going to be. Fly in along the wall, down the hill as fast as you like, through the branches, and up the other side."
ORIGIN = {
    "maker": "a place where everybody had their sandwiches",
    "today": "a flora was out of the wind for three hundred years",
    "needs": "a flora is one of forty-nine and has not got the hang of it yet",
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
    X = -S; at = lambda x, y, z: X * x + U * y + G * z
    ridge = lambda x: -655 + 1180 * min(1, abs(x) / 1000) ** 2.0
    land = lambda x, z: ridge(x) - 0.62 * abs(z) - 130 * (z / 500) ** 2 + 12 * math.sin(x / 90 + z / 70)
    for i in range(-19, 20):                                    # two hills
        for j in range(-9, 10):
            x, z = 56 * (i + 0.5 * (j % 2)), 58 * j; p = at(x, land(x, z), z)
            if 470 < np.linalg.norm(p) < 1104:
                tx = at(1, (land(x + 9, z) - land(x - 9, z)) / 18, 0); tz = at(0, (land(x, z + 9) - land(x, z - 9)) / 18, 1); n = W.unit(np.cross(tz, tx)); n = n if n @ U > 0 else -n
                w.part = "great hills"; w.plate(p, n, W.unit(tx), (52, 12, 50 * np.linalg.norm(tx)), leaf_)
    xs = [x for x in np.arange(-1000, 1001, 5.0)]; run = W.resample([at(x, ridge(x) + 40, 0) for x in xs], 46)       # they were like that
    for i, (a, b) in enumerate(zip(run, run[1:])):
        m = (a + b) / 2; t = W.unit(b - a); n = np.cross(G, t); n = n if n @ U > 0 else -n
        if abs(m @ X) < 96 or np.linalg.norm(m + n * 90) > 1108:
            continue
        for lay in range(2):
            for e in (-1, 1):
                w.part = "great wall"; w.plate(m + n * 38 * lay + G * e * 27 + t * (11 if lay else -11), n, t, (48, 32, 40), second)
        w.plate(m + n * 72, n, t, (76, 14, 41), second)
    fork = at(0, -560, 0); w.part = 'great trunk'; T.stem(w, [at(0, -690, 0), at(0, -620, 0), fork], lambda t: 82 - 14 * t, 10, 44, second, thick=16)
    for i in range(7):                                          # it has got its arms round it
        v = math.tau * (i + 0.5) / 7; o = X * math.cos(v) * 1.0 + G * math.sin(v) * 0.8
        pts = [fork, at(0, -500, 0) + o * 170, at(0, -330, 0) + o * 400, at(0, -60, 0) + o * 560, at(0, 240, 0) + o * 560, at(0, 500, 0) + o * 380]
        T.stem(w, pts, lambda t: 44 - 26 * t, 7, 46, second, thick=13)
    lumps = []
    for i, e in enumerate(W.fibonacci(96)):                     # and that is what everybody drew
        e = np.asarray(e); d = X * e[0] + U * e[1] + G * e[2]
        if e[1] < -0.30 or (d @ W.unit(G + U * 0.12)) > 0.80 or (d @ W.unit(G * 0.5 - X)) > 0.95:
            continue
        lumps.append((X * e[0] * 780 + U * (e[1] * 740 + 80) + G * e[2] * 640, 150 + 30 * math.sin(2.4 * i)))
    for i, (c, r) in enumerate(lumps):
        near = [q for k, q in enumerate(lumps) if k != i and np.linalg.norm(q[0] - c) < 360]
        for e in W.fibonacci(38):
            e = np.asarray(e); p = c + e * r
            if ok(p) and all(np.linalg.norm(p - a) > b * 0.93 for a, b in near):
                w.part = "great crown"; w.plate(p, W.unit(e + 0.25 * np.array([math.sin(p[0]), math.sin(p[1]), math.sin(p[2])])), T.round_about(W.unit(e), p[0]), (50, 11, 62), subject)
    for i in range(24):                                         # there are green bits, coming up
        v = math.tau * i / 24; x, z = 150 * math.cos(v), 150 * math.sin(v); b = at(x, land(x, z) + 14, z); w.part = "small shoots"
        w.plate(b + U * 24, X, U, (10, 10, 42), subject); w.plate(b + U * 52 + X * 12, W.unit(U - X * 0.5), X, (20, 9, 26), subject)
    for x, z, k in ((-430, 250, 0), (-360, 262, 1), (520, 210, 2), (640, -190, 0)):     # we will go as far as the tree
        g = at(x, land(x, z), z); up = U; sd = X; f = G; dm = (subject, second, subject)[k]
        for e in (-1, 1):
            w.part = "small walkers"; w.plate(g + up * 30 + sd * e * 12, f, up, (13, 14, 50), second)
        solid(g + up * 88, (sd, up, f), (25, 38, 20), 20, (18, 11, 19), dm, "small walkers"); solid(g + up * 148, (sd, up, f), (20, 21, 20), 13, (15, 10, 15), second if dm == subject else subject, "small walkers")
    for i in range(9):                                          # and some sheep who live here
        x, z = (-700, -640, -560, 300, 380, 720, 800, -820, 460)[i], (170, 260, 120, 300, 230, 120, 210, 90, 330)[i]; g = at(x, land(x, z) + 40, z)
        if np.linalg.norm(g) < 1080:
            solid(g, (X, U, G), (38, 26, 25), 16, (24, 13, 24), second, "small sheep"); w.part = "small sheep"; w.plate(g + X * 44 + U * 12, X, U, (20, 18, 26), subject)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "small walkers", "small sheep", "small shoots")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(30, 150, 1080).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-700, 200, 800).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(100, 1040, 300).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(260, -420, 960).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Linked", "membrane": "Geese", "cytoplasm": ("Samara", "even"), "sky": "Afterglow"}
FLORA = [
    {"species": "Haircap", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "CottonGrass", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Time"), ("Swallow", "Space"), ("Owl", "Space"), ("Kestrel", "Charge"), ("Hedgehog", "Mass"), ("Bee", "Time"))]
HIVES = []
