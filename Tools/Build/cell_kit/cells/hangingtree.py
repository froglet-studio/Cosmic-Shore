"""A tree by the sea with nothing under it. The stream washed the ground out from underneath, years ago, right down to a cave, and it did not fall in. It is hanging between the two sides by its roots, over the core, and it has got all its leaves on.

Nobody can explain it. It would rather that they did not look down.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "hangingtree"
SEED = 5059
NAME = "It Has Not Noticed Yet"
DESCRIPTION = "It was an ordinary tree, on some ground. Then the stream came through, a bit to the left of where it used to, and took a barrow of earth. And then another one. It took it out from the middle, very politely, over about sixty years, and the tree was looking at the sea, and did not feel anything. There is a cave now. You can stand up in it. There were some men who came, with a tin hat each, and they looked at the bottom of the tree, and there was the whole of it, all its feet, just hanging in the air with the sun coming in between them. And they said, that will be down by the winter. That was eleven winters. There has been a gale since then that took a pier. It is holding on at both ends with everything it has got, only it does not know that that is what it is doing. It thinks that it is standing. There is a sign up now, asking you not to say anything. Fly in off the sea, under the toes, once round the light, up between them, and out over the top through the leaves. Say good morning. Say it is a lovely bit of ground."
ORIGIN = {
    "maker": "a stream that came a bit to the left",
    "today": "a flora is in the cave, and is not saying anything",
    "needs": "a flora is holding on to the edge, to be on the safe side",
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
    def face(e, s, v):                                          # the two sides
        z = -900 + 1800 * s; y = -900 + 1290 * v; x = 560 + 90 * math.sin(z / 190 + 2 * e) * (1 - v) + 120 * (1 - v) * math.sin(math.pi * v) + 46 * math.sin(y / 88 + z / 240 + e) - 90 * v ** 3; return at(e * x, y, z)
    for e in (-1, 1):
        for i in range(24):
            for j in range(18):
                s, v = (i + 0.5 * (j % 2) + 0.25) / 24, (j + 0.5) / 18; p = face(e, s, v); r = np.linalg.norm(p)
                if not 450 < r < 1118:
                    continue
                a, b = face(e, s + 0.01, v) - p, face(e, s, v + 0.01) - p; n_ = W.unit(np.cross(a, b)); w.part = "great cliffs"; w.plate(p, n_, W.unit(a), (54 if j % 4 else 40, 10 if j % 4 else 15, 64), second if j % 4 else leaf_)
        for i in range(9):                                      # the top, where the ground is
            for j in range(20):
                p = at(e * (505 + 78 * i), 402 + 10 * math.sin(i + 2 * j), -860 + 90 * (j + 0.5 * (i % 2)))
                if np.linalg.norm(p) < 1118:
                    w.part = "great top"; w.plate(p, W.unit(U + 0.1 * math.sin(3 * i + j) * X), G, (72, 10, 84), second)
                    if (i * 5 + j * 3) % 4 == 0:
                        for m in range(3):
                            w.part = "small grass"; w.plate(p + U * 44 + X * (18 * m - 18), W.unit(X + 0.3 * m * G), W.unit(U + 0.2 * (m - 1) * X), (13, 9, 56), leaf_)
    knot = at(0, 560, 0); tr = [at(0, 520, 0), at(14, 640, 0), at(-10, 740, -10), at(20, 830, -10)]; w.part = "great trunk"; T.stem(w, W.resample(tr, 28), lambda s: 104 - 40 * s, 13, 28, subject, thick=12)
    for k in range(22):                                         # it is holding on at both ends
        e = 1 if k % 2 else -1; f = (k // 2) / 10 * 2 - 1; z1 = 620 * f; low = 0.5 + 0.5 * math.sin(2.7 * k); sag = 60 + 130 * low; q = [knot + at(e * 30, -10 - 30 * low, 40 * f), at(e * 180, 540 - sag * 0.5, 190 * f), at(e * 330, 475 - sag * 0.7, 390 * f), at(e * 460, 440 - sag * 0.2, 520 * f), at(e * 560, 436, z1), at(e * 680, 440, z1 * 1.12), at(e * 770, 380, z1 * 1.16)]; q = [p if np.linalg.norm(p) > 490 else p * 490 / np.linalg.norm(p) for p in q]; q = [p for p in q if np.linalg.norm(p) < 1110]; w.part = "great roots"; T.stem(w, W.resample(q, 28), lambda s: 48 - 30 * s, 7, 28, subject, thick=11)
    for k in range(20):                                         # and all of its feet, just hanging
        a = k * W.GOLDEN; o = X * math.cos(a) + G * math.sin(a) * 1.3; r = 470 + 60 * math.sin(3 * k); L = 260 + 300 * ((k * 0.618) % 1); q = [at(0, 500, 0) + o * 60, at(0, 440, 0) + o * 260, at(0, 330, 0) + W.unit(o) * r * 0.86, at(0, 100, 0) + W.unit(o) * (r + 40), at(0, 330 - L, 0) + W.unit(o) * (r + 30 + 30 * math.sin(k))]
        if abs(W.unit(o) @ X) > 0.86:
            continue
        q = [p if np.linalg.norm(p) > 480 else p * 480 / np.linalg.norm(p) for p in q]; w.part = "great feet"; T.stem(w, W.resample(q, 30), lambda s: 26 - 18 * s, 5, 30, subject, thick=11)
        rod_([q[-1] + W.unit(o) * 20 * math.sin(3 * v) - U * 110 * v for v in np.linspace(0.15, 1, 5)], 11, 11, subject, "small feet", 32)
    for k in range(11):                                         # and it has got all its leaves on
        a = math.tau * k / 11 + 0.2; o = X * math.cos(a) + G * math.sin(a); R = 420 + 120 * math.sin(2.3 * k); q = [at(0, 790, -10) + o * 20, at(0, 850, 0) + o * 170, at(0, 870, 0) + o * R * 0.7, at(0, 830 + 30 * math.sin(k), 0) + o * R]; q = [p for p in q if np.linalg.norm(p) < 1110]; w.part = "great boughs"; T.stem(w, W.resample(q, 28), lambda s: 34 - 22 * s, 6, 28, subject, thick=11)
        for c, rr in ((q[-1] + U * 20, 118), (q[len(q) // 2] + U * 56, 92)):
            for j in range(24):
                d = np.asarray(W.fibonacci(24)[j]); d = W.unit(X * d[0] + U * d[1] + G * d[2]); p = c + X * (d @ X) * rr * 1.2 + G * (d @ G) * rr * 1.2 + U * (d @ U) * rr * 0.62
                if np.linalg.norm(p) < 1120:
                    w.part = "great leaves"; w.plate(p, W.unit(d + 0.4 * U), T.round_about(d, 2.1 * j + k), (50, 14, 56), leaf_)
    for j in range(5):                                          # the stream, a bit to the left
        q = [at(-180 + 60 * j + 90 * math.sin(z / 210), -870 + 16 * math.sin(z / 60 + j), z) for z in np.linspace(-640, 640, 34)]; q = [p for p in q if np.linalg.norm(p) < 1115]; rod_(q, 44, 13, leaf_, "great stream", 52)
    for i in range(70):                                         # and the bottom of the cave
        x, z = 1000 * ((i * 0.618) % 1) - 500, 1300 * ((i * 0.7549) % 1) - 650; p = at(x, -905, z)
        if np.linalg.norm(p) < 1118:
            w.part = "great sand"; w.plate(p, U, W.unit(X + math.sin(i) * G), (82, 13, 82), second)
    for k, (x, z) in enumerate(((-260, 420), (-150, 470))):     # with a tin hat each
        c = at(x, -770, z); f = W.unit(-G - 0.5 * X * math.sin(k)); sd = np.cross(U, f); solid(c, (sd, U, f), (34, 52, 28), 26, (22, 12, 23), lambda e: (leaf_, subject)[k], "small men"); h = c + U * 84 - f * 10; solid(h, (sd, U, f), (27, 28, 27), 16, (19, 11, 20), lambda e: (subject, leaf_)[k], "small men"); w.part = "small hats"; w.plate(h + U * 30 - f * 12, W.unit(U - 0.5 * f), sd, (66, 20, 66), leaf_)
        for e in (-1, 1):
            rod_([c - U * 44 + sd * e * 14, c - U * 106 + sd * e * 16], 22, 22, leaf_, "small men", 36)
        rod_([c + U * 26 + sd * 34, c + U * 74 + sd * 58 + f * 26, c + U * 134 + sd * 56 + f * 44], 15, 15, (leaf_, subject)[k], "small men", 30)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1130, d, W.BED)
    first(w, "small men", "small hats", "small grass", "small feet")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, -40, 1110).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-300, 40, 1070).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(560, 700, 560).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(120, -660, 880).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Itwassoupwhenhesetoff", "membrane": "Downbelow", "cytoplasm": ("Castaway", "swell"), "sky": "Wolves"}
FLORA = [
    {"species": "RootCurtain", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Marram", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Puffin", "Time"), ("Gull", "Space"), ("Otter", "Mass"), ("Dragonfly", "Charge"), ("Swallow", "Space"), ("Crab", "Time"))]
HIVES = []
