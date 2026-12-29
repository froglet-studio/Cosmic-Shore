"""A pine wood by the sea where none of the trees go straight up. They go up a bit, and then right round, and then up. Nobody knows why. The biggest has gone round the core three times.

It is quieter than you would expect.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "loopwood"
SEED = 4987
NAME = "Somebody Put Some Music On"
DESCRIPTION = "They were all put in on the same day, in rows, by a man with a bit of string. They were going to be a proper wood. And for about a year it was. Then one of them went round. It was near the end of a row and it might have been an accident. And then the one next to it did, and it was better at it. There have been people in, with tape measures. They have said it is the wind. They have said that it is a caterpillar. They have said that it is something under the ground, and they looked, and it was sand. If you ask the trees there is a bit of a silence, and somebody coughs. But the man with the string lived in that hut, with the window open, and he had a gramophone, and he only had the one record. It was a waltz. He has been gone for a long time now. They still know it. Fly in low, and go through every one, there are a good many, one two three, once round the light with the big one, and out over the sea. Do not clap. They think that nobody knows."
ORIGIN = {
    "maker": "one record, and a window left open",
    "today": "a flora is counting, and is on two",
    "needs": "a flora is sitting this one out",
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
    X = -S; at = lambda x, y, z=0: X * x + U * y + G * z; H = lambda x, z: -800 + 0.00020 * (x * x + z * z) + 24 * math.sin(x / 130 + z / 210)
    for i in range(290):                                        # sand
        a = i * W.GOLDEN; r = 880 * math.sqrt((i + 0.5) / 290); x, z = r * math.cos(a), r * math.sin(a); p = at(x, H(x, z), z)
        if np.linalg.norm(p) < 1120:
            w.part = "great sand"; w.plate(p, W.unit(U - X * math.cos(x / 130 + z / 210) * 0.18), W.unit(X + 0.5 * math.sin(i) * G), (82, 14, 82), second)
    def plume(tip, d, r, k, part):                              # and up
        d = W.unit(d)
        for t in range(4):
            for j in range(11 - t):
                o = T.round_about(d, math.tau * (j + 0.5 * t) / (11 - t) + k); c = tip + d * (r * 0.42 * t) + o * r * (0.72 - 0.15 * t)
                if 450 < np.linalg.norm(c) < 1120:
                    w.part = part; w.plate(c, W.unit(d * 0.86 + o * 0.45), W.unit(o - 0.25 * d), (r * 0.36, 15, r * 0.62), leaf_)
    q = [at(-700, H(-700, -40) - 10, -40), at(-690, -430, -40)]   # the biggest, three times
    for s in np.linspace(0, 1, 90):
        b = math.pi * 0.92 - math.tau * 3 * s * -1 * -1 ; r = 548 + 60 * math.sin(math.pi * s); q.append(at(r * math.cos(b), r * math.sin(b) * 1.0 + 10, -190 + 400 * s))
    e_ = q[-1]; q += [e_ + U * 120 + X * -30, at(-600, 640, 250), at(-520, 800, 250)]
    q = [p if np.linalg.norm(p) > 500 else p * 500 / np.linalg.norm(p) for p in q]; q = W.resample(q, 30); w.part = "great trunk"; T.stem(w, q, lambda s: 72 - 40 * s, 10, 30, subject, thick=11); plume(q[-1], U + 0.3 * X, 190, 0.3, "great needles")
    for j in range(24, len(q) - 8, 9):                          # it has kept a few twigs on
        t = W.unit(q[j + 1] - q[j - 1]); o = W.unit(q[j] - t * (q[j] @ t)); o = W.unit(o + 0.5 * math.sin(3 * j) * np.cross(t, o)); rod_([q[j] + o * 58, q[j] + o * 100, q[j] + o * 142 + t * 26], 17, 17, subject, "great twigs", 34); plume(q[j] + o * 150 + t * 30, o + 0.3 * t, 72, j, "small needles")
    for k, (x, z, R, tw) in enumerate(((-420, 640, 118, 0.2), (120, 760, 104, -0.3), (560, 520, 126, 0.5), (830, 60, 108, 1.2), (620, -520, 120, 0.7), (60, -780, 130, 0.0), (-520, -640, 116, -0.6), (-800, 330, 92, 1.1), (330, 330, 78, 0.9))):   # and the rest of the row
        f = X * math.cos(tw) + G * math.sin(tw); g = at(x, H(x, z) - 8, z); h = 150 + 40 * math.sin(2 * k); c = g + U * (h + R) + f * R * 0.0; side = np.cross(f, U); turns = 1 + (k % 2); p_ = [g, g + U * h * 0.6 + f * R * 0.5, g + U * h * 0.95 + f * R * 0.85]
        for s in np.linspace(0, 1, 26 * turns):
            b = -0.35 + math.tau * turns * s; p_.append(c + f * R * math.cos(b) + U * (R * math.sin(b) + 30) + side * (-34 * turns + 72 * turns * s))
        l = p_[-1]; p_ += [l + U * 70 - f * 16, l + U * 160 - f * 60, l + U * 235 - f * 84]; p_ = W.resample(p_, 25)
        if max(np.linalg.norm(p) for p in p_) > 1130:
            p_ = [p for p in p_ if np.linalg.norm(p) < 1118]
        w.part = "small trunks"; T.stem(w, p_, lambda s: 27 - 12 * s, 6, 25, subject, thick=11); plume(p_[-1], U - 0.2 * f, 96, k, "small needles"); m = len(p_) // 2; o = W.unit(p_[m] - c); plume(p_[m] + o * 34, o, 48, k, "small needles")
    hc = at(-90, H(-90, 560) + 92, 560); f = W.unit(G + 0.25 * X); sd = np.cross(U, f)              # he had a gramophone
    solid(hc - U * 40, (sd, U, f), (56, 34, 56), 22, (34, 14, 34), lambda e: second, "small gramophone"); w.part = "small gramophone"; w.plate(hc + U * 8, U, sd, (90, 11, 90), leaf_)
    hb = hc + U * 40 - sd * 40; hd = W.unit(f + 0.75 * U + 0.3 * sd); rod_([hb, hb + U * 46, hb + U * 78 + hd * 20], 20, 20, leaf_, "small gramophone", 32)
    for t in range(4):
        for j in range(8):
            o = T.round_about(hd, math.tau * j / 8); r = 16 + 22 * t + 7 * t * t; w.part = "small gramophone"; w.plate(hb + U * 84 + hd * (34 + 28 * t) + o * r, W.unit(o - 0.8 * hd), hd, (max(14, r * 0.70), 9, 38), subject)
    for j in range(7):                                          # it is only the sea
        z = -760 - 30 * j; pts = [at(x, -560 + 26 * j + 18 * math.sin(x / 90 + 1.7 * j), z + 40 * math.cos(x / 300)) for x in np.linspace(-760, 760, 40)]; pts = [p for p in pts if np.linalg.norm(p) < 1118]
        if len(pts) > 5:
            rod_(pts, 30, 14, leaf_, "great sea", 54)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1130, d, W.BED)
    first(w, "small gramophone", "small needles", "great twigs")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, -60, 1110).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-760, 160, 760).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 940, 540).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(420, -440, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Treehouse", "membrane": "Pagodatower", "cytoplasm": ("Treeline", "streams"), "sky": "Lighthouses"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "SeaHolly", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crane", "Time"), ("Gull", "Space"), ("Hedgehog", "Mass"), ("Dragonfly", "Charge"), ("Nightjar", "Space"), ("Moth", "Time"))]
HIVES = []
