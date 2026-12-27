"""A bear as big as a hill, curled up round the core with its nose in its tail, asleep for the winter. It has been asleep for longer than that, really, and there is a pine wood growing on it.

It goes up when it breathes in, and all the trees go up as well.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "wintersleep"
SEED = 4799
NAME = "Do Not Shut the Door So Hard"
DESCRIPTION = "It was only going to be until March. It had a big supper, and it went round three times, and it got the warm bit in the middle, and it put its nose in its tail and it thought, there. And some pine cones came down on it. And it did not wake up for that. And it did not wake up for March. It snowed on it, and it got greener, and somebody put a path over it, and there is a hut on its bottom with a man in it who thinks that he lives on a hill. He does wonder about the breathing. He tells people it is the wind. It is having the one about the fish. You can see its foot go. Fly in over its shoulder, down the inside where it is warm and all tummy, right round the light, under its chin, not too near, and out between the pines going up, and wait, and then going down. It said wake me when it is spring. Nobody wants to be the one."
ORIGIN = {
    "maker": "a hill that has a pulse",
    "today": "a flora thinks that it is on a slope, and that slopes do that",
    "needs": "a flora is behind its ear, where it is always about the middle of May",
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
    X = -S; at = lambda x, y, z=0: X * x + U * y + G * z
    tl = 0.30; E1 = X; E2 = W.unit(U * math.cos(tl) - G * math.sin(tl)); N = W.unit(np.cross(E1, E2)); N = N if N @ G > 0 else -N
    sn = lambda v: [130, 205, 245, 235, 225, 250, 268, 240, 150][0] if v < 0 else float(np.interp(v, np.linspace(0, 1, 9), [120, 190, 240, 232, 222, 246, 262, 236, 150]))
    A0, A1 = -1.72, 3.42; an = lambda v: A0 + (A1 - A0) * v         # round three times, and nose in tail
    CR = lambda v: 660 + 22 * math.sin(3 * v)
    cen = lambda v: (E1 * math.cos(an(v)) + E2 * math.sin(an(v))) * CR(v)
    rad = lambda v: E1 * math.cos(an(v)) + E2 * math.sin(an(v))
    def SK(v, b, k=0.0):                                            # b = 0 outward, pi = tummy
        r = sn(v); o = rad(v); c = cen(v); f = 0.88 + 0.03 * math.cos(9 * b + 40 * v)
        return c + (o * math.cos(b) * (r * 0.95 + k) + N * math.sin(b) * (r * 1.02 + k)) * f
    vs = np.linspace(0, 1, 47); bs = np.linspace(0, math.tau, 31); tum = lambda i, j: 11 <= j <= 18
    w.part = "great fur"; T.sheet(w, lambda v, b: SK(v, b), vs, bs, second, tum, thick=8)
    w.part = "great tummy"; T.sheet(w, lambda v, b: SK(v, b, -8), vs, bs, subject, lambda i, j: not tum(i, j), thick=9)
    tn = W.unit(-E1 * math.sin(an(1)) + E2 * math.cos(an(1))); HC = cen(1) + tn * 150 + N * 150; go = W.unit(tn * 0.42 + N * 0.88 + U * 0.02); up = W.unit(U - go * (U @ go) - 0.10 * E1); up = W.unit(up - go * (up @ go)); sd = np.cross(up, go)
    solid(HC, (sd, up, go), (196, 172, 205), 128, (46, 10, 48), lambda e: second, "great head", lambda e: e[2] > -0.8)
    mz = HC + go * 190 - up * 70; solid(mz, (sd, up, go), (92, 66, 96), 60, (38, 13, 40), lambda e: subject, "great muzzle", lambda e: e[2] > -0.35); w.part = "great nose"; w.plate(mz + go * 96 + up * 46, W.unit(go + up), sd, (42, 22, 66), leaf_)
    rod_([mz + go * (114 - 6 * abs(k) ** 2) - up * (14 + 9 * k * k) + sd * 24 * k for k in np.linspace(-2.4, 2.4, 9)], 20, 18, leaf_, "great mouth", 24)
    for e in (-1, 1):
        def Fh(x, y, z=0):
            q = max(0.02, 1 - (x / 196) ** 2 - (y / 172) ** 2); return HC + sd * x + up * y + go * (205 * math.sqrt(q) + 16 + z)
        rod_([Fh(e * (40 + 100 * v), 58 - 34 * math.sin(math.pi * v), 26) for v in np.linspace(0, 1, 8)], 30, 26, subject, "great eyes", 24)       # shut
        ec = HC + sd * e * 146 + up * 158 - go * 40; w.part = "great ears"; f = W.unit(go * 0.7 + sd * e * 0.5)
        solid(ec, (np.cross(up, f), up, f), (68, 72, 34), 30, (36, 14, 38), lambda q: second, "great ears"); w.plate(ec + f * 48 + up * 6, f, up, (62, 14, 62), subject)
    for v0, e, L in ((0.86, 1, 250), (0.80, -1, 235), (0.16, 1, 230), (0.10, -1, 215)):      # paws, and one foot is going
        b0 = 2.05 if e > 0 else -2.05; p0 = SK(v0, b0, 6); o = W.unit(p0 - cen(v0)); tn = W.unit(-E1 * math.sin(an(v0)) + E2 * math.cos(an(v0))) * (1 if v0 > 0.5 else -1); q = [p0 - o * 50, p0 + N * e * 70 + tn * 60 + rad(v0) * 40, p0 + N * e * 50 + tn * (L * 0.75) + rad(v0) * 70]
        w.part = "great legs"; T.stem(w, W.resample(q, 26), lambda s: 86 - 12 * s, 12, 26, second, thick=9); d = W.unit(q[2] - q[1]); solid(q[2] + d * 26, (np.cross(d, N * e), N * e, d), (92, 72, 78), 44, (36, 13, 38), lambda g: second, "great paws")
        for k in range(5):
            s_ = np.cross(d, N * e) * (k - 2) * 34; rod_([q[2] + d * (96 - 8 * abs(k - 2)) + s_ + N * e * 8, q[2] + d * (134 - 8 * abs(k - 2)) + s_ - N * e * 10], 17, 17, leaf_, "great claws", 24)
    tc = SK(0.0, 0.35, 0) - W.unit(-E1 * math.sin(A0) + E2 * math.cos(A0)) * 40; solid(tc, (E1, E2, N), (74, 74, 74), 40, (36, 14, 36), lambda e: second, "great tail")
    n_ = 0                                                          # and there is a pine wood growing on it
    for i in range(150):
        v = 0.05 + 0.86 * ((i * 0.7549) % 1); b = -1.75 + 3.5 * ((i * 0.5698) % 1); p = SK(v, b, 6); d = W.unit(0.95 * rad(v) * math.cos(b) + N * math.sin(b)); h = 120 + 95 * math.sin(1.7 * i) ** 2
        if np.linalg.norm(p + d * h) > 1150 or np.linalg.norm(p - (cen(0.40) + rad(0.40) * 230)) < 120:
            continue
        if any(np.linalg.norm(p - z) < 88 for z in w.__dict__.setdefault("pins", [])):
            continue
        w.pins.append(p); n_ += 1; g = W.unit(np.cross(d, N + 0.1 * E1)); k_ = np.cross(d, g); rod_([p, p + d * 40], 20, 20, second, "pine trunks", 40)
        for t_ in range(3):
            r = (56 - 15 * t_) * h / 165; y = h * (0.24 + 0.25 * t_); w.part = "great pines"; T.sheet(w, lambda a, u: p + d * (y + u * h * 0.30) + (g * math.cos(a) + k_ * math.sin(a)) * r * (1 - 0.86 * u), np.linspace(0, math.tau, 9), np.linspace(0, 1, 3), leaf_, thick=11)
    hd = rad(0.40); hp = cen(0.40) + hd * (sn(0.40) * 0.84 + 14); g = W.unit(np.cross(hd, N)); k_ = np.cross(hd, g)     # a hut on its bottom
    for l in range(4):
        for m in range(4):
            a = m * math.pi / 2; o = g * math.cos(a) + k_ * math.sin(a); s_ = np.cross(hd, o); w.part = "small hut"
            if not (m == 1 and l < 2):
                w.plate(hp + hd * (18 + 24 * l) + o * 58, o, s_, (21, 13, 112), subject)
    for e in (-1, 1):
        for j in range(3):
            w.part = "hut roof"; w.plate(hp + hd * (150 - 22 * j) + g * e * (17 + 28 * j), W.unit(hd + g * e * 0.8), k_, (34, 14, 150), leaf_)
    for k in range(3):                                              # zed
        c = (at(-800, 330, 500), at(-770, 560, 430), at(-640, 800, 330))[k]; s_ = 34 + 13 * k; e1 = E1; e2 = E2
        if np.linalg.norm(c) < 1120:
            rod_([c - e1 * s_ + e2 * s_, c + e1 * s_ + e2 * s_], 17, 17, subject, "zeds", 34); rod_([c + e1 * s_ * 0.8 + e2 * s_ * 0.66, c - e1 * s_ * 0.8 - e2 * s_ * 0.66], 17, 17, subject, "zeds", 34); rod_([c - e1 * s_ - e2 * s_, c + e1 * s_ - e2 * s_], 17, 17, subject, "zeds", 34)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1130, d, W.BED)
    first(w, "great eyes", "great nose", "great mouth", "great claws", "zeds", "small hut", "hut roof")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, 60, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-760, 240, 760).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 960, 520).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(560, -520, 820).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Clawmachine", "membrane": "Woodside", "cytoplasm": ("Firwood", "even"), "sky": "Skeps"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Owl", "Time"), ("Moth", "Space"), ("Hedgehog", "Mass"), ("Firefly", "Charge"), ("Flittermouse", "Space"), ("Pike", "Time"))]
HIVES = []
