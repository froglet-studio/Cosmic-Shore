"""A girl who was running, and has stopped, because her feet have gone into the ground. She is leaning right round the core with her arms up over the top of it, and her arms are boughs, and her fingers are leaves. The young man who was chasing her has just come round the corner.

He only wanted a word.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "daphne"
SEED = 5502
NAME = "He Only Wanted a Word"
DESCRIPTION = "He had been told by somebody very important that he was good looking, and he had believed it. And he saw her, and he said, excuse me. And she ran. And he ran, and he said, I am the god of music, and she ran faster. She was quick. She would have been in the newspapers. But he was a god, and he did not get a stitch. And she got to the river, and the river was her dad, and she said, Dad. And he did the only thing that he could think of. Her toes went first. And then there was bark, up to here, and it was not nasty, it was like a warm bath. And her hair went green, and she put her arms up, and they stayed up. And he put his hand out, and there was a heart going, very quick, under the wood. He has worn a bit of it on his head ever since, and he thinks that it is a compliment. Fly in past him, up the side of her from the roots, along under her arms, and out through her fingers. She is a very good tree. Nobody says excuse me."
ORIGIN = {
    "maker": "a girl, a god and a dad who had to think quickly",
    "today": "a flora used to be her toes",
    "needs": "a flora has not noticed that she has stopped",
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
    sp = [at(-250, -900, 40), at(-430, -700, 40), at(-600, -400, 30), at(-690, -80, 20), at(-690, 190, 10), at(-590, 420, 10)]
    rad = lambda t: 108 + 46 * math.exp(-((t - 0.44) / 0.13) ** 2) - 14 * math.exp(-((t - 0.64) / 0.07) ** 2) + 36 * math.exp(-((t - 0.85) / 0.09) ** 2) - 70 * max(0, (t - 0.92) / 0.08)
    run = W.resample(sp, 10); cut = int(len(run) * 0.56)
    w.part = "great bark"; T.stem(w, run[:cut], lambda t: rad(t * 0.56), 17, 44, second, thick=10, furrow=0.12, stagger=0.5)
    w.part = "great dress"; T.stem(w, run[cut - 2:], lambda t: rad(0.56 + t * 0.44) * 0.97, 16, 34, leaf_, thick=10, twist=0.9)
    for i in range(15):                                         # bark going up over the dress, in tongues
        a = i * W.GOLDEN; k = cut + 6 + (i * 5) % 26; c = run[k]; t = W.unit(run[k + 1] - run[k - 1]); x_ = W.unit(np.cross(t, G)); o = x_ * math.cos(a) + np.cross(t, x_) * math.sin(a); p = c + o * (rad(k / len(run)) + 14)
        if ok(p): w.part = "great tongues"; w.plate(p, o, t, (26, 12, 74), second)
    for i in range(11):                                         # her toes went first
        a = -0.5 + (math.pi + 1.0) * i / 10; o = X * math.cos(a) * 0.95 + G * math.sin(a); b = at(-250, -880, 40); L = 250 + 60 * math.sin(3 * i); pts = [b + o * 60 + U * 40, b + o * 150 - U * 30, b + o * L - U * (40 + 30 * math.sin(i))]
        pts = [p if np.linalg.norm(p) < 1060 else p * 1060 / np.linalg.norm(p) for p in pts]; w.part = "great roots"; T.stem(w, pts, lambda t: 34 - 22 * t, 6, 36, second, thick=10)
    sh = run[-1]; hd = at(-520, 560, 210); ff = W.unit(X * 0.42 + G * 0.86 + U * 0.12); up = W.unit(U * 0.85 + X * 0.35 - ff * 0.2); up = W.unit(up - ff * (up @ ff)); sd = np.cross(up, ff)
    rod_([sh - U * 20, (sh + hd) / 2, hd - up * 90], 74, 66, subject, "great neck", 34)
    solid(hd, (sd, up, ff), (100, 128, 108), 120, (39, 13, 40), subject, "great head")
    for s in (-1, 1): w.part = "small eyes"; w.plate(hd + ff * 116 + sd * s * 42 + up * 14, ff, sd, (18, 16, 40), leaf_); w.plate(hd + ff * 112 + sd * s * 44 + up * 54, ff, W.unit(sd + up * 0.2 * s), (12, 16, 48), second)
    w.plate(hd + ff * 124 - up * 18, W.unit(ff + sd * 0.3), up, (20, 16, 44), subject); w.plate(hd + ff * 114 - up * 66, ff, sd, (30, 16, 34), second)
    for i in range(16):                                         # and her hair went green
        a = -1.7 + 3.4 * i / 15; o = W.unit(sd * math.sin(a) + up * math.cos(a) * 0.9 - ff * 0.35); p0 = hd + o * 122; e = p0 - X * (230 + 60 * math.sin(2 * i)) - U * (60 + 70 * (i % 3)) - G * (60 - 14 * i) ; m = (p0 + e) / 2 + U * 40; q = W.resample([p0, m, e], 48)
        for a_, b_ in zip(q, q[1:]): p = (a_ + b_) / 2; w.part = "great hair"; ok(p) and w.plate(p, W.unit(np.cross(b_ - a_, G) + 0.4 * G), W.unit(b_ - a_), (30, 10, 46), leaf_)
    arms = ([at(-590, 380, 90), at(-380, 690, 130), at(-60, 800, 110), at(260, 770, 60), at(560, 610, 20)], [at(-640, 390, -80), at(-560, 730, -160), at(-300, 900, -180), at(0, 960, -120), at(300, 930, -60)])
    for m, A in enumerate(arms):
        R = W.resample(A, 12); n = len(R); c1 = int(n * 0.34); w.part = "great arms"; T.stem(w, R[:c1], lambda t: 50 - 8 * t, 9, 36, subject, thick=10); w.part = "great boughs"; T.stem(w, R[c1 - 1:], lambda t: 42 - 26 * t, 8, 40, second, thick=10)
        for i in range(26):
            k = int(n * (0.40 + 0.59 * i / 25)); k = min(k, n - 2); c = R[k]; t = W.unit(R[k + 1] - R[k - 1]); a = i * W.GOLDEN; x_ = W.unit(np.cross(t, G)); o = W.unit(x_ * math.cos(a) + np.cross(t, x_) * math.sin(a) + 0.55 * t); L = 170 + 70 * math.sin(1.7 * i); e = c + o * L + U * 16
            if np.linalg.norm(e) < 520: e = e * 530 / np.linalg.norm(e)
            if np.linalg.norm(e) > 1050: e = e * 1050 / np.linalg.norm(e)
            rod_([c + o * 26, (c + e) / 2 + U * 10, e], 14, 13, second, "great twigs", 38); dn = W.unit(e - c); s_ = W.unit(np.cross(dn, U) + 0.01 * X)
            for j in range(5):
                for s in (-1, 1): p = c + (e - c) * (0.34 + 0.16 * j) + s_ * s * 30; w.part = "great leaves"; ok(p) and w.plate(p, W.unit(np.cross(dn, s_) + 0.3 * s * s_), W.unit(dn + s_ * s * 0.9), (24, 9, 58), leaf_)
            p = e + dn * 26; ok(p) and w.plate(p, W.unit(np.cross(dn, s_)), dn, (24, 9, 60), leaf_)
    hip = at(560, -330, 330); f = W.unit(-X * 0.95 + U * 0.1 + G * 0.1)      # excuse me
    person(hip, W.unit(U - X * 0.22), f, 1.55, (((-90, 120, 60), (-60, 150, 132)), ((92, 84, -50), (96, 20, -20))), (((-34, -30, 84), (-34, -110, 60)), ((34, -64, -40), (34, -80, -130))), leaf_, 1, second, subject, second, "small god")
    for i in range(110):                                        # the river, who is her dad
        u = (i % 22) / 21; j = i // 22; z = -560 + 1120 * u; x = 330 + 70 * j + 90 * math.sin(3.4 * u); p = at(x, -760 + 26 * math.sin(6 * u + j), z); w.part = "great river"; ok(p) and w.plate(p, U, W.unit(G + X * 0.27 * math.cos(3.4 * u)), (52, 9, 48), leaf_ if j % 2 else second)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "small eyes", "great tongues", "great twigs", "small god")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(30, 20, 1095).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(620, -120, 880).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-200, 860, 640).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-560, -420, 840).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Storybook", "membrane": "Mindthewetink", "cytoplasm": ("Flatout", "streams"), "sky": "Tentacles"}
FLORA = [
    {"species": "Willow", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.6},
    {"species": "Muguet", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Space"), ("Hare", "Time"), ("Bee", "Charge"), ("Hummingbird", "Charge"), ("Hedgehog", "Mass"), ("Beetle", "Mass"))]
HIVES = []
