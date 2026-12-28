"""A banyan that was arrested in 1898 by an officer who had had a very good supper, because he saw it coming towards him. It was put in chains. It is still in them. The core is inside, among the props, and there has never been a trial.

It says that it was not going anywhere.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "arrestedtree"
SEED = 5189
NAME = "I Was Not Going Anywhere"
DESCRIPTION = "It was a very good supper. He was walking home from it, and he was doing it carefully, and there was the tree, over on the left, where it always is. And then he had another look, and it was nearer. So he told it to halt. He said it twice, you have to say it twice. And it did not halt, it was sort of going from side to side. So he called out the sergeant and had it arrested. The sergeant did not say anything. He was a good sergeant. He went and got the chains, the big ones, for the guns, and they put them on it, three times round and down to some pegs, and somebody wrote it all in the book. Name, tree. Address, here. And in the morning the officer had a bad head and nobody liked to bring it up. And then it was the next year. They have had a hundred and twenty eight years of nobody liking to bring it up. There is a notice on it. It says, I am under arrest. Children come and visit. Fly in under the chains, between the legs of it, once round the light, and out through the top, where they did not think of putting one. If anybody asks, it was with you all evening."
ORIGIN = {
    "maker": "a very good supper",
    "today": "a flora is a character witness",
    "needs": "a flora is an accomplice, and is lying low",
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
    o = lambda a: X * math.cos(a) + G * math.sin(a)
    def land(x, z):
        return -600 - 0.00014 * (x * x + z * z)
    for i in range(190):
        t = i * W.GOLDEN; R = 960 * math.sqrt((i + 0.5) / 190); p = at(R * math.cos(t), land(R * math.cos(t), R * math.sin(t)), R * math.sin(t))
        if 600 < np.linalg.norm(p) < 1115:
            w.part = "great yard"; w.plate(p, W.unit(U + 0.05 * math.sin(3 * i) * X), T.round_about(U, 2.1 * i), (70, 10, 70), leaf_ if i % 3 == 0 else second)
    n = 13; body = lambda v: 545 + 60 * (2 * v - 1) ** 2 - 20 * v
    for k in range(n):                                          # between the legs of it
        a = math.tau * (k + 0.5) / n + 0.05 * math.sin(3 * k); 
        if abs(a - math.pi / 2) < 0.20:
            continue
        s0 = [at(0, -596) + o(a + 0.05 * math.sin(5 * k)) * (700 + 30 * math.sin(2 * k)), at(0, -430) + o(a) * 600, at(0, -150) + o(a + 0.07 * math.sin(2 * k)) * 560, at(0, 160) + o(a - 0.05 * math.sin(3 * k)) * 552, at(0, 430) + o(a) * 530, at(0, 600) + o(a) * 440]; r = 46 + 15 * math.sin(2.7 * k); w.part = "great props"; T.stem(w, W.resample(s0, 31), lambda s: r * (1.25 - 0.45 * s), 9, 31, second, thick=12)
        for m in (-1, 1):
            q = [p + np.cross(U, o(a)) * m * (r + 16) + o(a) * 10 * math.sin(4 * i + k) for i, p in enumerate(s0[1:5])]; w.part = "great props"; T.stem(w, W.resample(q, 28), lambda s: 15, 5, 28, second, thick=10)
    def chain(q, z, part="great chains"):                       # the big ones, for the guns
        q = W.resample(q, 88 * z); m = len(q)
        for i in range(m - 1):
            c = (q[i] + q[i + 1]) / 2; d = W.unit(q[i + 1] - q[i]); out = W.unit(c - U * (c @ U)); out = W.unit(out - d * (out @ d)); s_ = np.cross(d, out) if i % 2 else out; nn = np.cross(d, s_); L, B = 66 * z, 31 * z
            if np.linalg.norm(c) < 1095:
                w.part = part
                for e in (-1, 1):
                    w.plate(c + s_ * e * B, nn, d, (19 * z, 21 * z, 84 * z), subject)
                    w.plate(c + d * e * L * 0.92, nn, s_, (19 * z, 21 * z, 44 * z), subject)
    for j, y0 in enumerate((-330, -20, 270)):                   # three times round
        chain([at(0, y0 + 46 * math.sin(2 * a + j) + 60 * math.sin(a + 2 * j)) + o(a) * (668 - 26 * j + 20 * math.sin(5 * a)) for a in np.linspace(0.6 * j, 0.6 * j + math.tau, 60)], 1.5)
    for k in range(6):                                          # and down to some pegs
        a = math.tau * (k + 0.28) / 6; R = 900; g = at(R * math.cos(a), land(R * math.cos(a), R * math.sin(a)) + 30, R * math.sin(a)); top = at(0, -300 + 60 * math.sin(3 * k)) + o(a) * 700; chain([top, (top + g) / 2 - U * 60, g], 1.1); w.part = "great pegs"; rod_([g - U * 30 + o(a) * 10, g + U * 70 + o(a) * 34], 40, 40, subject, "great pegs", 50); w.plate(g + U * 82 + o(a) * 36, W.unit(U + 0.3 * o(a)), o(a), (74, 22, 74), subject)
    for k in range(9):                                          # the top, where they did not think of putting one
        a = math.tau * (k + 0.3) / 9; s0 = [at(0, 590) + o(a) * 420, at(0, 690) + o(a) * 520, at(0, 720 + 40 * math.sin(3 * k)) + o(a) * 700]; w.part = "great boughs"; T.stem(w, W.resample(s0, 29), lambda s: 44 - 20 * s, 7, 29, second, thick=12)
        for c, R in ((s0[-1] + U * 30, 165), (s0[1] + U * 130, 135), (at(0, 880) + o(a) * 300, 105)):
            for j in range(34):
                f = np.asarray(W.fibonacci(34)[j]); f = W.unit(X * f[0] + U * f[1] + G * f[2]); p = c + f * R - U * (f @ U) * R * 0.45
                if 480 < np.linalg.norm(p) < 1118:
                    w.part = "great leaves"; w.plate(p, W.unit(f + 0.5 * U), T.round_about(f, 2.1 * j + k), (R * 0.40, 13, R * 0.44), leaf_)
        for m in range(4):                                      # these have not got to the ground, yet
            q0 = s0[-1] + np.cross(U, o(a)) * (60 * m - 90) - U * 40; L = 150 + 90 * math.sin(2 * m + k); rod_([q0 - U * L * v + o(a) * 8 * math.sin(4 * v + m) for v in np.linspace(0, 1, 5)], 12, 12, second, "great danglers", 30)
    b0 = at(0, 420) + G * 590; w.part = "great notice"          # there is a notice on it
    for i in range(5):
        for j in range(3):
            w.plate(b0 + X * 52 * (i - 2) + U * 40 * (j - 1), G, X, (24, 14, 36), leaf_)
    for j in range(2):
        for i in range(4):
            w.part = "small letters"; w.plate(b0 + G * 24 + X * (48 * i - 72) + U * (20 - 40 * j), G, X, (24, 9, 30 if (i + j) % 2 else 20), subject)
    for k, (x, z) in enumerate(((250, 790), (380, 730))):       # and the sergeant did not say anything
        c = at(x, land(x, z) + 130, z); f = W.unit(-G * 0.8 - X * (0.6 if k == 0 else 0.2)); sd = np.cross(U, f); lean = W.unit(U + sd * (0.22 if k == 0 else 0)); solid(c, (sd, lean, f), (40 - 6 * k, 62, 32), 30, (23, 13, 26), lambda e: subject if k == 0 else leaf_, "small soldiers"); h = c + lean * 100; solid(h, (sd, lean, f), (29, 31, 29), 20, (19, 11, 21), lambda e: leaf_ if k == 0 else subject, "small soldiers"); w.part = "small hats"; w.plate(h + lean * 34, lean, sd, (84, 12, 84), leaf_); w.plate(h + lean * 54, lean, sd, (48, 28, 48), leaf_)
        for e in (-1, 1):
            rod_([c - lean * 50 + sd * e * 17, c - lean * 124 + sd * e * 19], 24, 24, leaf_ if k == 0 else subject, "small soldiers", 38)
            up_ = e > 0 and k == 0; rod_([c + lean * 32 + sd * e * 38, c + lean * (50 if up_ else -8) + sd * e * 62 + f * 22, c + lean * (86 if up_ else -44) + sd * e * 60 + f * (92 if up_ else 14)], 16, 16, subject if k == 0 else leaf_, "small soldiers", 34)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1130, d, W.BED)
    first(w, "small soldiers", "small hats", "small letters")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(30, -40, 1115).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-540, 100, 960).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(560, 330, 880).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(200, -420, 1000).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Linked", "membrane": "Justthelastbit", "cytoplasm": ("Key", "even"), "sky": "Readyornotthen"}
FLORA = [
    {"species": "StranglerFig", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Maidenhair", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Macaw", "Time"), ("Firefly", "Charge"), ("Mouse", "Mass"), ("Owl", "Space"), ("Gecko", "Time"), ("Butterfly", "Space"))]
HIVES = []
