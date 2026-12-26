"""A row of paper trees, folded and cut out and pulled open, standing all the way round the core and holding hands, with the scissors still in the last one.

There are bits all over the carpet.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "papertrees"
SEED = 4483
NAME = "You Only Have to Cut Out One"
DESCRIPTION = "You fold it, and you fold it, and you fold it again, and you draw half of a tree. It has got to be half. And then you cut that out, just the one, and you must not cut the ends of the branches, whatever you do, because that is their hands. And she did it. She had her tongue out. And she got hold of the two ends and she pulled. And it was a wood. It went right across the carpet and it went round the lamp and it was still coming. She had only cut out one. She has looked in the envelope to see where the others were. Fly in at the gap, round the light, through the holes, and mind the scissors. They are the good scissors. They are the ones that nobody is allowed to have. And do not breathe out. Nobody open a door."
ORIGIN = {
    "maker": "a girl with her tongue out",
    "today": "a flora has been told to hold hands and is not letting go",
    "needs": "a flora is hiding in the bits",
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
    X = -S; at = lambda a: X * math.cos(a) + G * math.sin(a); N = 9
    def wd(y):                                                  # half of a tree; it has got to be half
        if y < 0.10:
            return 0.15
        if y < 0.175:
            return 1.0                                          # that is their hands
        for lo, hi, a, b in ((0.175, 0.44, 0.86, 0.36), (0.44, 0.72, 0.76, 0.24), (0.72, 1.001, 0.52, 0.03)):
            if y < hi:
                return a + (b - a) * (y - lo) / (hi - lo)
        return 0.03
    ys = np.array([0, 0.05, 0.099, 0.101, 0.135, 0.17, 0.215, 0.26, 0.305, 0.35, 0.395, 0.439, 0.441, 0.48, 0.52, 0.56, 0.60, 0.64, 0.68, 0.719, 0.721, 0.76, 0.80, 0.84, 0.88, 0.92, 0.96, 0.99])
    us = np.linspace(-1, 1, 11); half = math.pi / N
    for t in range(1, N):                                       # and it was still coming
        a0 = math.pi / 2 + math.tau * t / N; lean = 26 * math.sin(2.1 * t)
        def f(u, v, a0=a0, lean=lean):
            w_ = wd(v) * u; return at(a0 + half * w_ * 0.985) * (735 - 105 * abs(w_) + lean * v) + U * (-470 + 1010 * v)
        def hole(i, j):                                         # through the holes
            u = (us[i] + us[i + 1]) / 2; y = (ys[j] + ys[j + 1]) / 2; k = abs(u) * wd(y)
            return (abs(y - 0.24) / 0.10 + abs(k - 0.42) / 0.20 < 1) or (abs(y - 0.55) / 0.085 + k / 0.17 < 1) or (abs(y - 0.31) / 0.05 + k / 0.11 < 1)
        w.part = "great paper trees"; T.sheet(w, f, us, ys, leaf_ if t % 2 else second, skip=hole, thick=9)
    p = at(math.pi / 2 - 0.47) * 830 + U * -190; o = at(math.pi / 2 - 0.47); r = W.unit(np.cross(U, o)); r = r if r @ X > 0 else -r; ax = W.unit(U * 0.62 + r * 0.78); cr = W.unit(np.cross(o, ax)); pt = lambda x, y, z=0: p + ax * x + cr * y + o * z
    for s in (-1, 1):                                           # the good scissors
        q = 0.21 * s; ca, sa = math.cos(q), math.sin(q); z = 17 * s
        for k in range(10):
            x = 24 + 37 * k; h = 74 * (1 - (k / 10.5) ** 1.6) + 12; w.part = "great scissors"; w.plate(pt(x * ca, x * sa + s * h * 0.30, z), o, ax * ca + cr * sa, (h, 14, 36), subject)
        rod_([pt(-x * ca, -x * sa, z) for x in (18, 90, 160)], 44, 20, subject, "great scissors", 36)
        c = pt(-262, -s * 98, z); rod_([c + (ax * math.cos(v) * 96 + cr * math.sin(v) * 70) for v in np.linspace(0, math.tau, 27)], 33, 27, subject, "great scissors", 36)
    w.part = "great scissors"; w.plate(pt(0, 0, 44), o, ax, (42, 16, 42), second)
    for i in range(230):                                        # there are bits all over the carpet
        a = i * W.GOLDEN; r_ = 1000 * math.sqrt((i + 6) / 236); y = -560 - 34 * ((i * 0.7549) % 1); n = W.unit(U + 0.55 * at(2.3 * i)); w.part = "great bits"
        if r_ < 1010:
            w.plate(at(a) * r_ + U * y, n, W.unit(np.cross(n, at(1.7 * i))), (30 + 14 * math.sin(3 * i), 8, 44 + 16 * math.sin(5 * i)), subject)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 850, d, W.BED)
    first(w, "great scissors")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-40, 20, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-760, 240, 760).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 960, 460).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(560, -120, 930).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Parasols", "membrane": "Stitches", "cytoplasm": ("Snowflake", "even"), "sky": "Starfield"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Moth", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Butterfly", "Space"), ("Wisp", "Time"))]
HIVES = []
