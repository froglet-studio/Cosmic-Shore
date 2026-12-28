"""A beech tree that has tied itself in one great knot round the core so as to remember something, roots at one end and leaves all the way.

It has forgotten what.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "knottree"
SEED = 4219
NAME = "It Was to Remember Something"
DESCRIPTION = "It was a very important thing. It was the sort of thing that you must not forget, and it said to itself, I will forget that. So it tied a knot in itself. That is what you do. You do it in your handkerchief, and it has not got a handkerchief. And that was two hundred and eleven years ago. And it took it ages, it had to grow round, and it had to grow back, and it had to go through the middle and it got its head stuck. And every spring all the leaves come out and they all say, go on then, what was it. And it stands there. And it can feel that there is a knot. And it goes through the alphabet. And there is an owl that knows. It told the owl, in case. And the owl is waiting to be asked. Fly in through the loop, round the light, over and under and over along the bark, and out by the roots. If it comes to you, say it out loud. It began with a P."
ORIGIN = {
    "maker": "one tree, in rather a hurry, a long time ago",
    "today": "a flora does not want to forget",
    "needs": "a flora that says it will come to it if everybody stops looking",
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
    X = -S; R = 676; A = 158
    def kn(t):                                                  # over and under and over
        o = X * math.cos(t) + U * math.sin(t); return o * (R + A * math.cos(1.5 * t)) + G * A * 1.18 * math.sin(1.5 * t)
    pol = lambda a, r, z: (X * math.cos(a) + U * math.sin(a)) * r + G * z
    core = [kn(t) for t in np.linspace(0.42, 2 * math.tau - 0.42, 120)]
    foot = [pol(-0.52, 950, 215), pol(-0.36, 945, 225), pol(-0.16, 918, 205), pol(0.10, 880, 178)]; top = [pol(-0.10, 880, -178), pol(0.16, 925, -200), pol(0.36, 965, -190), pol(0.54, 985, -150)]
    run = W.resample(foot + core + top, 46); L = len(run); rad = lambda t: 74 - 34 * t
    w.part = "great trunk"; T.stem(w, run, rad, 12, 46, lambda a, i: subject if i % 3 else second, thick=15, furrow=0.10)
    b = run[0]; d = W.unit(run[0] - run[2]); x, y = T.round_about(d, 0), T.round_about(d, math.pi / 2)
    for k in range(11):                                         # roots at one end
        v = math.tau * k / 11; o = x * math.cos(v) + y * math.sin(v); q = [b + o * 50, b + o * 110 + d * 80, b + o * 170 + d * (150 + 30 * (k % 2)) + x * 26 * math.sin(3 * k), b + o * 260 + d * (190 + 50 * (k % 3))]; rod_([p for p in W.resample(q, 34) if np.linalg.norm(p) < 1098], 38, 32, second, "great roots", 40)
    for i in range(4, L - 1):                                   # and leaves all the way
        c = run[i]; t = W.unit(run[min(i + 1, L - 1)] - run[i - 1]); r = rad(i / L)
        for m in range(1 if i < L - 26 else 2):
            a = i * W.GOLDEN + 3 * m; o = T.round_about(t, a)
            if o @ W.unit(c) < -0.35:                           # none on the inside, there is a light on
                o = -o
            tip = c + o * (r + 84 + 22 * (i % 3))
            if W.unit(c) @ U > 0.93 or not (470 < np.linalg.norm(tip) < 1060) or min(np.linalg.norm(tip - q) - rad(j / L) for j, q in enumerate(run) if abs(j - i) > 5) < 56:
                continue
            rod_([c + o * (r + 10), tip], 15, 14, second, "twigs", 40); n0 = W.unit(o + 0.3 * t)
            for j in range(6):
                v = math.tau * j / 6 + i; s = T.round_about(o, v); p = tip + s * 40; w.part = "leaves"; w.plate(p, W.unit(o * 0.86 + s * 0.4), W.unit(s * 0.86 - o * 0.4), (33, 10, 56), leaf_)
            w.part = "leaves"; w.plate(tip + o * 24, o, t, (30, 10, 40), leaf_)
    c = run[-1] + W.unit(run[-1]) * 0                           # its head
    for i, e in enumerate(W.fibonacci(84)):
        e = np.asarray(e); p = c + e * np.array((150, 150, 150)) + U * 40
        if ok(p) and np.linalg.norm(p) < 1096:
            n = W.unit(e); w.part = "leaves"; w.plate(p, n, T.round_about(n, i), (44, 11, 56), leaf_)
    j = min(range(L), key=lambda i: np.linalg.norm(W.unit(run[i]) - U) - 0.0004 * np.linalg.norm(run[i])); c = run[j]; h = c + U * (rad(j / L) + 74) + G * 10          # there is an owl that knows
    solid(h, (X, U, G), (48, 66, 42), 46, (24, 13, 24), second, "great owl")
    for s in (-1, 1):
        for i in range(8):
            v = math.tau * i / 8; w.part = "great owl eyes"; w.plate(h + X * (21 * s + 15 * math.cos(v)) + U * (32 + 15 * math.sin(v)) + G * 48, G, X * -math.sin(v) + U * math.cos(v), (9, 11, 13), leaf_)
        w.part = "great owl eyes"; w.plate(h + X * 21 * s + U * 32 + G * 52, G, U, (11, 12, 11), subject); w.part = "great owl"; w.plate(h + X * 34 * s + U * 76, G, W.unit(U + X * s * 0.5), (14, 14, 34), second); w.plate(h + X * 17 * s - U * 68 + G * 12, U, G, (20, 13, 34), subject)
    w.part = "great owl eyes"; w.plate(h + U * 16 + G * 54, G, U, (12, 16, 20), subject)
    for c in [q for i, q in enumerate(run[6:-6]) if i % 6 == 0 and np.linalg.norm(q) > 770][:9]:
        o = -W.unit(c); w.sow(c + o * 84, o, W.BED)
    first(w, "great owl eyes", "great owl", "great trunk", "great roots", "twigs", "leaves")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-40, 40, 1090).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-760, 200, 760).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(160, 840, 640).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(420, -560, 820).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Catinfront", "membrane": "Tieddown", "cytoplasm": ("Bakersdozen", "knot"), "sky": "Rightoverleft"}
FLORA = [
    {"species": "NestFern", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Haircap", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Moth", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Siskin", "Space"), ("Butterfly", "Time"))]
HIVES = []
