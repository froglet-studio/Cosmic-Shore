"""A round wood that was planted fifty years ago in ten rings, one inside the other, to find out how far apart trees like to be. It has grown up into the shape of a bowl, and the core is in it. Nobody had looked at it from above until now.

People thought that it was visitors.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "ringplanting"
SEED = 5431
NAME = "It Was Only to See How Far Apart They Like to Be"
DESCRIPTION = "They saw it from an aeroplane. Two of them, side by side, in the middle of all that forest, perfect. Rings. And of course people went mad. There was a man on the television with a map. They said, it is a message, they said, it is where they came down. And in an office there was an old man with a filing cabinet, and he said, oh, is it finished? Because in 1973 they had wanted to know something. They had wanted to know how much room a tree likes. So they put one in the middle, and then ten, and then a ring, and a ring, and each one a bit further out than the one before. And they wrote it down, and they went home, and they waited for fifty years. And the answer is that the ones with more room are taller, and the ones in the middle have got their elbows in. It was only that. It is still the most beautiful thing that anybody ever did to find out something dull. Fly in over the rim, down the steps of it, round the light, and out through the gap where one did not take."
ORIGIN = {
    "maker": "one question and fifty years",
    "today": "a flora is in the seventh ring and has plenty of room",
    "needs": "a flora is in the middle with its elbows in",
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
    ax = W.unit(U * 0.90 + G * 0.44); e1 = X; e2 = W.unit(np.cross(ax, e1)); e2 = e2 if e2 @ G > 0 else -e2; rg = lambda v: e1 * math.cos(v) + e2 * math.sin(v)
    bowl = lambda r: -ax * (690 - 0.00080 * r * r)              # the ground
    for k, r in enumerate((225, 330, 432, 532, 630, 726, 818, 906, 985)):
        H = 92 + 27 * k; wd = 52 + 3.4 * k; n = int(math.tau * r / (wd * 1.22)); dom = subject if k % 2 else leaf_
        for i in range(n):
            if k in (6, 7, 8) and i == int(n * 0.30): continue    # one did not take
            v = math.tau * (i + 0.5 * (k % 2)) / n; b = rg(v) * r + bowl(r); up = W.unit(ax * 1.0 - rg(v) * 0.12); h = min(H, 1090 - np.linalg.norm(b)) if b @ up > 0 else H; h = max(h, 90)
            x_ = W.unit(np.cross(up, rg(v))); z_ = np.cross(x_, up)
            if np.linalg.norm(b + up * h) > 1120: continue
            for m in range(4):                                  # a pine, as thin as it can get away with
                a = math.tau * (m + 0.5) / 4; o = x_ * math.cos(a) + z_ * math.sin(a); s_ = np.cross(up, o); lean = math.atan2(wd * 0.40, h * 0.86); ln = W.unit(up * math.cos(lean) - o * math.sin(lean)); nn = W.unit(o * math.cos(lean) + up * math.sin(lean))
                w.part = "great pines %d" % (k % 2); w.plate(b + up * h * 0.32 + o * wd * 0.36, nn, ln, (wd * 0.62, 9, h * 0.50), dom); w.plate(b + up * h * 0.76 + o * wd * 0.155, nn, ln, (wd * 0.27, 9, h * 0.34), dom)
        M = int(math.tau * r / 66)
        for i in range(M):                                      # so that they could walk round and measure
            v = math.tau * i / M; q = rg(v) * (r + 50) + bowl(r + 50) - ax * 14
            if ok(q): w.part = "small paths"; w.plate(q, W.unit(ax - rg(v) * 0.0016 * r), W.unit(np.cross(ax, rg(v))), (24, 9, 56), second)
    c = at(330, 560, 560); f = W.unit(-X - U * 0.12 + G * 0.10); sd = W.unit(np.cross(U, f)); up = np.cross(f, sd); q = 1.35      # they saw it from an aeroplane
    for i in range(9):
        r = (17, 27, 33, 35, 34, 29, 23, 17, 11)[i] * q
        for m in range(8):
            a = math.tau * (m + 0.5 * (i % 2)) / 8; o = sd * math.cos(a) + up * math.sin(a); p = c + f * (4 - i) * 31 * q + o * r; w.part = "small aeroplane"; w.plate(p, o, f, (math.tau * r / 8 * 0.9, 10, 28 * q), subject)
    for s in (-1, 1):
        for i in range(6):
            for g in (0, 1): w.part = "small wings"; w.plate(c + up * (34 if g == 0 else 30) * q + f * (44 - 32 * g) * q + sd * s * (22 + 36 * i) * q, up, sd, (28 * q, 10, 33 * q), subject)
        for i in range(2): w.plate(c - f * 118 * q + sd * s * (24 + 28 * i) * q, up, sd, (36 * q, 10, 26 * q), subject)
        w.part = "small people"; solid(c + sd * s * 46 * q + up * 10 * q + f * 28 * q, (sd, up, f), (15 * q, 16 * q, 15 * q), 8, (14 * q, 10, 15 * q), leaf_, "small people")
    w.part = "small wings"; w.plate(c - f * 122 * q + up * 36 * q, sd, up, (34 * q, 10, 44 * q), subject)
    for m in range(3): a = math.tau * m / 3 + 0.4; o = sd * math.cos(a) + up * math.sin(a); w.part = "small propeller"; w.plate(c + f * 146 * q + o * 30 * q, f, o, (13 * q, 9, 50 * q), leaf_)
    p = bowl(0) + ax * 20 + rg(1.2) * 86; folk(p, ax, W.unit(rg(1.2)), 2, leaf_, subject, 0.9)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "small aeroplane", "small wings", "small people")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, 430, 1000).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-740, 560, 560).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(120, 1080, 240).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(420, -60, 1010).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Zoetrope", "membrane": "Weddingday", "cytoplasm": ("Needles", "rings"), "sky": "Afterglow"}
FLORA = [
    {"species": "Conifer", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.6},
    {"species": "CottonGrass", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Kestrel", "Charge"), ("Swallow", "Space"), ("Squirrel", "Time"), ("Bee", "Charge"), ("Owl", "Space"), ("Beetle", "Mass"))]
HIVES = []
