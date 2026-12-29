"""An ice run going twice round the core through a pine wood, banked up at the sides, with four sledges on it and nobody in charge of any of them.

The small one is in front.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "toboggan"
SEED = 4253
NAME = "You Steer and I Will Scream"
DESCRIPTION = "It is only a sort of gutter. It has got ice in it. And you sit in the front, and I will sit behind you, and he will sit behind me, and whoever is at the back does the pushing and then has to jump. That was the plan. And he jumped, and it had gone. So there are three on it, and there is one running. And there is no brake. There is your feet. And there is a lean, where it goes round, and it goes right up the side, and you can see the tops of the trees and they are next to you. And then you can see them again. They were the same trees. And somebody has gone past on a tea tray with her knitting. She does it every day, it is how she gets to the shops. Fly in at the top, round the light, down in the gutter with the rest of them, and out at the bottom in a heap. Again. Can we go again."
ORIGIN = {
    "maker": "a hill, a bucket of water, and a very cold night",
    "today": "a flora watches it all go past twice",
    "needs": "a flora that will hold your gloves, but it is not getting on",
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
    def rider(c, up, t, kind, dom, sc):                         # hold tight please
        x = np.cross(up, t); hd = c + up * 108 + t * 8; solid(c + up * 44, (x, up, t), (32, 40, 28), 26, (24, 12, 24), dom, "riders"); solid(hd, (x, up, t), (28, 27, 29), 22, (21, 11, 21), dom, "riders")
        for s in (-1, 1):
            w.part = "rider ears"; L = (90, 40, 56, 30)[kind % 4]; e = W.unit(up * 0.7 - t * 0.9 + x * s * 0.3); w.plate(hd + x * s * 20 + up * 22 + e * L * 0.45, W.unit(t + 0.6 * up), e, (17, 11, L), dom)
            w.part = "rider eyes"; w.plate(hd + x * s * 13 + t * 36 + up * 6, t, up, (12, 10, 15), sc); w.part = "rider paws"; w.plate(c + up * (92 if kind % 2 else 60) + x * s * 40 + t * 22, x, W.unit(up * (1 if kind % 2 else 0.1) + 0.7 * t), (15, 14, 44), dom)
        w.part = "rider scarves"; [w.plate(hd - up * 28 - t * (50 + 35 * z) + x * 9 * math.sin(2 * z + kind), W.unit(up + 0.3 * math.cos(2 * z) * t), t, (22, 9, 32), sc) for z in range(4)]
    def pine(b, n, x, H, Wd, k, dom, trunk):                    # one small pine, standing whichever way `n` is
        z = np.cross(n, x); w.part = "pine trunks"
        for i in range(2):
            w.plate(b + n * (H * 0.10 + H * 0.17 * i), x, n, (15, 15, H * 0.16), trunk)
        for i in range(3):
            c = b + n * H * (0.36 + 0.22 * i); q = Wd * (1 - 0.27 * i)
            for j in range(5):
                v = math.tau * (j + 0.5 * (i % 2)) / 5 + k; o = x * math.cos(v) + z * math.sin(v); w.part = "pines"; w.plate(c + o * q * 0.52, W.unit(n * 0.8 + o * 0.6), W.unit(o * 0.8 - n * 0.6), (math.tau * q / 5 * 0.62, 9, q * 0.86), dom)
        w.part = "pines"; w.plate(b + n * H * 0.97, x, n, (15, 15, H * 0.15), dom)
    R = 812; TN = 2.12; A0 = 3.91; H0 = 470; H1 = -392; w0 = 92
    def cen(u):
        a = A0 + math.tau * TN * u; o = S * math.cos(a) + G * math.sin(a); return o * (R + 16 * math.sin(3 * a)) + U * (H0 + (H1 - H0) * u + 16 * math.sin(5 * a)), o
    def cr(u, v):                                               # it is only a sort of gutter
        c, o = cen(u); b = 0.62; up = W.unit(U * math.cos(b) - o * math.sin(b)); s = W.unit(o * math.cos(b) + U * math.sin(b)); return c + s * w0 * math.sin(v) - up * w0 * math.cos(v)
    w.part = "great run"; T.sheet(w, cr, np.linspace(0, 1, 236), np.linspace(-1.55, 1.75, 8), lambda i, j: subject if j in (0, 1, 5, 6) else leaf_, thick=13)
    for v in (-1.72, 1.92):
        rod_([cr(u, v) for u in np.linspace(0, 1, 200)], 26, 22, second, "great rail", 44)
    for i in range(34):                                         # legs to it
        u = (i + 0.5) / 34; c, o = cen(u); foot = c - U * (w0 + 26); y = land(c @ S, c @ G) + 16; below = [cen(u + 1 / TN)[0]] if u + 1 / TN < 1 else []
        lo = (below[0] @ U + 150) if below else y
        if foot @ U - lo > 40:
            for s in (-1, 1):
                rod_([foot + o * s * 34, foot + o * s * (34 if below else 62) + U * (lo - foot @ U)], 22, 20, second, "great legs", 46)
    for u, n_ in ((0.105, 3), (0.34, 1), (0.585, 2), (0.80, 1), (0.93, 2)):          # and nobody in charge of any of them
        for k in range(n_):
            uu = u - 0.0092 * k; b0, b1 = cr(uu, 0.30), cr(uu + 0.004, 0.30); t = W.unit(b1 - b0); c, o = cen(uu); up = W.unit(c - b0); up = W.unit(up - t * (up @ t)); x = np.cross(up, t); b = b0 + up * 34
            rider(b + up * 10, up, t, k + n_, second, subject); w.part = "sledges"; w.plate(b, up, t, (84, 15, 88), leaf_)
            for s in (-1, 1):
                w.plate(b - up * 17 + x * s * 34, x, t, (15, 13, 96), second)
            if k == 0:
                [w.plate(b + t * (58 + 18 * z) + up * (6 + 22 * z), W.unit(up - t * 0.5 * z), W.unit(t + up * 0.6 * z), (80, 14, 34), leaf_) for z in range(2)]
    for i in range(46):                                         # you can see the tops of the trees and they are next to you
        a = i * W.GOLDEN; r = 520 + 100 * ((i * 0.7549) % 1) if i % 2 else 965 + 40 * ((i * 0.7549) % 1); s, g = math.cos(a) * r, math.sin(a) * r
        if g > 300 and abs(s) < 330:
            continue
        y = land(s, g) + 16; pine(P(s, y, g), U, S, 250 if r > 900 else 230 + 60 * (i % 2), 84 if r < 900 else 70, i, leaf_, second)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "rider eyes", "rider ears", "rider paws", "riders", "rider scarves", "sledges", "great run", "great rail", "great legs", "pine trunks", "pines")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-40, 60, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-860, 330, 560).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(260, 900, 540).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(300, -470, 930).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Rollerskate", "membrane": "Icefishing", "cytoplasm": ("Snowday", "streams"), "sky": "Rime"}
FLORA = [
    {"species": "CottonGrass", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Haircap", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Moth", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Siskin", "Space"), ("Flittermouse", "Time"))]
HIVES = []
