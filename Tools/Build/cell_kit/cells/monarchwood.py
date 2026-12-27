"""A wood of fir trees on top of a mountain, with so many butterflies on it that the branches hang down. They came two and a half thousand miles to get to it. The core is where the sun comes in, and they are all just starting to open.

Not one of them has ever been there before.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "monarchwood"
SEED = 5399
NAME = "None of Them Has Been Here Before"
DESCRIPTION = "It is this mountain. It is not the next one. It is about eleven trees on this mountain. And they come, every year, on the second of November, from two and a half thousand miles away, and they weigh the same as a paper clip. And here is the thing. It was not them last year. It was not their mothers. It was their great-grandmothers. Nobody took them. Nobody drew it on anything. They just all got up one morning, in a field, in the cold, and thought, that way. And they get here, and they get hold of the tree, and then the next one gets hold of the tree, and when there is no more tree they get hold of each other. And the boughs come down like snow is on them. And they shut, and they are brown, and you would think that it was dead leaves. And then the sun comes round. Fly in with the last of them, down the long line, round between the trees, and wait at the light. Listen. You can hear it. It is the sound of a very small clap, a hundred million times."
ORIGIN = {
    "maker": "a paper clip that knew the way",
    "today": "a flora is not a tree but has got forty of them on it",
    "needs": "a flora will be told about this by its great-grandchildren",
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
    def fly_(p, n, up, q, open_, tag="small butterflies"):       # one, more or less open
        n = W.unit(n); up = W.unit(up - n * (up @ n)); sd = np.cross(up, n)
        if ok(p): w.part = "small butterfly bodies"; w.plate(p + n * 16, n, up, (8 * q, 9, 40 * q), leaf_)
        for s in (-1, 1):
            o = W.unit(sd * s * open_ + n * (1.02 - open_)); nn = W.unit(np.cross(o, up)); w.part = tag
            if ok(p + o * 22 * q): w.plate(p + o * 29 * q + up * 9 * q, nn, W.unit(up * 0.55 + o), (27 * q, 9, 44 * q), subject); w.plate(p + o * 23 * q - up * 19 * q, nn, W.unit(-up * 0.8 + o), (23 * q, 9, 30 * q), subject)
    n = 0
    trees = [(-650, -150, 1.0, 0), (640, -210, 1.05, 1), (-60, -700, 1.0, 2)]
    for x, z, big, k in trees:
        H0, H1 = (-660, 800) if big else (-760, -330)
        c = at(x, 0, z); lim = math.sqrt(1035 ** 2 - x * x - z * z)
        H0, H1 = max(H0, -lim), min(H1, lim)
        w.part = "great trunk"; T.stem(w, [c + U * H0, c + U * (H0 + H1) / 2 + X * 16, c + U * H1], lambda t: 50 - 38 * t if big else 38 - 6 * t, 8, 46, second, thick=12)
        N = 7 if big else 0
        for i in range(N):                                      # and the boughs come down like snow is on them
            y = H0 + 210 + (H1 - H0 - 230) * i / (N - 1); L = 300 * (1 - 0.72 * i / (N - 1)) + 40
            for m in range(6):
                v = math.tau * (m + 0.5 * (i % 2)) / 6 + k; o = ring(v); e = c + o * L + U * (y - 0.62 * L)
                if np.linalg.norm(e) < 450 or np.linalg.norm(c + o * L * 0.6 + U * y) < 450: continue
                pts = [c + o * 30 + U * y, c + o * L * 0.6 + U * (y - 0.12 * L), e]; rod_(pts, 24, 20, second, "great boughs", 58)
                run = W.resample(pts, 60); t = W.unit(np.cross(U, o))
                for j, p in enumerate(run[1:]):
                    if p @ G > 0 and np.linalg.norm(p - G * (p @ G)) < 440: continue
                    if i % 2:                                   # this one is a tree
                        for s in (-1, 1):
                            b = p + t * s * 46 - U * 34
                            if ok(b): w.part = "great needles"; w.plate(b, W.unit(U + t * s * 0.9), W.unit(t * s - U * 0.6 + o * 0.4), (48, 9, 84), leaf_)
                    else:                                       # and this one is all butterflies
                        n += 1
                        for h in range(3): fly_(p + t * 62 * math.sin(2.4 * n + 2.1 * h) - U * (4 + 62 * h) + o * 14 * h, o * 0.8 + t * math.sin(2.4 * n + 2.1 * h), U, 1.3, 0.30 + 0.6 * ((n * 0.618 + h * 0.37) % 1))
    for i in range(250):                                        # the last of them, down the long line
        u = i / 250; v = 0.35 + math.tau * 1.35 * u; R = 1010 - 380 * u + 60 * math.sin(i * 2.4); y = 620 - 760 * u + 70 * math.sin(i * 1.7); p = ring(v) * R + U * y; t = W.unit(np.cross(ring(v), U) * -1 - U * 0.3)
        if np.linalg.norm(p) < 1096 and not (p @ G > 0 and np.linalg.norm(p - G * (p @ G)) < 440): fly_(p, W.unit(U + 0.5 * ring(i * 1.3)), t, 1.25 + 0.3 * math.sin(i), 0.45 + 0.5 * ((i * 0.618) % 1))
    c = at(330, -330, 470); f = W.unit(G * 0.9 + U * 0.35 - X * 0.25); up = W.unit(U - f * (f @ U)); sd = np.cross(up, f); q = 1.0     # and wait at the light
    for s in (-1, 1):
        for g, (a0, a1, L, lift) in enumerate(((0.12, 1.12, 300, 30), (-0.95, 0.02, 220, -10))):
            A, B = 9, 7
            for i in range(A):
                for j in range(B):
                    a = a0 + (a1 - a0) * (i + 0.5) / A; r = L * (j + 0.7) / B * (0.84 + 0.16 * math.sin(math.pi * (i + 0.5) / A)); d = sd * s * math.cos(a) + up * math.sin(a); p = c + d * (r + 14) + f * r * 0.24
                    edge = j == B - 1 or i in (0, A - 1) and j > 1 or (j * 3 + i) % 6 == 0 and j > 3
                    if ok(p): w.part = "small dark veins" if edge else "great butterfly"; w.plate(p, W.unit(f - d * 0.24), d, (max(12, (a1 - a0) * r / A * 0.88), 11, L / B * 0.90), leaf_ if edge else subject)
    rod_([c - up * 120, c, c + up * 110], 26, 26, leaf_, "small butterfly bodies", 34)
    for s in (-1, 1): rod_([c + up * 112, c + up * 190 + sd * s * 40, c + up * 250 + sd * s * 90 + f * 10], 10, 10, leaf_, "small feelers", 34)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "small butterflies", "small butterfly bodies", "small dark veins")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-40, 60, 1090).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-800, 330, 640).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 930, 500).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(330, -380, 980).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Butterflybush", "membrane": "Weatherworks", "cytoplasm": ("Firwood", "streams"), "sky": "Wolves"}
FLORA = [
    {"species": "Conifer", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.6},
    {"species": "Muguet", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hummingbird", "Charge"), ("Swallow", "Space"), ("Bee", "Charge"), ("Squirrel", "Time"), ("Beetle", "Mass"), ("Mouse", "Time"))]
HIVES = []
