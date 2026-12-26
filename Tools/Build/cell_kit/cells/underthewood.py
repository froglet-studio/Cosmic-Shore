"""A round slab of woodland seen edge on, with the core in the hole through the middle of it. Above it stand the trees. Below it every root is joined to every other root by threads, and all of the threads come in and wind down round the core.

The quiet half is on top.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "underthewood"
SEED = 4343
NAME = "They Have Been Talking About You"
DESCRIPTION = "It looks very quiet from up here. They are just standing there. They have been just standing there for two hundred years, not saying anything, and you walk about between them with your sandwiches and you think, what a lovely peaceful place. Now get down. Get right down, and go under the edge, and look. That is what they are like. Every single one of them is on the line. The big one is telling the little one to stand up straight. The one that fell over is still getting sugar from the one next door. The birches have got something going with the firs and everybody knows. And it all goes through the middle, and the middle does not repeat things. The middle only says, oh, really. And there was something about sandwiches. Fly in on the edge of it, with the wood above you and the talk below you, round the light the way that the threads go, and up through the hole, and stand very still. They know which one you are."
ORIGIN = {
    "maker": "somebody with one ear on the grass",
    "today": "a flora says that it said nothing",
    "needs": "a flora that has been on the line since breakfast",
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
    X = -S; at = lambda a: X * math.cos(a) + G * math.sin(a); gy = lambda r, a: 14 * math.sin(3 * a + r / 120) + 9 * math.sin(5 * a - r / 90)
    rim = lambda a: 896 + 26 * math.sin(5 * a) + 15 * math.sin(11 * a + 1)
    w.part = "great turf"; T.sheet(w, lambda u, v: at(u) * (452 + (rim(u) - 452) * v) + U * (24 + gy(452 + 354 * v, u) - 26 * v ** 6), np.linspace(0, math.tau, 105), np.linspace(0, 1, 10), leaf_, thick=7)
    w.part = "great soil"; T.sheet(w, lambda u, v: at(u) * (456 + (rim(u) - 470) * v) + U * (-20 + gy(452 + 354 * v, u) - 16 * math.sin(math.pi * v)), np.linspace(0, math.tau, 85), np.linspace(0, 1, 7), second, thick=8)
    NT = 13; tips = []
    for i in range(NT):                                         # they are just standing there
        a = math.tau * (i + 0.5) / NT + 0.10 * math.sin(4 * i); r = (610, 800, 700)[i % 3] + 14 * math.sin(3 * i); b = at(a) * r + U * (30 + gy(r, a)); H = 500 + 110 * ((i * 0.7549) % 1); o = at(a)
        if i % 3 == 1:
            pine(b, U, X, H * 0.92, 172, i, leaf_, second)
        else:
            lean = W.unit(U + 0.10 * o * math.sin(2 * i)); tp = b + lean * H * 0.62; w.part = "great trunks"; T.stem(w, W.resample([b, b + lean * H * 0.3 + o * 8, tp], 32), lambda u: 33 - 13 * u, 6, 32, second, thick=11); c = b + lean * H * 0.84
            for k in range(4):
                v = 1.57 * k + i; d = X * math.cos(v) + G * math.sin(v); rod_([b + lean * H * (0.40 + 0.05 * k), tp + d * 54 - U * 10], 14, 13, second, "boughs", 32)
            for k, e in enumerate(W.fibonacci(104)):
                e = np.asarray(e); p = c + (e[0] * X + 0.80 * e[1] * U + e[2] * G) * 142 * (1 + 0.10 * math.sin(4 * k + i)); n = W.unit(p - c); w.part = "leaves"; w.plate(p, W.unit(n + 0.30 * T.round_about(n, 2.1 * k)), T.round_about(n, 2.1 * k + 1), (33, 9, 40), leaf_)
        for k in range(5):                                      # and this is what holds them up
            v = math.tau * k / 5 + i; d = X * math.cos(v) + G * math.sin(v); L = 108 + 30 * math.sin(3 * k + i); p0 = at(a) * r - U * 48; p1 = p0 + d * L * 0.55 - U * 84; p2 = p0 + d * L - U * (200 + 50 * math.sin(2 * k + i)); w.part = "great roots"; T.stem(w, W.resample([p0 + d * 14, p1, p2], 28), lambda u: 17 - 9 * u, 4, 28, second, thick=9); tips.append((a, p2))
    def talk(pts, wd, tag):
        q = [np.asarray(p) for p in W.resample(pts, 9)]; rod_(q, wd, wd - 1, subject, tag, 34)
    n = len(tips)
    for i, (a, p) in enumerate(tips):                           # every single one of them is on the line
        for m in ((i + 5) % n, (i + 7) % n):
            q = tips[m][1]; mid = (p + q) / 2; rr = max(540.0, np.linalg.norm(mid - U * (mid @ U))); mid = W.unit(mid - U * (mid @ U)) * rr + U * (mid @ U - 60 - 95 * ((i + m) % 4) - 24 * math.sin(2.3 * i + m)); talk([p, (p + mid) / 2 - U * (30 + 30 * ((i + m) % 4)), mid, (q + mid) / 2 - U * (30 + 30 * ((i + m) % 4)), q], 11, "threads"); w.part = "words"; w.plate(mid - U * 20, U, X, (27, 24, 27), leaf_)
    for i in range(26):                                         # and it all goes through the middle
        a, p = tips[(i * 5) % n]; run = [p, p * 0.90 - U * 60]
        for k in range(12):
            u = k / 11; el = -0.42 - 0.92 * u; aa = a + 1.15 * u; run.append((at(aa) * math.cos(el) + U * math.sin(el)) * (468 - 16 * u))
        talk(run, 14, "great threads")
        for k in (3, 7):
            q = run[2 + k]; w.part = "words"; w.plate(q * 1.075, W.unit(q), T.round_about(W.unit(q), i), (27, 22, 27), leaf_)
    for i in range(24):                                         # what comes up to have a look
        a = i * W.GOLDEN; r = 490 + 350 * ((i * 0.7549) % 1); b = at(a) * r + U * (32 + gy(r, a)); k = 1 + 0.6 * ((i * 0.5698) % 1)
        w.part = "mushrooms"; w.plate(b + U * 24 * k, X, U, (16, 15, 42 * k), leaf_)
        for m in range(6):
            v = math.tau * m / 6; d = X * math.cos(v) + G * math.sin(v); w.plate(b + U * 48 * k + d * 17 * k, W.unit(U + 0.7 * d), d, (21 * k, 11, 25 * k), subject)
    Q = 1.05; a = 1.22; r = 830; h = at(a) * r + U * (34 + gy(r, a) + 176 * Q); f = W.unit(-at(a)); person(h, U, f, Q, (((-80, 60, 30), (-46, 104, 26)), ((74, -10, 20), (84, -70, 34))), (((-26, -88, 4), (-30, -172, 0)), ((26, -88, 4), (30, -172, 0))), leaf_, False, subject, second, second, "great listener")
    for i in range(26):
        a = i * W.GOLDEN; r = 480 + 360 * ((i * 0.5698) % 1); w.sow(at(a) * r + U * (40 + gy(r, a)), U, W.BED)
    first(w, "mushrooms")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-40, -30, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(700, -300, 800).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 860, 600).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-420, -800, 560).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Chromatin", "membrane": "Stitches", "cytoplasm": ("Spore", "streams"), "sky": "Starfield"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "NestFern", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Moth", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Weta", "Space"), ("Wisp", "Time"))]
HIVES = []
