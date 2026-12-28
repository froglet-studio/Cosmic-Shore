"""The morning that something came down out of the sky over a forest, a long way from anywhere, and went off before it landed. Every tree for thirty miles has been laid flat, all pointing away from it. The ones that were right underneath are still standing up.

A man was sitting on his porch.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "flatforest"
SEED = 4871
NAME = "He Was Sitting on the Porch"
DESCRIPTION = "He had his shirt off, because it was June. He had just sat down. It was a quarter past seven, and there was nobody else for about forty miles, and that is how he likes it. And the sky came open. There was a light in it with a bigger light round it, and he thought that his shirt was on fire, and he looked, and he was not wearing it. And then the porch was over there. And then there was a noise. And when he got up, there was not a tree. There were eighty million of them, and somebody had combed them. They all went outwards, as neat as anything. It was nineteen years before anyone came to ask. He told them about the shirt. Fly in under the light, down among the bare ones that never fell over, and along with the trunks, any way at all, it is always away, until you get to the edge where they start to be trees again. There is a man up there. He would like his hat."
ORIGIN = {
    "maker": "something about as big as a church, that never quite arrived",
    "today": "a flora is coming up between the trunks, because there is a lot of light now",
    "needs": "a flora has been told about it, and does not go under anything bright",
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
    X = -S; at = lambda x, y, z=0: X * x + U * y + G * z; RB = 1060
    def B(th, a, r=RB):                                         # th = how far from right underneath
        return (-U * math.cos(th) + (X * math.cos(a) + G * math.sin(a)) * math.sin(th)) * r
    rows = 15; THM = 1.72
    for i in range(rows):                                       # the ground, in patches
        th = 0.05 + (THM - 0.05) * (i + 0.5) / rows; n_ = max(5, int(math.tau * math.sin(th) * RB / 128))
        for j in range(n_):
            a = math.tau * (j + 0.5 * (i % 2)) / n_
            if math.sin(4.1 * i + 2.7 * j) > 0.72:
                continue
            p = B(th, a, RB + 34 + 9 * math.sin(3 * a + 4 * th)); w.part = "great ground"; w.plate(p, -W.unit(p), W.unit(B(th + 0.05, a) - B(th - 0.05, a)), (math.tau * math.sin(th) * RB / n_ * 0.95, 12, (THM / rows) * RB * 0.92), second)
    n = 0                                                       # eighty million of them, and somebody had combed them
    for i in range(330):
        v = (i + 0.5) / 330; th = 0.36 + 1.12 * v ** 0.72; a = i * W.GOLDEN; L = 150 + 50 * math.sin(2.7 * i) ** 2; da = 0.035 * math.sin(1.9 * i); p0 = B(th, a, RB - 8); p1 = B(th + L / RB, a + da, RB - 14 - 10 * math.sin(3.3 * i) ** 2); d = W.unit(p1 - p0); n_ = -W.unit(p0)
        if np.linalg.norm(p0 * [1, 1, 1]) > 1100 or th + L / RB > 1.66:
            continue
        rod_([p0 + (p1 - p0) * u + n_ * 6 for u in np.linspace(0, 1, 4)], 21, 18, leaf_, "fallen trees", 60)
        g = np.cross(n_, d); w.part = "root plates"; w.plate(p0 - d * 14 + n_ * 22, d, g, (54, 13, 48), subject)
        if i % 2 == 0:
            for u, e in ((0.55, 1), (0.72, -1), (0.88, 1)):
                rod_([p0 + (p1 - p0) * u + n_ * 14, p0 + (p1 - p0) * (u + 0.10) + n_ * 32 + g * e * 30], 10, 10, leaf_, "broken boughs", 40)
    for i in range(44):                                         # right underneath, still standing up
        v = (i + 0.5) / 44; th = 0.33 * math.sqrt(v); a = i * W.GOLDEN; p = B(th, a, RB); d = W.unit(U - 0.25 * W.unit(p)); h = 250 + 130 * math.sin(2.2 * i) ** 2; rod_([p, p + d * h * 0.5, p + d * h], 24, 20, leaf_ , "bare poles", 60)
        for u in (0.45, 0.7):
            g = T.round_about(d, 2.1 * i + 5 * u); w.part = "bare poles"; rod_([p + d * h * u + g * 10, p + d * h * (u + 0.05) + g * 40], 9, 9, leaf_, "bare poles", 34)
    for i in range(64):                                         # and at the edge they start to be trees again
        a = math.tau * i / 64 + 0.02 * math.sin(5 * i); th = 1.60 + 0.07 * math.sin(3.7 * i); p = B(th, a, RB - 6); d = -W.unit(p); lean = W.unit(B(th + 0.05, a) - B(th - 0.05, a)); d = W.unit(d + lean * 0.35); h = 150 + 50 * math.sin(2.3 * i) ** 2; g = W.unit(np.cross(d, lean)); k_ = np.cross(d, g); rod_([p, p + d * 40], 20, 20, second, "pine trunks", 44)
        for t_ in range(3):
            r = (56 - 15 * t_) * h / 165; y = h * (0.24 + 0.25 * t_); w.part = "far pines"; T.sheet(w, lambda b, u: p + d * (y + u * h * 0.30) + (g * math.cos(b) + k_ * math.sin(b)) * r * (1 - 0.86 * u), np.linspace(0, math.tau, 9), np.linspace(0, 1, 3), second, thick=11)
    for q, (R, ti) in enumerate(((520, 0.0), (640, 0.0), (780, 0.0))):       # the sky came open
        for a in np.linspace(0, math.tau, int(26 + 8 * q), endpoint=False):
            o = X * math.cos(a) + G * math.sin(a); p = o * R + U * (235 + 150 * q + 22 * math.sin(5 * a)); L = 62 + 26 * math.sin(7 * a + q) ** 2; w.part = "great flash"; w.plate(p, W.unit(U + 0.55 * o), o, (math.tau * R / (26 + 8 * q) * 0.62, 16, L * 1.35), subject)
    for i in range(46):                                         # and where it came in
        v = i / 46; c = at(-60 - 560 * v, 470 + 560 * v, -110 - 330 * v); 
        if np.linalg.norm(c) < 1130:
            b = 2.4 * i; g = X * math.cos(b) + G * math.sin(b); r = 24 + 74 * v; p = c + g * r; w.part = "great trail"
            if np.linalg.norm(p) < 1130:
                w.plate(p, g, W.unit(at(-560, 560, -330)), (34, 15, 76), subject)
    a = 1.02; th = 1.30; p = B(th, a, RB - 40); up = -W.unit(p); f = W.unit(np.cross(up, U)); s_ = np.cross(up, f)     # a man, and his porch
    for i in range(5):
        w.part = "small porch"; w.plate(p + up * 26 + s_ * (-80 + 40 * i), up, f, (35, 13, 170), subject)
    for e in (-1, 1):
        for z in (-1, 1):
            rod_([p + s_ * 80 * e + f * 76 * z + up * 34, p + s_ * 80 * e + f * 76 * z + up * 190], 19, 19, second, "small porch", 52)
        for j in range(2):
            w.part = "small roof"; w.plate(p + up * (236 - 40 * j) + s_ * e * (24 + 44 * j), W.unit(up + 0.8 * s_ * e), f, (52, 13, 190), leaf_)
    h_ = p + f * 190 + up * 70                                  # not on it
    solid(h_, (s_, up, f), (34, 36, 50), 28, (21, 12, 23), lambda e: second, "small man"); solid(h_ + f * 76 + up * 6, (s_, up, f), (29, 30, 29), 18, (19, 11, 20), lambda e: second, "small man")
    for e in (-1, 1):
        rod_([h_ - f * 40 + s_ * e * 18, h_ - f * 80 + s_ * e * 30 + up * 34, h_ - f * 120 + s_ * e * 34 + up * 20], 18, 18, leaf_, "small legs", 30); rod_([h_ + f * 34 + s_ * e * 34, h_ + f * 60 + s_ * e * 76 + up * 22, h_ + f * 96 + s_ * e * 96 + up * 50], 15, 15, second, "small arms", 30)
    ht = h_ + f * 150 + up * 120; w.part = "small hat"; w.plate(ht, W.unit(up + 0.5 * f), s_, (92, 12, 92), subject); w.plate(ht + W.unit(up + 0.5 * f) * 24, W.unit(up + 0.5 * f), s_, (48, 32, 48), subject)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1130, d, W.BED)
    first(w, "small hat", "small man", "small legs", "small arms", "small porch", "small roof", "great flash")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, 330, 960).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-560, 260, 680).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(200, 940, 420).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(420, -460, 760).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Cucumberslices", "membrane": "Flames", "cytoplasm": ("Rutting", "even"), "sky": "Stagline"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moose", "Time"), ("Owl", "Space"), ("Wolf", "Mass"), ("Firefly", "Charge"), ("Swift", "Space"), ("Moth", "Time"))]
HIVES = []
