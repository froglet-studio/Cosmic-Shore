"""A bare tree in a gale with its arms wrapped round the last leaf it has got, and the wind pulling on the other end.

It says it is not ready.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "oneleaf"
SEED = 3943
NAME = "It Has Got Quite Attached to This One"
DESCRIPTION = "It had forty thousand of them. And it did let go of them, it was very good about it, it did a few on Monday, and a lot on Tuesday, and on Wednesday the whole of one side went. And they all said thank you, and off they went. And then there was one. And it is not a special one. It is a bit brown, and something has had a bite out of it. But it was the first one out, in April, when it was still snowing, and it came out all on its own, and it was so pleased. And the wind said, come on. And the tree said, in a minute. And the wind said, you said that yesterday. And it has got hold of the stalk with both hands. And the wind does have a lot of other trees to do. Fly in under the elbows, round the light, along the leaf to the bite, and out with the wind. There is a tiny bud, just behind where it is holding on. It has not noticed that yet."
ORIGIN = {
    "maker": "a year, a wind with a list, and a tree that is not ready",
    "today": "a flora lets go of its leaves",
    "needs": "a flora that lets go of all of its leaves but one",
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
    base = P(560, 0, -60); gy = land(base @ S, base @ G); spine = [base + U * (gy + 24), P(590, -330, -20), P(640, -60, 20), P(600, 240, 60), P(470, 480, 100), P(330, 620, 130)]; run = W.resample(spine, 40); n = len(run)
    w.part = "great trunk"; T.stem(w, run, lambda t: 148 - 82 * t + 60 * max(0, 0.15 - t) * 6, 15, 40, leaf_, thick=5)
    for m in range(8):
        b = math.tau * m / 8 + 0.2; e = P(math.cos(b), 0, math.sin(b)); q = base + U * gy; rod_([q + U * 120 + e * 110, q + U * 46 + e * 230, q + U * 30 + e * 330 + np.cross(U, e) * 60], 56, 36, leaf_, "great roots", 42)
    hold = P(-60, 330, 640)                                     # with both hands
    for s, el in ((1, P(420, 610, 520)), (-1, P(470, 150, 640))):
        a = run[int(n * (0.86 if s > 0 else 0.55))]; pts = W.resample([a, (a + el) / 2 + G * 60, el, hold + P(40, 40 * s, 10)], 34); w.part = "great arms"; T.stem(w, pts, lambda t: 60 - 30 * t, 9, 34, leaf_, thick=7)
        for m in range(5):
            o = P(0.1, 0, 0); b = math.pi * (0.15 + 0.7 * m / 4) * s; e = P(-0.75, 0.5 * math.sin(b), 0.62 * math.cos(b)); q = hold + P(30 - 22 * m, 40 * s, 0); rod_([q, q + P(-34, -20 * s, 52), q + P(-60, -76 * s, 44)], 19, 19, leaf_, "great fingers", 26)
    for i, (t, d, L) in enumerate(((0.98, P(-0.6, 0.7, -0.2), 330), (0.90, P(0.5, 0.8, 0.1), 310), (0.80, P(0.8, 0.45, -0.4), 330), (0.72, P(-0.2, 0.6, -0.8), 360), (0.62, P(0.9, 0.1, 0.3), 260), (0.94, P(-0.3, 0.75, -0.65), 330))):
        a = run[int((n - 1) * t)]; d = W.unit(d); bend = lambda v: a + d * L * v - S * 130 * v * v      # the wind
        rr = [p for p in W.resample([bend(v) for v in np.linspace(0.1, 1, 9)], 32) if ok(p) and np.linalg.norm(p) < 1085]
        if len(rr) > 2:
            w.part = "bare boughs"; T.stem(w, rr, lambda t: 32 - 20 * t, 7, 32, leaf_, thick=7)
        for v in (0.45, 0.62, 0.78, 0.92, 1.0):
            for s in (-1, 1):
                q = bend(v); e = W.unit(d + np.cross(d, G) * s * 0.9 - S * 0.5); rod_([q + e * 14, q + e * 72, q + e * 124 - S * 44], 12, 12, leaf_, "bare twigs", 30)
    fc = run[int(n * 0.64)]; f = W.unit(G - 0.55 * S); up = W.unit(U - f * (U @ f)); x = np.cross(up, f); r0 = 108       # it is not ready
    for s in (-1, 1):
        c = fc + up * 50 + x * s * 44 + f * r0
        for m in range(8):
            b = math.tau * m / 8; w.part = "great eyes"; w.plate(c + (x * math.cos(b) + up * math.sin(b)) * 31, f, W.unit(-x * math.sin(b) + up * math.cos(b)), (17, 24, 22), subject)
        w.part = "great eyes"; w.plate(c + f * 12 - x * 6 - up * 8, f, up, (24, 20, 28), second); w.part = "great brows"; w.plate(c + up * 62 + f * 14, f, W.unit(x * s + up * -0.5), (17, 24, 66), subject)
    for m in range(7):
        b = -1 + m / 3; w.part = "great frown"; w.plate(fc - up * (52 + 26 * b * b) + x * 44 * b + f * (r0 + 4), f, W.unit(x - up * 0.9 * b), (17, 24, 19), subject)
    # the last leaf
    tip = P(-900, 60, 300); ax = W.unit(tip - hold); L = np.linalg.norm(tip - hold); n0 = W.unit(P(0.12, 0.42, 0.9)); n0 = W.unit(n0 - ax * (n0 @ ax)); sd = np.cross(n0, ax)
    rod_([hold + ax * 24, hold + ax * 120, hold + ax * 200], 34, 32, second, "great stalk", 32); w0 = lambda u: 300 * math.sin(math.pi * u ** 0.72) ** 0.85 * (1 + 0.10 * math.cos(22 * u))
    def leaf(u, v):
        u = 0.02 + 0.96 * u; b = 2 * v - 1; c = hold + ax * (200 + (L - 200) * u); return c + sd * b * w0(u) + n0 * (70 * b * b * math.sin(math.pi * u) + 52 * math.sin(7 * u) + 24 * math.sin(6 * u + 3 * b)) - U * 60 * u * u
    bite = lambda i, j: (i / 19 - 0.60) ** 2 * 5 + (j / 13 - 1.0) ** 2 * 2.6 < 0.16
    w.part = "great leaf"; T.sheet(w, leaf, np.linspace(0, 1, 21), np.linspace(0, 1, 15), lambda i, j: second if j in (6, 7) else subject, skip=lambda i, j: bite(i, j), thick=12)
    for m in range(7):
        u0 = 0.10 + 0.11 * m
        for s in (-1, 1):
            q = [leaf(min(1, u0 + 0.10 * v), 0.5 + s * 0.46 * v) + n0 * 24 for v in (0.10, 0.5, 0.95)]
            if not (s > 0 and 0.42 < u0 < 0.62):
                rod_(q, 16, 18, second, "great veins", 40)
    rod_([leaf(v, 0.5) + n0 * 26 for v in np.linspace(0.0, 1, 9)], 26, 22, second, "great veins", 44)
    for i in range(7):                                          # it has a lot of other trees to do
        y0, z0 = -330 + 150 * i, 330 + 260 * math.sin(2.1 * i); q = [P(460 - 170 * m, y0 + 46 * math.sin(m * 0.8 + i), z0 + 60 * math.cos(m * 0.7 + i) + 26 * m) for m in range(8)]; e = q[-1]; q += [e + P(-70, 40, 0), e + P(-60, 100, 0), e + P(10, 104, 0), e + P(20, 58, 0)]
        q = [p for p in q if 520 < np.linalg.norm(p) < 1080]
        if len(q) > 3 and min(np.linalg.norm(a - hold) for a in q) > 120:
            rod_(q, 22, 16, second, "great wind", 42)
    for i in range(120):                                        # forty thousand
        a = i * W.GOLDEN; r = 380 + 600 * ((i * 0.7549) % 1); p = P(math.cos(a) * r, 0, math.sin(a) * r); p = p + U * (land(p @ S, p @ G) + 30 + 40 * ((i * 0.5698) % 1))
        if ok(p) and clear(p, 200):
            w.part = "fallen leaves"; w.plate(p, W.unit(U + 0.7 * T.round_about(U, i)), W.unit(-S + 0.6 * T.round_about(U, 2 * i)), (48, 16, 76), subject if i % 3 else second)
    p = hold + P(120, 66, 20); solid(p, (S, W.unit(U + 0.5 * G), W.unit(G - 0.5 * U)), (18, 30, 18), 12, (15, 14, 17), subject, "great bud")
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great bud", "great eyes", "great brows", "great frown", "great veins", "great stalk", "great fingers", "great leaf", "great wind")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-250, 220, 1065).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-820, 420, 560).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(120, 960, 430).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(60, -300, 1030).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Washingline", "membrane": "Fourseasons", "cytoplasm": ("Nibbling", "streams"), "sky": "Lanternroom"}
FLORA = [
    {"species": "Haircap", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "NestFern", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Moth", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Wisp", "Time"), ("Butterfly", "Space"))]
HIVES = []
