"""A girl on a swing who has gone so high that she has gone right over the top. She is all the way round the core, six times, once for every part of it, on the one swing from the one bough.

Everybody always said that you could.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "swingwood"
SEED = 4547
NAME = "All the Way Over the Top"
DESCRIPTION = "There was a boy who did it. Everybody knows. He was somebody's cousin. He went higher and higher and higher and he went right over the bough, all the way round, and he came back inside out. That is what they say. That is why you are not allowed. And she has thought about it for a year and it does not make any sense, inside out, and on Saturday there was nobody in the garden. You put your legs out, and you put your legs in. You lean. The whole tree does a creak. And there is a bit at the top where it goes quiet, and the ropes go soft, and you do not weigh anything, and you have to decide. Fly in between the ropes, round the light, and go round with her, legs out, legs in. She is not inside out. She has checked. She has still got both her shoes. No, one."
ORIGIN = {
    "maker": "one girl, a plank, and a Saturday",
    "today": "a flora is holding on with everything that it has got",
    "needs": "a flora is being sick behind the tree",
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
    X = -S; f = W.unit(G + 0.30 * X + 0.16 * U); a_ = W.unit(np.cross(U, f)); a_ = a_ if a_ @ X > 0 else -a_; b_ = np.cross(f, a_); b_ = b_ if b_ @ U > 0 else -b_; at = lambda a: a_ * math.cos(a) + b_ * math.sin(a); tg = lambda a: -a_ * math.sin(a) + b_ * math.cos(a)
    for r, wd in ((444, 40), (478, 24)):                        # the one bough, where it goes round
        for z in (-92, 92):
            rod_([at(q) * r + f * z for q in np.linspace(0, math.tau, 61)], wd, 26, second, "great collar", 44)
    N = 6
    for k in range(N):                                          # legs out, legs in
        a = math.tau * k / N - math.pi / 2; d = at(a); t = tg(a); up = -d; Rr = 1010; bow = 40 * math.cos(a) 
        for z in (-112, 112):
            rod_([d * r + t * (-bow * math.sin(math.pi * (r - 490) / 520)) + f * z for r in np.linspace(500, Rr + 16, 8)], 19, 17, second, "great ropes", 50)
        w.part = "great seats"
        for j in (-1, 0, 1):
            w.plate(d * (Rr + 22) + t * 34 * j, d, f, (32, 21, 250), second)
        out = 0.5 + 0.5 * math.cos(a - 0.3); hip = d * (Rr - 40); Q = 1.62
        legs = tuple(((s * 24, -10 - 8 * (1 - out), 88), (s * 28, -10 - 78 * (1 - out) + 30 * out, 96 + 78 * out - 40 * (1 - out))) for s in (-1, 1)); arms = tuple(((s * 66, 96, 20), (s * 68, 150, 30)) for s in (-1, 1))
        person(hip, W.unit(up - t * 0.22 * (2 * out - 1)), t, Q, arms, legs, second, True, leaf_ if k % 1 == 0 else leaf_, subject, subject, "great girl")
        for j in range(3):                                      # her hair coming after her
            q = hip + up * (178 * Q) - t * (74 + 40 * j) + f * 0 - up * (6 * j * j) ; w.part = "great hair"; w.plate(q, f, t, (40 - 8 * j, 34 - 6 * j, 36), subject)
    T0 = -f * 900; tr = W.unit(U)                                # the one tree, and it does a creak
    w.part = "great bough"; T.stem(w, W.resample([T0 - U * 60, -f * 820 + U * 60, -f * 640 + U * 40, -f * 520], 36), lambda s: 100 - 34 * s, 12, 36, second, thick=13)
    w.part = "great trunk"; T.stem(w, W.resample([T0 - U * 640 + a_ * 40, T0 - U * 380, T0 - U * 60 - a_ * 20, T0 + U * 260 + a_ * 30, T0 * 0.94 + U * 560], 38), lambda s: 150 - 88 * s + 50 * max(0, 0.12 - s) / 0.12, 15, 38, second, thick=13)
    for i in range(15):                                         # the leaves of it, a long way behind
        q = i * W.GOLDEN; r = 470 * math.sqrt((i + 0.6) / 15); c = T0 * 0.86 + a_ * r * math.cos(q) + b_ * (330 + 0.62 * r * math.sin(q)); c = W.unit(c) * min(1010, max(900, np.linalg.norm(c))); n = W.unit(c)
        solid(c, (a_, b_, f), (128, 104, 100), 78, (34, 12, 34), lambda e: leaf_, "great leaves", keep=lambda e: True)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1040, d, W.BED)
    first(w, "great seats")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-40, 20, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-800, 260, 700).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 900, 560).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(560, -420, 840).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Flock", "membrane": "Stitches", "cytoplasm": ("Spore", "streams"), "sky": "Starfield"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Moth", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Butterfly", "Space"), ("Wisp", "Time"))]
HIVES = []
