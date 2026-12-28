"""A big round tree being moved, roots and all, with its roots done up in sacking as big as a house. The core is inside the sacking, and twelve people are underneath it, carrying it over their heads.

Nobody has said where to.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "treemove"
SEED = 4357
NAME = "It Is Going Next Door but One"
DESCRIPTION = "To you. To me. No, to you. It is going next door but one. It was a present. It has been in the ground at Mrs Abara\'s for ninety years and she has got a smaller house now, so they dug all round it on Thursday, and they did it up in sacks, and it came up like a tooth. There are twelve of them under there. Eleven of them are carrying and one of them has just got his hands up. And nobody can see anything but knees, so there is a lady walking in front, backwards, saying left a bit. And the tree has never been anywhere. It is having a lovely time. It can see the sea. Fly in where the sack has split, round the light, down among all the roots, and out under the bottom of it between the legs. And if you have got a minute, put a hand up. No, nearer the middle."
ORIGIN = {
    "maker": "twelve people and a lady walking backwards",
    "today": "a flora is steering",
    "needs": "a flora was asleep up there and has not noticed yet",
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
    X = -S; at = lambda a: X * math.cos(a) + G * math.sin(a); FL = -930
    sph = lambda a, e, r: (at(a) * math.cos(e) + U * math.sin(e)) * r
    rr = lambda a, e: 545 + 16 * math.sin(5 * a + 3 * e) + 12 * math.sin(3 * a - 7 * e)
    A = np.linspace(0, math.tau, 61); E = np.linspace(-1.42, 1.05, 27)
    def split(i, j):                                            # where the sack has given way
        a = (A[i] + A[i + 1]) / 2; e = (E[j] + E[j + 1]) / 2; d = abs((a - math.pi / 2 + math.pi) % math.tau - math.pi)
        b = abs((a - 4.1 + math.pi) % math.tau - math.pi)
        return d < 0.62 - 0.55 * abs(e + 0.1) + 0.07 * math.sin(9 * e + 2 * i) or b < 0.34 - 0.5 * abs(e - 0.1)
    w.part = "great sacking"; T.sheet(w, lambda a, e: sph(a, e, rr(a, e)), A, E, lambda i, j: subject, split, 11)
    for k in range(6):                                          # done up with rope
        ax = W.unit(at(math.tau * k / 6 + 0.2) * 0.85 + U * (0.45 if k % 2 else -0.45)); t0 = W.unit(np.cross(ax, U)); t1 = np.cross(ax, t0); pts = []
        for m in range(97):
            v = math.tau * m / 96; d = t0 * math.cos(v) + t1 * math.sin(v); pts.append(d * 612)
        run = []
        for p in pts:
            if p @ U < 540:
                run.append(p)
            elif len(run) > 3:
                rod_(run, 19, 17, second, "great ropes", 40); run = []
            else:
                run = []
        if len(run) > 3:
            rod_(run, 19, 17, second, "great ropes", 40)
    top = U * 470
    w.part = "great trunk"; T.stem(w, W.resample([U * 465, U * 560 + X * 8, U * 700, U * 770], 30), lambda u: 112 - 44 * u, 12, 32, second, thick=14)
    for i in range(13):                                         # what was under the ground
        v = math.tau * (i + 0.4) / 13; e0 = 1.12; pts = [sph(v, 1.35, 476)]
        for m in range(7):
            u = m / 6; e = 1.12 - (1.5 + 0.7 * math.sin(2.3 * i)) * u; pts.append(sph(v + 0.45 * math.sin(3 * u + i) * u, e, 474 + 8 * math.sin(4 * u + i)))
        T.stem(w, W.resample(pts, 30), lambda u: 23 - 13 * u, 5, 32, leaf_ if i % 3 == 0 else second, thick=9)
    for i in range(6):
        v = math.tau * (i + 0.5) / 6; d = at(v); rod_([U * 740 + d * 40, U * 830 + d * 190, U * 880 + d * 390], 26, 23, second, "great boughs", 36)
    for i in range(11):                                         # it is having a lovely time
        v = math.tau * i / 8 + 0.2; c = at(v) * (440 + 24 * math.sin(3 * i)) + U * (830 + 34 * math.sin(2 * i)) if i < 8 else at(2.1 * i) * 150 + U * 925; R = 190 if i < 8 else 178
        for k, z in enumerate(W.fibonacci(92)):
            z = np.asarray(z); p = c + (z[0] * X + 0.85 * z[1] * U + z[2] * G) * R * (1 + 0.1 * math.sin(4 * k + i)); n = W.unit(p - c)
            if 600 < np.linalg.norm(p) < 1125 and p @ U > 660 and n @ W.unit(p - U * 780) > -0.2:
                w.part = "great leaves"; w.plate(p, W.unit(n + 0.3 * T.round_about(n, 2.1 * k)), T.round_about(n, 2.1 * k + 1), (38, 11, 48), leaf_)
    w.part = "great road"; T.sheet(w, lambda u, v: X * (590 * math.sin(math.pi * u / 2)) + G * (v * math.sqrt(max(0.02, 1 - math.sin(math.pi * u / 2) ** 2)) * 560) + U * (FL - 6), np.linspace(-0.97, 0.97, 26), np.linspace(-1, 1, 15), lambda i, j: leaf_ if (i + j) % 2 else second, thick=9)
    for i in range(12):                                         # eleven of them are carrying
        a = math.tau * (i + 0.5) / 12; r = 250 if i % 2 else 400; Q = 1.12 if i % 2 else 1.30; st = 0.45 * math.sin(2.4 * i); h = at(a) * r + U * (FL + 40 + 172 * Q); up = 190
        person(h, U, W.unit(X + 0.2 * math.sin(i) * G), Q, (((-66, 120, 10), (-70, up, 6)), ((66, 120, 10), (70, up, 6))), (((-26, -84, 70 * st), (-30, -168, 40 * st)), ((26, -84, -70 * st), (30, -168, -80 * st))), leaf_, i % 2 == 0, subject, leaf_, second, "great carriers")
    Q = 1.05; h = X * 560 + G * 120 + U * (FL + 40 + 172 * Q); person(h, U, -X, Q, (((-120, 60, 10), (-190, 70, 20)), ((60, 40, 50), (30, 10, 90))), (((-26, -88, 4), (-30, -170, 0)), ((26, -88, 4), (30, -170, 0))), leaf_, True, subject, second, second, "great lady")
    for i in range(26):
        a = i * W.GOLDEN; w.sow(at(a) * 500 * math.sqrt((i * 0.7549) % 1) + U * (FL + 4), U, W.BED)
    first(w, "great lady")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-40, -60, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(720, -300, 780).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 860, 600).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-520, -760, 560).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Crowns", "membrane": "Undersoil", "cytoplasm": ("Upsidedownday", "layers"), "sky": "Castles"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Waxwing", "Time"), ("MoleCricket", "Space"), ("Badger", "Mass"),
    ("Beetle", "Charge"), ("Starling", "Space"), ("Moth", "Time"))]
HIVES = []
