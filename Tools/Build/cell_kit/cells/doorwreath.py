"""A wreath for a front door as big as a hill, holly and berries and fir cones wired on to a ring of willow all the way round the core, with a bow at the bottom and a robin on it.

It was meant to come down in January.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "doorwreath"
SEED = 4441
NAME = "It Stays Up Until Twelfth Night"
DESCRIPTION = "It has got a bit of everything in. That is how you tell a good one. It has got holly off the lane, and it has got some of the big fir, and she did the berries one at a time with wire, and her tongue out. And it goes up on the first of December and it comes down on twelfth night, and if it does not come down then you have to leave it there all year, that is the rule, or something happens. Nobody knows what. Her uncle knew. So it is June. And it has taken. It has put a root down into the letterbox. There is a robin sitting on four eggs, and the postman comes round the back. And the holly has got as far as next door, and they have asked if they can have the bow. Fly in through the ring, round the light, all the way round it with the leaves going past, and out by the robin. Do not take it down now. It is far too late to take it down now."
ORIGIN = {
    "maker": "somebody with cold hands and a reel of wire",
    "today": "a flora came with it and was not in the price",
    "needs": "a flora has been the door for eleven years",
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
    X = -S; at = lambda a: X * math.cos(a) + U * math.sin(a); ta = lambda a: -X * math.sin(a) + U * math.cos(a); R = 735
    ring = lambda a, v, m: at(a) * (R + m * math.cos(v)) + G * m * math.sin(v)
    for k in range(3):                                          # a ring of willow
        pts = [ring(a, 3 * a + math.tau * k / 3 + 0.2 * math.sin(4 * a), 66 + 8 * math.sin(5 * a + k)) for a in np.linspace(0, math.tau, 150)]
        w.part = "great willow"; T.stem(w, W.resample(pts, 36), lambda u: 19, 4, 40, second, thick=8)
    N = 620
    for i in range(N):                                          # holly off the lane
        a = math.tau * i / N; v = i * W.GOLDEN; m = 122 + 26 * ((i * 0.7549) % 1); p = ring(a, v, m); n = W.unit(p - at(a) * R); d = W.unit(ta(a) * 0.95 + n * 0.75 + 0.3 * math.sin(3 * i) * np.cross(ta(a), n)); nn = W.unit(np.cross(np.cross(d, n), d)); sd = np.cross(nn, d)
        if a > 4.40 and a < 5.02:
            continue
        w.part = "great holly"; L = 74 + 16 * math.sin(2 * i); q = p + d * 26
        w.plate(q, nn, d, (31, 9, L), leaf_)
        for s in (-1, 1):                                       # and the prickles
            for z in (-0.18, 0.24):
                w.plate(q + d * L * z + sd * s * 24, W.unit(nn + 0.3 * s * sd), W.unit(sd * s + 0.5 * d), (15, 8, 24), leaf_)
    for i in range(26):                                         # the berries, one at a time
        a = 5.15 + (math.tau - 0.88) * (i + 0.5) / 26; v = 0.5 + 1.1 * math.sin(2.4 * i) + 0.9; c = ring(a, v, 212); n = W.unit(c - at(a) * R); e1 = ta(a); e2 = np.cross(n, e1)
        for k in range(3):
            z = math.tau * k / 3 + i; solid(c + (e1 * math.cos(z) + e2 * math.sin(z)) * 38 + n * 6 * k, (e1, n, e2), (31, 31, 31), 13, (27, 17, 27), lambda e: subject, "great berries")
    for i in range(6):                                          # some of the big fir
        a = 5.55 + (math.tau - 1.6) * (i + 0.5) / 6; c0 = ring(a, 1.35 if i % 2 else 2.0, 190); ax = W.unit(c0 - at(a) * R + 0.8 * ta(a) * (1 if i % 2 else -1)); b1 = W.unit(np.cross(ax, G)); b2 = np.cross(ax, b1); w.part = "great cones"
        for j in range(7):
            rr = 48 * math.sin(math.pi * (0.16 + 0.76 * j / 6)); nn = max(5, int(rr / 6.5))
            for k in range(nn):
                z = math.tau * (k + 0.5 * (j % 2)) / nn; d = b1 * math.cos(z) + b2 * math.sin(z); w.plate(c0 + ax * (20 + 21 * j) + d * rr, W.unit(0.8 * ax - 0.6 * d), W.unit(d + 0.5 * ax), (27, 11, 34), second)
    B = at(-math.pi / 2) * (R - 6) + G * 120                    # they have asked if they can have the bow
    for s in (-1, 1):
        def loop(u, v, s=s):
            z = math.tau * u; return B + X * s * (175 * (1 - math.cos(z)) + 20) + U * (118 * math.sin(z) + 34 * (1 - math.cos(z))) + G * (v * (0.45 + 0.55 * abs(math.sin(z / 2))) + 26 * math.sin(z))
        w.part = "great bow"; T.sheet(w, loop, np.linspace(0.03, 0.97, 25), np.linspace(-92, 92, 5), lambda i, j: second if j in (0, 3) else subject, thick=11)
        tail = lambda u, v, s=s: B + X * s * (30 + 210 * u + 26 * math.sin(5 * u)) - U * (40 + 290 * u) + (X * 0.8 * s + U * 0.35) * v * (0.55 + 0.45 * u) + G * 30 * math.sin(5 * u + s)
        w.part = "great bow"; T.sheet(w, tail, np.linspace(0.08, 1, 11), np.linspace(-66, 66, 4), lambda i, j: subject, lambda i, j: i == 9 and j == 1, 11)
    solid(B + G * 14, (X, U, G), (52, 48, 66), 26, (32, 14, 32), lambda e: second, "great bow")
    a = 3.95; c = ring(a, math.pi / 2, 232) + U * 40; f = W.unit(G + 0.7 * X); up = U; xx = np.cross(up, f)       # there is a robin sitting on four eggs
    solid(c, (xx, up, f), (56, 58, 74), 40, (32, 14, 32), lambda e: subject if e[2] > 0.25 and e[1] > -0.5 else second, "great robin"); solid(c + up * 74 + f * 38, (xx, up, f), (40, 37, 42), 22, (28, 13, 28), lambda e: subject if e[2] > 0.3 and e[1] < 0.3 else second, "great robin")
    w.part = "great robin"; w.plate(c + up * 76 + f * 92, up, f, (15, 14, 30), leaf_); w.plate(c - f * 104 + up * 8, up, f, (34, 12, 74), second)
    for s in (-1, 1):
        w.plate(c + up * 92 + f * 66 + xx * s * 32, xx, up, (13, 12, 13), leaf_)
    for i in range(26):
        a = -1.1 + 5.0 * ((i * 0.7549) % 1); w.sow(ring(a, i * W.GOLDEN, 218), W.unit(ring(a, i * W.GOLDEN, 218) - at(a) * R), W.BED)
    first(w, "great robin")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-40, 20, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-760, 60, 780).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(240, 560, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(560, -520, 800).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Couldyougetthat", "membrane": "Nobodysawathing", "cytoplasm": ("Pinewood", "beads"), "sky": "Notbythehair"}
FLORA = [
    {"species": "Mistletoe", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Waxwing", "Time"), ("Owl", "Space"), ("Moth", "Mass"),
    ("Squirrel", "Charge"), ("Firefly", "Space"), ("Mouse", "Time"))]
HIVES = []
