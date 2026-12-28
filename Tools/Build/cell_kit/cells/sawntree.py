"""A magician is sawing a tree in half. There are two boxes with stars on, the crown is sticking out at one end and the roots are sticking out of the other, and in between where there ought to be some trunk there is the core.

The roots are still wiggling.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "sawntree"
SEED = 4729
NAME = "He Has Done This Before"
DESCRIPTION = "Nobody move. He has asked for complete silence. He has shown everybody the saw. A lady from the front row came up and had a feel of the teeth, and she said yes, and she has gone and sat down again. And then he did it. It took ages. It went all over the carpet. And he has pulled the two halves apart, and look. There is nothing up his sleeve. The top end is having a lovely time. The top end waved. The bottom end is wiggling all its toes, and there is a light in the middle, and he was not expecting that, you can tell by the way that he has got his smile on. There is a page in the book for putting it back. He has left the book on the bus. Fly in between the boxes, round the light, in at the sawn end and out through the leaves, up over the saw, and down the cape. Then clap. Go on, clap. He needs the time."
ORIGIN = {
    "maker": "a magician who has left the book on the bus",
    "today": "a flora is in the left box and has not noticed anything",
    "needs": "a flora was in the hat, and that is another trick entirely",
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
    X = -S; at = lambda x, y, z=0: X * x + U * y + G * z; B0, B1, H = 462, 870, 238
    for e in (-1, 1):
        n1, n2 = 9, 9                                           # two boxes, open at the sawn end
        for i in range(n1):
            x = B0 + (B1 - B0) * (i + 0.5) / n1
            for j in range(n2):
                z = -H + 2 * H * (j + 0.5) / n2
                for o, t in ((G, U), (-G, U), (U, G), (-U, G)):
                    if abs(o @ G) > 0.5 and o @ G > 0 and abs(z) < 105 and 1.5 < i < 7:
                        continue                                # a window in the front of it
                    w.part = "great boxes"; w.plate(X * e * x + o * H + t * z, o, t, ((B1 - B0) / n1 * 0.93, 14, 2 * H / n2 * 0.93), subject)
        for x in (B0 - 4, B1 + 4):
            for (y, z), (y2, z2) in (((-1, -1), (-1, 1)), ((-1, 1), (1, 1)), ((1, 1), (1, -1)), ((1, -1), (-1, -1))):
                rod_([at(e * x, (y + (y2 - y) * v) * (H + 16), (z + (z2 - z) * v) * (H + 16)) for v in np.linspace(0, 1, 9)], 34, 30, second, "great box edges", 42)
        for y in (-1, 1):
            for z in (-1, 1):
                rod_([at(e * x, y * (H + 16), z * (H + 16)) for x in np.linspace(B0 + 20, B1 - 20, 9)], 34, 30, second, "great box edges", 42)
        for i in range(-4, 5):                                  # the ends with a hole in
            for j in range(-4, 5):
                if math.hypot(i, j) * 42 > 92:
                    w.part = "great boxes"; w.plate(at(e * B1, i * 42, j * 42), X * e, U, (39, 13, 39), subject)
        for sx, sy, R in ((0.24, 0.80, 40), (0.84, -0.78, 44), (0.10, -0.76, 30), (0.72, 0.80, 32)):      # stars on
            c = at(e * (B0 + (B1 - B0) * sx), sy * H * 0.92, H + 22); w.part = "great stars"
            for k in range(5):
                a = math.pi / 2 + math.tau * k / 5; d = X * math.cos(a) + U * math.sin(a); w.plate(c + d * R * 0.55, G, d, (R * 0.55, 11, R * 1.0), leaf_)
        w.part = "great trunk"; T.stem(w, W.resample([at(e * 446, 0), at(e * 640, 6), at(e * 920, 0)], 30), lambda s: 116 - 22 * s, 15, 30, second, thick=14)
        for k in range(1, 5):                                   # where he sawed it
            rr = 24 * k; nn_ = max(1, int(math.tau * rr / 30)); w.part = "great rings"
            for j in range(nn_):
                a = math.tau * j / nn_ + 0.2 * k; w.plate(at(e * (452 + 0.0 * k), math.cos(a) * (rr - 8), math.sin(a) * (rr - 8)), X, U * math.cos(a) + G * math.sin(a), (26, 12, 20), leaf_)
        for x in (520, 800):                                    # on trestles, with wheels
            for z in (-1, 1):
                rod_([at(e * x, -H - 20, z * 60), at(e * (x + 10), -480, z * 150), at(e * (x + 10), -690, z * 210)], 34, 30, second, "great trestles", 40)
                c = at(e * (x + 10), -726, z * 210); rod_([c + (X * math.cos(a) + U * math.sin(a)) * 44 for a in np.linspace(0, math.tau, 13)], 26, 18, leaf_, "great wheels", 24)
            rod_([at(e * (x + 6), -430, z) for z in np.linspace(-134, 134, 7)], 26, 24, second, "great trestles", 40)
    HC = at(-1000, 10); TT = 0                                  # the top end is having a lovely time
    def curls(c, sz, n, R, tag, skip):                          # a crown in curls, not a ball
        ls = [c + (X * q[0] * sz[0] + U * q[1] * sz[1] + G * q[2] * sz[2]) for q in map(np.asarray, W.fibonacci(n))]
        for m, l in enumerate(ls):
            for i in range(44):
                d0 = np.asarray(W.fibonacci(44)[i]); d = W.unit(X * d0[0] + U * d0[1] + G * d0[2]); p = l + d * R * (1 + 0.12 * math.sin(3 * m))
                if d @ W.unit(l - c) < -0.1 or np.linalg.norm(p) > 1140 or skip(p) or min(np.linalg.norm(p - z) for j, z in enumerate(ls) if j != m) < R * 0.96:
                    continue
                y_ = W.unit(np.cross(d, G + 0.2 * U)); w.part = tag; w.plate(p, d, W.unit(y_ + 0.5 * math.sin(i) * np.cross(d, y_)), (R * 0.40, 15, R * 0.52), leaf_)
    fo = W.unit(G - 0.25 * X); curls(HC, (70, 215, 190), 13, 112, "great crown", lambda p: p @ X > -868 or (np.linalg.norm(p - HC - fo * ((p - HC) @ fo)) < 125 and (p - HC) @ fo > 0))
    fo = W.unit(G - 0.25 * X); fx = W.unit(np.cross(U, fo)); fx = fx if fx @ X > 0 else -fx; F = lambda x, y, z=0: HC + fo * (196 + z) + fx * x + U * y
    solid(HC + fo * 120, (fx, U, fo), (112, 132, 76), 46, (36, 13, 38), lambda e: second, "great face", lambda e: e[2] > -0.1)
    for e in (-1, 1):
        rod_([F(e * 42 + 24 * math.cos(v), 26 + 22 * math.sin(v), 14) for v in np.linspace(0.2, 2.9, 7)], 14, 14, subject, "great eyes", 18)
        w.part = "great cheeks"; w.plate(F(e * 66, -22, 2), fo, U, (28, 13, 26), subject)
    rod_([F(52 * math.sin(v), -24 - 40 * math.cos(v), 14) for v in np.linspace(-1.35, 1.35, 9)], 19, 14, subject, "great smile", 22)
    for e in (-1, 1):                                           # the top end waved
        pts = [at(-880, e * 60, 20), at(-900, e * 230, 60), at(-840, e * 380, 130), at(-810, e * 520, 170)] if e > 0 else [at(-880, -70, 20), at(-930, -240, 60), at(-900, -380, 120)]
        w.part = "great arms"; T.stem(w, W.resample(pts, 26), lambda s: 26 - 10 * s, 6, 26, second, thick=11)
        t = W.unit(pts[-1] - pts[-2])
        for k in range(5):
            d = W.unit(t + (k - 2) * 0.42 * X); rod_([pts[-1] + d * v for v in (8, 44, 78)], 15, 14, second, "great arms", 30); w.part = "great leaves"; w.plate(pts[-1] + d * 108, W.unit(G + 0.2 * U), d, (38, 11, 54), leaf_)
    for k in range(9):                                          # and the bottom end is wiggling its toes
        a = math.tau * k / 9; o = U * math.cos(a) + G * math.sin(a); pts = [at(880, 0) + o * 56, at(960, 0) + o * 104 + U * 12 * math.sin(k), at(1010, 0) + o * 190, at(1000, 0) + o * (280 + 24 * math.sin(2 * k)), at(955 - 20 * math.cos(2 * k), 0) + o * 350]
        w.part = "great roots"; T.stem(w, W.resample(pts, 27), lambda s: 34 - 24 * s, 7, 27, second, thick=11)
        for v in (0.55, 0.8):
            i = int(v * (len(pts) - 1)); b = pts[i]; d = W.unit(o * 0.5 + X * 0.3 + np.cross(X, o) * (1 if k % 2 else -1)); rod_([b + d * z for z in (20, 52, 84)], 14, 13, second, "great roots", 30)
    Q = 1.48; hp = at(690, H + 24 + 176 * Q, 0); fd = W.unit(-0.72 * X + 0.69 * G); rs = W.unit(np.cross(U, fd))
    person(hp, U, fd, Q, (((-78, 112, 56), (-70, 104, 130)), ((78, 112, 56), (66, 104, 130))), (((-24, -88, 4), (-30, -165, 0)), ((24, -88, 4), (32, -165, 6))), second, True, second, subject, second, "great magician")
    cp = lambda u, v: hp + U * (138 - 280 * v) * Q * 0.98 - fd * (44 + 40 * v + 16 * math.cos(5 * u) * v) * Q + rs * math.sin(u) * (66 + 60 * v) * Q + fd * (1 - math.cos(u)) * 46 * Q       # a cape
    w.part = "great cape"; T.sheet(w, cp, np.linspace(-1.35, 1.35, 15), np.linspace(0, 1, 12), leaf_, thick=11)
    sh = lambda x, y: at(-440 + 900 * x, 640 + y + 40 * x, 236)      # he has shown everybody the saw
    for i in range(24):
        x = (i + 0.5) / 24; h = 60 + 74 * x; w.part = "great saw"
        for j in range(2):
            w.plate(sh(x, -h / 2 + h * (j + 0.5) / 2 * 1.0), G, X, (h / 2 * 0.94, 13, 35), leaf_)
        w.part = "great teeth"; w.plate(sh(x, -h / 2 - 16), G, W.unit(U + 0.5 * X), (20, 12, 30), leaf_)
    rod_([sh(1.03, 56), sh(1.12, 74), sh(1.19, 20), sh(1.15, -56), sh(1.04, -66), sh(1.03, 0), sh(1.03, 56)], 40, 34, subject, "great saw handle", 34)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1130, d, W.BED)
    first(w, "great eyes", "great smile", "great stars", "great rings", "great magician")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, 120, 1090).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-560, 260, 930).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 980, 460).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(620, -460, 820).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Itisawoodenone", "membrane": "Circusparade", "cytoplasm": ("Woodcutting", "even"), "sky": "Didntfeelathing"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Time"), ("Swan", "Space"), ("Harlequin", "Mass"), ("Firefly", "Charge"), ("Kitten", "Space"), ("Moth", "Time"))]
HIVES = []
