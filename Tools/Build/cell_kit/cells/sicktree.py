"""A great old tree that is not very well. There is a hollow in its chest with the core in it, and it has a bandage on, and one bough in a sling, and a thermometer in its mouth. The tree surgeon has come, and has got his ladder up, and is having a listen.

It has told him that it is only a cough.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "sicktree"
SEED = 4657
NAME = "Say Ninety Nine"
DESCRIPTION = "It went a bit yellow in October, and everybody said that is just October. And it had a drip. And it creaked, but it has always creaked. It said that it was fine. It said there are trees a lot worse off. And then on Tuesday a bough went, just went, nobody was near it, and somebody rang the man. So he has come, and he has wiped his feet, and he has warmed the end of it on his sleeve, he does not have to do that. Deep breath, he said. And all of the birds went up a bit and came down a bit. And again. He has got his head on one side. He is not writing anything down. Well, he says, there is somebody living in there. Fly in at the hollow, round the light, up the inside past the ribs of it, and out along the good arm, and mind the thermometer. It wants plenty of water. It wants to keep off its feet."
ORIGIN = {
    "maker": "a tree that does not like to make a fuss",
    "today": "a flora is what it has got, there is a lot of it about",
    "needs": "a flora is sitting with it, and has brought grapes",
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
    X = -S; at = lambda a: X * math.cos(a) + G * math.sin(a); PF = math.pi / 2
    tr = lambda y: 505 + 60 * max(0, (y - 380) / 300) + 330 * max(0, (-y - 430) / 420) ** 2 if y < 700 else 565
    rr = lambda q, y: (tr(y) if y > -860 else 830) * (1 + 0.030 * math.cos(11 * q + 0.004 * y)) + (0 if y < 300 else -0.0009 * (y - 300) ** 2)
    ys = np.linspace(-800, 800, 41); qs = np.linspace(0, math.tau, 67)
    def hole(q, y):
        d = abs((q - PF + math.pi) % math.tau - math.pi); return (d / 0.80) ** 2 + ((y + 10) / 390) ** 2 < 1      # a hollow in its chest
    w.part = "great bark"; T.sheet(w, lambda q, y: at(q) * rr(q, y) + U * y, qs, ys, second, skip=lambda i, j: hole((qs[i] + qs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2) or (j % 7 == 3 and i % 5 == 1) or (i % 6 == 4 and j % 9 < 4), thick=7)
    lip = [at(PF + 0.84 * math.cos(v)) * (rr(PF, 0) + 34) + U * (-10 + 415 * math.sin(v)) for v in np.linspace(0, math.tau, 57)]; rod_(lip, 46, 40, second, "great lip", 44)
    BY = lambda q: 500 + 90 * math.sin(q - PF + 0.5)            # it has a bandage on
    for k in range(3):
        rod_([at(q) * (rr(q, -470) + 58 + 9 * k) + U * (-440 - 70 * k + 60 * math.sin(q - PF + 0.4) + 14 * math.sin(2 * q + k)) for q in np.linspace(0, math.tau, 91)], 62, 24, subject, "great bandage", 46)
    F9 = lambda x, y, z=0: at(PF - x / 560) * (rr(PF, y) + 26 + z) + U * y
    for s in (-1, 1):                                           # only a cough
        ec = (s * 210, 610); n = at(PF - ec[0] / 560); t = np.cross(U, n)
        for r, m, tm in ((0, 1, second), (22, 7, second), (46, 13, leaf_), (68, 18, leaf_)):
            for j in range(m):
                v = math.tau * j / m; w.part = "great eyes"; w.plate(F9(ec[0], ec[1], 26) + (t * math.cos(v) + U * math.sin(v)) * r, n, t * -math.sin(v) + U * math.cos(v), (20, 15, 21), tm)
        rod_([F9(ec[0] + s * x, ec[1] + 104 - 0.16 * (x + 90) , 60) for x in np.linspace(-100, 100, 7)], 42, 26, subject, "great brows", 34)
        rod_([F9(ec[0] + x, ec[1] - 96 - 16 * (1 - (x / 80) ** 2), 26) for x in np.linspace(-80, 80, 6)], 18, 18, subject, "great bags", 32)
    rod_([F9(x, 470 - 0.0016 * x * x + 0, 34) for x in np.linspace(-170, 170, 12)], 34, 30, subject, "great mouth", 32)
    m0 = F9(60, 466, 40); md = W.unit(0.55 * G + X + 0.30 * U); rod_([m0 + md * v for v in range(20, 290, 38)], 30, 30, leaf_, "great thermometer", 38); solid(m0 + md * 306, (np.cross(md, U), np.cross(md, np.cross(md, U)), md), (30, 30, 34), 14, (24, 13, 24), lambda e: subject, "great thermometer")
    ns = F9(0, 556, 30); solid(ns, (X, U, G), (46, 58, 50), 22, (28, 14, 28), lambda e: second, "great nose")
    arms = [([at(0.10) * 520 + U * 640, at(0.05) * 700 + U * 700, at(0.0) * 860 + U * 640, at(0.0) * 900 + U * 470], 60), ([at(2.95) * 520 + U * 640, at(3.0) * 700 + U * 640, at(3.0) * 800 + U * 440, at(2.7) * 850 + U * 240, at(2.3) * 800 + U * 180], 62), ([at(-0.9) * 420 + U * 800, at(-0.9) * 560 + U * 950], 50), ([at(-2.2) * 420 + U * 800, at(-2.2) * 560 + U * 950], 50), ([at(4.7) * 300 + U * 820, at(4.7) * 420 + U * 1010], 46), ([at(1.1) * 380 + U * 790, at(1.1) * 430 + U * 980], 40), ([at(2.1) * 380 + U * 790, at(2.1) * 430 + U * 990], 40)]
    tips = []
    for pts, r0 in arms:
        w.part = "great arms"; T.stem(w, W.resample(pts, 28), lambda v: r0 - 0.55 * r0 * v, 9, 28, second, thick=8); tips.append((pts[-1], W.unit(pts[-1] - pts[-2])))
    sl = arms[1][0]                                             # one bough in a sling
    for k in range(9):
        v = k / 8; p = sl[2] * (1 - v) ** 2 + 2 * v * (1 - v) * sl[3] + v * v * sl[4]; 
        rod_([p + U * 84 + W.unit(p - U * (p @ U)) * 46, p - U * 78 + W.unit(p - U * (p @ U)) * 52, p - U * 104, p - U * 78 - W.unit(p - U * (p @ U)) * 52], 48, 24, subject, "great sling", 40)
    rod_([sl[3] + U * 100, at(2.75) * 740 + U * 560, at(2.6) * 640 + U * 790], 34, 14, subject, "great sling", 42)
    for i in range(420):                                        # a bit yellow in October
        c, g = tips[(0, 2, 3, 4, 5, 6, 0)[i % 7]]; d0 = np.asarray(W.fibonacci(420)[i]); d = W.unit(d0[0] * X + d0[1] * U + d0[2] * G); p = c + d * (90 + 150 * ((i * 0.7549) % 1)) - U * 40
        if np.linalg.norm(p) > 1120:
            continue
        x = W.unit(np.cross(d, U + 0.3 * X)); w.part = "great leaves"; w.plate(p, W.unit(d + 0.5 * np.cross(d, x)), x, (58, 22, 64), leaf_)
    LQ = PF + 1.02; base = at(LQ) * 1000 - U * 560; topl = at(LQ) * 640 + U * 120; sd = np.cross(U, at(LQ))      # the tree surgeon has got his ladder up
    for s in (-1, 1):
        rod_([base + sd * s * 58 + (topl - base) * v for v in np.linspace(0, 1, 18)], 28, 28, leaf_, "great ladder", 44)
    for k in range(13):
        c = base + (topl - base) * (k + 0.6) / 13.4; w.part = "great ladder"; w.plate(c, W.unit(topl - base), sd, (22, 22, 84), leaf_)
    Q = 1.0; ft = base + (topl - base) * 0.50 + at(LQ) * 74 + U * 30; hp = ft + U * 176 * Q; at9 = person(hp, W.unit(U - 0.12 * at(LQ)), W.unit(-at(LQ) - 0.5 * sd), Q, (((-66, 100, 60), (-40, 120, 130)), ((70, 110, 60), (60, 150, 130))), (((-26, -88, 14), (-28, -165, 0)), ((26, -78, 34), (30, -120, 10))), subject, False, leaf_, subject, second, "great surgeon")
    hd = hp + U * 200; e_ = at(PF + 0.93) * 660 + U * 60; rod_([hd - U * 60 + G * 60, hd - U * 120 + G * 120, hp + G * 170 - U * 30, e_ + G * 90 - U * 60, e_], 15, 15, subject, "great listener", 34); w.part = "great listener"; w.plate(e_ - at(PF + 0.93) * 10, at(PF + 0.93), U, (56, 16, 56), subject)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1130, d, W.BED)
    first(w, "great eyes", "great mouth", "great listener")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, 120, 1090).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-700, 240, 820).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 900, 620).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(560, -420, 860).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Bronchi", "membrane": "Steam", "cytoplasm": ("Drop", "even"), "sky": "Sincethursday"}
FLORA = [
    {"species": "MossBeard", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "PixieCup", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Koala", "Time"), ("Moth", "Space"), ("Longhorn", "Mass"),
    ("Lacewing", "Charge"), ("Weevil", "Space"), ("Mantispa", "Time"))]
HIVES = []
