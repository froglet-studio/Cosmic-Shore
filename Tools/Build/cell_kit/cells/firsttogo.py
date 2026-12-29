"""The first leaf of the autumn has just let go. It is a very big one, and it is coming down all round the core, rocking, as they do. There are eleven beetles on it, who were asleep, and a snail, who has decided that it is a boat.

Everybody else on the tree is watching.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "firsttogo"
SEED = 5021
NAME = "Well, Somebody Had to Go First"
DESCRIPTION = "All summer long nobody mentioned it. It was a good summer. There was a bit of a chill on Sunday, and they all went rather red, and they said, no, after you. Nobody knows what makes one of them do it. There was no wind. It just had a feeling. And it is not like you would think. You do not go down. You go along, and there is a bit where you stop, and then you go back the other way, ever so slowly, like somebody looking for their seat. She has been in the same place since April, and all that she had ever seen was the back of the leaf in front. She can see a church. She can see a cow. She has gone right round the light, she did not know that there was a light. They are calling down to her. What is it like. And she has thought about it, and she says, come on. Fly in under the stalk, down along the middle, once round the light where she has curled up a bit at the edges, and out off the tip. There are four thousand to come. You will want a rake."
ORIGIN = {
    "maker": "a chill on Sunday",
    "today": "a flora is on the leaf, and thinks this is normal",
    "needs": "a flora is still on the tree, holding on with everything",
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
    Rr = 566; ax = W.unit(X * 0.94 + U * 0.28 + G * 0.12); u0 = W.unit(-U * 0.90 - G * 0.30); u0 = W.unit(u0 - ax * (u0 @ ax)); v0 = np.cross(ax, u0)
    def leaf(l, b, lift=0):                                     # l along the middle, b across, curled round the core
        a = b / Rr; bend = 1 + 0.10 * (l / 900) ** 2; r = Rr * bend + lift + 34 * math.sin(l / 170 + 1.0) * (abs(b) / 700) + 120 * max(0, abs(l) / 900 - 0.45) ** 1.3
        return ax * l + (u0 * math.cos(a) + v0 * math.sin(a)) * r - ax * 0
    def half(l):                                                # an oak leaf, with its lobes
        s = (l + 900) / 1800
        if not 0 < s < 1:
            return 0
        env = 900 * math.sin(math.pi * s ** 0.82) ** 0.75; return env * (0.60 + 0.40 * abs(math.cos(math.pi * 4.6 * s + 0.3)) ** 0.8)
    n = 0
    for i in range(42):
        l = -880 + 43 * i
        for j in range(-21, 22):
            b = 43 * j + (21 if i % 2 else 0)
            if abs(b) > half(l) or abs(b) < 25:
                continue
            p = leaf(l, b); r = np.linalg.norm(p)
            if not 470 < r < 1115:
                continue
            nn = np.cross(leaf(l + 6, b) - p, leaf(l, b + 6) - p); nn = W.unit(nn); e = 1 if b > 0 else -1; vein = W.unit((leaf(l + 9, b + 7 * e) - p)); w.part = "great leaf"; w.plate(p, W.unit(nn + 0.05 * math.sin(3 * i + 5 * j) * U), W.unit(vein - nn * (vein @ nn)), (39, 11, 40), subject)
    mid = [leaf(l, 0, 26) for l in np.linspace(-1000, 850, 60)]; mid = [p for p in mid if 480 < np.linalg.norm(p) < 1115]; w.part = "great veins"; T.stem(w, W.resample(mid, 30), lambda s: 29 - 17 * s, 7, 30, leaf_, thick=13)
    for m in range(11):                                         # veins
        l0 = -760 + 138 * m
        for e in (-1, 1):
            q = []
            for s in np.linspace(0.05, 1, 15):
                b = 850 * s; l = l0 + 0.55 * b
                if b < half(l) - 12:
                    q.append(leaf(l, e * b, 24))
            q = [p for p in q if 480 < np.linalg.norm(p) < 1115]
            if len(q) > 3:
                rod_(W.resample(q, 32), 22, 20, leaf_, "great veins", 46)
    for k in range(11):                                         # who were asleep
        l = -560 + 118 * k; b = (190 + 90 * math.sin(2.1 * k)) * (1 if k % 2 else -1); c = leaf(l, b, -30); up = -W.unit(c - ax * (c @ ax)); f = W.unit(ax * math.cos(k) + np.cross(up, ax) * math.sin(k)); sd = np.cross(up, f)
        if np.linalg.norm(c + up * 24) < 462:
            c = leaf(l, b, 34); up = -up; sd = -sd
        solid(c + up * 14, (sd, up, f), (27, 21, 35), 16, (18, 10, 19), lambda e: second, "small beetles"); solid(c + up * 12 + f * 44, (sd, up, f), (15, 14, 13), 6, (13, 9, 13), lambda e: leaf_, "small beetles")
    c = leaf(-420, 250, 62); up = W.unit(c - ax * (c @ ax)); f = ax; sd = np.cross(up, f)                  # a snail, who has decided that it is a boat
    rod_([c - f * 90 - up * 22, c - f * 20 - up * 20, c + f * 60 - up * 14, c + f * 110 + up * 24, c + f * 134 + up * 66], 42, 30, leaf_, "small snail", 34)
    for i in range(34):
        b = 0.42 * i; u = 74 * (1 - i / 38); w.part = "small snail"; w.plate(c - f * 10 + up * 62 + (f * math.cos(b) + up * math.sin(b)) * u, W.unit(f * math.cos(b) + up * math.sin(b)), W.unit(up * math.cos(b) - f * math.sin(b)), (54 * (1 - i / 50), 15, 28), second)
    for e in (-1, 1):
        rod_([c + f * 138 + up * 76 + sd * 12 * e, c + f * 160 + up * 116 + sd * 22 * e], 11, 11, leaf_, "small snail", 30)
    for k in range(5):                                          # and everybody else, watching
        b0 = -0.9 + 0.45 * k; o = X * math.sin(b0) * 0.95 + G * (-0.25 - 0.3 * math.cos(2 * k)); q = [U * 1000 + o * 200 - G * 260, U * 930 + o * 420 - G * 200, U * 800 + o * 640 - G * 160, U * 640 + o * 860 - G * 120]; q = [p * min(1, 1100 / np.linalg.norm(p)) for p in q]; w.part = "great boughs"; T.stem(w, W.resample(q, 30), lambda s: 40 - 22 * s, 7, 30, second, thick=13)
        for m in range(8):
            p = q[0] + (q[-1] - q[0]) * (0.25 + 0.1 * m) + (q[1] - (q[0] + q[-1]) / 2) * 0.5; e = 1 if m % 2 else -1; d = W.unit(X * e * 0.6 - U * 0.9 + G * math.sin(m + k)); s1 = W.unit(np.cross(d, G + 0.3 * X * math.sin(m)))
            for l, wd in ((44, 38), (84, 64), (124, 52), (156, 30)):
                z = p + d * l
                if 470 < np.linalg.norm(z) < 1115:
                    w.part = "other leaves"; w.plate(z, W.unit(np.cross(s1, d) + 0.2 * U), d, (wd, 11, 34), second)
    for k in range(7):                                          # looking for their seat
        q = [at(-560 + 210 * k + 60 * math.sin(3 * v + k) + 80 * math.sin(6 * v), 760 - 330 * v, -600 - 40 * k + 90 * math.cos(6 * v)) for v in np.linspace(0, 1, 14)]
        q = [p for p in q if 560 < np.linalg.norm(p) < 1110]
        if len(q) > 4 and k % 2:
            rod_(q, 11, 11, leaf_, "the way down", 46)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1130, d, W.BED)
    first(w, "small beetles", "small snail", "great veins")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, 480, 1000).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-760, 360, 700).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 940, 540).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(300, -760, 760).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Anyminutenow", "membrane": "Flowerbed", "cytoplasm": ("Nibbling", "whorl"), "sky": "Leafcarriers"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Mistletoe", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Dragonfly", "Time"), ("Swallow", "Space"), ("Squirrel", "Mass"), ("Shieldbug", "Charge"), ("Starling", "Space"), ("LeafInsect", "Time"))]
HIVES = []
