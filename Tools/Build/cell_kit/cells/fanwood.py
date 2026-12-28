"""A folding fan as wide as a hill, open behind the core, with a pine wood and two mountains painted on it, and the pines have started to come up off the paper.

It only wants somebody to wave it.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "fanwood"
SEED = 4421
NAME = "It Only Wants a Flick"
DESCRIPTION = "You open it with a flick. That is the whole thing. If you have to use both hands you should not have one. It goes frrp, and there is a wood. There are two mountains and a lot of pines, and there is the moon, and he painted it in an afternoon and went for his tea. And she has had it out at every wedding since. And she fans, and there is a bit of a breeze, and it smells of trees. Everybody says so. Somebody always looks round for the window. And when the speeches have gone on for long enough, she shuts it, frrp, and for a second there is nobody in the room who can remember what he was saying. There was a wood, and then there was not. Fly in from the front, round the light, along the folds between the pines, and out over the top of the mountains. Frrp."
ORIGIN = {
    "maker": "a man with a very small brush, before tea",
    "today": "a flora has been painted in and would like to be asked next time",
    "needs": "a flora stands wherever the breeze is",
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
    X = -S; P = U * -790; TH = 1.12; NP = 22
    def fan(th, r, lift=0.0):                                   # frrp
        g = -486 + 880 * math.sin(th) ** 2 * min(1.0, r / 1150) ** 1.3; f = (NP * (th + TH) / (2 * TH)) % 1; pl = (abs(2 * f - 1) - 0.5) * 84 * min(1.0, r / 800)
        return P + X * math.sin(th) * r + U * math.cos(th) * r + G * (g + pl + lift)
    out = lambda th: 1730 - 590 * (abs(th) / TH) ** 1.3
    def painted(th, r):                                         # he painted it in an afternoon
        x = math.sin(th) * r; y = math.cos(th) * r; m = max(1330 - 1.0 * abs(x + 360), 1210 - 0.85 * abs(x - 430)); q = out(th) - r
        if q < 44 or r < 440:
            return second
        if math.hypot(x - 60, y - 1440) < 135:
            return subject
        if y < m:
            return leaf_ if y > m - 92 else subject if (y - m) % 170 < 92 else second
        return leaf_ if y > m + 150 else second
    A = [-TH + 2 * TH * i / (2 * NP) for i in range(2 * NP + 1)]; V = np.linspace(0, 1, 24)
    w.part = "great paper"; T.sheet(w, lambda th, v: fan(th, 392 + (out(th) - 392) * v), A, V, lambda i, j: painted((A[i] + A[i + 1]) / 2, 392 + (out((A[i] + A[i + 1]) / 2) - 392) * (V[j] + V[j + 1]) / 2), thick=9)
    for i in range(NP + 1):                                     # the sticks
        th = -TH + 2 * TH * i / NP; e = i in (0, NP); rod_([fan(th, r) * 1.0 + G * (18 if e else -24) for r in ((30, 200, 420) if not e else (30, 300, 700, out(th) + 8))], 30 if e else 22, 26 if e else 15, second, "great sticks", 40)
    solid(P + G * -470, (X, U, G), (44, 44, 60), 22, (30, 14, 30), lambda e: subject, "great rivet")
    rows = [(i, 0) for i in range(11)] + [(i, 1) for i in range(9)]
    for i, k in rows:                                           # and they have started to come up off the paper
        n = 11 if k == 0 else 9; u = i / (n - 1); th = (1 if i % 2 else -1) * (0.40 + 0.58 * u) if k == 0 else (1 if i % 2 else -1) * (0.30 + 0.56 * u); r = (560 if k == 0 else 870) + 60 * math.sin(3 * i + k); b = fan(th, r, 110 + 20 * k)
        up = W.unit(X * math.sin(th) + U * math.cos(th) + 0.30 * G); H = 320 + 50 * math.sin(4 * i + k); pine(b, up, W.unit(np.cross(up, G)), H, 112, i, leaf_, second)
    for i in range(7):                                          # geese
        a = 0.30 + 0.05 * abs(i - 3); th = -0.62 + 0.055 * (i - 3); r = 1500 - 34 * abs(i - 3); p = fan(th, r, 120); w.part = "geese"
        for s in (-1, 1):
            w.plate(p + X * s * 22 + U * 9, W.unit(G + 0.2 * U), W.unit(X * s + 0.45 * U), (17, 11, 46), subject)
    c = P - G * 360; q = [c + U * 30, c - U * 40 + X * 22, c - U * 96 + X * 8]; rod_(q, 19, 17, subject, "great cord", 30); w.part = "great tassel"
    for i in range(10):
        v = math.tau * i / 10; d = X * math.cos(v) + G * math.sin(v); w.plate(c - U * 158 + X * 8 + d * 27, d, U, (17, 11, 116), subject)
    for i in range(26):
        th = -0.9 + 1.8 * ((i * 0.7549) % 1); w.sow(fan(th, 460 + 640 * ((i * 0.5698) % 1), 60), W.unit(G + 0.3 * U), W.BED)
    first(w, "geese")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-40, 20, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-760, 60, 780).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(240, 760, 760).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(560, -420, 860).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Cloudynine", "membrane": "Houseofcards", "cytoplasm": ("Firwood", "clumps"), "sky": "Pagodas"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Iris", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crane", "Time"), ("Pteridophora", "Space"), ("Butterfly", "Mass"),
    ("MoonMoth", "Charge"), ("Dragonfly", "Space"), ("Cicada", "Time"))]
HIVES = []
