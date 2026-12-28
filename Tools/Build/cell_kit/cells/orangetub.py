"""An orange tree in a very grand box, on wheels. It lives outside in the summer. It is the first of November, and somebody has said that there might be a frost, and so it is being taken in, and it takes six men. The core is the best orange.

It has been doing this for three hundred years.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "orangetub"
SEED = 4973
NAME = "Mind the Paintwork"
DESCRIPTION = "There were a hundred and fifty of them, once, and they all had names. They stand out on the gravel from May, being oranges, and everybody walks about in between and says how lovely, and then there comes a morning when the head man goes out in his slippers, and looks up, and breathes, and he can see it. And he goes in and rings the bell. Then it is all hands. In they come, on their wheels, in order of height, over the gravel, which they do not like, and round the fountain, and up a plank. Left a bit. Left. No. His left. It is as heavy as an elephant and it is a good deal more easily upset. If you go over a stone you lose nine oranges. They sit it out in a long room with the stove on, all in a row, and they do not say anything until May. The king had one that was in flower on every day of the year. He is not here now. The tree is. Fly in through the leaves, it smells marvellous, once round the best one, and down past the box, and give them a push."
ORIGIN = {
    "maker": "three hundred years, and six men",
    "today": "a flora is being taken in as well, under an arm",
    "needs": "a flora has been left out, and is quite looking forward to it",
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
    n = 520                                                     # clipped, to a ball
    for i in range(n):
        d = np.asarray(W.fibonacci(n)[i]); d = W.unit(X * d[0] + U * d[1] + G * d[2])
        if d @ U < -0.86 or (d @ G > 0.50 and math.hypot(d @ X, d @ U - 0.08) < 0.56) or (d @ G < -0.6 and math.hypot(d @ X, d @ U) < 0.5):
            continue
        r = 610 + 34 * math.sin(2.7 * i); s_ = T.round_about(d, 2.1 * i); w.part = "great leaves"; w.plate(d * r, W.unit(d + 0.5 * s_), np.cross(d, s_), (54, 14, 72), leaf_)
        if i % 3 == 0:
            t = T.round_about(d, 1.3 * i); w.plate(d * (r - 74), W.unit(d - 0.4 * t), t, (48, 13, 62), leaf_)
    for i in range(46):                                         # oranges
        d = np.asarray(W.fibonacci(46)[i]); d = W.unit(X * d[0] + U * d[1] + G * d[2])
        if d @ U < -0.8:
            continue
        s_ = T.round_about(d, i); solid(d * 716, (s_, d, np.cross(d, s_)), (44, 42, 44), 30, (29, 14, 29), lambda e: subject, "great oranges"); w.part = "small stalks"; w.plate(d * 772, d, s_, (17, 19, 17), second)
    for k in range(10):                                         # what holds it up
        a = math.tau * k / 10 + 0.1; o = X * math.cos(a) + G * math.sin(a); q = [at(0, -640, 0) + o * 20, at(0, -560, 0) + o * 130, at(0, -400, 0) + o * 330, at(0, -120, 0) + o * 520, at(0, 170, 0) + o * 520]; w.part = "great boughs"; T.stem(w, W.resample(q, 27), lambda s: 34 - 18 * s, 6, 27, second, thick=11)
    w.part = "great boughs"; T.stem(w, W.resample([at(0, -716, 0), at(6, -670, 0), at(-4, -610, 0)], 24), lambda s: 70, 11, 24, second, thick=12)
    B, y0, y1 = 285, -930, -690                                # a very grand box
    for f in range(4):
        o = [X, G, -X, -G][f]; t = np.cross(U, o)
        for j in range(6):
            w.part = "great box"; w.plate(o * B + t * (-B + 2 * B * (j + 0.5) / 6) + U * (y0 + y1) / 2, o, U, (2 * B / 6 * 0.90, 22, 204), subject)
        for y in (y0 + 14, y1 - 6):
            rod_([o * (B + 16) + t * v + U * y for v in np.linspace(-B, B, 7)], 32, 24, leaf_, "great box", 62)
        c = o * B + t * B; rod_([c + U * y for y in np.linspace(y0 - 10, y1 + 24, 5)], 46, 46, leaf_, "great box", 62)
        solid(c + U * (y1 + 74), (o, U, t), (38, 40, 38), 24, (26, 14, 26), lambda e: subject, "great knobs")
    for x in (-200, 200):
        for z in (-320, 320):
            if np.linalg.norm(at(x, -965, z)) < 1120:
                c = at(x, -965, z); rod_([c + (X * math.cos(b) + U * math.sin(b)) * 62 for b in np.linspace(0, math.tau, 15)], 24, 32, second, "great wheels", 23); w.part = "great wheels"; w.plate(c, G, U, (46, 14, 46), leaf_)
    def push(p, f, k, dom):                                     # it takes six men
        f = W.unit(f); lean = W.unit(U * 0.80 + f * 0.62); sd = np.cross(U, f); c = p + lean * 118; solid(c, (sd, lean, np.cross(sd, lean)), (38, 60, 32), 32, (25, 13, 26), lambda e: dom, "small men"); h = c + lean * 98; solid(h, (sd, U, f), (32, 34, 32), 20, (22, 12, 23), lambda e: leaf_ if dom != leaf_ else second, "small heads"); w.part = "small wigs"; w.plate(h + U * 40 - f * 6, W.unit(U - 0.3 * f), sd, (62, 18, 58), subject)
        for e in (-1, 1):
            rod_([c - lean * 50 + sd * e * 18, p + U * 34 + sd * e * 20 + f * (18 * e), p + sd * e * 22 - f * (24 - 20 * e)], 22, 22, dom, "small legs", 36); rod_([c + lean * 34 + sd * e * 38, c + lean * 40 + f * 52 + sd * e * 34, c + lean * 34 + f * 104 + sd * e * 28], 18, 18, dom, "small arms", 34)
    gy = -1000
    for k, z in enumerate((-90, 90)):
        push(at(-452, gy + 34, z * 1.3), X, k, leaf_)
    for k, (x, z) in enumerate(((500, 150), (500, -60), (440, 330))):
        push(at(x, gy + 50, z), X, k + 3, second); rod_([at(306, -830, 0.5 * z), at(400, -832, 0.75 * z), at(x - 20, -830, z)], 13, 13, subject, "small ropes", 40)
    hm = at(-150, gy + 10, 490); hf = W.unit(G + X * 0.3); hs = np.cross(U, hf); solid(hm + U * 92, (hs, U, hf), (44, 62, 38), 34, (26, 13, 27), lambda e: leaf_, "small men"); solid(hm + U * 190, (hs, U, hf), (33, 35, 33), 20, (22, 12, 23), lambda e: second, "small heads"); rod_([hm + U * 126 + hs * 44, hm + U * 200 + hs * 80, hm + U * 270 + hs * 70], 18, 18, leaf_, "small arms", 34); w.part = "small wigs"; w.plate(hm + U * 232, U, hs, (70, 24, 66), subject)
    for i in range(110):                                        # gravel, which they do not like
        a = i * W.GOLDEN; r = 520 * math.sqrt((i + 0.5) / 110); p = at(r * math.cos(a), -1046 + 0.0003 * r * r, r * math.sin(a))
        if np.linalg.norm(p) < 1140:
            w.part = "great gravel"; w.plate(p, W.unit(U - 0.0008 * (p - U * (p @ U))), W.unit(X + math.sin(i) * G), (72, 13, 72), second)
    for i, (x, y, z) in enumerate(((-520, -900, 300), (330, -700, 420), (-300, -760, 480), (560, -640, 300), (-620, -640, 200))):    # you lose nine oranges
        solid(at(x, y, z), (X, U, G), (30, 30, 30), 14, (22, 13, 22), lambda e: subject, "dropped oranges")
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1130, d, W.BED)
    first(w, "small men", "small heads", "small wigs", "small arms", "small legs", "small ropes", "small stalks", "dropped oranges")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, -60, 1110).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-760, 60, 800).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 940, 500).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(260, -700, 800).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Segments", "membrane": "Fourseasons", "cytoplasm": ("Cartload", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Iris", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Bee", "Time"), ("Swallow", "Space"), ("Peafowl", "Mass"), ("Ladybird", "Charge"), ("Siskin", "Space"), ("Butterfly", "Time"))]
HIVES = []
