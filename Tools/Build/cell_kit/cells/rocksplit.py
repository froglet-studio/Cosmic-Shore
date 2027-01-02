"""A boulder as big as a church, and it has come in two. Up on the top of the crack there is a tree, with its feet down both sides, leaning on it. In the middle, where the rock used to be, there is the core.

It only wanted somewhere to sit.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "rocksplit"
SEED = 4957
NAME = "It Asked Very Quietly"
DESCRIPTION = "It was a hard one. The ice brought it, and could not be bothered to take it any further. They tried it with a hammer. They tried it with a bigger hammer, and there is a man down there now who has got a hammer with no end on it. They said that it would want dynamite. And one day a bird sat on the top, and had a think, and went, and it left a pip. The pip got into a crack that you could not have got a stamp in. It did not push. It just had a drink, and got a very small bit fatter, and said is that all right. And the next year it said is that all right. It has never raised its voice. It asked four hundred times. And one night in March there was a noise that they heard in the next valley, and in the morning it was in halves, and the tree was standing there with its feet apart, looking at something else. Fly in through the crack, it is quite wide now, once round the light, up between its toes, and out through the leaves. Say please."
ORIGIN = {
    "maker": "a pip, and four hundred years",
    "today": "a flora is in a much smaller crack, and has only just asked",
    "needs": "a flora is on the left half, and will not speak to the right",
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
    def skin(e, th, ph):                                        # half of a boulder
        n = 1 + 0.045 * math.sin(3.1 * th + e) * math.sin(2.7 * ph) + 0.03 * math.sin(7 * th + 5 * ph + 2 * e); c, s = math.cos(ph), math.sin(ph); tilt = 0.10; x = 462 + 520 * c * n; y = -190 + 640 * s * math.cos(th) * n; z = 610 * s * math.sin(th) * n; return at(e * (x + tilt * y), y - tilt * (x - 462) * 1.0, z)
    for e in (-1, 1):
        for i in range(12):
            ph = math.pi / 2 * (i + 0.5) / 12; n = max(5, int(math.sin(ph) * 40))
            for j in range(n):
                th = math.tau * (j + 0.5 * (i % 2)) / n; p = skin(e, th, ph); a, b = skin(e, th + 0.03, ph), skin(e, th, ph + 0.03); nn = W.unit(np.cross(a - p, b - p)); nn = nn * (1 if nn @ (p - at(e * 500, -190, 0)) > 0 else -1); r = np.linalg.norm(p)
                if r < 1120 and r > 430:
                    w.part = "great rock"; w.plate(p, W.unit(nn + 0.10 * math.sin(3 * j + i) * U), W.unit(b - p), (640 * math.tau * math.sin(ph) / n * 0.93, 24, 80), second)
        for i in range(-7, 8):                                  # and the insides of it, which nobody had seen
            for j in range(-7, 8):
                y, z = -190 + 84 * i, 80 * (j + 0.5 * (i % 2)); q = at(e * (462 + 0.10 * y), y, z)
                if ((y + 190) / 640) ** 2 + (z / 610) ** 2 < 0.86 and np.linalg.norm(q) > 480:
                    w.part = "great insides"; w.plate(q, X * -e, W.unit(U + 0.2 * math.sin(i + j) * G), (68, 13, 70), leaf_)
    knot = at(0, 610, -20)                                      # the tree, looking at something else
    w.part = "great trunk"; tr = [at(0, 560, -20), at(16, 660, -30), at(-24, 770, -30), at(10, 880, -20)]; T.stem(w, W.resample(tr, 26), lambda s: 128 - 50 * s, 15, 26, subject, thick=12)
    feet = []
    for k in range(18):                                         # with its feet down both sides
        e = 1 if k % 2 else -1; f = (k // 2) / 8 * 2 - 1; q = [knot + at(e * 40, -16, 60 * f), at(e * 210, 570, 170 * f)]
        th = 0.10 + 1.45 * f; m_ = 9 + (k * 5) % 5
        for i in range(m_):
            ph = max(0.16, math.pi / 2 * (0.98 - 0.50 * i / m_ - 0.1 * abs(f))); t2 = th * (1 + 0.12 * i) + 0.10 * math.sin(2.1 * i + k); p = skin(e, t2, ph); p = p + W.unit(p - at(e * 500, -190, 0)) * 46; q.append(p)
        q = [p for p in q if 470 < np.linalg.norm(p) < 1105]; w.part = "great feet"; T.stem(w, W.resample(q, 28), lambda s: 50 - 34 * s, 7, 28, subject, thick=11)
    for k in range(9):                                          # and some down the middle, in case
        a = math.tau * k / 9 + 0.2; e = 1 if math.cos(a) > 0 else -1; x0 = 0.55 * math.cos(a); o = W.unit(at(x0, 0, math.sin(a))); q = [knot - U * 20 + o * 40, at(0, 470, 0) + o * 250, at(0, 260, 0) + o * 445, at(0, 0, 0) + o * 520, at(0, -260, 0) + o * 470, at(0, -480, 0) + o * (300 - 20 * math.sin(k)), at(0, -640, 0) + o * 180]
        if abs(o @ X) < 0.80 and k % 2:
            q = [p if np.linalg.norm(p) > 470 else p * 470 / np.linalg.norm(p) for p in q]; w.part = "great feet"; T.stem(w, W.resample(q, 28), lambda s: 34 - 22 * s, 6, 28, subject, thick=11)
    for k in range(9):                                          # leaves
        a = math.tau * k / 9 + 0.3; o = X * math.cos(a) + G * math.sin(a); q = [at(0, 800 + 16 * (k % 3), -20), at(0, 850, -20) + o * 150, at(0, 850 + 30 * math.sin(k), 0) + o * (330 + 90 * (k % 2)), at(0, 800 + 50 * math.sin(2 * k), 0) + o * (480 + 120 * (k % 2))]; w.part = "great boughs"; T.stem(w, W.resample(q, 28), lambda s: 34 - 20 * s, 6, 28, subject, thick=11)
        for c in (q[-1], q[-2]):
            for j in range(26):
                d = np.asarray(W.fibonacci(26)[j]); d = W.unit(X * d[0] + U * d[1] + G * d[2]); p = c + X * (d @ X) * 150 + G * (d @ G) * 150 + U * (30 + (d @ U) * 88)
                if d @ U > -0.55 and np.linalg.norm(p) < 1120:
                    w.part = "great leaves"; w.plate(p, d, T.round_about(d, 2.1 * j), (52, 15, 58), leaf_)
    for i in range(170):                                        # the ground it was left on
        a = i * W.GOLDEN; r = 860 * math.sqrt((i + 0.5) / 170); p = at(r * math.cos(a), -885 + 0.00026 * r * r + 10 * math.sin(r / 60), r * math.sin(a))
        if np.linalg.norm(p) < 1125:
            w.part = "great ground"; w.plate(p, W.unit(U + 0.1 * math.sin(i) * X), W.unit(X + math.sin(i) * G), (92, 14, 92), second)
    c = at(-60, -720, 560); f = W.unit(-G * 0.5 + X * 0.6); sd = np.cross(U, f)        # a hammer with no end on it
    solid(c, (sd, U, f), (44, 62, 36), 34, (27, 14, 28), lambda e: subject, "small man"); solid(c + U * 102, (sd, U, f), (36, 38, 36), 22, (24, 13, 25), lambda e: leaf_, "small head")
    for e in (-1, 1):
        rod_([c - U * 52 + sd * e * 20, c - U * 112 + sd * e * 22], 26, 26, leaf_, "small legs", 40)
    rod_([c + U * 34 + sd * 44, c + U * 76 + sd * 86 + f * 20, c + U * 140 + sd * 96 + f * 40], 20, 20, subject, "small arms", 34); rod_([c + U * 112 + sd * 96 + f * 40, c + U * 176 + sd * 100 + f * 44, c + U * 240 + sd * 104 + f * 48], 16, 16, leaf_, "small hammer", 36)
    hc = at(150, -770, 610); w.part = "small hammer"; w.plate(hc, U, X, (52, 40, 96), subject)
    for k, (x, z) in enumerate(((330, 560), (-360, 540), (-250, 620), (420, 480))):
        w.part = "chips"; w.plate(at(x, -790, z), W.unit(U + 0.6 * X * math.sin(k)), W.unit(G + X * math.cos(k)), (46, 30, 52), leaf_)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1130, d, W.BED)
    first(w, "small man", "small head", "small hammer", "small arms", "small legs", "chips")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, 60, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-660, 160, 860).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 1000, 420).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(200, -560, 920).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Seesaw", "membrane": "Comesundone", "cytoplasm": ("Sherd", "clumps"), "sky": "Onlybit"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Liverwort", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Colugo", "Space"), ("Badger", "Mass"), ("StagBeetle", "Charge"), ("Owl", "Space"), ("Gecko", "Time"))]
HIVES = []
