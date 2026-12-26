"""A tree that came in a box, on the carpet, before anybody has put it together. All of the bits are hanging in the air where they go, with the pegs between them, and the core is in the middle of it holding the instructions up.

There is one screw left over.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "flatpacktree"
SEED = 4751
NAME = "There Is One Left Over"
DESCRIPTION = "It says two people. It has got a picture of two people, and they are smiling, and it has got a picture of one person, and there is a line through him. Well. There is just the one of him. He has laid everything out. He has got eleven of A, and he has got a bag of B, and he has found C, he was kneeling on it. That is the bottom, that goes in the ground. You do not need glue. And that slides on to that, and that goes in there, and you turn it a quarter, and then you have to turn it all back because it is upside down. He has been asked not to do the leaves until the end. He has done some of the leaves. It is going to be an oak. It might be a wardrobe. Fly in between the boughs, along a dotted line, round the light, down the hole for the long bolt, and out past the key. Then have a look on the carpet. There. By the skirting board. That was important, that one."
ORIGIN = {
    "maker": "a box with a tree in it and a picture of two people smiling",
    "today": "a flora is part number F and nobody has opened that bag",
    "needs": "a flora has read the instructions, and has said nothing",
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
    def frame(d):
        g = W.unit(np.cross(d, G + 0.17 * U)); return g, np.cross(d, g)
    def cap(c, d, r, tag, dom):                                 # a sawn end, with the hole in it
        g, h = frame(d); w.part = tag
        for rr in np.arange(26, r, 27):
            n = max(5, int(math.tau * rr / 28))
            for j in range(n):
                a = math.tau * j / n; w.plate(c + (g * math.cos(a) + h * math.sin(a)) * rr, d, g * math.cos(a) + h * math.sin(a), (25, 9, 24), dom)
    def log(p, q, r0, r1, n=11):
        d = W.unit(q - p); w.part = "great wood"; T.stem(w, W.resample([p, (p + q) / 2, q], 28), lambda s: r0 + (r1 - r0) * s, n, 28, second, thick=8); cap(p - d * 2, d, r0 - 8, "great ends", leaf_); cap(q + d * 2, d, r1 - 8, "great ends", leaf_)
    def peg(p, q, off):                                         # with the pegs between them
        d = W.unit(q - p); g, h = frame(d); L = np.linalg.norm(q - p)
        for a in range(3):
            o = (g * math.cos(2.094 * a) + h * math.sin(2.094 * a)) * off; rod_([p + o + d * L * v for v in (0.18, 0.5, 0.82)], 30, 30, subject, "great pegs", 30)
    log(at(0, -700), at(0, -470), 176, 158, 19); peg(at(0, -800), at(0, -704), 90)       # the trunk, in bits
    w.part = "great wood"; T.stem(w, W.resample([at(0, -920), at(0, -860), at(0, -804)], 26), lambda s: 214 - 34 * s, 21, 26, second, thick=8); cap(at(0, -800), U, 172, "great ends", leaf_)
    for k in range(8):
        a = math.tau * k / 8; o = X * math.cos(a) + G * math.sin(a); peg(at(0, -900) + o * 222, at(0, -906) + o * 290, 16); rod_([at(0, -906) + o * 300, at(0, -950) + o * 390, at(0, -958) + o * 480, at(0, -930) + o * 560], 60 - 0 * k, 46, second, "great roots", 42)
    log(at(0, 470), at(0, 640), 140, 126, 17); peg(at(0, 644), at(0, 716), 66); log(at(0, 720), at(0, 850), 112, 96, 15); peg(at(0, 854), at(0, 916), 44); log(at(0, 920), at(0, 1010), 74, 60, 11)
    DS = [(q + 0.35 * r, (-0.10, 0.34, 0.66)[r] + 0.10 * math.sin(2 * q)) for r, n in ((0, 9), (1, 8), (2, 6)) for q in np.arange(n) * math.tau / n]
    for m, (q, y) in enumerate(DS):                             # all of the bits are where they go
        d = W.unit((X * math.cos(q) + G * math.sin(q)) * math.cos(y) + U * math.sin(y)); 
        if d @ W.unit(0.03 * X + 0.05 * U + G) > 0.955:
            continue
        g, h = frame(d); z = W.unit(U - d * (d @ U)); s_ = np.cross(d, z); r = 46 - 8 * (m % 3)
        log(d * 470, d * 610, r + 10, r, 9); peg(d * 614, d * 676, 20); log(d * 680, d * 800, r - 2, r - 10, 8); peg(d * 804, d * 862, 14)
        c = d * 868; fk = [W.unit(d + 0.62 * k * s_ + 0.12 * z) for k in (-1, 0, 1)]
        for k, dd in enumerate(fk):                             # he has done some of the leaves
            rod_([c + dd * v for v in (0, 40, 84, 126)], 24, 22, second, "great twigs", 40)
            rod_([c + dd * v for v in (146, 172)], 13, 13, subject, "great pegs", 26) if k == 1 else None
            if (m + k) % 4 == 3:
                continue
            b = c + dd * 178; n_ = W.unit(np.cross(dd, np.cross(z, dd)))
            for v in range(3):
                p = b + dd * 30 * v
                if np.linalg.norm(p + dd * 20) < 1160:
                    w.part = "great leaves"; w.plate(p, n_, dd, ((56, 92, 54)[v], 14, 29), leaf_)
        rod_([d * v for v in (426, 446)], 14, 14, subject, "great pegs", 18)
    kp = at(560, -470, 560); ka = W.unit(X * 0.62 + U * 0.78 - 0.1 * G); kb = W.unit(np.cross(ka, G)); kb = kb if kb @ X < 0 else -kb      # and out past the key
    rod_([kp + kb * 170, kp + kb * 60, kp + kb * 14 + ka * 14, kp + ka * 60, kp + ka * 200, kp + ka * 420], 64, 58, subject, "great key", 36)
    def screw(c, d, L, tag):
        g, h = frame(d); rod_([c + d * v for v in np.linspace(0, L, 5)], 26, 26, subject, tag, 36); rod_([c + d * (20 + v * (L - 30)) + (g * math.cos(22 * v) + h * math.sin(22 * v)) * 28 for v in np.linspace(0, 1, 26)], 14, 13, subject, tag, 24)
        for a in range(8):
            w.part = tag; o = g * math.cos(a * math.pi / 4) + h * math.sin(a * math.pi / 4); w.plate(c + d * (L + 14) + o * 36, d, o, (30, 22, 44), subject)
    screw(at(-600, -500, 560), W.unit(-0.5 * X + 0.75 * U + 0.4 * G), 190, "great screw")       # there is one left over
    for k in range(7):
        c = at(-300 + 100 * k, -690 - 18 * abs(k - 3), 590 + 12 * (k % 2)); d = W.unit(X * math.sin(2 * k) + 0.3 * U + G * math.cos(3 * k)); rod_([c - d * 34, c, c + d * 34], 24, 24, subject, "loose pegs", 32)
    Q = 1.15; hp = at(-330, -640, 660); person(hp, U, W.unit(0.35 * X - 0.1 * G + 0.5 * G), Q, (((-64, 80, 70), (-44, 96, 128)), ((64, 80, 70), (44, 96, 128))), (((-40, -10, 70), (-60, -80, 40)), ((40, -10, 70), (70, -80, 50))), leaf_, True, second, leaf_, second, "small man")
    fd = W.unit(0.35 * X + 0.4 * G); rs = W.unit(np.cross(U, fd)); pp = hp + U * 116 * Q + fd * 158 * Q
    for i in range(-2, 3):                                      # holding the instructions
        for j in range(-1, 2):
            w.part = "the instructions"; w.plate(pp + rs * i * 36 + U * j * 36, W.unit(fd + 0.10 * i * rs), U, (33, 11, 34), leaf_)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1130, d, W.BED)
    first(w, "great screw", "great key", "great pegs", "small man", "the instructions")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, 60, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-800, 160, 740).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 1000, 360).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(560, -560, 780).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Segments", "membrane": "Circuit", "cytoplasm": ("Salt", "clumps"), "sky": "Pencil"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Kitten", "Time"), ("Alucita", "Space"), ("GiraffeWeevil", "Mass"), ("Ladybird", "Charge"), ("Silverfish", "Space"), ("Moth", "Time"))]
HIVES = []
