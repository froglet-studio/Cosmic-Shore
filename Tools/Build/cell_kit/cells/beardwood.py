"""An old man who has let it go, and it has grown into a wood. His beard comes down all round under the core with pines in it, and there are birds nesting all over it, and the core is in his open mouth, because he has just found out.

He only sat down for five minutes.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "beardwood"
SEED = 4517
NAME = "There Is a Wren in It Somewhere"
DESCRIPTION = "It was only going to be for the winter. It was going to keep his neck warm. And then it was spring, and he was busy, and one morning there was a noise, and it was coming from him. There were two owls in it. He keeps very still for the owls. There is a hen, he does not know whose hen it is. Something has dug a hole. There are pines in it now, proper ones, and last week a man came round and measured them. And he does not mind, he would not say that he minds, only he had a biscuit on Tuesday and he did not get to the end of it, and he heard somebody say thank you. Fly in at his mouth, he has got it open anyway, round the light, down through the beard between the pines, and out by the hen. There is a wren in it somewhere. He has never seen the wren. He has only heard about it from the owls."
ORIGIN = {
    "maker": "an old man who cannot find his comb",
    "today": "a flora has been in there since March",
    "needs": "a flora says it has got lovely views of his chin",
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
    X = -S; at = lambda a: X * math.cos(a) + G * math.sin(a); dg = math.radians
    D = lambda th, ph: (X * math.sin(dg(th)) + G * math.cos(dg(th))) * math.cos(dg(ph)) + U * math.sin(dg(ph))
    RF = 610; ths = np.linspace(-104, 104, 45); phs = np.linspace(-34, 62, 21)
    mouth = lambda th, ph: (th / 37) ** 2 + ((ph + 6) / 25) ** 2 < 1
    w.part = "great face"; T.sheet(w, lambda u, v: D(u, v) * (RF + 22 * math.exp(-((abs(u) - 42) / 16) ** 2 - ((v - 14) / 11) ** 2)), ths, phs, subject, skip=lambda i, j: mouth((ths[i] + ths[i + 1]) / 2, (phs[j] + phs[j + 1]) / 2) or (phs[j] < -12 and abs(ths[i]) < 60 and phs[j] < -30), thick=12)
    n_ = D(0, 25); solid(n_ * 690, (X, W.unit(np.cross(n_, X)) * -1, n_), (74, 84, 84), 62, (32, 14, 32), lambda e: subject, "great nose")
    for s in (-1, 1):
        e = D(21 * s, 37); up = W.unit(U - e * (U @ e)); r = np.cross(up, e); c = e * 640
        solid(c, (r, up, e), (92, 98, 56), 60, (30, 13, 30), lambda e: second, "great eyes", keep=lambda e: e[2] > -0.1); w.part = "great pupils"; w.plate(c + e * 72 - up * 26, e, up, (44, 18, 44), leaf_)
        for k in range(9):                                      # both of his eyebrows gone up
            q = -1 + 0.25 * k; b = D((21 + 15 * q) * s, 53 - 6 * q * q); w.part = "great eyebrows"; w.plate(b * 694, b, W.unit(up + r * s * q * 0.5), (24, 26, 86), leaf_)
        ear = D(100 * s, 16); rod_([ear * 668 + (U * math.sin(q) * 86 + G * math.cos(q) * 52) for q in np.linspace(0, math.tau, 17)], 34, 28, subject, "great ears", 34)
        for k in range(3):                                      # the moustache
            pts = [D(s * th, 15 + 2 * k - 0.62 * th + 0.0118 * max(0, th - 26) ** 2) * (668 + 26 * k + 0.5 * th) for th in np.linspace(4, 76 - 6 * k, 15)]
            w.part = "great moustache"; T.stem(w, W.resample(pts, 34), lambda t: 15 + 15 * math.sin(math.pi * min(1, 0.25 + 0.75 * t)), 5, 34, leaf_, thick=11)
    lock = []
    for i in range(54):                                         # it was only going to be for the winter
        th = -112 + 224 * i / 53; row = i % 3; ph0 = -30 - 7 * row if abs(th) < 60 else -14 - 9 * row; o = X * math.sin(dg(th)) + G * math.cos(dg(th)); t = X * math.cos(dg(th)) - G * math.sin(dg(th)); L = (560 + 70 * math.sin(2.3 * i)) * (0.72 + 0.28 * math.cos(dg(th)))
        b0 = D(th, ph0) * (RF + 36 + 30 * (2 - row)); cv = lambda u, b0=b0, o=o, t=t, L=L, i=i: b0 - U * L * u + o * (150 * math.sin(math.pi * 0.62 * u) - 210 * u * u) + t * 34 * math.sin(7 * u + 1.7 * i) * u
        w.part = "great beard"; T.sheet(w, lambda u, v: cv(u) + t * v * 38 * (1 - u ** 3) + o * 10 * (1 - v * v), np.linspace(0, 0.985, 19), np.linspace(-1, 1, 4), leaf_, thick=10); lock.append((cv, o))
    for i in range(0, 54, 3):                                   # proper ones
        cv, o = lock[i]; u = 0.22 + 0.52 * ((i * 0.7549) % 1); p = cv(u) + o * 48; pine(p, W.unit(o + 0.75 * U), W.unit(np.cross(o, U)), 170, 74, i, second, subject)
    for k, (i, u, Q) in enumerate(((15, 0.40, 1.15), (21, 0.52, 1.15), (37, 0.42, 1.3), (29, 0.66, 0.8), (9, 0.55, 0.8), (45, 0.5, 0.8))):     # two owls and a hen
        cv, o = lock[i]; p = cv(u) + o * (62 + 40 * Q); x = np.cross(U, o)
        rod_([p - U * 40 * Q + (x * math.cos(q) + o * math.sin(q)) * 72 * Q for q in np.linspace(0, math.tau, 17)], 30, 26, second, "great nests", 32)
        solid(p + U * 30 * Q, (x, U, o), (50 * Q, (74 if k < 2 else 52) * Q, 56 * Q), int(34 * Q * Q), (28, 13, 28), lambda e: subject, "great birds")
        if k < 2:
            for s in (-1, 1):
                w.part = "great bird eyes"; w.plate(p + U * 66 * Q + x * s * 24 * Q + o * 66 * Q, o, U, (32, 15, 32), second)
        else:
            w.part = "great birds"; w.plate(p + U * 88 * Q + o * 40 * Q, x, U, (40 * Q, 30 * Q, 40 * Q), subject); w.part = "great bird eyes"; w.plate(p + U * 88 * Q + o * 78 * Q, U, o, (16, 15, 30), second)
            w.part = "great birds"; w.plate(p + U * 52 * Q - o * 74 * Q, x, W.unit(U - 0.6 * o), (44 * Q, 14, 74 * Q), subject)
    ha = W.unit(U + 0.10 * X - 0.30 * G); h1 = W.unit(np.cross(ha, G)); h2 = np.cross(ha, h1); hr = lambda q: h1 * math.cos(q) + h2 * math.sin(q)
    w.part = "great hat"; T.sheet(w, lambda q, v: ha * (596 - 34 * v * v + 26 * v * math.cos(2 * q)) + hr(q) * (330 + 400 * v), np.linspace(0, math.tau, 49), np.linspace(0, 1, 9), second, thick=12)
    w.part = "great hat"; T.sheet(w, lambda q, v: ha * (610 + 410 * v) + hr(q) * (325 - 60 * v + 16 * math.sin(3 * q) * v), np.linspace(0, math.tau, 41), np.linspace(0, 1, 10), second, skip=lambda i, j: j in (0, 1), thick=12)
    w.part = "great hat"; T.sheet(w, lambda q, v: ha * (1032 - 46 * (1 - v)) + hr(q) * 258 * v, np.linspace(0, math.tau, 25), np.linspace(0.1, 1, 5), second, thick=12)
    w.part = "great hat band"; T.sheet(w, lambda q, v: ha * (626 + 74 * v) + hr(q) * 334, np.linspace(0, math.tau, 41), np.linspace(0, 1, 3), subject, thick=14)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 900, d, W.BED)
    first(w, "great pupils", "great bird eyes")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-140, 400, 1010).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-760, 140, 790).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(420, -520, 860).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(420, 560, 820).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Buzzhesaid", "membrane": "Itwasonlydamp", "cytoplasm": ("Shaving", "even"), "sky": "Bears"}
FLORA = [
    {"species": "BeardLichen", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Opisthocomus", "Time"), ("Owl", "Space"), ("Alucita", "Mass"),
    ("Weevil", "Charge"), ("Harvestman", "Space"), ("Mouse", "Time"))]
HIVES = []
