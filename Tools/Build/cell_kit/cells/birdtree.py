"""A great tree with the core sitting in the crown of it, and it is not a tree. It is about a thousand birds all keeping still in the shape of one, and down one side the first of them have started to go.

Somebody trod on a twig.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "birdtree"
SEED = 4349
NAME = "Quick, Be a Tree"
DESCRIPTION = "Do not cough. It is not a tree. It is starlings. They saw you coming, and there was nowhere to sit, and one of them said, quick, be a tree. So that is what they did. There is a lot of them, so it is a good one. It has got roots. It has got a hole for an owl. They have been doing it since ten to four and their feet hurt, because they have not got them on anything. And it would have been perfectly all right, only one of them on the end thinks that you have got crisps. Fly in under the lowest leaves, only they are not leaves, and round the light, up through the middle of it with your elbows in, and out with the ones who are leaving. And do not look back. There will not be anything there, and it is a horrible feeling."
ORIGIN = {
    "maker": "somebody counting birds, who has written down one tree",
    "today": "a flora has hidden behind it and is now standing in the open",
    "needs": "a flora that was going to climb it",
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
    X = -S; at = lambda a: X * math.cos(a) + G * math.sin(a)
    def bird(p, t, n, z, flap, dom, tag):                       # one of about a thousand
        if not 440 < np.linalg.norm(p) < 1120:
            return
        t = W.unit(t); n = W.unit(n - t * (n @ t)); s = np.cross(n, t); w.part = tag; w.plate(p, n, t, (0.24 * z, 0.17 * z, 0.92 * z), dom)
        for q in (-1, 1):
            d = W.unit(q * s * math.cos(flap) + n * math.sin(flap) - 0.25 * t); m = np.cross(d, t) * q; w.plate(p + d * 0.42 * z + t * 0.10 * z, W.unit(m), d, (0.36 * z, 7, 0.62 * z), dom)
    c = U * 170
    def crown(e):                                               # how far out the leaves go, that way
        a = math.atan2(e @ G, e @ X); y = e @ U; return (640 + 150 * max(0.0, math.sin(2.5 * a + 0.6)) * (1 - y * y) + 60 * math.sin(4 * a + 3 * y) + 110 * max(0.0, y)) * (1 - 0.18 * max(0.0, -y))
    for k in range(560):                                        # be a tree
        e = np.asarray(W.fibonacci(560)[k]) if k == 0 else FB[k]
        if k == 0:
            FB = [np.asarray(q) for q in W.fibonacci(560)]; e = FB[0]
        e = e[0] * X + e[1] * U + e[2] * G; gone = (e @ X) + 0.35 * (e @ U)
        if e @ U < -0.74 or gone > 0.80 and (k * 0.7549) % 1 < 0.75:
            continue
        r = crown(e) * (1 if k % 3 else 0.86); p = c + e * r; bird(p, T.round_about(e, 0.9 * math.sin(3 * (e @ U) + 2 * (e @ X)) + (0 if k % 2 else 0.5)), e, 74, 0.45 + 0.35 * math.sin(k), leaf_, "great leaves")
    for k in range(250):                                        # it has got a trunk
        u = ((k * 0.7549) % 1); v = k * W.GOLDEN; y = -462 - 470 * u; r = 108 + 64 * (1 - u) ** 3 + 175 * u ** 5; p = at(v) * r + U * y
        bird(p, U + 0.35 * at(v + 1.57), at(v), 72, 0.30 + 0.2 * math.sin(k), second, "great trunk")
    for j in range(7):                                          # it has got roots
        v = math.tau * j / 7 + 0.2
        for k in range(9):
            r = 250 + 52 * k; p = at(v + 0.10 * math.sin(k * 0.8 + j)) * r + U * (-918 - 9 * k)
            bird(p, at(v), U, 70 - 2 * k, 0.12, second, "great roots")
    for j in range(8):                                          # and boughs, if you look up
        v = math.tau * (j + 0.5) / 8
        for k in range(10):
            u = k / 9; q = at(v) * (150 + 430 * u ** 0.8) + U * (-470 + 430 * u ** 1.5); q = q if np.linalg.norm(q) > 462 else W.unit(q) * 462; bird(q, at(v) + U * 0.9, W.unit(q), 72, 0.25, second, "great boughs")
    way = np.array([[430, 640, 60], [690, 640, 40], [900, 480, 0], [1010, 200, -30], [1010, -120, -40], [900, -430, -30], [700, -700, 0]], float)
    for k in range(300):                                        # only one of them thinks that you have got crisps
        u = ((k * 0.7549) % 1) ** 0.85 * 5.98; i = int(u); q = way[i] + (way[i + 1] - way[i]) * (u - i); d = way[i + 1] - way[i]; q = X * q[0] + U * q[1] + G * q[2]; d = W.unit(X * d[0] + U * d[1] + G * d[2]); o = np.cross(d, G); sp = (90 + 34 * u) * math.sqrt((k * 0.5698) % 1)
        bird(q + o * sp * 0.8 * math.cos(k * 2.399) + G * 1.5 * sp * math.sin(k * 2.399), d + 0.25 * o * math.sin(1.3 * k), G + 0.4 * o * math.sin(k), 78, 0.75 * math.sin(k * 1.7), subject, "great leavers")
    for i in range(26):
        a = i * W.GOLDEN; w.sow(at(a) * (260 + 330 * ((i * 0.7549) % 1)) - U * 985, U, W.BED)
    first(w, "great leavers")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-40, 20, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(620, 140, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-300, 900, 560).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-420, -760, 640).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Dirigible", "membrane": "Shelaiditherself", "cytoplasm": ("Supper", "even"), "sky": "Readyornotthen"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Mistletoe", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Drongo", "Time"), ("Cacatua", "Space"), ("Swallow", "Mass"),
    ("Midge", "Charge"), ("Lacewing", "Space"), ("Cicada", "Time"))]
HIVES = []
