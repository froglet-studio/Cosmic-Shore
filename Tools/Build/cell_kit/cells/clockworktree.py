"""A tree made by a clockmaker, with cog wheels for leaves all turning each other round the core and a key in its side as long as a boat.

It wants winding.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "clockworktree"
SEED = 4139
NAME = "It Loses a Minute in the Autumn"
DESCRIPTION = "He could not keep a plant alive. He had tried. He had tried with a fern and he had tried with a cactus. And so he made one. And it took him forty years, and he did it properly, it has got roots, and they are springs. And every leaf is a wheel, and every wheel is turning the next one, and it goes all the way round, and the last one is turning the first one. And it is right, twice a day, about being a tree. And in the spring it goes tick. And in the autumn the leaves come off one at a time, on the hour, and he goes round with a little tin. And there is a bird in it that he did not make. And she has built a nest, in the works, and it has stopped the whole of March. And he has not said anything. He has made it a very small hat. Fly in through the gap in the wheels, round the light, along between the teeth, and out down the key. Somebody give it six turns. Not seven."
ORIGIN = {
    "maker": "forty years, a small screwdriver, and a man who could not keep a fern",
    "today": "a flora is wound up",
    "needs": "a flora with a guarantee",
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
    pk = []; kd = W.unit(P(0.93, 0.10, 0.30))
    for i in range(2600):                                       # and every leaf is a wheel
        h = 1 - 2 * ((i * 0.7549) % 1); a = i * W.GOLDEN; q = math.sqrt(max(0, 1 - h * h)); d = P(math.cos(a) * q, h, math.sin(a) * q)
        for R in (212, 172, 134, 100, 74):
            if (i < 160 and R < 172) or (i < 700 and R < 134) or (i < 1500 and R < 100):
                break
            rr = 640; th = R / rr
            if d @ U < -0.72 or math.acos(max(-1, min(1, d @ G))) < th + 0.26 or math.acos(max(-1, min(1, d @ kd))) < th + 0.12:
                continue
            if all(math.acos(max(-1, min(1, d @ e))) > th + t2 + 0.010 for e, t2, _ in pk):
                pk.append((d, th, R)); break
    for i, (d, th, R) in enumerate(pk):
        c = d * (640 + 12 * (i % 2)); x = T.round_about(d, 0.37 * i); y = np.cross(d, x); nt = max(9, int(math.tau * R / 44)); col = subject if R > 90 else (second if i % 2 else leaf_)
        for j in range(nt):
            v = math.tau * j / nt; o = x * math.cos(v) + y * math.sin(v); e = np.cross(d, o); w.part = "great wheels"; w.plate(c + o * (R - 40), d, e, (34, 20, math.tau * (R - 40) / nt * 0.95), col); w.part = "great teeth"; w.plate(c + o * (R - 10), d, o, (math.tau * R / nt * 0.50, 20, 24), col)
        for j in range(5 if R > 120 else 3 if R > 90 else 0):
            v = math.tau * j / (5 if R > 120 else 3); o = x * math.cos(v) + y * math.sin(v); rod_([c + o * 30, c + o * (R - 60)], 19, 17, col, "great spokes", 40)
        w.part = "great hubs"; w.plate(c + d * 10, d, x, (max(26, R * 0.26), 38, max(26, R * 0.26)), leaf_ if col != leaf_ else second)
    k0 = kd * 560; k1 = kd * 900; sx = W.unit(np.cross(kd, U)); up = np.cross(sx, kd)                                                          # not seven
    for i in range(int(330 / 44)):
        for j in range(8):
            v = math.tau * j / 8; o = sx * math.cos(v) + up * math.sin(v); w.part = "great key"; w.plate(k0 + kd * (30 + 44 * i) + o * 34, o, kd, (25, 16, 42), second)
    for s in (-1, 1):
        for j in range(20):
            v = math.tau * j / 20; q = up * s * 122 + (up * math.cos(v) * 118 + kd * math.sin(v) * 96); e = W.unit(-up * math.sin(v) * 118 + kd * math.cos(v) * 96); p = k1 + kd * 20 + q
            if np.linalg.norm(p) < 1095 and abs(q @ up) > 14:
                w.part = "great key bow"; w.plate(p, np.cross(e, sx), e, (52, 30, 34), second)
    for i in range(4):                                          # the trunk, with the works showing
        for j in range(16):
            v = math.tau * (j + 0.5 * (i % 2)) / 16; rr = 250 + 16 * (3 - i); o = P(math.cos(v), 0, math.sin(v)); p = o * rr + U * (-585 + 42 * i)
            if np.linalg.norm(p) > 490 and p @ U > land(p @ S, p @ G) + 14:
                w.part = "great trunk"; w.plate(p, o, U, (math.tau * rr / 16 * 0.92, 24, 39), second if j % 4 else leaf_)
    for m in range(9):                                          # it has got roots, and they are springs
        v = math.tau * (m + 0.35) / 9; o = P(math.cos(v), 0, math.sin(v)); y = np.cross(U, o); pts = []
        for t in np.linspace(0, 1, 120):
            r = 300 + 610 * t; b = o * r; g0 = land(b @ S, b @ G); a = math.tau * 7.5 * t; k = 62 * (1 - 0.35 * t); pts.append(b + U * (g0 + 26 + k + k * math.sin(a)) + y * k * math.cos(a))
        pts = [p for p in pts if ok(p) and np.linalg.norm(p) < 1090]; rod_(pts, 19, 17, second if m % 2 else leaf_, "great springs", 38)
    for i, (p, hd) in enumerate(((P(-560, 560, 330), P(0.7, 0, 0.6)), (P(-690, -220, 560), P(0.8, 0.1, 0.4)), (P(330, 690, 420), P(-0.8, 0, 0.5)))):     # and there is a bird in it that he did not make
        f = W.unit(hd); x = np.cross(U, f); k = 1.15; solid(p, (x, U, f), (44 * k, 46 * k, 70 * k), 42, (30, 16, 32), subject if i else leaf_, "great birds"); h = p + f * 72 * k + U * 44 * k; solid(h, (x, U, f), (32 * k, 32 * k, 34 * k), 24, (24, 15, 25), subject if i else leaf_, "great birds"); rod_([h + f * 34 * k, h + f * 76 * k - U * 4], 17, 15, second, "great beaks", 30); rod_([p - f * 64 * k + U * 14, p - f * 150 * k + U * 44], 40, 14, subject if i else leaf_, "great birds", 40)
        for s in (-1, 1):
            w.part = "great bird eyes"; w.plate(h + x * s * 34 * k + f * 10 + U * 8, x * s, U, (15, 14, 15), second)
        if i == 0:                                              # it has got a very small hat
            [solid(h + U * (38 + 10 * z) * k, (x, U, f), (34 - 14 * z, 9, 34 - 14 * z), 8, (20, 13, 20), subject, "great birds") for z in range(2)]
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great bird eyes", "great beaks", "great birds", "great key bow", "great key", "great hubs", "great spokes", "great teeth", "great wheels", "great trunk")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-90, 70, 1094).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-900, 130, 600).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(210, 770, 760).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(320, -330, 990).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Cuckooclock", "membrane": "Cuckooclock", "cytoplasm": ("Horology", "layers"), "sky": "Neighbour"}
FLORA = [
    {"species": "Haircap", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Time"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Siskin", "Space"), ("Moth", "Time"))]
HIVES = []
