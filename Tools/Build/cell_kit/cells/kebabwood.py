"""A kebab as long as a valley, held over a barbecue as wide as a lake. It has got a wood on it, and a toadstool, and a slice of log, and the core is the tomato.

He has been told not to keep prodding it.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "kebabwood"
SEED = 4481
NAME = "Turn It Before It Catches"
DESCRIPTION = "He said he would do it. He has got the apron. And there was not anything in, there was half a pepper, so he went up the garden with a skewer, and he was gone for a bit, and he came back with a wood on it. A whole one. A round one. And she said, what is that. And he said, that is the vegetarian. There is a toadstool, there is a nice bit of log, there is another wood, and he did think about the cottage, he had the cottage in his hand, and then somebody opened a window. And in the middle there is one tomato, and it is far too hot. It is always the tomato. Fly in over the smoke, round the light, along the skewer, and down between the bars. Mind, it has got to be turned. Somebody turn it. It is black on that side. No, that is just the bark."
ORIGIN = {
    "maker": "a man who will not be told",
    "today": "a flora has asked if there is a salad",
    "needs": "a flora has put itself on a skewer, between two mushrooms",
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
    X = -S; at = lambda a: X * math.cos(a) + G * math.sin(a); K = W.unit(X * 0.95 + U * 0.13 + G * 0.10); a1 = W.unit(np.cross(K, G)); a1 = a1 if a1 @ U > 0 else -a1; a2 = np.cross(K, a1); ar = lambda q: a1 * math.cos(q) + a2 * math.sin(q)
    rod_([K * s for s in (424, 800, 1100)], 24, 22, second, "great skewer", 36); rod_([K * -s for s in (424, 800, 1040)], 24, 22, second, "great skewer", 36)
    for k in range(3):
        w.part = "great skewer"; w.plate(K * (1118 + 18 * k), a1, K, (21 - 5 * k, 20 - 4 * k, 17), second)
    rod_([K * -1098 + (K * math.cos(q) + a1 * math.sin(q)) * 58 for q in np.linspace(0, math.tau, 21)], 24, 22, second, "great skewer", 34)
    def ball(s, R, n, H):                                       # a whole wood, a round one
        c = K * s; solid(c, (a1, K, a2), (R, R, R), int(5 + R * R / 105), (34, 14, 34), lambda e: subject, "great balls", keep=lambda e: abs(e[1]) < 0.93)
        for i in range(n):
            e = np.asarray(W.fibonacci(n)[i]); d = W.unit(e[0] * a1 + e[1] * K * 0.82 + e[2] * a2)
            pine(c + d * (R + 12), d, W.unit(np.cross(d, K)), H, 62, i, leaf_, second)
    def slice_(s, R, h):                                        # a nice bit of log
        for z in (-h, h):
            for r in np.arange(48, R - 20, 37):
                rod_([K * (s + z) + ar(q) * r for q in np.linspace(0, math.tau, 8 + int(r // 6))], 24, 17, second, "great log", 33)
        w.part = "great log bark"; T.sheet(w, lambda q, z: K * (s + z * (h + 12)) + ar(q) * (R + 9 * math.sin(9 * q)), np.linspace(0, math.tau, 43), np.linspace(-1, 1, 5), subject, thick=15)
    def cap(s, R, z):                                           # a toadstool
        c = K * s; solid(c, (a1, K * z, a2), (R, R * 0.72, R), int(R * R / 190), (36, 15, 36), lambda e: second, "great cap", keep=lambda e: -0.02 < e[1] < 0.97)
        for q in range(26):
            v = math.tau * q / 26; w.part = "great gills"; w.plate(c - K * z * 12 + ar(v) * R * 0.60, -a1 * math.sin(v) + a2 * math.cos(v), ar(v), (22, 11, R * 0.66), leaf_)
        for q in range(12):
            v = q * W.GOLDEN; e = 0.40 + 0.045 * q; n = W.unit(ar(v) * e + K * z * 0.75); w.part = "great spots"; p = c + ar(v) * (n @ ar(v)) * R + K * z * (n @ (K * z)) * R * 0.72; w.plate(p + n * 24, n, K, (42, 14, 42), subject)
    cap(500, 285, 1); ball(790, 122, 30, 150); slice_(1010, 225, 34)
    slice_(-520, 265, 42); ball(-775, 112, 28, 145); cap(-950, 235, -1)
    Y = -690; RG = 800                                          # and down between the bars
    for i in range(17):
        x = -720 + 90 * i; l = math.sqrt(max(1.0, RG * RG - x * x)) - 16; rod_([X * x + G * -l + U * Y, X * x + U * Y, X * x + G * l + U * Y], 21, 18, second, "great bars", 44)
    rod_([at(q) * RG + U * Y for q in np.linspace(0, math.tau, 91)], 34, 28, second, "great bars", 48)
    w.part = "great barbecue"; T.sheet(w, lambda q, v: at(q) * 836 * math.cos(1.05 * v) + U * (Y + 10 - 340 * math.sin(1.05 * v)), np.linspace(0, math.tau, 65), np.linspace(0, 1, 9), leaf_, thick=11)
    for i in range(120):                                        # the coals
        a = i * W.GOLDEN; r = 560 * math.sqrt((i + 0.5) / 120); p = at(a) * r + U * (Y - 120 - 60 * (1 - (r / 560) ** 2) + 9 * math.sin(4 * i)); w.part = "great coals"; w.plate(p, W.unit(U + 0.5 * at(2.3 * i)), at(1.7 * i), (42, 26, 48), subject)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 850, d, W.BED)
    first(w, "great spots")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-40, 20, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-760, 160, 760).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 960, 460).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(600, -300, 860).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Cauldron", "membrane": "Flames", "cytoplasm": ("Cinders", "even"), "sky": "Woodland"}
FLORA = [
    {"species": "Cholla", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Babirusa", "Time"), ("Casuarius", "Space"), ("Basilisk", "Mass"),
    ("Hornet", "Charge"), ("Fennec", "Space"), ("Firefly", "Time"))]
HIVES = []
