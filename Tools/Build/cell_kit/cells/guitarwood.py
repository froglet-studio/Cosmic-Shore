"""Seven thousand trees that a farmer planted on the plain in the shape of a guitar, because his wife had said that it would be nice. The core is the hole in the middle. It is a mile long. You cannot tell what it is unless you are up in an aeroplane, and he does not like aeroplanes.

He has seen the photographs.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "guitarwood"
SEED = 5227
NAME = "He Does Not Like Aeroplanes"
DESCRIPTION = "She saw it out of the window. They were coming home, and there was a farm down there that looked just like a milking pail, by accident, and she said, we could do a guitar. She loved them. And he said, later. We will talk about it later. He was busy, there was the harvest. And there was not a later. She was twenty five. So a bit after that he went and asked some people who do gardens, and they all laughed, so he did it himself, with the children, and four of them stood in a row to get the sides even. It is cypress round the edge and gum trees for the strings, because they are blue. And the hares ate it, and he did it again, and the hares ate it again, and he put a bit of tin round every single one. That was seven thousand. And now they are as tall as a church, and the pilots go a bit out of their way, and they say to everybody on board, if you would like to look out of the left. He has never been up. He walks along the strings, in the evening. He can tell which one he is on. Fly in low across the plain, once round the light, along the neck, and then go up. Go right up. Look back."
ORIGIN = {
    "maker": "something that she saw out of the window",
    "today": "a flora has worked out that it is in the bottom string",
    "needs": "a flora was told that it could not be a hedge and also be music",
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
    X = -S; N = W.unit(U * 0.70 + G * 0.72); V = W.unit(U - N * (U @ N)); V = W.unit(V * 0.94 + X * 0.34); H = np.cross(V, N); on = lambda x, y, h=0: H * x + V * y + N * h
    def half(y):                                                # how wide it is, going up
        lo = math.sqrt(max(0, 1 - ((y + 330) / 510) ** 2)) * 690; up = math.sqrt(max(0, 1 - ((y - 330) / 330) ** 2)) * 560; ws = 555 * math.exp(-((y - 60) / 220) ** 2); return max(lo, up, ws if -100 < y < 330 else 0)
    ed = [(half(y), y) for y in np.linspace(-839, 659, 500)]; ed = [(0, -840)] + ed + [(0, 660)]; pt = np.array(ed); sg = np.hypot(*np.diff(pt, axis=0).T); cu = np.concatenate([[0], np.cumsum(sg)])
    def tree(p, h, r, dom, part, k):                            # as tall as a church
        if not 470 < np.linalg.norm(p) < 1112 or np.linalg.norm(p + N * h) > 1115:
            return
        w.part = part
        for m in range(4):
            v = (m + 0.5) / 4; rr = r * (0.62, 1.0, 0.80, 0.40)[m]
            for i in range(5):
                b = math.tau * (i + 0.5 * (m % 2)) / 5 + k; d = H * math.cos(b) + V * math.sin(b); w.plate(p + N * (h * v + 14) + d * rr * 0.72, W.unit(d + N * (0.1 + 0.5 * (m > 1))), N, (rr * 0.98, 11, h * 0.235), dom)
    n = int(cu[-1] / 62)
    for i in range(n + 1):                                      # cypress round the edge
        d = cu[-1] * i / n; x, y = np.interp(d, cu, pt[:, 0]), np.interp(d, cu, pt[:, 1])
        for e in (-1, 1):
            if x > 74 or y < 0:
                tree(on(e * x, y), 150 + 14 * math.sin(3 * i), 34, leaf_, "great cypress", i)
    for i in range(int(math.tau * 520 / 62)):                   # and round the hole in the middle
        b = math.tau * i / int(math.tau * 520 / 62); tree(on(520 * math.cos(b), 520 * math.sin(b), 30), 104, 30, leaf_, "great cypress", i)
    for i in range(17):                                         # along the neck
        for e in (-1, 1):
            tree(on(e * (86 - 0.5 * i), 690 + 26 * i if i < 15 else 1060), 84, 26, leaf_, "great cypress", i) if i % 2 == 0 else None
    for k in range(6):                                          # gum trees for the strings, because they are blue
        x0 = (k - 2.5) * 25
        for y in list(range(-660, -515, 33)) + list(range(560, 1010, 33)):
            p = on(x0 * (1 if y > 0 else 1.6), y, 26)
            if 480 < np.linalg.norm(p) < 1105:
                w.part = "great strings"; w.plate(p + N * 20, H, V, (52, 13, 28), second)
        s0 = [on(x0 * 1.6, -500, 60), on(x0 * 1.5, -440, 260), on(x0 * 1.4, -250, 455), on(x0 * 1.2, 0, 520), on(x0 * 1.1, 250, 455), on(x0, 440, 260), on(x0, 540, 60)]; rod_(s0, 11, 13, second, "great strings", 40)
    for i in range(9):                                          # the bridge
        w.part = "great bridge"; w.plate(on(-176 + 44 * i, -690, 40), N, H, (46, 60, 40), second)
    for i in range(44):                                         # and the field that it is in
        for j in range(46):
            x, y = -1080 + 50 * (i + 0.5 * (j % 2)), -1100 + 50 * j; p = on(x, y, -8); r = np.linalg.norm(p); inside = abs(x) < half(y) - 26 if -838 < y < 658 else (abs(x) < 66 and 0 < y < 1070)
            if r > 1108 or math.hypot(x, y) < 505:
                continue
            if inside:
                w.part = "great front"; w.plate(p, N, V if (i + j) % 2 else H, (44, 9, 44), subject)
            elif (i * 2 + j * 3) % 7 < 2:
                w.part = "great plain"; w.plate(p - N * 24, W.unit(N + 0.06 * math.sin(i + j) * H), V, (43, 9, 43), second)
    for e in (-1, 1):                                           # the pegs
        for i in range(3):
            q = on(e * 118, 890 + 60 * i, 34)
            if np.linalg.norm(q) < 1090:
                w.part = "great pegs"; w.plate(q, N, H, (30, 34, 62), subject)
    c = on(-430, 250, 560) * 0.98; f = W.unit(V * 0.3 + H * 0.95); sd = np.cross(N, f)      # if you would like to look out of the left
    for i in range(5):
        r = (20, 27, 27, 21, 12)[i]
        for m in range(6):
            b = math.tau * m / 6; d = sd * math.cos(b) + N * math.sin(b); w.part = "small aeroplane"; w.plate(c + f * (84 - 42 * i) + d * r, d, f, (r * 1.02, 10, 40), subject)
    for e in (-1, 1):
        w.part = "small aeroplane"; w.plate(c + sd * e * 104 + f * 14 + N * 34, N, sd, (52, 11, 148), leaf_); w.plate(c + sd * e * 36 - f * 98 + N * 8, N, sd, (28, 10, 56), leaf_)
    w.plate(c - f * 100 + N * 44, sd, N, (30, 10, 52), leaf_); w.plate(c + f * 116, f, sd, (12, 9, 88), leaf_)
    g = on(-250, -560, 40); fw = V; s1 = H; solid(g + N * 26, (s1, N, fw), (24, 40, 21), 20, (18, 11, 20), lambda e: leaf_, "small farmer"); solid(g + N * 92, (s1, N, fw), (21, 22, 21), 13, (16, 10, 16), lambda e: second, "small farmer"); w.part = "small farmer"; w.plate(g + N * 114, N, s1, (66, 10, 66), leaf_)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1130, d, W.BED)
    first(w, "small aeroplane", "small farmer", "great bridge", "great pegs")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(10, 790, 790).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-560, 560, 780).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(60, 1040, 360).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(200, 200, 1080).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Scarecrow", "membrane": "Windmill", "cytoplasm": ("Campfire", "even"), "sky": "Windmills"}
FLORA = [
    {"species": "PampasGrass", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Mass"), ("Swallow", "Space"), ("Owl", "Time"), ("Bee", "Charge"), ("Swift", "Space"), ("Grasshopper", "Time"))]
HIVES = []
