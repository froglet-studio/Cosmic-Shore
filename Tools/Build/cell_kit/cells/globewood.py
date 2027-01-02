"""A globe off a school desk with the core inside it, and every country on it is a wood, with the trees standing up. The sea is only the wires. And there is one finger, as big as a train, coming down to stop it going round.

Wherever it stops, that is where they are going to live.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "globewood"
SEED = 4591
NAME = "Wherever It Stops"
DESCRIPTION = "You shut your eyes, and you spin it, and you put your finger down, and that is it, you have to go there. That is the rule. You cannot have another go. She has had the sea eleven times. She has had the same bit of sea twice. He got a place with a volcano, and he has started learning the word for hello. And it goes round, and it ticks where it is bent, and you can feel all of it going by under the end of your finger, it is smooth, and it is smooth, and it is trees. It is all trees. She can feel them bending over. And there is somebody down there in a clearing with a cup of tea who has just looked up. Fly in through the sea, round the light, up under the biggest wood, and out over the top, and mind the finger. Not yet. Do not look. Now."
ORIGIN = {
    "maker": "a girl with her eyes shut, or nearly",
    "today": "a flora lives there and has not been asked",
    "needs": "a flora is on the bit that is under the stand and nobody ever gets it",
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
    X = -S; ax = W.unit(U + 0.42 * X); a_ = W.unit(np.cross(ax, G)); a_ = a_ if a_ @ X > 0 else -a_; b_ = np.cross(a_, ax); b_ = b_ if b_ @ G > 0 else -b_; at = lambda a: a_ * math.cos(a) + b_ * math.sin(a); R = 640
    d3 = lambda q, v: at(q) * math.cos(v) + ax * math.sin(v)
    blobs = [(d3(math.pi / 2 - 0.86, 0.50), 0.46), (d3(math.pi / 2 - 0.62, -0.36), 0.33), (d3(math.pi / 2 + 0.92, 0.12), 0.40), (d3(math.pi / 2 + 1.25, 0.62), 0.30), (d3(math.pi / 2 + 0.62, -0.72), 0.24), (d3(-0.5, 0.05), 0.40), (d3(-1.35, 0.52), 0.42), (d3(-1.9, -0.35), 0.44), (d3(-2.6, 0.30), 0.30), (d3(0.2, -0.80), 0.26), (d3(0.4, 1.12), 0.24)]
    def land_(d):                                               # every country on it is a wood
        return max(r - math.acos(max(-1.0, min(1.0, float(d @ b)))) + 0.05 * math.sin(9 * (d @ X) + 3 * k) + 0.05 * math.sin(11 * (d @ U) + k) for k, (b, r) in enumerate(blobs))
    th = np.linspace(0, math.tau, 91); ph = np.linspace(-1.42, 1.42, 43); w.part = "great countries"
    T.sheet(w, lambda q, v: d3(q, v) * (R + 10 * math.sin(8 * q) * math.cos(3 * v)), th, ph, leaf_, skip=lambda i, j: land_(d3((th[i] + th[i + 1]) / 2, (ph[j] + ph[j + 1]) / 2)) < 0, thick=14)
    for v in np.linspace(-1.15, 1.15, 9):                       # the sea is only the wires
        run = [q for q in np.linspace(0, math.tau, int(90 * math.cos(v)) + 12)]
        for q0, q1 in zip(run[:-1], run[1:]):
            m = d3((q0 + q1) / 2, v)
            if land_(m) < -0.03:
                w.part = "great wires"; w.plate(m * R, m, W.unit(d3(q1, v) - d3(q0, v)), (15, 13, R * math.cos(v) * (q1 - q0) * 0.92), second)
    for k in range(20):
        q = math.tau * k / 20
        for v0 in np.linspace(-1.36, 1.30, 40):
            m = d3(q, v0 + 0.033)
            if land_(m) < -0.03:
                w.part = "great wires"; w.plate(m * R, m, W.unit(d3(q, v0 + 0.07) - d3(q, v0)), (13, 13, 38), second)
    n_ = 0; tip = blobs[0][0]
    for i in range(420):                                        # with the trees standing up
        e = np.asarray(W.fibonacci(420)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G)
        if land_(d) < 0.07 or d @ tip > 0.955:
            continue
        n_ += 1; H = 118 + 46 * math.sin(2.7 * i); x = W.unit(np.cross(d, at(2.3 * i) + 0.2 * ax)); o2 = np.cross(d, x); b = d * (R + 14); bend = W.unit(d + 0.7 * W.unit(d - tip * (d @ tip)) * max(0, (d @ tip - 0.80) / 0.16)); w.part = "pine trunks"; w.plate(b + bend * 20, x, bend, (14, 14, 32), second)
        for y, r in ((0.52, 0.34), (0.98, 0.20)):
            for m in range(5):
                q = math.tau * m / 5 + i; o = x * math.cos(q) + o2 * math.sin(q); w.part = "pines"; w.plate(b + bend * H * y + o * H * r * 0.62, W.unit(bend * 0.6 + o), W.unit(o * 0.6 - bend), (H * r * 0.86, 10, H * 0.40), leaf_)
    arc = [d3(-math.pi / 2 * 0 + math.pi, v) * 800 for v in np.linspace(-math.pi / 2, math.pi / 2, 47)]                                                # and it ticks where it is bent
    rod_(arc, 58, 26, subject, "great stand", 52); rod_([p * 1.035 for p in arc], 22, 18, second, "great stand marks", 58)
    for s in (-1, 1):
        rod_([ax * s * v for v in (660, 760, 850)], 40, 36, subject, "great stand", 44); solid(ax * s * 868, (a_, ax, b_), (46, 40, 46), 18, (28, 14, 28), lambda e: subject, "great stand")
    ft = -ax * 800; fo = -U * 1010 + X * -180; rod_([ft, (ft + fo) / 2 - U * 20, fo], 70, 62, subject, "great stand", 46); ats = lambda q: X * math.cos(q) + G * math.sin(q)
    for r in range(3):
        w.part = "great foot"; T.sheet(w, lambda q, v: fo + ats(q) * (60 + 300 * v) + U * (24 - 62 * v * v), np.linspace(0, math.tau, 45), np.linspace(0, 1, 7), subject, thick=16) if r == 0 else None
    tpt = tip * (R + 46); go = W.unit(tip + 0.55 * U + 0.35 * X); L1, L2, L3 = 150, 270, 330                                     # one finger, as big as a train
    pts = [tpt, tpt + go * 120, tpt + go * 230 + U * 10]
    w.part = "great finger"; T.stem(w, W.resample([tpt + go * v for v in (0, 40, 90, 160, 240, 330)], 26), lambda s: 34 + 48 * min(1, s * 4) ** 0.6 + 8 * math.sin(9 * s), 13, 26, subject, thick=14)
    ee = tpt + go * 356; ex = W.unit(np.cross(go, U)); ey = np.cross(go, ex)
    w.part = "great finger"; T.sheet(w, lambda v, u: ee + (ex * math.cos(v) + ey * math.sin(v)) * (8 + 84 * u) + go * 34 * (1 - u * u), np.linspace(0, math.tau, 17), np.linspace(0, 1, 4), subject, thick=12)   # and it goes on up, but not in here
    for d in (150, 164, 250, 264):
        rod_([tpt + go * d + (ex * math.cos(v) + ey * math.sin(v)) * 104 for v in np.linspace(0, math.tau, 21)], 14, 12, second, "great creases", 32)
    nl = W.unit(np.cross(np.cross(go, G), go)); nl = nl if nl @ G > 0 else -nl; sd = np.cross(go, nl)
    for m in range(3):
        for k in range(2):
            w.part = "great nail"; w.plate(tpt + go * (52 + 34 * k) + nl * (90 + 8 * k - 8 * abs(m - 1)) + sd * (m - 1) * 34, W.unit(nl + sd * (m - 1) * 0.4), go, (31, 14, 31), second)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 960, d, W.BED)
    first(w, "great nail")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, 60, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(880, 330, 560).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 900, 620).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(560, -420, 860).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Schoolglobe", "membrane": "Orbits", "cytoplasm": ("Dart", "swell"), "sky": "Upstairsatthefront"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Marram", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swift", "Time"), ("Megaptera", "Space"), ("Fregata", "Mass"),
    ("Starling", "Charge"), ("Goose", "Space"), ("Wasp", "Time"))]
HIVES = []
