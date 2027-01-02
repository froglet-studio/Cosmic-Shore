"""A tree beside a long straight road with nothing on it, hung all over with shoes. They are tied together in pairs and thrown up. The core is in the middle where the boughs divide. There is only one car, and somebody is standing next to it in their socks.

It began with an argument.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "shoetree"
SEED = 5197
NAME = "She Could Walk Home, Then"
DESCRIPTION = "They had been married that morning, and they had stopped to have a look at the view, and there was not one. And they fell out about it. She said that she would walk home, then. And he said, you will not get far without these, and he took her shoes, and he tied them together, and he threw them up into the tree. And he drove off. He did eleven miles. There was a man in a bar who said to him, go back. So he went back, and she was sitting there underneath it with her arms folded, and he looked at her, and he looked up, and then he took off his own shoes and tied them together and threw them up next to hers. That is the bottom two, on the left. They are quite small ones. After that everybody did it. There are boots and there are ballet shoes, there is one flipper, and people get out with a pair in their hand and no idea why. Then they have to drive in their socks. Fly in under the toes, mind the laces, once round the light, up through the boughs, and out along the road. It takes about four goes. The trick is to let go of both of them at once."
ORIGIN = {
    "maker": "a view, and there was not one",
    "today": "a flora is not wearing any, and never has",
    "needs": "a flora has lived in a left boot since the spring",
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
    o = lambda a: X * math.cos(a) + G * math.sin(a); land = -640
    for i in range(23):
        for j in range(23):
            x, z = -960 + 86 * (i + 0.5 * (j % 2)), -960 + 86 * j; p = at(x, land - 0.00008 * (x * x + z * z), z); r = np.linalg.norm(p); road = abs(x - 0.25 * z - 330) < 120
            if 620 < r < 1115 and not road and (3 * i + 5 * j) % 4:
                w.part = "great desert"; w.plate(p, W.unit(U + 0.05 * math.sin(i + 2 * j) * X), G if (i + j) % 2 else X, (66, 10, 66), second)
    rd = W.unit(G + 0.25 * X); rs = np.cross(U, rd)             # a long straight road with nothing on it
    for i in range(24):
        for m in range(3):
            p = at(330, land + 6) + rd * (80 * i - 920) + rs * 74 * (m - 1); p = p - U * 0.00008 * ((p @ X) ** 2 + (p @ G) ** 2)
            if np.linalg.norm(p) < 1115:
                w.part = "great road"; w.plate(p, U, rd, (34 if m != 1 else 32, 9, 37), leaf_ if m != 1 or i % 2 else subject)
    trunk = [at(0, land - 10), at(-14, -590), at(6, -520), at(0, -478)]; w.part = "great tree"; T.stem(w, W.resample(trunk, 28), lambda s: 128 - 20 * s, 15, 28, subject, thick=13)
    tips = []
    for k in range(8):                                          # where the boughs divide
        a = math.tau * (k + 0.5) / 8 + 0.08 * math.sin(3 * k); q = [at(0, -520) + o(a) * 60, at(0, -440) + o(a) * 300, at(0, -230) + o(a) * 500, at(0, 60) + o(a + 0.05 * math.sin(k)) * 575, at(0, 330 + 40 * math.sin(2 * k)) + o(a + 0.12 * math.sin(2 * k)) * 640, at(0, 620 + 90 * math.sin(3 * k)) + o(a + 0.2 * math.sin(2 * k)) * 660]; q = [p if np.linalg.norm(p) > 500 else p * 500 / np.linalg.norm(p) for p in q]; q = W.resample(q, 29); w.part = "great tree"; T.stem(w, q, lambda s: 64 - 46 * s, 9, 29, subject, thick=12); tips.append((q[-4], o(a)))
        for m in range(7):
            v = 0.30 + 0.105 * m; p0 = q[min(len(q) - 1, int(v * len(q)))]; b = (1 if m % 2 else -1) * (0.7 + 0.2 * math.sin(3 * m + k)); d = W.unit(o(a) * math.cos(b) + np.cross(U, o(a)) * math.sin(b) + U * (0.12 + 0.5 * v)); L = 330 - 130 * v + 50 * math.sin(2 * m + k); s0 = [p0, p0 + d * L * 0.5 + U * 16, p0 + d * L - U * 6]; s0 = [p for p in s0 if np.linalg.norm(p) < 1090]
            if len(s0) < 3:
                continue
            w.part = "great tree"; T.stem(w, W.resample(s0, 28), lambda s: 23 - 13 * s, 5, 28, subject, thick=11); (tips.append if (m + k) % 3 else (lambda z: None))((s0[1] * 0.35 + s0[2] * 0.65, d))
    def shoe(c, f, dn, z, dom, kind):                           # f to the toe, dn to the sole
        up = -dn; sd = np.cross(up, f); w.part = "great shoes"  # a boot, side on: sole, heel, toe, leg
        w.plate(c + dn * 40 * z + f * 16 * z, up, f, (30 * z, 11 * z, 128 * z), second); w.plate(c + dn * 58 * z - f * 34 * z, up, f, (30 * z, 20 * z, 30 * z), second)
        w.plate(c + dn * 12 * z + f * 56 * z, W.unit(up + f * 0.55), f, (30 * z, 28 * z, 42 * z), dom); w.plate(c + dn * 10 * z + f * 6 * z, sd, f, (36 * z, 32 * z, 50 * z), dom)
        w.plate(c + dn * 10 * z - f * 38 * z, sd, f, (36 * z, 32 * z, 28 * z), dom)
        for e in range(2 if kind else 1):
            w.plate(c + up * (30 + 40 * e) * z - f * 24 * z, sd, up, (54 * z, 32 * z, 34 * z), dom)
        w.plate(c + up * (54 + 40 * bool(kind)) * z - f * 24 * z, up, f, (40 * z, 9 * z, 64 * z), second)
    for k, (p, d) in enumerate(tips):                           # tied together in pairs and thrown up
        s_ = W.unit(np.cross(U, d) + 0.01 * X)
        for e in (-1, 1):
            L = 74 + 56 * (0.5 + 0.5 * math.sin(2.7 * k + e)); z = 1.28 + 0.40 * ((k * 0.618) % 1); b = 1.9 * k + 1.3 * e; f = W.unit(X * math.cos(b) + G * math.sin(b) - U * (0.34 + 0.24 * math.sin(k))); dn = W.unit(-U - f * (-U @ f)); c = p + s_ * e * (26 + 26 * z) - U * (L + 90 * z)
            if 500 < np.linalg.norm(c) < 1060 and not (W.unit(c) @ G > 0.74 and abs(c @ U) < 420):
                rod_([p + s_ * e * 10 - U * 22, p + s_ * e * 26 - U * (L * 0.6 + 10), c - f * 24 * z + (-dn) * (62 + 40 * bool(k % 3)) * z], 8, 8, second, "small laces", 26); shoe(c, f, dn, z, leaf_, k % 3)
    c = at(330, land + 74) + rd * 760 - U * 40; f = -rd; sd = np.cross(U, f)           # there is only one car
    for e in (-1, 1):
        for i in range(4):
            w.part = "small car"; w.plate(c + sd * e * 58 + f * (62 * i - 93), sd * e, f, (28, 16, 40), leaf_)
        for i in (-1, 1):
            w.part = "small wheels"; w.plate(c + sd * e * 62 + f * 74 * i - U * 34, sd * e, U, (38, 18, 38), second)
    for i in range(4):
        w.part = "small car"; w.plate(c + U * (30 if i in (0, 3) else 74) + f * (66 * i - 99), U, sd, (62, 14, 100), leaf_)
    q = c - sd * 150 + U * 36 + f * 40; ff = W.unit(at(0, 0) - q - U * ((at(0, 0) - q) @ U)); s1 = np.cross(U, ff)
    solid(q, (s1, U, ff), (28, 46, 24), 22, (20, 12, 22), lambda e: subject, "small person"); solid(q + U * 76 - ff * 8, (s1, U, ff), (24, 25, 24), 15, (17, 11, 18), lambda e: leaf_, "small person")
    for e in (-1, 1):
        rod_([q - U * 38 + s1 * e * 13, q - U * 96 + s1 * e * 15], 18, 18, leaf_, "small person", 32); rod_([q + U * 26 + s1 * e * 30, q + U * 52 + s1 * e * 50 + ff * 24, q + U * (120 if e > 0 else 30) + s1 * e * 50 + ff * 44], 13, 13, subject, "small person", 30)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1130, d, W.BED)
    first(w, "small laces", "small person", "small car", "small wheels")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(30, -20, 1115).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-500, 140, 960).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(240, 860, 640).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(140, -520, 960).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Wheresthelastone", "membrane": "Middleoftheroad", "cytoplasm": ("Personalbest", "even"), "sky": "Lanterns"}
FLORA = [
    {"species": "PricklyPear", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Marram", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Vulture", "Time"), ("Swallow", "Space"), ("Hare", "Mass"), ("Firefly", "Charge"), ("Owl", "Space"), ("Tumbleweed", "Time"))]
HIVES = []
