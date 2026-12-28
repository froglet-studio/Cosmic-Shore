"""A small wooden bridge over a stream with the core under the arch, three sticks coming out from underneath, and two people leaning over the rail to see whose is first.

They are the same stick.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "stickrace"
SEED = 3767
NAME = "Mine Is the One With the Bend in It"
DESCRIPTION = "You have to drop them, you must not throw. You drop them at the same time, on the upstream side, and there is a bit of an argument about what is the same time. And then you run across. It is four steps. And you lean over, and you look, and there is nothing. There is just water. And it goes on being just water. And that is the best bit of the whole thing, if you ask me, I would stop it there. And then something comes out. And you both say, that is mine. And it is a stick, it does not say. She said, mine is the one with the bend in it. And I said, they have all got a bend in them. And then another one comes out, and nobody wants that one. And we did it till it was dark. And I looked it up, and I had won eleven, and she had won eleven, and there was one that never came out at all. I go back and look. Fly in under the arch, round the light, out with the current, and up over the rail. It is still under there. It is having a lovely time."
ORIGIN = {
    "maker": "a stream not in any hurry, a plank bridge, and two people with nothing else to do",
    "today": "a flora drops its sticks and forgets them",
    "needs": "a flora that somebody has picked, out of all of them, to win",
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
    ax = lambda g_: 90 * math.sin(0.0032 * g_)                  # the stream comes at you
    w.part = "great water"
    for j in range(15):
        off = -330 + 660 * (j + 0.5) / 15; pts = []
        for g_ in np.linspace(-820, 900, 60):
            x = off * (1 + 0.10 * math.sin(0.006 * g_)) + ax(g_) ; y = land(x, g_) + 44 + 13 * math.sin(0.014 * g_ + 1.3 * j); pts.append(P(x, y, g_))
        run = W.resample(pts, 60); w.part = "great water"
        for i, (a, b) in enumerate(zip(run, run[1:])):
            m = (a + b) / 2
            if ok(m) and clear(m, 150) and (i * 3 + j * 5) % 9:
                w.plate(m, W.unit(U + 0.15 * W.unit(b - a) * math.sin(i)), W.unit(b - a), (35, 9, 55), second if (i + 2 * j) % 5 else leaf_)
    arch = lambda x, k=0.0: (P(math.sin(x) * 1, math.cos(x), 0)) * (610 + k)     # over the top of the light
    hw = 235; lim = 1.30
    w.part = "great planks"
    n = 41
    for i in range(n):
        x = -lim + 2 * lim * (i + 0.5) / n; o = W.unit(arch(x)); t = W.unit(np.cross(G, o))
        for z in (-1.5, -0.5, 0.5, 1.5):
            p = arch(x) + G * z * hw * 0.5 + o * 5 * math.sin(3.1 * i)
            if ok(p):
                w.plate(p, o, G, (33, 15, hw * 0.47), subject)
    for z in (-1, 1):
        g_ = z * (hw + 6); w.part = "great beams"
        for k, wd, th, dm in ((-34, 46, 34, second), (232, 34, 32, second), (140, 24, 20, second)):
            run = W.resample([arch(x, k) + G * g_ for x in np.linspace(-lim, lim, 90)], 40)
            for a, b in zip(run, run[1:]):
                if ok((a + b) / 2):
                    w.plate((a + b) / 2, W.unit(a - G * g_), W.unit(b - a), (th, wd, 38), dm)
        w.part = "great posts"
        for i in range(9):
            x = -lim + 0.06 + (2 * lim - 0.12) * i / 8; o = W.unit(arch(x))
            for k in np.arange(-2, 262, 36):
                p = arch(x, k) + G * (g_ + z * 26)
                if ok(p):
                    w.plate(p, G, o, (34, 14, 34), leaf_)
            w.plate(arch(x, 272) + G * (g_ + z * 26), o, G, (44, 16, 40), second)
    for z in (-1, 1):                                           # the banks
        for i in range(34):
            g_ = -800 + 1600 * ((i * 0.7549) % 1); x = z * (520 + 110 * ((i * 0.5698) % 1)) + ax(g_); p = P(x, land(x, g_) + 44, g_); r = 34 + 26 * ((i * 0.31) % 1)
            if ok(p) and clear(p, 220) and np.linalg.norm(p) < 1060:
                solid(p, (S, U, G), (r * 1.3, r * 0.8, r), 22, (30, 15, 32), second, "stones")
        for i in range(60):
            g_ = -780 + 1560 * ((i * 0.5698) % 1); x = z * (440 + 60 * ((i * 0.7549) % 1)) + ax(g_); H = 130 + 120 * ((i * 0.31) % 1); b = P(x, land(x, g_) + 24, g_); h = W.unit(U + 0.3 * T.round_about(U, i))
            if ok(b + h * H) and clear(b + h * H, 240) and np.linalg.norm(b + h * H) > 500:
                w.part = "reeds"; w.rod([b + h * H * t for t in np.linspace(0, 1, 5)], 12, 10, 30, leaf_)
    for q, (x, g_, a, bend) in enumerate(((-150, 520, 0.25, 0.9), (70, 640, -0.35, 0.5), (185, 430, 0.9, 0.2))):   # and nobody wants that one
        x += ax(g_); c = P(x, land(x, g_) + 104, g_); d = W.unit(P(math.sin(a), 0, math.cos(a))); e = np.cross(U, d); w.part = "great sticks"
        run = W.resample([c + d * t * 150 + e * bend * 70 * (t * t - 0.4) + U * 10 * math.sin(3 * t) for t in np.linspace(-1, 1, 14)], 30)
        T.stem(w, run, lambda t: 22 - 7 * t, 7, 30, subject, thick=13); w.rod([run[4] + (e * 0.8 + U * 0.5 + d * 0.5) * t for t in (18, 46, 74)], 14, 14, 26, subject)
        w.part = "great ripples"
        for m in range(15):
            b = math.tau * m / 15; p = c - U * 40 + (d * math.cos(b) * 205 + e * math.sin(b) * 92)
            if ok(p) and clear(p, 150):
                w.plate(p, U, W.unit(-d * math.sin(b) * 205 + e * math.cos(b) * 92), (13, 11, 50), subject)
    for q, z in enumerate((-1, 1)):                             # and you both say, that is mine
        x = z * 0.25 - 0.03; o = W.unit(arch(x)); t = W.unit(np.cross(o, G)); foot = arch(x, 14) + G * (hw - 90); hip = foot + o * 158 + G * 12; ch = arch(x, 268) + G * (hw + 28); lean = W.unit(ch - hip); y = lean; f = W.unit(np.cross(t, y)); f = f if f @ G > 0 else -f
        w.part = "great people"
        for s in (-1, 1):
            r_ = W.resample([foot + t * s * 34, hip + t * s * 30], 30)
            for a, b in zip(r_, r_[1:]):
                w.plate((a + b) / 2, G, W.unit(b - a), (32, 30, 28), leaf_)
            w.part = "great people boots"; w.plate(foot + t * s * 34 + G * 18 - o * 2, o, G, (38, 26, 74), subject); w.part = "great people"
        solid((hip + ch) / 2 + o * 8, (t, y, f), (60, 92, 46), 96, (29, 15, 30), subject if q else second, "great people")
        hd = ch + lean * 62 + o * 42 + G * 26; fz = W.unit(G * 0.62 - o * 0.55); uy = W.unit(o - fz * (o @ fz)); solid(hd, (t, uy, fz), (52, 56, 52), 80, (27, 14, 27), lambda e: leaf_ if e[1] > 0.30 or e[2] < -0.25 else second, "great people heads")
        w.part = "great people eyes"
        for s in (-1, 1):
            w.plate(hd + t * s * 20 + uy * 4 + fz * 60, fz, uy, (12, 12, 17), leaf_)
        arm = [ch + t * z * 58 - y * 12, ch + t * z * 74 + G * 70 - o * 26, ch + t * z * 40 + G * 128 - o * 104]; r_ = W.resample(arm, 28); w.part = "great people arms"    # pointing
        for a, b in zip(r_, r_[1:]):
            if ok((a + b) / 2):
                w.plate((a + b) / 2, t, W.unit(b - a), (26, 24, 27), subject if q else second)
        if q:
            for s in (-1, 1):                                   # hers has bunches
                w.part = "great people heads"
                for m in range(3):
                    w.plate(hd + t * s * (66 + 13 * m) + uy * (22 - 25 * m), fz, W.unit(-uy + 0.4 * t * s), (28 - 4 * m, 24, 27), leaf_)
    for i in range(10):                                         # and trees, not looking
        a, r = i * W.GOLDEN + 0.9, 930; s, g_ = r * math.cos(a), r * math.sin(a); run = [P(s, y, g_) for y in np.arange(land(s, g_) + 24, math.sqrt(1080 ** 2 - r * r), 40)]
        if len(run) > 5 and all(clear(p, 330) for p in run) and abs(s) > 480 and g_ < 350:
            w.part = "trees"; T.stem(w, run, lambda t: 34, 7, 38, leaf_, thick=6)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great people eyes", "great people arms", "great people heads", "great people boots", "great people", "great sticks", "great ripples")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(60, 180, 1090).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-560, 330, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(420, 900, 440).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(240, -330, 1025).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Beaverlodge", "membrane": "Bulrushes", "cytoplasm": ("Fetch", "arches"), "sky": "Currents"}
FLORA = [
    {"species": "NestFern", "element": "Time", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Barley", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Midge", "Charge"), ("Butterfly", "Space"), ("Wisp", "Mass"), ("Beetle", "Mass"), ("Ladybird", "Time"))]
HIVES = []
