"""A row of trees that one man has grown into shapes. The biggest is six trees planted in a ring and trained in and out of each other, all the way up, until they are one basket, with the core in it. Round it are a ladder, a corkscrew, a needle and thread and a pair of hearts, and they are all alive.

He says that he talks to them.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "basketwood"
SEED = 5099
NAME = "He Says That He Just Talks to Them"
DESCRIPTION = "He grew beans, that was his work. He had seen two branches in a hedge that had rubbed together and turned into one, and he went home and he could not leave it alone. So he planted six little trees in a ring, no thicker than your finger, and he bent them, and he tied them where they crossed, and he waited. You do have to wait. It was about four years until they stopped being six trees, and about ten until you could not get your hand in. And then he did a ladder. And then he did one like a corkscrew, and a needle with its thread in it, and he put a sign up on the road and charged people twelve cents. They all asked the same thing, they would stand there with their mouths open and say, but how do you get them to do that? And he never told anybody. There was a fence round it when he was working. He told the children, though, if they asked him nicely. He said, I just talk to them. Fly in through any of the holes, they were all left there on purpose, once round the light, up inside, and out through the top where it goes back to being trees. Talk to it. You never know."
ORIGIN = {
    "maker": "a hedge, where two branches had rubbed together",
    "today": "a flora is being tied to a stick, very gently",
    "needs": "a flora has been told what it is going to be, and is thinking about it",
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
    X = -S; at = lambda x, y, z=0: X * x + U * y + G * z
    def land(x, z):
        return -560 - 0.00016 * (x * x + z * z) + 12 * math.sin(x / 150 + z / 210)
    for i in range(24):
        for j in range(24):
            x, z = -1000 + 87 * (i + 0.5 * (j % 2)), -1000 + 87 * j; p = at(x, land(x, z), z); r = np.linalg.norm(p)
            if 560 < r < 1115 and (i * 3 + j * 5) % 11:
                w.part = "great lawn"; w.plate(p, W.unit(U + 0.05 * math.sin(i + j) * X), G if (i + j) % 2 else X, (74, 13, 74), second)
    def body(v):                                                # the round of the basket, from the ground to the top
        return 330 + 215 * math.sin(math.pi * min(1, v * 0.96 + 0.05)) ** 0.8
    low, top = -548, 560
    def on(a, v, lift=0):
        y = low + (top - low) * v; r = body(v) + lift; r = max(r, math.sqrt(max(0, 492 ** 2 - y * y))); return at(r * math.cos(a), y, r * math.sin(a))
    n = 8
    for k in range(n):                                          # trained in and out of each other
        for e in (-1, 1):
            a0 = math.tau * (k + 0.25) / n; q = [on(a0 + e * 1.62 * v + e * 0.05 * math.sin(9 * v), v, 15 * e * math.cos(math.pi * v * 1.62 / (math.pi / n) )) for v in np.linspace(0.0, 1, 60)]; w.part = "great basket"; T.stem(w, W.resample(q, 30), lambda s: 34 - 12 * s, 7, 30, subject, thick=12)
        for v in np.linspace(0.06, 0.94, 11):                   # and tied where they cross
            if (int(v * 100) + k) % 3 == 0:
                p = on(math.tau * (k + 0.25) / n, v, 52); w.part = "small ties"; w.plate(p, W.unit(p - U * (p @ U)), U, (34, 13, 20), leaf_)
    for k in range(n):                                          # where it goes back to being trees
        a = math.tau * (k + 0.5) / n; o = X * math.cos(a) + G * math.sin(a); q = [on(a, 1.0), at(0, 640) + o * 345, at(0, 730) + o * 400, at(0, 810 + 30 * math.sin(2 * k)) + o * 470]; w.part = "great tops"; T.stem(w, W.resample(q, 30), lambda s: 28 - 14 * s, 6, 30, subject, thick=12)
        for c, R in ((q[-1] + U * 40, 112), (q[2] + o * 70 + U * 20, 80)):
            for j in range(26):
                d = np.asarray(W.fibonacci(26)[j]); d = W.unit(X * d[0] + U * d[1] + G * d[2]); p = c + d * R - U * (d @ U) * R * 0.3
                if 470 < np.linalg.norm(p) < 1120:
                    w.part = "great leaves"; w.plate(p, W.unit(d + 0.4 * U), T.round_about(d, 2.1 * j + k), (46, 14, 52), leaf_)
    def crown(c, R, m=22):
        for j in range(m):
            d = np.asarray(W.fibonacci(m)[j]); d = W.unit(X * d[0] + U * d[1] + G * d[2]); p = c + d * R - U * (d @ U) * R * 0.25
            if 470 < np.linalg.norm(p) < 1120:
                w.part = "great leaves"; w.plate(p, W.unit(d + 0.4 * U), T.round_about(d, 2.1 * j), (42, 13, 46), leaf_)
    def grow(q, r0, r1, part):
        q = [p for p in q if np.linalg.norm(p) < 1118]; w.part = part; T.stem(w, W.resample(q, 27), lambda s: r0 + (r1 - r0) * s, 6, 27, second, thick=13)
    def spot(a, R):
        o = X * math.cos(a) + G * math.sin(a); return at(R * math.cos(a), land(R * math.cos(a), R * math.sin(a)), R * math.sin(a)), np.cross(U, o), o
    g, s_, o = spot(0.05, 800)                                  # a ladder
    for e in (-1, 1):
        grow([g + s_ * e * 74, g + s_ * e * 74 + U * 260, g + s_ * e * 60 + U * 470], 24, 17, "great ladder")
    for m in range(6):
        rod_([g - s_ * 66 + U * (70 + 66 * m), g + U * (80 + 66 * m), g + s_ * 66 + U * (70 + 66 * m)], 22, 20, second, "great ladder", 34)
    crown(g + U * 545, 100)
    g, s_, o = spot(math.pi - 0.05, 800)                        # one like a corkscrew
    for e in (0, math.pi):
        grow([g + (s_ * math.cos(e + 9.4 * v) + o * math.sin(e + 9.4 * v)) * 74 + U * 480 * v for v in np.linspace(0, 1, 40)], 24, 17, "great corkscrew")
    crown(g + U * 550, 104)
    g, s_, o = spot(1.02, 880)                                  # a needle and thread
    grow([g, g + U * 130, g + U * 170 - s_ * 50, g + U * 260 - s_ * 62, g + U * 340 - s_ * 40, g + U * 380], 22, 15, "great needle"); grow([g + U * 140 + s_ * 8, g + U * 180 + s_ * 50, g + U * 260 + s_ * 62, g + U * 340 + s_ * 40, g + U * 384 + s_ * 6], 17, 14, "great needle"); rod_([g - s_ * 150 + U * 6 + o * 40, g - s_ * 110 + U * 170 + o * 40, g - s_ * 20 + U * 254 + o * 6, g + s_ * 60 + U * 236 - o * 40, g + s_ * 150 + U * 120 - o * 40, g + s_ * 190 + U * 6 - o * 30], 17, 15, leaf_, "great thread", 28); crown(g + U * 440, 74, 18)
    g, s_, o = spot(math.pi - 1.02, 880)                        # two hearts, one on the other
    for lift, z in ((30, 1.0), (225, 0.82)):
        for e in (-1, 1):
            grow([g + U * lift + s_ * e * 6, g + U * (lift + 90 * z) + s_ * e * 74 * z, g + U * (lift + 160 * z) + s_ * e * 82 * z, g + U * (lift + 192 * z) + s_ * e * 44 * z, g + U * (lift + 165 * z) + s_ * e * 7], 19, 15, "great hearts")
    crown(g + U * 465, 74, 18)
    c = at(-170, land(-170, 800) + 104, 800); f = W.unit(-G + 0.2 * X); sd = np.cross(U, f); solid(c, (sd, U, f), (30, 50, 25), 24, (20, 12, 22), lambda e: leaf_, "small man"); h = c + U * 80; solid(h, (sd, U, f), (24, 26, 25), 16, (17, 11, 18), lambda e: subject, "small man"); w.part = "small hat"; w.plate(h + U * 25, U, sd, (82, 11, 82), leaf_); w.plate(h + U * 42, U, sd, (42, 22, 42), leaf_)
    for e in (-1, 1):
        rod_([c - U * 42 + sd * e * 13, c - U * 100 + sd * e * 15], 20, 20, leaf_, "small man", 36)
        rod_([c + U * 24 + sd * e * 30, c + U * 34 + sd * e * 62 + f * 20, c + U * (92 if e > 0 else 20) + sd * e * 66 + f * 52], 14, 14, leaf_, "small man", 30)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1130, d, W.BED)
    first(w, "small man", "small hat", "small ties")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(30, -60, 1115).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-480, 60, 980).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(560, 330, 860).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(120, -300, 1070).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Bonsai", "membrane": "Workbasket", "cytoplasm": ("Barrowload", "twine"), "sky": "Slowlyatfirst"}
FLORA = [
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Wisteria", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Siskin", "Space"), ("Hedgehog", "Mass"), ("Bee", "Charge"), ("Swallow", "Space"), ("Owl", "Time"))]
HIVES = []
