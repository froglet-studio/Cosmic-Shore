"""An old wooden ship whose masts have started growing again, under full sail with the core for its cargo and a wood coming out of the top of it.

It has been at sea for a long time and it remembers.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "greenship"
SEED = 4157
NAME = "The Masts Have Come Out in Leaf"
DESCRIPTION = "It was a wood first. It was forty oaks and a dozen pines, and they came with men and a list. And it has been a ship ever since, it has been round the world, and it was very good at it. And then last Tuesday it rained, it was a warm sort of rain, and in the morning there was a leaf. It was on the big mast, just by the flag. And the captain said, we will say no more about it. And now there is a blackbird. There are apples. There is a branch come in through his cabin window and he has hung his coat on it. And she will not go where you point her, she keeps turning round. There is a hill she knows. And the cook has seen a squirrel, and they are eleven hundred miles from anywhere. And nobody has said it, but they have all started taking their boots off. Fly in over the side, round the light, up through the sails, and out under the lady at the front. Mind the acorns."
ORIGIN = {
    "maker": "forty oaks, a dozen pines, and one warm wet night at sea",
    "today": "a flora is made into a ship",
    "needs": "a flora that was a ship for a hundred years and has just remembered something",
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
    sheer = lambda t: -150 + 250 * abs(t) ** 2.4 + (60 if t < -0.72 else 0)
    beam = lambda t: 640 * max(0.0, 1 - abs(t) ** (2.6 if t > 0 else 4.5)) ** 0.55 + 14
    keel = lambda t: -520 + 330 * max(0, abs(t) - 0.62) ** 1.5 / 0.23
    def hull(u, v, s):                                          # it was a wood first
        t = 2 * u - 1; k, h, b = keel(t), sheer(t), beam(t); c = v ** 0.62; return P(-t * 900, k + (h - k) * v ** 1.5, s * b * math.sin(0.5 * math.pi * min(1, 0.10 + 0.90 * c)) * (0.86 + 0.14 * v))
    for s in (-1, 1):
        w.part = "great hull"; T.sheet(w, lambda u, v: hull(u, v, s), np.linspace(0.02, 0.985, 41), np.linspace(0.0, 1, 14), lambda i, j: subject if j in (9, 11) else second, skip=lambda i, j: (j == 10 and i % 5 == 2 and 6 < i < 34) or (s > 0 and 17 < i < 23 and 7 < j < 10), thick=17)
        rl = W.resample([hull(u, 1, s) + U * 30 for u in np.linspace(0.02, 0.985, 80)], 46); [setattr(w, "part", "great rail") or w.plate((a + b) / 2, U, W.unit(b - a), (40, 24, 44), subject) for a, b in zip(rl, rl[1:])]
    def crown(c, r, n, col, tag):
        for k in range(n):
            a = k * W.GOLDEN; h = 1 - 2 * (k + 0.5) / n; q = math.sqrt(1 - h * h); d = P(math.cos(a) * q, h, math.sin(a) * q); p = c + d * r * (1 + 0.13 * math.sin(3 * a + 2 * h))
            if ok(p) and np.linalg.norm(p) < 1095:
                w.part = tag; w.plate(p, W.unit(d + 0.3 * T.round_about(U, a)), T.round_about(W.unit(d), k), (r * 0.42, 12, r * 0.52), col)
    for m, (s0, top) in enumerate(((-590, 800), (590, 800))):   # and the captain said, we will say no more about it
        mt = [P(s0 + 10 * math.sin(y / 120), y, 0) for y in np.arange(-440, top, 47)]; mt = [p for p in mt if ok(p) and np.linalg.norm(p) < 1060]; w.part = "great masts"; T.stem(w, mt, lambda t: 40 - 18 * t, 9, 47, second, thick=17)
        for k, (y, L) in enumerate(((110, 350), (400, 300), (640, 210))):
            yd = P(s0, y, 0); rod_([yd - G * L, yd - G * L * 0.5 + U * 12, yd + G * L * 0.5 + U * 12, yd + G * L], 26, 24, second, "great yards", 46)
            hgt = (225, 235, 175)[k]
            w.part = "great sails"; T.sheet(w, lambda u, v: P(s0 - 44 - 95 * math.sin(math.pi * v) * math.sin(math.pi * (0.08 + 0.84 * u)), y - 34 - (hgt - 30 * math.sin(math.pi * u)) * v, L * 0.92 * (2 * u - 1) * (1 + 0.08 * v)), np.linspace(0, 1, 2 + int(L / 24)), np.linspace(0, 1, 6), lambda i, j: subject, skip=lambda i, j: (3 * i + 5 * j) % 23 == 7, thick=12)
            for s in (-1, 1):                                   # there was a leaf
                e = yd + G * s * L; q = [e, e + G * s * 40 + U * 46, e + G * s * 60 + U * 100]; q = [p for p in q if np.linalg.norm(p) < 1080]
                if len(q) > 1:
                    rod_(q, 17, 16, second, "great twigs", 34)
                crown(e + U * 78 + G * s * 24, 74 - 8 * k, 26, leaf_, "great leaves"); crown(yd + G * s * L * 0.42 + U * 58, 44, 13, leaf_, "great leaves")
        crown(P(s0, top - 30, 0), 128, 46, leaf_, "great leaves")
        for i in range(9):                                      # there are apples
            a = 2.4 * i + m; p = P(s0, top - 40, 0) + W.unit(P(math.cos(a), 0.4 * math.sin(3 * i), math.sin(a))) * 158
            if ok(p) and np.linalg.norm(p) < 1095:
                w.part = "apples"; w.plate(p, W.unit(p - P(s0, top, 0)), U, (30, 28, 30), subject)
    fw = P(-900, 90, 0); sp = [fw + P(60, -10, 0), P(-960, 190, 0), P(-1000, 300, 0)]; rod_(sp, 40, 38, second, "great bowsprit", 46); crown(P(-985, 350, 0), 58, 18, leaf_, "great leaves")
    ldy = P(-985, 20, 0); f = W.unit(P(-0.9, 0.35, 0)); up = W.unit(U - f * (U @ f)); x = np.cross(up, f); solid(ldy, (x, up, f), (38, 60, 34), 28, (28, 17, 30), subject, "great lady"); solid(ldy + up * 88, (x, up, f), (28, 32, 28), 18, (22, 14, 23), leaf_, "great lady")      # the lady at the front
    lp = P(815, 330, 0); [rod_([P(815, 130, 0), P(815, 270, 0)], 20, 20, second, "great lamp", 44)]; solid(lp, (S, U, G), (36, 46, 36), 18, (28, 15, 30), subject, "great lamp")
    for i, (s_, g_, a) in enumerate(((-300, 575, 0.2), (330, 565, -0.4), (0, -620, 3.0))):          # they have all started taking their boots off
        q = 0.62; h = P(s_, -98 + 176 * q, g_); f = W.unit(P(math.sin(a), 0, math.cos(a))); person(h, U, f, q, (((-94, 60, 10), (-100, -20, 20)), ((92, 150, 30), (120, 240, 60))), (((-28, -88, 6), (-30, -172, 0)), ((28, -88, 6), (30, -172, 0))), leaf_, True, subject, leaf_, second, f"great sailor {i}")
    for i in range(3):                                          # the sea, where she has been
        for s in (-1, 1):
            wk = [P(-930 + 60 * i + 1500 * t, -430 - 20 * i, s * (120 + 90 * i + 560 * t ** 0.7)) for t in np.linspace(0, 1, 60)]; wk = [p for p in W.resample(wk, 46) if ok(p) and np.linalg.norm(p) < 1090]
            for z, p in enumerate(wk[:-1]):
                w.part = "great wake"; q = p + U * 18 * math.sin(z * 0.9 + i); w.plate(q, W.unit(U + 0.5 * math.cos(z * 0.9 + i) * S), W.unit(wk[z + 1] - p), (36, 14, 43), leaf_)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great sailor 0", "great lady", "great lamp", "apples", "great bowsprit", "great yards", "great rail", "great masts", "great sails")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-150, 150, 1085).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-860, 330, 560).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-120, 880, 630).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-420, -330, 960).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Lightship", "membrane": "Shipanddolphins", "cytoplasm": ("Regattaday", "swell"), "sky": "Moonroad"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Haircap", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Siskin", "Space"), ("Moth", "Time"))]
HIVES = []
