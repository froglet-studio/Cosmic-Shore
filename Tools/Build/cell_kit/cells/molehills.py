"""A lawn at the edge of the wood that used to be flat, a man with a spade held up over his head watching one molehill, and the mole looking out of the one behind him.

It has brought a chair.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "molehills"
SEED = 4021
NAME = "It Was a Lovely Lawn"
DESCRIPTION = "It was a lovely lawn. He had it perfectly flat. He used to go out with a pair of scissors. And then there was one, in the middle. And he flattened it, and there were two. And he has tried smoke, and he has tried music, and he has tried shouting down it. And he has not been in to his dinner. And his wife has stopped asking. And he is stood there now, as still as anything, with the spade right up over his head, and he is looking at that one. He knows. It moved. He is not even going to blink. And the mole has come up at the back. And it can not see him, it can not see anything, but it can hear him breathing. And it is ever such a nice evening. And the mole thinks, he has been working very hard on that garden, that man, I must do him some more. Fly in under the spade, round the light, down one hole and up another, and out behind his back. Shh."
ORIGIN = {
    "maker": "a lawn, a pair of scissors, and a mole who wants to help",
    "today": "a flora is rooted in the ground",
    "needs": "a flora that is rooted in the ground, whenever the ground will stay where it is",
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
    def hill(s_, g_, r, h, open_):
        g0 = land(s_, g_); n = int(4.4 * r * r / 2600 * 2.2)
        for i in range(n):
            q = math.sqrt((i + 0.5) / n); a = i * W.GOLDEN; y = h * (0.5 + 0.5 * math.cos(math.pi * q)); p = P(s_ + r * q * math.cos(a), g0 + 24 + y, g_ + r * q * math.sin(a)); sl = 0.5 * h * math.pi / r * math.sin(math.pi * q); nn = W.unit(P(math.cos(a) * sl, 1, math.sin(a) * sl))
            if ok(p) and not (open_ and q < 0.30):
                w.part = "molehills"; w.plate(p, W.unit(nn + 0.22 * T.round_about(U, 3 * i)), T.round_about(nn, i), (48, 26, 50), second)
        return P(s_, g0 + 24 + h, g_)
    H = [hill(s_, g_, r, h, o) for s_, g_, r, h, o in ((-330, 640, 190, 150, False), (470, 610, 230, 190, True), (60, 900, 120, 80, False), (-700, 330, 170, 130, False), (760, 120, 170, 130, False), (-560, -480, 180, 140, False), (220, -700, 200, 150, False), (640, -470, 170, 130, False), (-90, -900, 120, 90, False), (-860, -120, 130, 90, False), (800, 520, 110, 80, False), (-640, 760, 110, 70, False))]
    # he is not even going to blink
    Q = 1.75; g1 = land(40, 640); hip = P(70, g1 + 24 + 176 * Q, 650); f = W.unit(P(-0.90, -0.22, 0.30)); up = W.unit(P(0.10, 1, 0.02)); at = person(hip, up, f, Q, (((-70, 200, -6), (-20, 268, -34)), ((74, 192, 10), (26, 262, 24))), (((-40, -86, 34), (-52, -172, 10)), ((40, -86, -14), (52, -172, -44))), leaf_, False, subject, subject, leaf_, "great man", 1)
    a_, b_ = at((-30, 262, -110)), at((10, 292, 120)); d = W.unit(a_ - b_); rod_([b_ - d * 20, a_ + d * 90], 24, 24, second, "great spade", 40); rod_([b_ - d * 34 + np.cross(U, d) * 44, b_ - d * 34 - np.cross(U, d) * 44], 24, 24, second, "great spade", 40)
    bl = a_ + d * 100; sd = W.unit(np.cross(U, d)); w.part = "great blade"; [w.plate(bl + d * (24 + 45 * i) + sd * 46 * (j - 1), W.unit(np.cross(sd, d)), d, (43, 18, 42 if i < 3 or j == 1 else 26), subject) for i in range(4) for j in range(3)]
    # the mole has come up at the back
    k = 2.1; c = H[1] + U * 16; f = W.unit(P(-0.36, 0.22, 0.90)); xx = W.unit(np.cross(U, f)); solid(c, (xx, U, W.unit(np.cross(xx, U))), (62 * k, 78 * k, 58 * k), 88, (44, 24, 46), subject, "great mole"); hd = c + U * 74 * k + f * 34 * k; hu = np.cross(f, xx); hu = hu if hu @ U > 0 else -hu; solid(hd, (xx, hu, f), (54 * k, 48 * k, 60 * k), 62, (39, 22, 41), subject, "great mole")
    for i in range(5):
        v = i / 4; rr = (30 - 15 * v) * k; q = hd + f * (58 + 40 * v) * k; w.part = "great mole nose"; [w.plate(q + (xx * math.cos(e) + hu * math.sin(e)) * rr, W.unit(xx * math.cos(e) + hu * math.sin(e) + 0.3 * f), f, (rr * 0.95, 15, 19), leaf_) for e in np.arange(0, 6.2, 1.05)]
    w.part = "great mole nose"; w.plate(hd + f * 110 * k, f, xx, (34, 26, 38), leaf_)
    for s in (-1, 1):
        rod_([hd + xx * s * 40 * k + hu * 16 * k + f * 44 * k, hd + xx * s * 14 * k + hu * 24 * k + f * 58 * k], 12, 14, leaf_, "great mole eyes", 24); pw = c + xx * s * 78 * k + U * 30 * k + f * 34 * k; solid(pw, (xx, U, f), (30 * k, 34 * k, 16 * k), 26, (33, 20, 34), subject, "great mole hands")
        for m in range(5):
            e = W.unit(U * math.cos(0.42 * (m - 2)) + xx * math.sin(0.42 * (m - 2))); rod_([pw + e * 34 * k, pw + e * 62 * k], 17, 15, leaf_, "great mole claws", 30); [rod_([hd + f * 92 * k + xx * s * 14 * k, hd + f * 88 * k + xx * s * (66 + 6 * m) * k + hu * (10 * (m - 1)) * k], 6, 6, leaf_, "great whiskers", 40) if m < 3 else None]
    hx = P(-470, 0, -760); g0 = land(-470, -760); w.part = "great cottage"   # his wife has stopped asking
    for x_ in np.arange(-150, 151, 50):
        for y in range(5):
            for s in (-1, 1):
                p = hx + U * (g0 + 46 + 50 * y) + S * x_ + G * s * 105
                if not (s > 0 and abs(x_) < 26 and y < 3) and not (s > 0 and abs(abs(x_) - 100) < 5 and y == 2) and ok(p):
                    w.plate(p, G, U, (47, 20, 47), leaf_)
    for x_ in np.arange(-175, 176, 50):
        for s in (-1, 1):
            for m in range(4):
                p = hx + U * (g0 + 420 - 40 * m) + S * x_ + G * s * (20 + 40 * m)
                if np.linalg.norm(p) < 1090:
                    w.part = "great roof"; w.plate(p, W.unit(U + s * G), W.unit(s * G - U), (47, 18, 50), subject)
    for i in range(12):
        b = math.pi * (0.94 + 1.12 * i / 11); r = 900 + 60 * (i % 2); p = P(math.cos(b) * r, 0, math.sin(b) * r); g0 = land(p @ S, p @ G); HH = 520 + 260 * ((i * 0.618) % 1)
        if np.linalg.norm(p - P(hx @ S, 0, hx @ G)) < 260:
            continue
        rod_([p + U * (g0 + 26), p + U * (g0 + HH * 0.6)], 30, 30, leaf_, "wood", 46); c = p + U * (g0 + HH)
        solid(c, (S, U, G), (150, 170, 150), 50, (76, 12, 80), second, "wood", keep=lambda e: np.linalg.norm(c + (S * e[0] + G * e[2]) * 150 + U * e[1] * 170) < 1090)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great whiskers", "great mole eyes", "great mole nose", "great mole claws", "great mole hands", "great mole", "great man face", "great man hat", "great man hands", "great man boots", "great man arms", "great man legs", "great spade", "great blade")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-520, -40, 960).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(820, 120, 700).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-500, 760, 600).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(60, -330, 1040).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Onthecountofthree", "membrane": "Upperiscope", "cytoplasm": ("Acorn", "even"), "sky": "Upforamoment"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Barley", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Time"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Grasshopper", "Mass"), ("Flittermouse", "Space"))]
HIVES = []
