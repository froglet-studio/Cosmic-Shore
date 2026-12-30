"""A wood at the bottom of a lake. The mountain fell across the valley one night and the water came up over the trees, and it is so cold down there that they have still got their needles on. On the top there are only some poles. The core is underneath, with the fish.

Somebody has come to look, in flippers.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "lakewood"
SEED = 5167
NAME = "The Lake Came Up and Nobody Told the Trees"
DESCRIPTION = "From the road it is some old poles sticking up out of a lake. It looks like somebody has lost a lot of ships. People stop, and they take one photograph, and it is not a very good one, and they go. You have to get in. It is not warm. You put your face under, and it is all still there. The whole wood. It is standing on its own floor with its arms out, every one, with every needle on, and it is green, and there are fish in it where the birds go. There was a shake, that was all, it was in the night, and half a hill sat down across the bottom of the valley, and the river stopped, and it started coming up. It took a year. The trees thought that it was mist. And it is so cold that nothing has gone off. A hundred years, and you could still hang something on it. You swim down between them and you keep wanting to say sorry. Fly in along the top past the poles, down through the skin of the water, once round the light with the trout, and up again where the hole is. Breathe out slowly. Nobody down there has noticed yet."
ORIGIN = {
    "maker": "half a hill, that sat down in the night",
    "today": "a flora is a waterweed, and is trying to look like a fern so as not to upset anybody",
    "needs": "a flora is holding its breath",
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
    o = lambda a: X * math.cos(a) + G * math.sin(a); skin = 470
    def land(x, z):
        return -600 - 0.00012 * (x * x + z * z) + 26 * math.sin(x / 170 + 1) * math.cos(z / 190)
    for i in range(25):
        for j in range(25):
            x, z = -1000 + 84 * (i + 0.5 * (j % 2)), -1000 + 84 * j; p = at(x, land(x, z), z); r = np.linalg.norm(p)
            if 590 < r < 1115 and (i * 3 + j * 5) % 11:
                w.part = "great floor"; w.plate(p, W.unit(U + 0.08 * math.sin(i + j) * X), G if (i + j) % 2 else X, (70, 11, 70), second)
    spots = [(0.24, 720), (0.80, 860), (2.34, 860), (2.92, 720), (3.45, 800), (3.98, 640), (4.42, 820), (4.90, 660), (5.36, 830), (5.86, 660), (6.20, 930), (3.16, 960)]
    for k, (a, R) in enumerate(spots):                          # with its arms out, every one
        x, z = R * math.cos(a), R * math.sin(a); g = at(x, land(x, z), z); H = min(math.sqrt(max(0, 1095 ** 2 - R * R)), 800 + 120 * math.sin(2 * k)) - land(x, z); ln = X * 0.03 * math.sin(3 * k) + G * 0.03 * math.cos(2 * k); st = W.resample([g, g + (U + ln) * H * 0.5, g + (U + ln * 1.4) * H], 30); st = [p for p in st if np.linalg.norm(p) < 1112]; w.part = "great trees"; T.stem(w, st, lambda s: 31 - 23 * s, 7, 30, subject, thick=12)
        n = 13
        for m in range(n):                                      # every needle on, up to the water and not an inch more
            y = land(x, z) + 90 + (skin - 60 - land(x, z) - 90) * m / (n - 1); c = g + (U + ln) * (y - land(x, z)); L = 190 * (1 - 0.62 * m / n) + 18 * math.sin(3 * m + k); nb = 7 if m < 8 else 6
            for i in range(nb):
                b = math.tau * (i + 0.5 * (m % 2)) / nb + 0.6 * k; d = o(b); tip = c + d * L - U * L * 0.34; mid = c + d * L * 0.55 - U * L * 0.10
                for q0, sz in ((mid, (L * 0.36, 8, L * 0.56)), (tip, (L * 0.28, 7, L * 0.42))):
                    if 470 < np.linalg.norm(q0) < 1115:
                        ax = W.unit(tip - c); w.part = "great needles"; w.plate(q0, W.unit(U - ax * (U @ ax)), ax, sz, leaf_)
    for j in range(13):                                         # the skin of the water, and where the hole is
        R = 90 + 74 * j; n = max(5, int(R * math.tau / 96))
        for i in range(n):
            a = math.tau * (i + 0.5 * (j % 2)) / n; p = at(R * math.cos(a), skin + 14 * math.sin(R / 70 - 2 * a), R * math.sin(a))
            if np.linalg.norm(p) < 1105 and math.hypot(R * math.cos(a) - 60, R * math.sin(a) - 560) > 210 and (2 * i + 3 * j) % 5 < 3:
                w.part = "great skin"; w.plate(p, W.unit(U + 0.15 * math.cos(R / 70 - 2 * a) * o(a)), np.cross(U, o(a)), (24, 8, 86), second)
    def fish(c, f, z, dom):
        sd = np.cross(U, f); solid(c, (sd, U, f), (17 * z, 30 * z, 74 * z), 22, (24 * z, 10, 26 * z), lambda e: dom, "great fish")
        for e in (-1, 1):
            d = W.unit(-f + U * e * 0.8); w.part = "small fins"; w.plate(c - f * 92 * z + d * 26 * z, sd, d, (22 * z, 9, 54 * z), dom)
        w.part = "small fins"; w.plate(c + U * 40 * z - f * 6 * z, sd, W.unit(-f + 0.6 * U), (24 * z, 9, 40 * z), dom)
    for k in range(17):                                         # there are fish in it where the birds go
        a = 0.30 + math.tau * k / 17; R = 570 + 70 * math.sin(2.3 * k); y = 210 * math.sin(2 * a + 0.4) + 60 * math.sin(3 * k); p = at(0, y) + o(a) * R; f = W.unit(np.cross(U, o(a)) * -1 + U * 0.35 * math.cos(2 * a + 0.4)); fish(p, f, 1.0 + 0.3 * math.sin(1.7 * k), subject)
    c = at(-210, 190, 800); f = W.unit(X * 0.75 - G * 0.35 - U * 0.55); up = W.unit(U - f * (U @ f)); sd = np.cross(up, f)                  # in flippers
    solid(c, (sd, up, f), (30, 25, 58), 28, (22, 12, 24), lambda e: leaf_, "small diver"); h = c + f * 86 + up * 8; solid(h, (sd, up, f), (25, 25, 26), 16, (18, 11, 18), lambda e: subject, "small diver"); w.part = "small diver"; w.plate(h + f * 30, f, sd, (24, 10, 42), leaf_); w.plate(c + up * 38 - f * 6, up, f, (30, 26, 78), subject)
    for e in (-1, 1):
        rod_([c - f * 54 + sd * e * 15, c - f * 110 + sd * e * 24 + up * e * 12, c - f * 158 + sd * e * 24 + up * e * 30], 19, 19, leaf_, "small diver", 32); d = W.unit(-f + up * e * 0.5); w.part = "small diver"; w.plate(c - f * 162 + sd * e * 24 + up * e * 32 + d * 44, W.unit(up - d * (up @ d)), d, (44, 9, 84), subject); rod_([c + f * 36 + sd * e * 32, c + f * 66 + sd * e * 66, c + f * 116 + sd * e * 70], 15, 15, leaf_, "small diver", 30)
    for k in range(7):                                          # breathe out slowly
        p = h + up * (40 + 46 * k) + X * 14 * math.sin(2 * k); w.part = "small bubbles"; w.plate(p, W.unit(G + 0.4 * X * math.sin(k)), U, (17 + 3 * k, 13, 17 + 3 * k), subject)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1130, d, W.BED)
    first(w, "small diver", "small bubbles", "small fins")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, -20, 1115).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-480, -200, 980).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(200, 880, 640).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(260, -440, 960).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Halfanhourround", "membrane": "Cranesover", "cytoplasm": ("Needles", "layers"), "sky": "Cygnets"}
FLORA = [
    {"species": "Bladderwrack", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Fiddlehead", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Otter", "Time"), ("Dragonfly", "Space"), ("Swallow", "Mass"), ("Firefly", "Charge"), ("Owl", "Space"), ("Fox", "Time"))]
HIVES = []
