"""A pair of scales as tall as a cathedral, standing over the core, with a whole pine wood and a cottage in one pan and one small bird in the other, and the bird is winning.

He has done it three times.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "weighwood"
SEED = 4457
NAME = "The Robin Has Not Moved"
DESCRIPTION = "He does it by weight. He has always done it by weight. You bring in your wood, and he puts it in the one side, and he puts something in the other side until it is level, and then he looks over his glasses and he tells you a number. And hers went up. The whole wood went up, with the cottage, and somebody in the cottage said ooh. And there was nothing in the other side. There was a robin that had come in for a warm. So he tapped it, he tapped the glass, only there is not any glass. He took a tree out. He put a tree back. He has blown on it. And the robin has not moved, and it is only a small robin, and it is looking straight at him. Fly in under the beam, round the light, down over the tops of the pines, and across to see the bird. Do not say a word to it. It has been like that all week."
ORIGIN = {
    "maker": "a man with an apron and a pencil",
    "today": "a flora has had its thumb on it the whole time",
    "needs": "a flora would rather not know",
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
    X = -S; at = lambda a: X * math.cos(a) + G * math.sin(a); BZ = -500; tilt = 0.24; HB = U * 660; bx = X * math.cos(tilt) + U * math.sin(tilt); by = np.cross(G, bx); by = by if by @ U > 0 else -by
    w.part = "great pillar"; T.stem(w, W.resample([G * BZ - U * 900, G * BZ - U * 400, G * BZ + U * 100, G * BZ + U * 560, G * BZ * 0.55 + U * 720, G * -60 + U * 760], 34), lambda u: 50 - 14 * u + 9 * math.sin(20 * u), 9, 36, second, thick=12)
    for r, y in ((330, -930), (250, -905), (170, -880)):
        w.part = "great foot"; T.sheet(w, lambda a, v: G * BZ + at(a) * (r * v) + U * (y + 22 * (1 - v)), np.linspace(0, math.tau, 33), np.linspace(0.5, 1, 4), second, thick=13)
    beam = lambda x: U * 700 + bx * x - by * 60 * (x / 760) ** 2
    for s in (-1, 1):
        w.part = "great beam"; T.stem(w, W.resample([beam(s * x) for x in (20, 200, 420, 620, 740)], 32), lambda u: 40 - 17 * u, 7, 34, second, thick=12)
        for k in range(8):                                      # the curly bits
            v = 0.4 + 0.62 * k; c = beam(s * 742) + bx * s * 30 + U * 6; w.part = "great beam"; w.plate(c + bx * s * 44 * math.cos(v) + by * 44 * math.sin(v), G, W.unit(-bx * s * math.sin(v) + by * math.cos(v)), (24, 15, 30), second)
    nd = by; rod_([U * 720 + G * 20, U * 720 + G * 20 + nd * 250], 20, 17, subject, "great needle", 34); w.part = "great needle"; w.plate(U * 720 + G * 20 + nd * 278, G, nd, (44, 15, 44), subject)
    for k in range(11):
        v = -0.7 + 1.4 * k / 10; w.part = "great dial"; d = U * math.cos(v) + X * math.sin(v); w.plate(U * 720 - G * 14 + d * 300, G, d, (12, 12, 44 if k % 5 == 0 else 24), second)
    solid(U * 720 + G * 8, (X, U, G), (56, 56, 56), 26, (32, 16, 32), lambda e: subject, "great needle")
    pans = []
    for s, RP in ((1, 330), (-1, 290)):                          # hers went up
        hk = beam(s * 700) - U * 40; c = np.array(hk) - U * (820 if s > 0 else 760); c = X * (s * 660) + U * (c @ U) + G * 60; pans.append((c, RP))
        for k in range(4):
            v = math.tau * (k + 0.5) / 4; q = c + at(v) * (RP - 6) + U * 58; run = W.resample([hk, q], 30)
            for m in range(len(run) - 1):
                d = W.unit(run[m + 1] - run[m]); f = W.unit(np.cross(d, G)); f = f if m % 2 else np.cross(d, f); w.part = "great chains"; w.plate((run[m] + run[m + 1]) / 2, f, d, (17, 11, 26), second)
        w.part = "great pans"; T.sheet(w, lambda a, v: c + at(a) * (RP * math.sin(1.35 * v)) + U * (-96 + 150 * (1 - math.cos(1.35 * v)) ** 1.0), np.linspace(0, math.tau, 41), np.linspace(0.06, 1.16, 11), subject, thick=12)
        rod_([c + at(a) * (RP + 34) + U * 56 for a in np.linspace(0, math.tau, 45)], 25, 21, second, "great rims", 44)
    c, RP = pans[0]
    w.part = "great turf"; T.sheet(w, lambda a, v: c + at(a) * (RP - 40) * v + U * (30 + 66 * (1 - v * v) + 7 * math.sin(5 * a)), np.linspace(0, math.tau, 31), np.linspace(0.08, 1, 8), leaf_, thick=13)
    for i in range(30):                                         # the whole wood went up
        a = i * W.GOLDEN; r = (RP - 62) * math.sqrt((i + 0.4) / 30); b = c + at(a) * r + U * (38 + 66 * (1 - (r / (RP - 40)) ** 2))
        if i == 7:
            hut(b + U * 6, U, W.unit(X + 0.5 * G), 104); continue
        if 5 <= i <= 9 or i in (12, 15):
            continue
        pine(b, U, at(a + 0.7), 250 + 70 * math.sin(4 * i), 84, i, leaf_, second)
    c, RP = pans[1]; f = W.unit(G + 0.75 * X); xx = np.cross(U, f); p = c + U * 34      # there was a robin that had come in for a warm
    solid(p, (xx, U, f), (92, 98, 118), 96, (36, 15, 36), lambda e: subject if e[2] > 0.2 and e[1] > -0.5 else leaf_, "great robin"); solid(p + U * 126 + f * 62, (xx, U, f), (66, 62, 69), 52, (29, 14, 29), lambda e: subject if e[2] > 0.3 and e[1] < 0.3 else leaf_, "great robin")
    w.part = "great robin"; w.plate(p + U * 128 + f * 150, U, f, (22, 20, 46), second); w.plate(p - f * 172 + U * 14, U, f, (54, 15, 116), leaf_)
    for s in (-1, 1):
        w.plate(p + U * 150 + f * 106 + xx * s * 52, xx, U, (20, 14, 20), second)
    for i in range(26):
        a = i * W.GOLDEN; c, RP = pans[0]; w.sow(c + at(a) * (RP - 70) * math.sqrt((i * 0.7549) % 1) + U * 108, U, W.BED)
    first(w, "great robin")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-40, 20, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(760, 160, 760).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 960, 460).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-780, -420, 640).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Seesaw", "membrane": "Clockwork", "cytoplasm": ("Treeline", "layers"), "sky": "Nodangeratall"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "StarMoss", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Kestrel", "Time"), ("Scarab", "Space"), ("Butterfly", "Mass"),
    ("Ant", "Charge"), ("Dungbeetle", "Space"), ("Myrmecobius", "Time"))]
HIVES = []
