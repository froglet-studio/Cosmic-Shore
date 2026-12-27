"""A tune written out in trees. Five wires go once and a quarter round the core, climbing as they go, with round trees sitting on them for the notes and a great curly vine at the front for the clef.

It goes up at the end.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "stavewood"
SEED = 4391
NAME = "It Goes Up at the End"
DESCRIPTION = "Dum. Dum. Da-da dum. No. Start again, he came in early. He always does it, that one, the short one with the bushy bit, he sees the bar coming and he gets excited. It is not a hard tune. It is only as long as from the gate to the pond. The oaks do the low part, and the ones with a branch across are to be done quickly and holding hands, and where there is a gap you breathe. You must breathe. They lost a chestnut that way. And there is a robin sitting on the top line in the last bar, and nobody knows if he is meant to be there, and they have always done him. It is much better with him. Fly in under the clef, round the light, along the wires with a tree for every note, and up. It goes up at the end. You have to go up on your toes for it."
ORIGIN = {
    "maker": "somebody whistling, over the hedge",
    "today": "a flora has got the top line and will not give it back",
    "needs": "a flora is only here for the triangle",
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
    X = -S; A0 = math.pi / 2 - 0.66; A1 = A0 + math.tau * 0.97; R = 770; GAP = 76
    at = lambda a: -X * math.cos(a) + G * math.sin(a); ta = lambda a: X * math.sin(a) + G * math.cos(a)
    yy = lambda a: -430 + 700 * max(0.0, (a - A0) / (A1 - A0)) ** 1.25 + 34 * math.sin(2.0 * (a - A0))
    st = lambda a, d: at(a) * (R - 40 * (a - A0) / (A1 - A0)) + U * (yy(a) + GAP * (d / 2 - 2))      # d counts lines and gaps from the bottom
    for k in range(5):
        rod_([st(a, 2 * k) for a in np.linspace(A0 - 0.30, A1, 150)], 17, 16, second, "great wires", 46)
    def head(a, d, dom, big=1.0):                               # a round tree for a note
        c = st(a, d); t = ta(a); o = at(a); q1 = W.unit(t + 0.42 * U); q2 = W.unit(np.cross(o, q1)); solid(c, (q1, q2, o), (76 * big, 55 * big, 55 * big), int(44 * big * big), (36, 14, 36), lambda e: dom, "great notes")
        return c
    def stem(a, d, up, L=270):
        s = 1 if up else -1; b = st(a, d) + ta(a) * s * 72; e = b + U * s * L; rod_([b, e], 21, 19, subject, "great stems", 36); return e
    def flag(e, a, up):
        s = 1 if up else -1; t = ta(a)
        for k in range(6):
            u = k / 5; p = e - U * s * (10 + 96 * u) + t * (18 + 70 * math.sin(2.2 * u)); w.part = "great flags"; w.plate(p, W.unit(at(a) + 0.2 * U), W.unit(t * math.cos(2.2 * u) - U * s), (40 - 24 * abs(u - 0.4), 13, 32), leaf_)
    tune = [("q", 2), ("e", 3, 5), ("q", 6), "|", ("h", 1), ("s", 3), "|", ("e", 5, 7), ("q", 4), "|", ("s", 2), ("e", 4, 6), "|", ("h", 7), ("q", 10)]
    beats = sum({"q": 1.0, "h": 1.5, "e": 1.55, "s": 1.05}[x[0]] if x != "|" else 0.55 for x in tune); a = A0 + 0.36; un = (A1 - a - 0.16) / beats
    for x in tune:
        if x == "|":
            m = a + 0.12 * un; rod_([st(m, 0) - U * 12, st(m, 8) + U * 12], 19, 17, second, "great bar lines", 40); a += 0.55 * un; continue
        if x[0] == "e":                                         # to be done quickly and holding hands
            m = a + 0.80 * un; up = x[1] + x[2] < 9; head(a, x[1], leaf_); head(m, x[2], leaf_); hi = (max if up else min)(x[1], x[2]); e1 = stem(a, x[1], up, 220 + GAP / 2 * abs(hi - x[1])); e2 = stem(m, x[2], up, 220 + GAP / 2 * abs(hi - x[2]))
            rod_([e1, (e1 + e2) / 2 + at((a + m) / 2) * 10, e2], 34, 17, subject, "great beams", 34); a += 1.55 * un; continue
        up = x[1] < 5; head(a, x[1], leaf_ if x[0] != "h" else subject, 1.0 if x[0] != "h" else 1.12); e = stem(a, x[1], up)
        if x[0] == "s":
            flag(e, a, up)
        a += {"q": 1.0, "h": 1.5, "s": 1.05}[x[0]] * un
    for m, th in ((A1 - 0.055, 17), (A1 - 0.015, 34)):
        rod_([st(m, 0) - U * 12, st(m, 8) + U * 12], th, th - 2, second, "great bar lines", 40)
    a = A0 + 0.02; o = W.unit(at(a) + 0.8 * G); t = W.unit(np.cross(U, o)); t = t if t @ X > 0 else -t                  # and a great curly vine for the clef
    cl = [(6, -10), (34, 12), (30, 46), (-8, 60), (-46, 40), (-56, -4), (-30, -48), (18, -66), (66, -46), (88, 8), (72, 70), (20, 128), (-14, 190), (-8, 262), (22, 312), (50, 284), (46, 214), (20, 120), (8, 0), (-4, -110), (-18, -196), (-54, -222), (-86, -190), (-66, -160)]
    P0 = st(a, 2) + o * 54; pts = [P0 + t * x * 1.60 + U * y * 1.50 + o * 26 * math.sin(0.55 * i) for i, (x, y) in enumerate(cl)]
    w.part = "great clef"; T.stem(w, W.resample(pts, 19), lambda u: 25 - 9 * abs(2 * u - 1), 6, 30, subject, thick=11)
    for i in range(15):
        q = pts[1 + i % (len(pts) - 2)]; d = W.unit(t * math.cos(2.4 * i) + U * math.sin(2.4 * i) + 0.8 * o); w.part = "great clef leaves"; w.plate(q + d * 58, W.unit(np.cross(d, t) + 0.4 * o), d, (32, 11, 48), leaf_)
    b = st(A1 - 0.10, 8) + U * 46; f = -ta(A1 - 0.10); xx = np.cross(U, f)      # nobody knows if he is meant to be there
    solid(b + U * 14, (xx, U, f), (30, 32, 42), 16, (27, 13, 27), lambda e: subject, "great robin"); solid(b + U * 58 + f * 18, (xx, U, f), (23, 21, 23), 10, (22, 12, 22), lambda e: leaf_, "great robin"); w.part = "great robin"; w.plate(b - f * 62 + U * 14, U, f, (24, 11, 52), leaf_); w.plate(b + U * 58 + f * 52, U, f, (11, 10, 18), second)
    for i in range(26):
        a = A0 + 0.1 + (A1 - A0 - 0.2) * (i + 0.5) / 26; w.sow(st(a, 8) + U * 24, U, W.BED)
    first(w, "great robin")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-40, 20, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-760, 100, 780).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 900, 560).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(560, -420, 860).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Piedpiper", "membrane": "Symphony", "cytoplasm": ("Sonata", "layers"), "sky": "Recitals"}
FLORA = [
    {"species": "Lupin", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Gentian", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Lyrebird", "Time"), ("Cicada", "Space"), ("Drongo", "Mass"),
    ("Grasshopper", "Charge"), ("Midge", "Space"), ("Rupicola", "Time"))]
HIVES = []
