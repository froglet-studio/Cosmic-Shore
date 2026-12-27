"""A man has thrown a whole tree trunk in the air, and here it is all the way over, once for every bit of the way. It goes up on one side of the core, right over the top, end over end, and comes down on the other.

It is not about how far.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "cabertoss"
SEED = 5323
NAME = "It Is Not About How Far"
DESCRIPTION = "It is a tree. It is a whole larch, it is as long as a bus is, a bit longer, they have only taken the twigs off. And a man in a skirt has walked up to it and picked it up by the thin end. And it is standing on his hands. It does not want to stand on his hands. So he has a bit of a run, because that is where it is going, and he stops, and it does not stop. And everybody thinks that he is trying to throw it a long way. No. It has got to turn over. It has got to go right over and come down on the fat end and fall away from him, dead straight, like the hand of a clock, twelve o'clock is perfect. And there is a man in a hat who runs behind just to say what time it is. The rest of the trees have all come to watch. They are standing very still. Nobody wants to be next, but it does look like it would be a bit of a laugh. Fly in over his head, up along the trunk, over the top with it, and come down at twelve o'clock."
ORIGIN = {
    "maker": "a man who saw a tree and thought, I could throw that",
    "today": "a flora went over twice and got eleven twenty-five",
    "needs": "a flora is standing at the back and has not made eye contact",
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
    def crown(lumps, n, plate, dom, tag):                       # leaves on the outside only
        for i, (c, r) in enumerate(lumps):
            near = [q for k, q in enumerate(lumps) if k != i and np.linalg.norm(q[0] - c) < q[1] + r]
            for e in W.fibonacci(int(n * (r / 150) ** 2) + 6):
                e = np.asarray(e); p = c + e * r
                if ok(p) and all(np.linalg.norm(p - a) > b * 0.93 for a, b in near):
                    w.part = tag; w.plate(p, W.unit(e + 0.22 * np.array([math.sin(p[0]), math.sin(p[1]), math.sin(p[2])])), T.round_about(W.unit(e), p[0]), plate, dom)
    def folk(g, up, f, k, a, b, Q=1.0):                         # somebody, standing about
        f = W.unit(f - up * (f @ up)); sd = np.cross(up, f); solid(g + up * 58 * Q, (sd, up, f), (27 * Q, 52 * Q, 22 * Q), 24, (19 * Q, 12, 23 * Q), a, "small people"); solid(g + up * 132 * Q, (sd, up, f), (22 * Q, 23 * Q, 22 * Q), 14, (16 * Q, 11, 17 * Q), b, "small people")
        for e in (-1, 1):
            h = (70, 128, 40)[(k + (e > 0)) % 3]; rod_([g + up * 88 * Q + sd * e * 26 * Q, g + up * (66 + h * 0.2) * Q + sd * e * 52 * Q + f * 16 * Q, g + up * h * Q + sd * e * 50 * Q + f * 44 * Q], 13, 12, a, "small people", 28)
    X = -S; at = lambda x, y, z: X * x + U * y + G * z; ring = lambda v: X * math.cos(v) + G * math.sin(v)
    K = 9
    for k in range(K):                                          # here it is all the way over
        a = math.radians(196 - 212 * k / (K - 1)); c = (X * math.cos(a) + U * math.sin(a)) * 765 + G * (30 * math.sin(2 * k)); e = a + math.radians(96 - 41 * k); ax = X * math.cos(e) + U * math.sin(e); s1 = G; s2 = np.cross(ax, s1); L = 292
        for i in range(13):
            t = -1 + 2 * (i + 0.5) / 13; r = 47 - 15 * t; p = c + ax * L * t
            for m in range(8):
                v = math.tau * (m + 0.5 * (i % 2)) / 8; d = s1 * math.cos(v) + s2 * math.sin(v)
                if ok(p + d * r):
                    w.part = "great trunk"; w.plate(p + d * r, d, ax, (math.tau * r / 8 * 0.88, 12, 42), leaf_ if i in (0, 12) else subject)
        for s in (-1, 1):
            w.part = "great ends"; w.plate(c + ax * L * s * 1.02, ax, s1, (60 - 16 * s, 11, 60 - 16 * s), leaf_)
        for i in range(3):                                      # they have only taken the twigs off
            v = 2.1 * i + k; d = s1 * math.cos(v) + s2 * math.sin(v); w.part = "small knots"; q = c + ax * L * (-0.5 + 0.5 * i); w.plate(q + d * 58, W.unit(ax), d, (15, 14, 26), leaf_)
    gy = -640
    M = 60
    for m in range(M):                                          # twelve o'clock is perfect
        v = math.tau * m / M
        for r in (700, 752):
            p = ring(v) * r + U * gy; w.part = "great clock"; w.plate(p, U, np.cross(U, ring(v)), (44, 11, math.tau * r / M * 0.88), second)
        if m % 5 == 0:
            for j in range(3 if m % 15 == 0 else 2):
                w.part = "great hours"; w.plate(ring(v) * (640 - 46 * j) + U * (gy + 8), U, ring(v), (44 if m % 15 == 0 else 26, 15, 40), subject)
    for i in range(150):
        t = i * W.GOLDEN; r = 90 + 590 * math.sqrt((i + 0.5) / 150); p = ring(t) * r + U * (gy - 26)
        w.part = "great grass"; w.plate(p, W.unit(U + 0.1 * math.sin(i) * X), T.round_about(U, t), (50, 11, 58), leaf_)
    man = at(-600, gy + 150, 250); person(man, U, at(0.8, 0.0, 0.7), 1.35, (((-96, 150, 40), (-60, 216, 84)), ((96, 150, 40), (60, 216, 84))), (((-34, -46, 30), (-34, -104, 6)), ((36, -50, -22), (40, -104, -52))), leaf_, True, second, subject, leaf_, "small thrower", 0)
    f = W.unit(at(0.8, 0, 0.7)); sd = np.cross(U, f)
    for i in range(14):                                         # a man in a skirt
        v = math.tau * i / 14; d = sd * math.cos(v) + f * math.sin(v)
        for j in range(2):
            w.part = "small skirt"; w.plate(man + d * (62 + 18 * j) + U * (-14 - 44 * j), W.unit(d + 0.4 * U), W.unit(-U + 0.4 * d), (31, 11, 42), subject if (i + j) % 2 else second)
    folk(at(-330, gy + 10, 560), U, at(1, 0, 0), 1, second, leaf_, 1.05); folk(at(420, gy + 10, 480), U, at(-1, 0, 0), 0, leaf_, second, 1.0); folk(at(520, gy + 10, 400), U, at(-1, 0, 0), 2, second, leaf_, 1.0)
    for i in range(21):                                         # they are standing very still
        v = math.radians(188 + 164 * i / 20); r = 850 + 26 * (i % 2); b = ring(v) * r + U * (gy + 12); H = min(560 + 60 * math.sin(2.1 * i), math.sqrt(1088 ** 2 - r * r) - gy - 12); w.part = "great larches"
        rod_([b, b + U * H * 0.3], 26, 24, second, "great larch trunks", 44)
        for m in range(9):
            q = 92 * (1.04 - m / 9.5); c = b + U * H * (0.20 + 0.78 * m / 9)
            for j in range(5):
                u = math.tau * (j + 0.5 * (m % 2)) / 5 + i; o = ring(u); p = c + o * q * 0.58
                if ok(p):
                    w.part = "great larches"; w.plate(p, W.unit(U * 0.7 + o * 0.7), W.unit(o * 0.76 - U * 0.64), (math.tau * q / 5 * 0.62, 10, q * 0.84), second)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "small thrower", "small skirt", "small people", "small knots")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(0, 60, 1095).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-560, 180, 920).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(160, 960, 500).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(420, -330, 960).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Circuscannon", "membrane": "Baobab", "cytoplasm": ("Needles", "even"), "sky": "Afterglow"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Foxglove", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Space"), ("Corgi", "Time"), ("Stag", "Mass"), ("Bee", "Charge"), ("Grasshopper", "Time"), ("Owl", "Space"))]
HIVES = []
