"""A long painting of mountains and pines on a scroll, standing open round the core with a roll still at each end, and somebody very small on a bridge in it.

You are not meant to see it all at once.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "handscroll"
SEED = 4283
NAME = "There Is Somebody Very Small on the Bridge"
DESCRIPTION = "You do it with two hands. You let a bit out with this one, and you take a bit in with that one, and so you go along. And there is a mountain. And there is a lot of nothing, and the nothing is mist, and he has not painted it, he has only left it, and that is the hardest part and it took him a week. And there are three pine trees who have known each other for a long time. And there is a waterfall. And there is a bridge, and there is somebody on it, very small, with a stick, he has stopped to look at the waterfall. And he has been looking at it for nine hundred years. And you go on. And there is his house, there is a light on in it, he is expected. And you want to say so. And you can roll it on a bit, to see if he gets there. And you can roll it back. Fly in at the gap, round the light, along the mountains with the river on your left, and out past the red stamp. Do not lick your fingers."
ORIGIN = {
    "maker": "an old man with one brush, who had never been there",
    "today": "a flora is done in four strokes",
    "needs": "a flora that has been left out on purpose, to make room",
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
    R = 772; H0, H1 = -372, 372; B0, B1 = math.pi / 2 + 0.60, math.pi / 2 + math.tau - 0.60; NU, NV = 126, 20; X = -S
    e_ = lambda a: X * math.cos(a) + G * math.sin(a); t_ = lambda a: -X * math.sin(a) + G * math.cos(a)
    pt = lambda u, y, d=0: e_(B0 + (B1 - B0) * u) * (R - d) + U * (y + 14 * math.sin(9 * u))
    def ridge(u, k):                                            # the tops of the mountains, three rows of them
        c = ((0.07, 0.10, 250), (0.30, 0.13, 330), (0.43, 0.07, 190), (0.66, 0.12, 300), (0.90, 0.08, 210)), ((0.17, 0.08, 90), (0.40, 0.10, 120), (0.57, 0.09, 60), (0.80, 0.10, 110)), ((0.04, 0.09, -110), (0.27, 0.07, -90), (0.74, 0.08, -80), (0.96, 0.07, -110))
        return max([-400] + [h + 40 - (460 if k == 0 else 330) * (abs(u - m) / wd) ** 1.35 + 16 * math.sin(90 * u + 7 * k) for m, wd, h in c[k]])
    fall = lambda u: abs(u - 0.505) < 0.013; river = lambda u: -262 + 26 * math.sin(11 * u) + (0 if u > 0.505 else -40)
    def ink(i, j):
        u = (i + 0.5) / NU; y = H0 + (H1 - H0) * (j + 0.5) / NV
        if j in (0, NV - 1):
            return second
        if fall(u) and -262 < y < 150:
            return leaf_
        return subject
    w.part = "great paper"; T.sheet(w, lambda u, y: pt(u, y), np.linspace(0, 1, NU + 1), np.linspace(H0, H1, NV + 1), ink, thick=11)
    for k, d, st in ((0, 26, 9), (1, 52, 8), (2, 78, 7)):       # and there is a lot of nothing, and the nothing is mist
        for i in range(NU):
            u = (i + 0.5) / NU; top = ridge(u, k)
            for z in range(st):
                y = top - 30 - 38 * z
                if y < H0 + 40 or z > 2 and (i * 0.7549 + z * 0.31) % 1 < (z - 2) / (st - 2) or fall(u) or top < -330:
                    continue
                s = (ridge(u + 0.004, k) - ridge(u - 0.004, k)) / (0.008 * (B1 - B0) * R); a = B0 + (B1 - B0) * u; al = W.unit(U + t_(a) * (0.35 if s > 0 else -0.35)); w.part = "mountains"; w.plate(pt(u, y, d), e_(a), al, (31 if z else 36, 11, 35), second if z < 1 or (i + z) % (5 + k) == 0 else leaf_)
    for i in range(NU):                                         # the river
        u = (i + 0.5) / NU; a = B0 + (B1 - B0) * u
        if ridge(u, 2) < -260 or u > 0.46:
            for z in range(2 if u < 0.505 else 3):
                w.part = "river"; w.plate(pt(u, river(u) - 24 * z, 30), e_(a), t_(a), (13, 9, 34), leaf_)
    def pine(u, y, h, d, k):                                    # done in four strokes
        b = pt(u, y, d); a = B0 + (B1 - B0) * u; t, n = t_(a), -e_(a); ln = 0.35 * math.sin(3 * k); q = [b, b + U * h * 0.4 + t * h * ln * 0.3, b + U * h * 0.75 + t * h * ln * 0.2, b + U * h + t * h * ln * 0.6]; w.part = "ink pines"; T.stem(w, W.resample(q, 30), lambda v: 13 - 6 * v, 4, 30, second, thick=9)
        for z in range(6):
            s = 1 if z % 2 else -1; c = q[1] + (q[3] - q[1]) * (0.18 + 0.16 * z); L = h * (0.34 - 0.03 * z)
            for m in range(3):
                w.part = "ink needles"; w.plate(c + t * s * L * (0.3 + 0.36 * m) + n * 14 * (m - 1) + U * (6 - 7 * m), W.unit(U + 0.2 * s * t), t, (40 - 6 * m, 11, L * 0.34), leaf_)
    for k, (u, y, h) in enumerate(((0.115, -250, 330), (0.135, -290, 270), (0.155, -270, 210), (0.36, -230, 230), (0.375, -260, 180), (0.63, -200, 250), (0.70, -270, 200), (0.845, -240, 300), (0.87, -280, 220))):
        pine(u, y, h, 116, k)
    ub = 0.555; ab = B0 + (B1 - B0) * ub; t, n = t_(ab), -e_(ab); c0 = pt(ub, -214, 110)          # and there is a bridge
    for i in range(17):
        v = (i - 8) / 8; p = c0 + t * 165 * v + U * 74 * math.cos(1.45 * v)
        w.part = "bridge"; w.plate(p, W.unit(U + t * 0.65 * v), n, (19, 13, 74), second)
        if i % 2 == 0:
            for s in (-1, 1):
                w.plate(p + n * 38 * s + U * 34, n, U, (11, 11, 50), subject)
    p = c0 + U * 82 + t * 6                                     # there is somebody on it, very small, with a stick
    w.part = "somebody"; [w.plate(p + t * 11 * s + U * 22, n, U, (12, 12, 36), leaf_) for s in (-1, 1)]; solid(p + U * 66, (t, U, n), (22, 34, 18), 14, (21, 11, 22), leaf_, "somebody"); solid(p + U * 116, (t, U, n), (14, 15, 14), 8, (15, 9, 15), subject, "somebody")
    for k in range(7):
        v = math.tau * k / 7; o = t * math.cos(v) + n * math.sin(v); w.part = "somebody"; w.plate(p + U * 136 + o * 17, W.unit(U + 0.5 * o), o, (20, 9, 30), second)
    rod_([p + t * -38, p + t * -34 + U * 110], 9, 9, second, "somebody", 34)
    uh = 0.775; ah = B0 + (B1 - B0) * uh; t, n = t_(ah), -e_(ah); c = pt(uh, -236, 118)          # and there is his house
    for s in (-1, 0, 1):
        w.part = "his house"; w.plate(c + t * 52 * s + U * 34, n, U, (44, 12, 66), subject if s else leaf_)
    for s in (-1, 1):
        for i in range(3):
            w.part = "his roof"; w.plate(c + U * 116 + n * 22 * s + t * 62 * (i - 1) + U * 9 * abs(i - 1), W.unit(U * 0.75 + n * s * 0.66), t, (58, 11, 58), second)
    for k, (y, z) in enumerate(((290, 0), (244, 1), (198, 0), (152, 1), (106, 0))):          # a poem, and the red stamp
        u = 0.955; a = B0 + (B1 - B0) * u; t, n = t_(a), e_(a); c = pt(u, y, 24); w.part = "poem"; w.plate(c, n, t, (11, 9, 40), second); w.plate(c - U * 16 + t * (12 if z else -10), n, U, (11, 9, 26), second); w.plate(c - U * 14 + t * (-14 if z else 14), n, W.unit(U + t), (10, 9, 22), second)
    for end, sg in ((B0, -1), (B1, 1)):                         # a roll still at each end
        e, t = e_(end), t_(end) * sg; c = e * (R + 66) + t * 26
        def roll(v, y, c=c, e=e, t=t):
            r = 92 - 5.2 * v; o = -e * math.cos(v) + t * math.sin(v); return c + o * r + U * y
        w.part = "great rolls"; T.sheet(w, roll, np.linspace(0.45, 0.45 + math.tau * 1.72, 29), np.linspace(H0, H1, 17), lambda i, j: second if j in (0, 15) else subject, thick=10)
        for s in (-1, 1):                                       # with a knob on
            b = c + U * s * 392; rod_([b, b + U * s * 62], 44, 40, leaf_, "great knobs", 30); solid(b + U * s * 88, (e, U, t), (40, 26, 40), 22, (26, 13, 26), leaf_, "great knobs")
    for i in range(9):
        u = 0.08 + 0.105 * i; a = B0 + (B1 - B0) * u; w.sow(e_(a) * (R - 10) + U * (H1 + 26 + 14 * math.sin(9 * u)), U, W.BED)
    first(w, "somebody", "poem", "his roof", "his house", "bridge", "ink pines", "ink needles", "river", "mountains", "great knobs", "great rolls", "great paper")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-40, 40, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-420, 140, -330).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 840, 640).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(330, -440, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Allofyouacross", "membrane": "Itwaslikethat", "cytoplasm": ("Bookshop", "even"), "sky": "Holdstill"}
FLORA = [
    {"species": "Haircap", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Barley", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Moth", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Siskin", "Space"), ("Butterfly", "Time"))]
HIVES = []
