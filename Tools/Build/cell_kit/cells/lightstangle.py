"""The lights for the tree, one string of them, out of the box where they were put away nicely last year. It goes round and round the core in the worst knot that anybody has ever seen, and the tree is standing there waiting.

One of them is out, so they all are.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "lightstangle"
SEED = 4519
NAME = "He Put Them Away Nicely"
DESCRIPTION = "He did it properly. He wants that understood. He wound them round a bit of card, last January, he put a rubber band on it, and he put it in the box, on the top, on its own, and he shut the lid. And nobody has been in there. And they have come out like this. It has got a bauble in it. It has got a fork in it. She said, do you want some help, and he said no, and that was at half past two. He has found an end. He has been very pleased with that end for some time. And it is dark now, and the tree has got its arms out, and she has been to the shop and bought some more. Fly in at the loop, round the light, over and under and under and over, and out along the plug. Do not pull it. Do not pull it! That is what it wants."
ORIGIN = {
    "maker": "nobody, it did it by itself in the box",
    "today": "a flora is holding one end and has been told not to move",
    "needs": "a flora has been under it since three o clock",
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
    X = -S; at = lambda a: X * math.cos(a) + G * math.sin(a); TS = W.unit(X * 0.94 - G * 0.34)
    N = 760; path = []                                          # over and under and under and over
    for i in range(N):
        u = i / (N - 1); a = math.tau * 15.0 * u; b = 1.15 * math.sin(math.tau * 3.37 * u + 0.6) ; ax = W.unit(U * math.cos(b) + (X * math.cos(2.2 * u * math.tau) + G * math.sin(2.2 * u * math.tau)) * math.sin(b)); e1 = W.unit(np.cross(ax, W.unit(G + 0.31 * X))); e2 = np.cross(ax, e1)
        r = 575 + 78 * math.sin(math.tau * 7.31 * u) + 34 * math.sin(math.tau * 19.7 * u + 1); path.append((e1 * math.cos(a) + e2 * math.sin(a)) * r + ax * 60 * math.sin(math.tau * 5.1 * u))
    m = W.unit(G + 0.05 * U); path = [p if W.unit(p) @ m < 0.80 else p * 1.0 for p in path]
    run = W.resample(path, 46); seg = []
    for i in range(len(run) - 1):
        c = (run[i] + run[i + 1]) / 2; d = run[i + 1] - run[i]
        if W.unit(c) @ m > 0.86:
            continue
        w.part = "great wire"; w.plate(c, W.unit(c), W.unit(d), (26, 17, 43), leaf_); seg.append((c, W.unit(d)))
    k = 0
    for i in range(3, len(seg), 9):                             # one of them is out, so they all are
        c, d = seg[i]; n = W.unit(c); o = W.unit(n + 0.9 * W.unit(np.cross(d, n)) * (1 if k % 2 else -1)); k += 1
        w.part = "great holders"; w.plate(c + o * 34, d, o, (36, 36, 30), second); t = c + o * 88
        solid(t, (d, o, np.cross(d, o)), (29, 45, 29), 13, (24, 8, 24), lambda e: subject, "great bulbs")
    b = -TS * 935 + U * 90                                      # the tree is standing there with its arms out
    if True:
        foot = b - U * 560; w.part = "great pot"; T.sheet(w, lambda q, v: foot + U * (180 * v) + at(q) * (84 + 34 * v), np.linspace(0, math.tau, 25), np.linspace(0, 1, 6), second, thick=20)
        T.stem(w, W.resample([foot + U * 120, foot + U * 330], 32), lambda s: 34, 8, 32, second, thick=12)
        for y, r in ((290, 214), (430, 184), (565, 148), (690, 106), (800, 62)):
            w.part = "great tree"; T.sheet(w, lambda q, v: foot + U * (y + 150 * (1 - v)) + at(q) * r * (0.12 + 0.88 * v) * (1 + 0.09 * v * math.cos(9 * q)), np.linspace(0, math.tau, 28), np.linspace(0, 1, 6), leaf_, thick=7)
    pl = TS * 1010 - U * 420; tail = [seg[-1][0], TS * 760 - U * 360 + G * 200, TS * 900 - U * 520 + G * 160, pl]; rod_(tail, 23, 21, leaf_, "great wire", 44)
    w.part = "great plug"; pd = W.unit(TS * 0.5 + U * 0.5 + G * 0.3); solid(pl + pd * 50, (W.unit(np.cross(pd, U)), W.unit(np.cross(pd, np.cross(pd, U))), pd), (62, 52, 72), 46, (30, 15, 30), lambda e: second, "great plug")
    for q in range(3):
        o = W.unit(np.cross(pd, U)); z = np.cross(pd, o); w.part = "great plug"; w.plate(pl + pd * 146 + o * 32 * (q - 1) + z * (24 if q == 1 else -12), z, pd, (19, 15, 56), second)
    Q = 1.2; f = W.unit(G * 0.5 - TS * 0.8); hip = TS * 700 - U * 660 + G * 330                                                 # he has found an end
    person(hip, U, f, Q, (((-90, 100, 90), (-60, 170, 170)), ((90, 100, 90), (60, 190, 160))), (((-40, -40, 110), (-44, -120, 120)), ((40, -40, 110), (44, -120, 120))), second, True, subject, subject, second, "great man")
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 940, d, W.BED)
    first(w, "great man")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-40, 20, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-760, 240, 760).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 960, 460).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(700, -240, 800).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Whoturnsthemoff", "membrane": "Fourseasons", "cytoplasm": ("Star", "even"), "sky": "Rightoverleft"}
FLORA = [
    {"species": "Mistletoe", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "GhostBells", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Firefly", "Time"), ("Moth", "Space"), ("Myrmecobius", "Mass"),
    ("Lacewing", "Charge"), ("Mouse", "Space"), ("Lantern", "Time"))]
HIVES = []
