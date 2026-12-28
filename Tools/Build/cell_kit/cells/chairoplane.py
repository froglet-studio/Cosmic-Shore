"""A great round tree that has started to turn, with a ring of chairs on chains under it and everybody in the wood flying out sideways round the core.

Nobody has found the lever.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "chairoplane"
SEED = 4241
NAME = "Somebody Has Found the Lever"
DESCRIPTION = "It was an ordinary tree. It had a very big top to it, and long, long bits hanging down, and somebody sat on one. And then somebody else sat on one. And a badger said, has this always been here, and it was a lever. And the tree said, hold tight please. And off it went. And it was lovely and slow, and you could wave to your mother. And then it was not slow. And now everybody is out at the side with their ears back, and there is a hedgehog that has let go of a sandwich, and the sandwich is keeping up. And your mother goes past. And your mother goes past. And your mother goes past. And there are fourteen chairs, and there are fifteen of them now, and nobody likes to say. Fly in between the chains, round the light, along with the chairs, and out when it lets you. Keep your arms in. Do not eat first."
ORIGIN = {
    "maker": "a big tree, and a badger that touched something",
    "today": "a flora goes round",
    "needs": "a flora that was only leaning on it, honestly, and it just went",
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
    N = 14; Y0 = 470; RC = 640; TURN = 0.42
    dirn = lambda a: S * math.cos(a) + G * math.sin(a)
    def top(u, v):                                              # it had a very big top to it
        a = math.tau * u; r = (RC + 26 * math.cos(N * a)) * math.sin(v); return dirn(a + 0.5 * (1 - v / 1.62)) * r + U * (Y0 + 330 * math.cos(v))
    w.part = "great top"; T.sheet(w, top, np.linspace(0, 1, 85), np.linspace(0.30, 1.62, 13), lambda i, j: leaf_ if (i // 6) % 2 else subject, thick=15)
    for i in range(210):
        a = i * W.GOLDEN; v = math.acos(1 - 0.93 * (i + 0.5) / 210) + 0.10; p = top(a / math.tau, v); n = W.unit(p - U * (Y0 - 260))
        if v > 0.34 and np.linalg.norm(p) < 1060:
            w.part = "leaves"; w.plate(p + n * 34, W.unit(n + 0.6 * T.round_about(n, i)), T.round_about(n, i + 1.4), (36, 10, 50), leaf_)
    for i in range(98):                                         # a rim with a lamp over every chair
        a = math.tau * i / 98; w.part = "great rim"; w.plate(dirn(a) * (RC + 34) + U * (Y0 - 24), dirn(a), np.cross(U, dirn(a)), (48, 26, math.tau * (RC + 34) / 98 * 0.93), second)
    for m in range(5):                                          # five trunks, so that there is room for the light
        a = math.tau * (m + 0.75) / 5; q = [dirn(a) * 640 + U * (land(640 * math.cos(a), 640 * math.sin(a)) + 20), dirn(a + 0.12) * 540 - U * 300, dirn(a + 0.3) * 505 + U * 20, dirn(a + 0.55) * 480 + U * 300, dirn(a + 0.7) * 420 + U * (Y0 + 40)]; w.part = "great trunks"; T.stem(w, W.resample(q, 46), lambda t: 48 - 14 * math.sin(math.pi * t), 9, 46, second, thick=15, furrow=0.10)
    for k in range(N):                                          # and everybody is out at the side with their ears back
        a = math.tau * (k + 1.0) / N; c = dirn(a + TURN) * 925 + U * (-70 + 40 * math.sin(2.3 * k)); h0 = dirn(a) * (RC + 20) + U * (Y0 - 50); up = W.unit(h0 - c); t = W.unit(np.cross(U, dirn(a + TURN))) * 1.0; t = W.unit(t - up * (t @ up)); x = np.cross(up, t)
        for s in (-1, 1):
            rod_([h0 + x * s * 8, c + up * 150 + x * s * 36, c + up * 16 + x * s * 46], 15, 14, second, "great chains", 42)
        w.part = "great chairs"; w.plate(c, up, t, (92, 16, 84), leaf_); w.plate(c - t * 48 + up * 46, t, up, (92, 14, 76), leaf_)
        kind = k % 4; hd = c + up * 112 + t * 4; solid(c + up * 46 - t * 4, (x, up, t), (33, 40, 28), 26, (24, 12, 24), subject, "riders"); solid(hd, (x, up, t), (29, 28, 30), 22, (21, 11, 21), subject, "riders")
        for s in (-1, 1):
            w.part = "rider ears"; L = (90, 40, 56, 30)[kind]; e = W.unit(up * 0.7 - t * 0.9 + x * s * 0.3); w.plate(hd + x * s * 20 + up * 22 + e * L * 0.45, W.unit(t + 0.6 * up), e, (17, 11, L), subject)
            w.part = "rider eyes"; w.plate(hd + x * s * 13 + t * 36 + up * 6, t, up, (12, 10, 15), leaf_); w.part = "rider paws"; w.plate(c + t * 46 - up * 26 + x * s * 20, t, W.unit(t * 0.25 - up), (20, 14, 46), subject); w.plate(c + up * 88 + x * s * 44 + t * 6, t, up, (16, 14, 44), subject)
        w.part = "rider scarves"; [w.plate(hd - up * 30 - t * (52 + 36 * z) + x * 10 * math.sin(2 * z + k), W.unit(up + 0.3 * math.cos(2 * z) * t), t, (24, 9, 33), leaf_ if z % 2 else second) for z in range(4)]
    b = P(-250, land(-250, 890) + 22, 890)                      # and it was a lever
    rod_([b, b + U * 210 - S * 90], 26, 24, second, "great lever", 40); [setattr(w, "part", "great lever") or w.plate(b + U * 226 - S * 97 + np.asarray(e) * 34, W.unit(np.asarray(e)), T.round_about(W.unit(np.asarray(e)), i), (26, 13, 26), subject) for i, e in enumerate(W.fibonacci(18))]
    w.part = "great lever"; w.plate(b + U * 20, U, S, (120, 24, 90), leaf_)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "rider eyes", "rider ears", "rider paws", "riders", "rider scarves", "great chairs", "great chains", "great lever", "great rim", "great trunks")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-40, -60, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-880, 60, 640).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(200, 960, 480).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(330, -440, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Itfoldsout", "membrane": "Funfair", "cytoplasm": ("Movingday", "streams"), "sky": "Hassomebodyseenit"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Haircap", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Moth", "Space"), ("Siskin", "Mass"))]
HIVES = []
