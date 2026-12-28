"""A giant asleep on its side round the core, so long asleep that there is a pine wood on its hip and a cottage on its shoulder with the chimney going.

The cottage has cracks in it. They think it is the clay.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "hillgiant"
SEED = 3929
NAME = "The Hill Turned Over"
DESCRIPTION = "They built the house in the summer, and it was a lovely spot. It was warm. That was the thing about it, the snow never lay there. And you could feel it go up, and you could feel it go down, about four times in a minute, and he said that is the wind. And they put in the pines for the shelter, and they did very well. And there was a sort of a cave, further along, with a hot draught coming out of it, and they dried the washing there. And she never said anything, but she did think that it was a funny shape for a hill. And one night in March the whole of the house went slowly over to one side. And all the plates came off. And there was a noise, like a cow in a church. And everything stopped, and the pines were all pointing at Leicester. And then a voice said, five more minutes. Fly in under the chin, round the light, over the hip through the trees, and round by the feet. Mind the washing."
ORIGIN = {
    "maker": "a very long walk, a warm evening, and nobody to wake him",
    "today": "a flora grows on a hill",
    "needs": "a flora that grows on somebody, and has never liked to mention it",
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
    gy = -560; bd = lambda a, r, y: P(math.cos(a) * r, y, math.sin(a) * r)
    # his back goes round the back
    key_ = [(2.86, 710, -310, 140), (3.22, 740, -215, 215), (3.62, 755, -150, 262), (4.04, 760, -190, 245), (4.46, 755, -250, 215), (4.86, 757, -180, 238), (5.24, 765, -90, 280), (5.62, 755, -160, 246), (5.98, 725, -310, 180)]
    path = [bd(a, r, y) for a, r, y, _ in key_]; run = W.resample(path, 46); rad_ = lambda t: float(np.interp(t, np.linspace(0, 1, len(key_)), [q[3] for q in key_])); w.part = "great body"
    p_, tt, xx, yy = T.frames(np.array(run)); nn = len(run) - 1
    for i in range(nn):                                         # as warm as toast
        c = (run[i] + run[i + 1]) / 2; d = W.unit(run[i + 1] - run[i]); o = W.unit(U - d * (U @ d)); x = np.cross(d, o); r = rad_((i + 0.5) / nn); m = int(math.tau * r / 58)
        for j in range(m):
            b = math.tau * (j + 0.5 * (i % 2)) / m; h = o * math.cos(b) + x * math.sin(b); p = c + h * r
            if ok(p) and np.linalg.norm(p) < 1096 and p @ U > land(p @ S, p @ G) + 8:
                belt = 13 <= i <= 14; w.part = "great belt" if belt else "great body"; w.plate(p, h, d, (math.tau * r / m * 0.93, 13, 43), leaf_ if belt else second if i > 14 else subject)
    top = lambda t, side=0.0: (lambda i: (lambda d: (lambda o: run[i] + (o * math.cos(side) + np.cross(d, o) * math.sin(side)) * rad_(i / nn))(W.unit(U - d * (U @ d))))(W.unit(run[i + 1] - run[i])))(min(nn - 1, int(t * nn)))
    hd = P(-705, -330, 420); f = W.unit(P(0.62, 0.05, 0.78)); up = W.unit(P(-0.72, 0.42, 0.55)); up = W.unit(up - f * (up @ f)); x = np.cross(up, f)     # five more minutes
    solid(hd, (x, up, f), (146, 172, 140), 150, (44, 17, 46), subject, "great head")
    nz = hd + f * 156 + up * 6; w.part = "great nose"; solid(nz, (x, up, f), (42, 58, 52), 34, (30, 16, 32), subject, "great nose"); solid(nz - up * 40 + f * 12, (x, up, f), (62, 32, 36), 24, (28, 14, 26), second, "great nose")
    for s in (-1, 1):
        for v in range(5):
            b = -0.9 + 0.45 * v; w.part = "great eyelids"; w.plate(hd + f * 134 + x * (s * 62 + 34 * math.sin(b)) + up * (44 - 20 * math.cos(b)), f, W.unit(x * math.cos(b) + up * 0.5 * math.sin(b)), (13, 17, 19), leaf_)
            w.part = "great eyebrows"; w.plate(hd + f * (126 - 3 * abs(v - 2)) + x * (s * 62 + 24 * (v - 2)) + up * (92 - 5 * (v - 2) ** 2), f, W.unit(x + up * 0.3 * s * (v - 2) * 0.3), (30, 26, 24), leaf_)
        for v in range(8):
            b = math.tau * v / 8; w.part = "great ears"; w.plate(hd + x * s * 156 + (f * math.cos(b) * 0.7 + up * math.sin(b)) * 46, x, W.unit(f * -math.sin(b) + up * math.cos(b)), (24, 20, 34), subject)
    for v in range(9):                                          # a hot draught
        b = math.tau * v / 9; w.part = "great mouth"; w.plate(hd + f * 140 - up * 84 + x * 44 * math.cos(b) + up * 26 * math.sin(b), f, W.unit(-x * math.sin(b) + up * math.cos(b)), (17, 19, 28), second)
    for i in range(13):                                         # and a beard, with things living in it
        b = -1.32 + 2.64 * i / 12; o = x * math.sin(b) + f * math.cos(b); L = 150 + 70 * math.cos(b) + 24 * (i % 2); q = hd - up * 96 + x * 172 * math.sin(b) + f * 172 * math.cos(b)
        pts = [q, q - up * L * 0.5 + o * 38 + U * 20, q - up * L + o * (70 + 26 * (i % 2)) + U * 60]; w.part = "great beard"
        r_ = [p for p in W.resample(pts, 40) if ok(p) and p @ U > land(p @ S, p @ G) + 26]
        if len(r_) > 1:
            rod_(r_, 34, 18, leaf_, "great beard", 40)
    sh = P(-560, -430, 560)                                     # one hand under his cheek
    solid(P(-600, -500, 470), (S, U, G), (110, 40, 90), 40, (36, 16, 38), subject, "great hand")
    arm = W.resample([top(0.24, -0.6 if top(0.24, -0.6) @ G > top(0.24, 0.6) @ G else 0.6), P(-420, -400, 640), P(-160, -480, 730)], 40); w.part = "great arm"; T.stem(w, [p for p in arm if ok(p)], lambda t: 78 - 22 * t, 11, 40, subject, thick=14)
    e = W.unit(arm[-1] - arm[-3]); c = arm[-1] + e * 60; solid(c, (np.cross(U, e), U, e), (74, 40, 72), 44, (32, 15, 34), subject, "great hand")
    for m in range(4):
        z = np.cross(U, e) * (m - 1.5) * 40; pts = [c + e * 60 + z, c + e * 126 + z * 1.1 + U * 12, c + e * 176 + z * 1.15 - U * 26]; w.part = "great fingers"; T.stem(w, W.resample(pts, 26), lambda t: 21 - 4 * t, 7, 26, subject, thick=12)
    for s, (kx, kz, fx, fz) in enumerate(((560, 640, 800, 250), (400, 760, 700, 520))):          # and round by the feet
        a_ = path[-1] + P(0, 70 - 90 * s, 0); kn = P(kx - 60, -420 - 40 * s, kz - 20); ft = P(fx - 30, -480, fz + 60)
        for q_, (p0, p1) in enumerate(((a_, kn), (kn, ft))):
            r_ = [p for p in W.resample([p0, (p0 + p1) / 2 + W.unit(P((p0 + p1) @ S, 0, (p0 + p1) @ G)) * 46, p1], 42) if ok(p) and np.linalg.norm(p) < 1060]
            if len(r_) > 2:
                w.part = "great legs"; T.stem(w, r_, lambda t: (108 - 26 * t) if q_ == 0 else 76 - 16 * t, 12, 42, second, thick=14)
    for i in range(24):                                         # the pines did very well
        t = 0.60 + 0.30 * ((i * 0.7549) % 1); sd = -0.75 + 1.5 * ((i * 0.5698) % 1); b0 = top(t, sd); ax = W.unit(U + 0.24 * (b0 - run[min(nn, int(t * nn))]) / 200 + S * 0.10); H = 190 + 130 * ((i * 0.618) % 1)
        if not ok(b0) or np.linalg.norm(b0 + ax * H) > 1092:
            continue
        rod_([b0 + ax * 14, b0 + ax * H * 0.32], 17, 17, second, "pines", 30); x_, y_ = W.tangent_pair(ax)
        for k in range(5):
            q = H * 0.26 * (1 - 0.18 * k); m = 7 - k
            for j in range(m):
                v = math.tau * (j + 0.5 * (k % 2)) / m; o = x_ * math.cos(v) + y_ * math.sin(v); p = b0 + ax * H * (0.30 + 0.155 * k) + o * q * 0.6
                if ok(p):
                    w.part = "pines"; w.plate(p, W.unit(ax * 0.7 + o * 0.7), W.unit(o * 0.7 - ax * 0.7), (math.tau * q / m * 0.60, 12, q * 0.95), leaf_)
    c = top(0.30) + U * 16; X = W.unit(S + 0.10 * U); Y = W.unit(U - X * (U @ X)); Z = np.cross(X, Y); Z = Z if Z @ G > 0 else -Z; w.part = "cottage"        # it was a lovely spot
    for sx in np.arange(-84, 85, 42):
        for y in (20, 58, 96):
            for s in (-1, 1):
                if s > 0 and (sx == 0 and y < 90 or abs(sx) == 42 and y == 58):
                    continue
                w.plate(c + X * sx + Y * y + Z * s * 62, Z, Y, (38, 13, 35), leaf_)
    for z in (-42, 0, 42):
        for y in (20, 58, 96, 134):
            for s in (-1, 1):
                if y < 120 or z == 0:
                    w.plate(c + X * s * 104 + Y * y + Z * z, X, Y, (38, 13, 35), leaf_)
    w.part = "cottage roof"
    for sx in np.arange(-104, 105, 42):
        for s in (-1, 1):
            for m in range(3):
                w.plate(c + X * sx + Y * (176 - 28 * m) + Z * s * (16 + 32 * m), W.unit(Y + Z * s * 0.9), W.unit(Z * s - Y * 0.9), (39, 13, 40), second)
    for m in range(3):
        w.plate(c + X * 70 + Y * (180 + 28 * m), Z, Y, (30, 28, 26), leaf_)
    rod_([c + X * 70 + Y * 262, c + X * 96 + Y * 330 + Z * 20, c + X * 70 + Y * 400 + Z * 40, c + X * 110 + Y * 480 + Z * 60], 34, 14, second, "chimney smoke", 34)
    q0, q1 = hd + up * 150 + U * 130 + f * 40, c + X * 110 + Y * 100 + Z * 80; rod_([q0, (q0 + q1) / 2 - U * 30, q1], 9, 9, leaf_, "washing line", 34)   # they dried the washing there
    for m in range(5):
        v = (m + 0.8) / 5.8; p = q0 + (q1 - q0) * v - U * (30 * math.sin(math.pi * v) + 40); d = W.unit(q1 - q0); w.part = "washing"; w.plate(p, np.cross(d, U), U, (44 if m % 2 else 30, 10, 66), subject if m % 2 else second)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great eyelids", "great beard", "great eyebrows", "great mouth", "great nose", "great ears", "great head", "washing", "cottage roof", "cottage", "chimney smoke", "great fingers", "great hand", "great arm", "great legs", "great belt")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(180, 420, 985).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-640, 320, 820).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(330, 880, 500).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-420, -40, 1010).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Onthecountofthree", "membrane": "Catasleep", "cytoplasm": ("Firwood", "even"), "sky": "Sierra"}
FLORA = [
    {"species": "Haircap", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Moth", "Time"), ("Wisp", "Space"))]
HIVES = []
