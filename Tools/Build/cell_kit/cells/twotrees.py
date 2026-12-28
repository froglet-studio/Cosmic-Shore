"""Two trees, a dark one and a pale one, that have grown up winding round each other with the core between them, holding hands at the bottom and with one lot of leaves between the two of them at the top.

They used to be either side of a gate.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "twotrees"
SEED = 4397
NAME = "They Met in the Hedge"
DESCRIPTION = "She was a birch. He was an oak, and he was not supposed to be there, he was dropped by a jay. They were either side of a gate and for eleven years they did not say anything. It was very windy one night and he leaned over, and he has always said that it was the wind. And she did not lean away. So they went up together. You cannot do it quickly. You go round a bit, and then you wait for them to go round a bit. The gate has gone. Somebody did come with a saw once, for the one, only you cannot do the one. And at the top nobody can say which leaves are whose, and in October hers go first, and he keeps his on until the spring, in case she is cold. Fly in between the two of them, round the light, up the way that they went, round and round, and out through the leaves. They will not mind. They have forgotten that you are here."
ORIGIN = {
    "maker": "a jay, by accident",
    "today": "a flora comes every year and brings them something small",
    "needs": "a flora is writing to its sister about it",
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
    X = -S; at = lambda a: X * math.cos(a) + G * math.sin(a); TW = math.tau * 1.30; AZ = 1.25
    def way(i, u):                                              # the way that they went
        y = -985 + 1590 * u; r = 78 + 452 * math.exp(-(y / 470) ** 2) + 120 * max(0.0, 0.16 - u) / 0.16; return at(AZ + math.pi * i - TW * (u - 0.5)) * r + U * y
    for i, dom in enumerate((second, subject)):
        pts = [way(i, u) for u in np.linspace(0, 1, 70)]; run = W.resample(pts, 27)
        w.part = "great trunks"; T.stem(w, run, lambda u, i=i: (66, 56)[i] - 30 * u + 26 * max(0.0, 0.1 - u) / 0.1 + 4 * math.sin(26 * u + i), 9, 29, (lambda a, k: second) if i == 0 else (lambda a, k: second if (a * 5 + k * 2) % 23 == 0 else subject), thick=12)
        for k in range(7):                                      # holding hands
            v = AZ + math.pi * i + TW / 2 - 1.5 + 3.0 * k / 6; p = way(i, 0.0); d = at(v); rod_([p + d * 50, p + d * 150 - U * 34, p + d * (240 + 30 * math.sin(3 * k)) - U * 62], 25, 22, dom, "great roots", 32)
        for k in range(13):                                     # going round a bit
            u = 0.17 + 0.052 * k; p = way(i, u); t = W.unit(way(i, u + 0.01) - way(i, u - 0.01)); o = W.unit(p - U * (p @ U)); v = 1.4 * math.sin(2.1 * k + i); d = W.unit(o * math.cos(v) + 0.5 * t * math.sin(v) + 0.45 * U); L = 150 + 60 * math.sin(1.7 * k + 2 * i)
            q = [p + o * 40, p + d * L * 0.6 + o * 30, p + d * L + U * 26 + o * 30]
            if np.linalg.norm(q[2]) > 1040:
                continue
            rod_(q, 22, 19, dom, "great boughs", 32); c = q[2] + d * 40
            for m, e in enumerate(W.fibonacci(34)):
                e = np.asarray(e); pp = c + (e[0] * X + 0.72 * e[1] * U + e[2] * G) * (74 + 14 * math.sin(m + k)); n = W.unit(pp - c); w.part = "great leaves"; w.plate(pp, W.unit(n + 0.3 * T.round_about(n, 2.1 * m)), T.round_about(n, 2.1 * m + 1), (31, 11, 38), leaf_)
    for j in range(9):                                          # nobody can say which leaves are whose
        v = math.tau * j / 7; c = at(v) * 270 + U * (770 + 40 * math.sin(3 * j)) if j < 7 else U * (900 + 60 * (j - 7)) + X * (90 if j == 7 else -60); R = 190; root = way(j % 2, 1.0)
        rod_([root, (root + c) / 2 + U * 20, c - W.unit(c - root) * 60], 24, 21, (second, subject)[j % 2], "great boughs", 34)
        for k, z in enumerate(W.fibonacci(96)):
            z = np.asarray(z); p = c + (z[0] * X + 0.8 * z[1] * U + z[2] * G) * R * (1 + 0.1 * math.sin(4 * k + j)); n = W.unit(p - c)
            if np.linalg.norm(p) < 1125 and p @ U > 560 and n @ W.unit(p - U * 760) > -0.1:
                w.part = "great leaves"; w.plate(p, W.unit(n + 0.3 * T.round_about(n, 2.1 * k)), T.round_about(n, 2.1 * k + 1), (38, 11, 47), leaf_)
    for i in range(26):
        a = i * W.GOLDEN; w.sow(at(a) * (200 + 160 * ((i * 0.7549) % 1)) - U * 1045, U, W.BED)
    first(w, "great roots")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-40, 20, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-760, 60, 780).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 900, 560).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(420, -640, 800).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Acorns", "membrane": "Stringsattached", "cytoplasm": ("Leaflitter", "even"), "sky": "Treehouses"}
FLORA = [
    {"species": "Honesty", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Nightjar", "Time"), ("Moth", "Space"), ("Kudu", "Mass"),
    ("Butterfly", "Charge"), ("Firefly", "Space"), ("Bee", "Time"))]
HIVES = []
