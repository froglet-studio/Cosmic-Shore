"""A bunch of trees, done up in paper with a ribbon round it, the way that you would give somebody a bunch of flowers. The core is in the middle, where the best one goes.

He is standing on the doorstep behind it.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "bunchwood"
SEED = 4507
NAME = "They Were Out of Flowers"
DESCRIPTION = "He had left it late. It was ten to six and the lady was putting the buckets in, and there was one carnation, and it had been trodden on. And he said, have you got anything. Have you got anything at all. And she looked at him for a bit. She has been doing this for a long time. And she went out the back with the big shears and he heard something fall over. She did it up lovely. She did it in the paper, she put some toadstools in for a bit of colour, she curled the ribbon on the scissors. He could not get it on the bus. And now he has rung the bell, and all that you can see of him is his shoes. Fly in over the top, round the light, down between the trunks, and out through the bow. There is an owl in it. Do not say about the owl. They want cutting at an angle, and they want a lot of water."
ORIGIN = {
    "maker": "a lady with some big shears",
    "today": "a flora says it is the thought that counts",
    "needs": "a flora has been put in for a bit of colour",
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
    X = -S; at = lambda a: X * math.cos(a) + G * math.sin(a); tie = -U * 650
    M = 34; n_ = 0
    for i in range(M):
        e = np.asarray(W.fibonacci(M)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G)
        if d @ U < -0.12 or d @ W.unit(G + 0.12 * U) > 0.74:
            continue
        n_ += 1; hz = d - U * (d @ U); hz = W.unit(hz) if np.linalg.norm(hz) > 0.05 else X; k = n_ % 4; c = d * (800 + 34 * math.sin(3 * i))
        flat = max(0.0, 1 - np.linalg.norm(d - U * (d @ U)))
        pts = [tie - U * 330 - hz * (70 + 20 * math.sin(i)), tie - U * 120 - hz * 22, tie + hz * 34, -U * 420 + hz * 260, -U * 110 + hz * 520, c * 0.70 + hz * 210 * (1 - flat * 0.6) - U * 0, c - d * 60]
        w.part = "great trunks"; T.stem(w, W.resample(pts, 34), lambda s: 17 - 4 * s, 4, 34, second, thick=12)
        x = W.unit(np.cross(d, G + 0.3 * X)); z = np.cross(d, x); rr = lambda q: x * math.cos(q) + z * math.sin(q)
        if k == 0:                                              # some toadstools in for a bit of colour
            solid(c, (x, d, z), (128, 96, 128), 74, (34, 14, 34), lambda e: subject, "great toadstools", keep=lambda e: e[1] > -0.10)
        elif k == 1:
            for y, r in ((-80, 118), (0, 92), (76, 62)):
                w.part = "great firs"; T.sheet(w, lambda q, v: c + d * (y + 92 * (1 - v)) + rr(q) * r * (0.12 + 0.88 * v) * (1 + 0.08 * v * math.cos(7 * q)), np.linspace(0, math.tau, 15), np.linspace(0, 1, 4), leaf_, thick=11)
        elif k == 2:
            solid(c + d * 26, (x, d, z), (78, 176, 78), 92, (32, 13, 32), lambda e: leaf_, "great poplars", keep=lambda e: e[1] > -0.95)
        else:
            solid(c + d * 6, (x, d, z), (122, 112, 122), 96, (34, 14, 34), lambda e: leaf_, "great round trees", keep=lambda e: e[1] > -0.92)
    def paper(q, v):                                            # she did it in the paper
        r = 92 + 660 * v ** 0.86 + 26 * v * math.cos(16 * q); return -U * (640 - 560 * v - 60 * v * math.sin(3 * q + 0.5)) + at(q) * r
    qs = np.linspace(0.5 * math.pi + 0.62, 2.5 * math.pi - 0.62, 57); w.part = "great paper"; T.sheet(w, paper, qs, np.linspace(0.02, 1, 15), second, thick=9)
    w.part = "great paper"; T.sheet(w, lambda q, v: tie - U * (30 + 300 * v) + at(q) * (100 + 120 * v + 12 * v * math.cos(12 * q)), np.linspace(0, math.tau, 33), np.linspace(0, 1, 7), second, thick=9)
    f = G; b = tie + f * 150                                    # out through the bow
    for y in (-24, 8):
        rod_([tie + U * y + at(q) * 124 for q in np.linspace(0, math.tau, 31)], 30, 26, subject, "great ribbon", 34)
    for s in (-1, 1):
        for r in (0, 1):
            rod_([b + X * s * (30 + 330 * (0.5 - 0.5 * math.cos(q))) + U * ((120 - 30 * r) * math.sin(q) * (1 if q < math.pi else 0.9) + 40 * (0.5 - 0.5 * math.cos(q))) + f * (34 * r + 20) for q in np.linspace(0.05, math.tau - 0.05, 31)], 34, 20, subject, "great ribbon", 34)
        rod_([b + f * 40 + X * s * (30 + 250 * u + 54 * math.sin(9 * u)) - U * (24 + 330 * u) for u in np.linspace(0, 1, 17)], 44, 18, subject, "great ribbon", 34)
    solid(b + f * 46 + U * 14, (X, U, f), (52, 46, 40), 24, (30, 14, 30), lambda e: subject, "great ribbon")
    for i in range(26):
        e = np.asarray(W.fibonacci(46)[i]); d = W.unit(e[0] * X + abs(e[1]) * U + e[2] * G); w.sow(d * 1010, d, W.BED)
    first(w, "great ribbon")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-40, 20, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-760, 240, 760).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 960, 460).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(560, -420, 840).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Beekeeper", "membrane": "Goodevening", "cytoplasm": ("Orchard", "even"), "sky": "Seehowyoulikeit"}
FLORA = [
    {"species": "Rose", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Macroglossum", "Time"), ("Bee", "Space"), ("Butterfly", "Mass"),
    ("Hummingbird", "Charge"), ("Ladybird", "Space"), ("Waxwing", "Time"))]
HIVES = []
