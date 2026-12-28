"""A pollard willow by the river, and once in seven years it has everything off. The head is a great knuckle with the core in it. One half still has its hair, straight up and out and as long as it likes. The other half has been done.

He has gone for his dinner.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "halfhaircut"
SEED = 4931
NAME = "The Same As Last Time, Please"
DESCRIPTION = "It is every seven years, and it sits very still. There is no use asking for anything else, because he only does the one. He comes in February, when it is not looking, with a ladder and a saw, and he takes the lot off, right down to the knuckles, and everybody who goes by on the bus says oh, what a shame. It is not a shame. It is a thousand years old. The ones that nobody cuts fall over at eighty. It is hair, is what it is, and it grows a yard by August, and it gets made into baskets. But he starts on the left, and he goes round. And at half past twelve, wherever he has got to, he puts the saw down, and gets on his bicycle. So for an hour there is this. The river has seen it. There were some ducks. Fly in through the long side, it is like brushing a horse, once round the light among the knuckles, and out over the short side, which is all stubs, and very cold about the ears. It will be nice when it is done."
ORIGIN = {
    "maker": "a saw, and seven years",
    "today": "a flora is behind an ear",
    "needs": "a flora was in the long side, and has been moved",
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
    X = -S; at = lambda x, y, z=0: X * x + U * y + G * z; cut = lambda d: d @ X > 0.05 + 0.10 * math.sin(4 * (d @ G))
    tr = [at(30, -930, -40), at(10, -800, -30), at(-14, -640, -10), at(0, -500, 0)]; w.part = "great trunk"; T.stem(w, W.resample(tr, 36), lambda s: 236 - 60 * math.sin(math.pi * min(1, s * 1.15)) + 50 * s * s, 24, 36, second, thick=16)
    F = [np.asarray(q) for q in W.fibonacci(64)]; tips = []
    for i, q in enumerate(F):                                   # the knuckles
        d = W.unit(q[0] * X + q[1] * U + q[2] * G)
        if d @ U < -0.42 or (d @ G > 0.86 and abs(d @ U) < 0.4) or (d @ X < -0.88) or d @ G < -0.93:
            continue
        r = 520 + 26 * math.sin(3 * i); side = T.round_about(d, 0.7 * i); up = np.cross(d, side); solid(d * r, (side, d, up), (82, 58, 76), 62, (38, 22, 38), lambda e: second, "great knuckles"); tips.append((d, r, i))
    for i in range(44):                                         # the arms they are the ends of
        a = i * W.GOLDEN; y = -430 + 60 * math.sin(i); d = W.unit(at(math.cos(a), -0.85, math.sin(a)))
        if i % 3 == 0 and not (d @ G > 0.6):
            e = W.unit(at(math.cos(a), 0.0 + 0.4 * math.sin(i), math.sin(a))); q = [W.unit(d * (1 - s) + e * s) * (510 + 10 * s) for s in np.linspace(0, 1, 14)]; w.part = "great arms"; T.stem(w, W.resample(q, 24), lambda s: 44 - 8 * s, 8, 24, leaf_, thick=13)
    n = 0
    for d, r, i in tips:                                        # hair
        if cut(d):
            for j in range(5):
                c = d * (r + 64) + T.round_about(d, 1.257 * j + i) * 44; dd = W.unit(d + 0.35 * T.round_about(d, 1.257 * j + i)); rod_([c, c + dd * 28, c + dd * 56], 24, 24, leaf_, "stubs", 34); w.part = "cut ends"; w.plate(c + dd * 70, dd, U + 0.01 * X, (30, 11, 30), subject)
        else:
            for j in range(8):
                o = T.round_about(d, 0.785 * j + i); c = d * (r + 54) + o * 40; ln = 520 + 60 * math.sin(2.1 * j + i); q = []
                for s in np.linspace(0, 1, 20):
                    p = c + W.unit(d + 0.42 * o + 0.30 * U) * ln * s + U * 46 * math.sin(math.pi * s) * 0.6 - U * 60 * s * s
                    if np.linalg.norm(p) < 1125:
                        q.append(p)
                if len(q) > 4:
                    rod_(q, 19, 17, subject, "great hair", 54); n += 1
    for i in range(150):                                        # the bank, and the river
        a = i * W.GOLDEN; r = 210 + 690 * math.sqrt((i + 0.5) / 150); x, z = r * math.cos(a), r * math.sin(a); p = at(x, -850 + 0.00022 * r * r + 16 * math.sin(x / 90 + z / 130), z)
        if np.linalg.norm(p) < 1120 and z < 520:
            w.part = "great bank"; w.plate(p, W.unit(U + 0.1 * math.sin(i) * X), W.unit(X + math.sin(i) * G), (98, 16, 98), second)
    for j in range(5):
        q = [at(x, -800 + 0.00030 * x * x + 14 * math.sin(x / 70 + 1.4 * j), 575 + 50 * j + 20 * math.sin(x / 200)) for x in np.linspace(-820, 820, 34)]; q = [p for p in q if np.linalg.norm(p) < 1115]; rod_(q, 30, 14, leaf_, "great river", 60)
    for i in range(70):                                         # what has come off
        x, z = 300 + 470 * ((i * 0.618) % 1), -260 + 640 * ((i * 0.7549) % 1); y = -760 + 0.00022 * (x * x + z * z) + 60 * ((i * 0.5698) % 1) * math.sin(math.pi * ((i * 0.618) % 1)); b = 2.4 * i; d = W.unit(X * math.cos(b) + G * math.sin(b) + 0.12 * math.sin(i) * U); c = at(x, y, z); q = [c + d * s for s in (-110, -55, 0, 55, 110)]; q = [p for p in q if np.linalg.norm(p) < 1115]
        if len(q) == 5:
            rod_(q, 18, 16, subject, "cut hair", 54)
    foot = at(610, -690, 300); top = at(560, 250, 210); s_ = W.unit(np.cross(top - foot, X)); L = top - foot                        # his ladder
    for e in (-1, 1):
        rod_([foot + L * s + s_ * 46 * e for s in np.linspace(0, 1, 22)], 24, 24, leaf_, "great ladder", 52)
    for m in range(16):
        c = foot + L * (m + 0.6) / 16.4; rod_([c - s_ * 30, c, c + s_ * 30], 17, 17, leaf_, "great ladder", 34)
    c = at(330, -640, 560); d = W.unit(X + 0.25 * U); u_ = np.cross(G, d); g_ = 0                                                  # and the saw
    for m in range(9):
        w.part = "small saw"; w.plate(c + d * (m * 30 - 90), G, d, (62 - 4 * m, 13, 28), leaf_); w.plate(c + d * (m * 30 - 90) - u_ * (42 - 2 * m), G, W.unit(d + u_), (15, 12, 15), subject)
    rod_([c - d * 118 + u_ * 30 * math.sin(b) + d * 34 * math.cos(b) - d * 30 for b in np.linspace(0, math.tau, 11)], 17, 20, second, "small saw", 24)
    for k in range(4):                                          # there were some ducks
        c = at(-420 + 200 * k, -690 + 0.0003 * (-420 + 200 * k) ** 2, 680 + 20 * math.sin(k)); f = W.unit(-X + 0.2 * math.sin(k) * G); sd = np.cross(U, f); solid(c, (sd, U, f), (28, 24, 46), 18, (20, 11, 21), lambda e: subject, "small ducks"); solid(c + f * 40 + U * 40, (sd, U, f), (18, 19, 20), 8, (17, 10, 17), lambda e: leaf_, "small duck heads"); w.part = "small bills"; w.plate(c + f * 72 + U * 36, U, f, (18, 9, 22), second)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1130, d, W.BED)
    first(w, "small saw", "small ducks", "small duck heads", "small bills", "cut ends", "stubs")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, -20, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-760, 160, 760).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 940, 540).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(420, -420, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Highstriker", "membrane": "Alittleoffthetop", "cytoplasm": ("Halfandhalf", "clumps"), "sky": "Sayinggrace"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Kingfisher", "Time"), ("Heron", "Space"), ("Otter", "Mass"), ("Dragonfly", "Charge"), ("Goose", "Space"), ("Rootvole", "Time"))]
HIVES = []
