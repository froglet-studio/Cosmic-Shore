"""A bamboo grove, and it has come into flower. It does this once in a hundred and twenty years. Every one of them does it on the same day, everywhere in the world, even the ones in pots, and nobody has ever found out how they know.

There is a panda, who has not seen this before and does not like it.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "bambooday"
SEED = 5009
NAME = "Even the Ones in Pots"
DESCRIPTION = "There was one on a windowsill in Leeds. It had been there since somebody's grandmother, and it had never done anything at all, and on a Tuesday it flowered. And they looked it up, and it had flowered in Kyoto as well, on the Tuesday, and on the side of a mountain in China, and in a car park. They all came off the one plant, a long time ago, and it told them. It said not yet. It said a hundred and twenty, and then all together. They have been counting ever since, in the dark, in the ground, in several languages, and not one of them has ever got it wrong. It is not much of a flower. It is a sort of tassel. But there are eleven million of them. And when it is over they stop. All of them. And then there is a small green point, and that one says, one. The panda has been told that it will be quite all right. He is not so sure. He would like to know what there is for tea. Fly in between them, up the inside, once round the light, and out through the tassels, and do not ask them how long. They will lose their place."
ORIGIN = {
    "maker": "a very long count, all together",
    "today": "a flora is a day early, and mortified",
    "needs": "a flora is on the windowsill in Leeds",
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
    X = -S; at = lambda x, y, z=0: X * x + U * y + G * z; ang = lambda a: X * math.cos(a) + G * math.sin(a); H = lambda r: -850 + 0.00024 * r * r
    NC = 24
    for k in range(NC):                                         # the ones who have been counting
        a = k * W.GOLDEN * 1.0; r = 500 + 400 * ((k * 0.7549) % 1); o = ang(a)
        if o @ G > 0.55 and abs(o @ X) < 0.66:
            r = 0; a += 1.7; o = ang(a); r = 700 + 190 * ((k * 0.5698) % 1)
        lean = 0.06 + 0.05 * math.sin(2 * k); R = 34 + 9 * math.sin(3.3 * k); base = o * r + U * (H(r) - 8); top = 640 + 200 * ((k * 0.618) % 1); joints = 9 + k % 3; pj = []
        for j in range(joints + 1):
            v = j / joints; pj.append(base + U * (top - H(r)) * v + o * (lean * 700 * v ** 2.2) + np.cross(U, o) * 30 * math.sin(k + 2 * v))
        pj = [p if np.linalg.norm(p) < 1112 else p * 1112 / np.linalg.norm(p) for p in pj]
        for j in range(joints):
            p, q = pj[j], pj[j + 1]; L = np.linalg.norm(q - p)
            if L < 60:
                continue
            t = (q - p) / L; rr = R * (1 - 0.055 * j); w.part = "great canes"; s1 = T.round_about(t, 0.4)
            for m in range(6):
                n_ = T.round_about(t, 0.4 + math.tau * m / 6)
                for h_ in ((0.5,) if L < 95 else (0.27, 0.73)):
                    w.plate(p + t * L * (0.03 + h_ * 0.94) + n_ * rr, n_, t, (rr * 1.02, 11, (L * 0.90 if L < 95 else L * 0.44)), leaf_)
                w.part = "great joints"; w.plate(q + n_ * (rr + 7), n_, t, (rr * 1.16, 14, 15), second); w.part = "great canes"
            if j < 2:
                continue
            for e in range(2):                                  # tassels
                d = W.unit(np.cross(t, T.round_about(t, 2.4 * j + k + math.pi * e)) + 0.35 * U); z = [q + d * (rr + 16), q + d * (rr + 66) + U * 14, q + d * (rr + 118) - U * 22, q + d * (rr + 146) - U * 92, q + d * (rr + 152) - U * 160]
                if min(np.linalg.norm(c) for c in z) < 455 or max(np.linalg.norm(c) for c in z) > 1118:
                    continue
                rod_(z, 13, 12, second, "small stalks", 40)
                for c in z[2:]:
                    for m in range(3):
                        n_ = T.round_about(U, 2.09 * m + j); w.part = "great tassels"; w.plate(c + n_ * 19 - U * 12, W.unit(n_ + 0.4 * U), W.unit(U - 0.2 * n_), (27, 13, 54), subject)
    for i in range(210):                                        # what has come down already
        a = i * W.GOLDEN; r = 900 * math.sqrt((i + 0.5) / 210); p = ang(a) * r + U * H(r)
        if np.linalg.norm(p) < 1120:
            w.part = "great ground"; w.plate(p, W.unit(U + 0.12 * math.sin(i) * X), W.unit(X + math.sin(i) * G), (88, 14, 88), leaf_)
            if i % 3 == 0:
                w.part = "fallen tassels"; w.plate(p + U * 24 + X * 14, W.unit(U + 0.3 * math.sin(2 * i) * G), W.unit(X + math.sin(3 * i) * G), (20, 11, 50), subject)
    c = at(40, -560, 640); f = W.unit(G + 0.15 * X); sd = np.cross(U, f)       # the panda
    solid(c, (sd, U, f), (150, 158, 122), 104, (37, 17, 37), lambda e: second if e[1] < 0.42 else leaf_, "great panda"); h = c + U * 236 + f * 20; solid(h, (sd, U, f), (124, 104, 104), 78, (34, 16, 34), lambda e: second, "panda head")
    for e in (-1, 1):
        solid(h + sd * e * 100 + U * 92, (sd, U, f), (40, 42, 24), 16, (24, 13, 24), lambda q: leaf_, "panda ears"); w.part = "panda eyes"; ep = h + f * 112 + sd * e * 47 + U * 14; w.plate(ep, W.unit(f + 0.35 * e * sd), W.unit(U + 0.5 * e * sd), (42, 15, 58), leaf_); w.plate(ep + f * 17 + sd * e * 2, f, U, (17, 12, 17), subject)
        rod_([c + sd * e * 140 + U * 96, c + sd * e * 176 + U * 20 + f * 60, c + sd * e * 110 - U * 6 + f * 140], 56, 52, leaf_, "panda arms", 50); solid(c + sd * e * 124 - U * 116 + f * 130, (sd, U, f), (54, 62, 40), 26, (29, 14, 29), lambda q: leaf_, "panda feet"); w.part = "panda feet"; w.plate(c + sd * e * 124 - U * 116 + f * 184, f, U, (46, 11, 46), second)
    w.part = "panda nose"; w.plate(h + f * 126 - U * 22, f, U, (32, 18, 21), leaf_); rod_([h + f * 124 - U * 58 - sd * 24, h + f * 127 - U * 50, h + f * 124 - U * 58 + sd * 24], 11, 13, leaf_, "panda nose", 24)
    rod_([c + f * 162 - sd * 130 - U * 30, c + f * 166 + U * 2, c + f * 162 + sd * 130 + U * 34], 26, 26, subject, "tea", 50)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1130, d, W.BED)
    first(w, "panda eyes", "panda nose", "panda ears", "panda feet", "tea", "great panda", "panda head", "small stalks", "fallen tassels")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, -40, 1110).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-660, 160, 860).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 940, 540).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-240, -560, 920).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Twolefttofind", "membrane": "Insideflower", "cytoplasm": ("Knuckles", "rings"), "sky": "Bambootime"}
FLORA = [
    {"species": "Bamboo", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Maidenhair", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Crane", "Space"), ("Monitor", "Mass"), ("Cicada", "Charge"), ("Duskbat", "Space"), ("Butterfly", "Time"))]
HIVES = []
