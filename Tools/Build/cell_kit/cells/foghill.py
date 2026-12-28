"""A hill at the edge of a desert where it never rains, with big nets standing up on it to catch the fog. The fog comes through in the morning, and a bit of it stays behind in the net, and runs down, and drips in a gutter, and goes along a pipe, and there is a wood.

There was no wood before. There was a man with a net.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "foghill"
SEED = 5508
NAME = "He Is Fishing for a Cloud"
DESCRIPTION = "It has not rained here since his grandfather. It has not rained here in the way that you have not been to the moon. But every morning, there is a cloud, and it comes up off the sea, and it walks up the hill, and goes straight through the village, and out of the back, and nobody has ever got a drop out of it. And this man looked at a spider. There was a web on his gate, and it was soaking. So he got two poles, and he got a net, the kind that you put over cherries, and he stood it up on the hill. And everybody came to look at him. And they said, what are you going to catch with that. And he said, that. They laughed so much that somebody had to sit down. And it dripped. It dripped into a bucket all night, and in the morning he put it on a tree about as big as your thumb. Fly in with the fog, through the net, you will not feel it, once round the light, and down the gutter to the wood. That one there is as big as a house. That is his thumb."
ORIGIN = {
    "maker": "a man, a net and a cloud that was only passing",
    "today": "a flora was as big as his thumb",
    "needs": "a flora has caught a bit too",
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
    def crown(lumps, n, plate, dom, tag):                       # leaves on the outside only
        for i, (c, r) in enumerate(lumps):
            near = [q for k, q in enumerate(lumps) if k != i and np.linalg.norm(q[0] - c) < q[1] + r]
            for e in W.fibonacci(int(n * (r / 150) ** 2) + 6):
                e = np.asarray(e); p = c + e * r
                if ok(p) and all(np.linalg.norm(p - a) > b * 0.93 for a, b in near):
                    w.part = tag; w.plate(p, W.unit(e + 0.22 * np.array([math.sin(p[0]), math.sin(p[1]), math.sin(p[2])])), T.round_about(W.unit(e), p[0]), plate, dom)
    def folk(g, up, f, k, a, b, Q=1.0):                         # somebody, standing about
        f = W.unit(f - up * (f @ up)); sd = np.cross(up, f); solid(g + up * 58 * Q, (sd, up, f), (27 * Q, 52 * Q, 22 * Q), 24, (19 * Q, 12, 23 * Q), a, "small people"); solid(g + up * 132 * Q, (sd, up, f), (22 * Q, 23 * Q, 22 * Q), 14, (16 * Q, 11, 17 * Q), b, "small people")
        for e in (-1, 1):
            h = (70, 128, 40)[(k + (e > 0)) % 3]; rod_([g + up * 88 * Q + sd * e * 26 * Q, g + up * (66 + h * 0.2) * Q + sd * e * 52 * Q + f * 16 * Q, g + up * h * Q + sd * e * 50 * Q + f * 44 * Q], 13, 12, a, "small people", 28)
    X = -S; at = lambda x, y, z: X * x + U * y + G * z; ring = lambda v: X * math.cos(v) + G * math.sin(v)
    land = lambda x, z: -760 + 330 * math.exp(-((x + 640) / 330) ** 2) + 330 * math.exp(-((x - 640) / 330) ** 2) + 0.00012 * z * z
    xs = np.linspace(-880, 880, 23); zs = np.linspace(-640, 640, 17); GL = lambda x, z: at(x, land(x, z), z)
    w.part = "great hill"; T.sheet(w, GL, xs, zs, lambda i, j: second, thick=5, skip=lambda i, j: not ok(GL((xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2)))
    nets = ((-640, 190, 0.35, 1.0), (640, 190, -0.35, 1.0), (-700, -110, 0.2, 1.0), (700, -110, -0.2, 1.0), (-560, -400, 0.1, 0.9), (560, -400, -0.1, 0.9), (-560, 470, 0.6, 0.8), (560, 470, -0.6, 0.8))
    for m, (x, z, tw, q) in enumerate(nets):                    # the nets
        s = 1 if x > 0 else -1; d = W.unit(X * math.cos(tw) + G * math.sin(tw)); n = np.cross(d, U); c = at(x, land(x, z), z); Wd = 235 * q; y0, y1 = 150 * q, 560 * q; bow = lambda u, v: n * 34 * math.sin(math.pi * u) * math.sin(math.pi * v)
        P = lambda u, v: c + d * (u * 2 - 1) * Wd + U * (y0 + (y1 - y0) * v) + bow(u, v)
        for e in (-1, 1):
            rod_([c + d * e * (Wd + 16) + U * (land(x + e * Wd, z) - land(x, z)) * 0.8, c + d * e * (Wd + 16) + U * (y1 + 34)], 20, 19, second, "great poles", 44)
        for a in range(11):
            for b in range(8):
                u, v = a / 10, (b + 0.5) / 8; p = P(u, v); w.part = "great nets"; ok(p) and w.plate(p, n, U, (9, 8, (y1 - y0) / 8 * 0.86), subject)
        for b in range(7):
            for a in range(10):
                p = P((a + 0.5) / 10, (b + 0.5) / 6.5 if b < 6 else 0.99) + n * 13; w.part = "great nets"; ok(p) and w.plate(p, n, d, (8, 8, Wd * 0.2 * 0.8), subject)
        rod_([P(0, 0) - U * 24, P(1, 0) - U * 34], 24, 14, leaf_, "small gutters", 46)
        for a in range(6): p = P((a + 0.5) / 6, 0) - U * (52 + 18 * (a % 3)); w.part = "small drips"; ok(p) and w.plate(p, n, U, (10, 9, 20), leaf_)
        g0 = P(0 if s > 0 else 1, 0) - U * 40; g1 = at(s * 250, land(250, z) + 26, z * 0.7); rod_([g0, (g0 + g1) / 2 - U * 60, g1], 15, 14, leaf_, "small pipes", 44)
    for i in range(66):                                         # and there is a wood
        x = -330 + 660 * ((i * 0.7549) % 1); z = -600 + 1240 * ((i * 0.5698) % 1); b = at(x, land(x, z) + 4, z); big = 1 - abs(x) / 460
        if ok(b): pine(b, U, X, (110 + 150 * ((i * 0.381) % 1)) * big + 60, 58 * big + 16, i, leaf_, second)
    man = at(-330, land(330, 600) + 160, 600); person(man, U, W.unit(-X * 0.4 + G * 0.9), 1.05, (((-80, 150, 20), (-90, 236, 40)), ((70, 70, 10), (76, 0, 20))), (((-32, -70, 6), (-34, -146, 0)), ((32, -70, 6), (34, -146, 0))), subject, 1, leaf_, subject, leaf_, "small man")
    for k in range(20):                                         # and here is the fog, going straight through
        s = 1 if k % 2 else -1; x = s * (430 + 420 * ((k * 0.7549) % 1)); y = -170 + 420 * ((k * 0.5698) % 1); q = [at(x + 46 * math.sin(0.008 * z + k) - s * 0.10 * z, y + 40 * math.sin(0.006 * z + 2 * k) - 0.10 * z, z) for z in range(-640, 700, 78)]
        for m, (a_, b_) in enumerate(zip(q, q[1:])):
            p = (a_ + b_) / 2; w.part = "great fog"; ok(p) and w.plate(p, W.unit(U + 0.3 * X), W.unit(b_ - a_), (15 + 9 * math.sin(math.pi * m / 17), 7, 70), leaf_)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "great nets", "small man", "small drips")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(30, 20, 1095).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-560, -80, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(200, 860, 620).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(520, -380, 860).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Onthecountofthree", "membrane": "Onestickplease", "cytoplasm": ("Underarock", "streams"), "sky": "Sentries"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.6},
    {"species": "Conifer", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Lycosa", "Mass"), ("Gecko", "Time"), ("Hummingbird", "Charge"), ("Swallow", "Space"), ("Mouse", "Time"), ("Beetle", "Mass"))]
HIVES = []
