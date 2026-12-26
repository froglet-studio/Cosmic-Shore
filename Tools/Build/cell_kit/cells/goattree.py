"""A thorny tree on a hot hillside with eleven goats standing in it. They are standing on the branches as if that was where goats live. The core is in the middle of the tree, in the shade.

The one at the top will not say how it is going to get down.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "goattree"
SEED = 5297
NAME = "There Are Goats in It"
DESCRIPTION = "It is an ordinary tree. It has got thorns as long as your finger, and a small hard fruit about the size of an olive, and a view. And you look at it, and you think, those are big birds. And one of them looks round. There are eleven goats up there. They are not stuck. They are not hanging on, they are just standing there, on a branch about as thick as your arm, all facing different ways, like people who are waiting for different buses. They have walked up. It is dry down on the ground and all the fruit is up here, so one morning somebody had a go. And they eat the fruit, and later on they spit the stones out, and there you are, that is another tree. Nobody taught them. There is a boy who is meant to be looking after them. He has got a hat on and he has gone to sleep. He has counted them twice, it is best if you count the feet. Fly in over the boy, up through the middle, from goat to goat, and do not make a sudden noise. They will all look at you."
ORIGIN = {
    "maker": "a goat that wanted to see what was at the top",
    "today": "a flora has got four goats on it and is being very polite",
    "needs": "a flora was spat out here on a Wednesday",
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
    def crown(lumps, n, plate, dom, tag):                       # leaves on the outside only
        for i, (c, r) in enumerate(lumps):
            near = [q for k, q in enumerate(lumps) if k != i and np.linalg.norm(q[0] - c) < q[1] + r]
            for e in W.fibonacci(int(n * (r / 150) ** 2) + 6):
                e = np.asarray(e); p = c + e * r
                if ok(p) and all(np.linalg.norm(p - a) > b * 0.93 for a, b in near):
                    w.part = tag; w.plate(p, W.unit(e + 0.22 * np.array([math.sin(p[0]), math.sin(p[1]), math.sin(p[2])])), T.round_about(W.unit(e), p[0]), plate, dom)
    def folk(g, up, f, k, a, b, Q=1.0):                         # somebody, standing about
        f = W.unit(f - up * (f @ up)); sd = np.cross(up, f); solid(g + up * 58 * Q, (sd, up, f), (27 * Q, 52 * Q, 22 * Q), 24, (19 * Q, 12, 23 * Q), a, "small people"); solid(g + up * 132 * Q, (sd, up, f), (22 * Q, 23 * Q, 22 * Q), 14, (16 * Q, 11, 17 * Q), b, "small people")
        for e in (-1, 1):
            h = (70, 128, 40)[(k + (e > 0)) % 3]; rod_([g + up * 88 * Q + sd * e * 26 * Q, g + up * (66 + h * 0.2) * Q + sd * e * 52 * Q + f * 16 * Q, g + up * h * Q + sd * e * 50 * Q + f * 44 * Q], 13, 12, a, "small people", 28)
    X = -S; at = lambda x, y, z: X * x + U * y + G * z; ring = lambda v: X * math.cos(v) + G * math.sin(v)
    def goat(b, f, Q, k, dom, horn):                            # four feet, all on the one branch
        up = U; f = W.unit(f - up * (f @ up)); sd = np.cross(up, f); c = b + up * 104 * Q
        solid(c, (sd, up, f), (33 * Q, 37 * Q, 70 * Q), 42, (25 * Q, 13, 27 * Q), dom, "great goats")
        for e in (-1, 1):
            for h in (-1, 1):
                rod_([c + sd * e * 20 * Q + f * h * 46 * Q - up * 26 * Q, b + sd * e * 11 * Q + f * h * (30 if k % 2 else 50) * Q + up * 10], 15 * Q, 14, dom, "great goats", 30)
        dn = (0, 0, 60, 0, -20)[k % 5]; n0, n1 = c + f * 58 * Q + up * 20 * Q, c + f * (104 + dn * 0.3) * Q + up * (92 - dn) * Q; rod_([n0, n1], 32 * Q, 28 * Q, dom, "great goats", 28)
        hf = W.unit(f + sd * (0.0, 0.8, -0.7, 0.4, -0.3)[k % 5] - up * 0.25); hs = np.cross(up, hf); h = n1 + hf * 26 * Q + up * 12 * Q; solid(h, (hs, up, hf), (18 * Q, 20 * Q, 34 * Q), 18, (17 * Q, 11, 18 * Q), dom, "great goats")
        for e in (-1, 1):
            rod_([h + hs * e * 13 * Q + up * 22 * Q - hf * 8 * Q, h + hs * e * 22 * Q + up * 58 * Q - hf * 24 * Q, h + hs * e * 34 * Q + up * 72 * Q - hf * 60 * Q], 13, 13, horn, "small horns", 26); w.part = "small ears"; w.plate(h + hs * e * 32 * Q + up * 6 * Q - hf * 14 * Q, up, hs, (13 * Q, 9, 30 * Q), horn)
        w.part = "small ears"; w.plate(h + hf * 16 * Q - up * 34 * Q, hf, up, (12 * Q, 9, 30 * Q), horn); w.plate(c - f * 76 * Q + up * 34 * Q, f, up, (13 * Q, 9, 32 * Q), horn)
    w.part = "great trunk"
    for i in range(3):
        v = math.tau * i / 3; T.stem(w, [at(0, -930, 0) + ring(v) * 150, at(0, -790, 0) + ring(v + 0.7) * 74, at(0, -650, 0) + ring(v + 1.5) * 80, at(0, -540, 0) + ring(v + 2.1) * 170], lambda t: 60 - 8 * t, 8, 44, second, thick=14)
    ON = ((-790, -270, 190, 1), (-650, 40, 330, -1), (-800, 330, 20, 1), (-430, 560, 130, -1), (30, 640, -110, 1), (450, 520, 190, -1), (780, 250, 40, 1), (650, -60, 340, -1), (800, -350, 90, -1), (-360, 250, -640, 1), (420, -10, -650, -1))
    BO, lumps = [], []
    for j, (x, y, z, s) in enumerate(ON):                       # about as thick as your arm
        p = at(x, y, z); f = W.unit(X * s + G * 0.35 * math.sin(2 * j)); goat(p, f, (1.40, 1.30, 1.22)[j % 3], j, subject, leaf_)
        m1 = W.unit(p * 0.45 - U * 560) * 590; m2 = W.unit(p - U * 260) * max(570, np.linalg.norm(p) * 0.86); q = p - U * 26
        BO.append([at(0, -560, 0) + W.unit(at(x, 0, z)) * 90, m1, m2, q - f * 170 - U * 40, q - f * 90, q + f * 110, q + f * 190 + U * 24]); lumps += [(q + f * 270 + U * 40, 78), (q - f * 230 - U * 20, 66)]
    for pts in BO:
        w.part = "great boughs"; T.stem(w, [p if np.linalg.norm(p) > 540 or k == 0 else W.unit(p) * 540 for k, p in enumerate(pts)], lambda t: 40 - 24 * t, 6, 46, second, thick=12)
    for i, (c, r) in enumerate(lumps):                          # thorns as long as your finger
        for k, e in enumerate(W.fibonacci(int(r / 3.2))):
            e = np.asarray(e); p = c + e * r * (0.6 + 0.4 * (k % 2))
            if ok(p) and min(np.linalg.norm(p - at(*o[:3]) - U * 150) for o in ON) > 190:
                w.part = "great leaves"; w.plate(p, W.unit(e + U * 0.6), T.round_about(W.unit(e + U * 0.6), i + k), (30, 11, 62), leaf_)
    for i in range(170):
        t = i * W.GOLDEN; R = 175 + 690 * math.sqrt((i + 0.5) / 170); p = ring(t) * R - U * (800 - 0.10 * R + 14 * math.sin(R / 40))
        if np.linalg.norm(p) < 1096:
            w.part = "great hillside"; w.plate(p, W.unit(U + 0.10 * math.sin(3 * i) * X), T.round_about(U, t), (54, 12, 60), leaf_)
    b = at(-260, -735, 560); solid(b, (U, G, X), (26, 28, 74), 26, (24, 12, 26), leaf_, "small boy"); solid(b + X * 104 + U * 6, (X, U, G), (26, 25, 25), 14, (18, 11, 19), second, "small boy"); w.part = "small boy"; w.plate(b + X * 116 + U * 36, W.unit(U + X * 0.5), G, (78, 11, 78), subject)
    for e in (-1, 1):
        rod_([b - X * 70 + G * e * 14, b - X * 130 + G * e * 26 + U * (30 if e > 0 else 0), b - X * 190 + G * e * 18], 17, 15, second, "small boy", 32)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "small boy", "small horns", "small ears")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(20, 60, 1090).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-660, 220, 840).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(240, 1030, 340).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(300, -380, 980).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Nest", "membrane": "Contours", "cytoplasm": ("Burr", "even"), "sky": "Afterglow"}
FLORA = [
    {"species": "Cholla", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Lavender", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gecko", "Time"), ("Swift", "Space"), ("Beetle", "Mass"), ("Bee", "Charge"), ("Butterfly", "Space"), ("Kestrel", "Space"))]
HIVES = []
