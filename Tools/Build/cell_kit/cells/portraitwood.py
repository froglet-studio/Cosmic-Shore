"""A family tree, a real one, with its boughs going round the core and everybody hung on it in a gold frame. They have all got the same nose. One of the frames has been turned to the wall.

The one at the very bottom is a fish.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "portraitwood"
SEED = 4651
NAME = "He Has Got Your Nose"
DESCRIPTION = "That is your grandmother, and that is her brother, who had the shop, and that one is the one who went to sea and came back again the same afternoon. She was a great beauty. You have to remember that it was a different time. That is him with the hat, and that is him without the hat. And that one we do not talk about. No. Well, there was a goat. That is all that I am going to say. And if you go down a bit it gets hairy, and if you go down a bit more there is nobody in the shoes. And right down there by the root, look, in the good frame, looking a bit surprised, is him. He got out. It was a Thursday. And he has got your nose. Fly in over the fish, round the light, up the big bough and past the uncles, and round behind the one that is turned to the wall. Go on. Have a look. It is not that bad."
ORIGIN = {
    "maker": "a fish that got out on a Thursday, and everybody after",
    "today": "a flora has asked to be put on it somewhere",
    "needs": "a flora is behind the goat one and has seen it",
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
    X = -S; f = W.unit(G + 0.10 * U); r_ = W.unit(np.cross(U, f)); r_ = r_ if r_ @ X > 0 else -r_; u_ = np.cross(f, r_); u_ = u_ if u_ @ U > 0 else -u_; ar = lambda q: r_ * math.cos(q) + u_ * math.sin(q)
    w.part = "great trunk"; T.stem(w, W.resample([u_ * -1090 + r_ * 24, u_ * -930, u_ * -760 - r_ * 16, u_ * -640], 32), lambda s: 118 - 44 * s, 15, 32, second, thick=15)
    for k in range(7):
        a = math.tau * k / 7 + 0.3; o = r_ * math.cos(a) + f * math.sin(a); rod_([u_ * -1010 + o * 108, u_ * -1050 + o * 200, u_ * -1058 + o * 300 + r_ * 20, u_ * -1040 + o * 390], 40, 32, second, "great roots", 40)
    bs = []                                                     # its boughs going round the core
    for s in (-1, 1):
        for z in (-1, 1):
            bs.append(([ (r_ * s * math.cos(v) + u_ * math.sin(v)) * (560 + 26 * math.sin(4 * v + z)) + f * z * (56 + 70 * math.cos(v)) for v in np.linspace(-1.30, 1.42 if z > 0 else 0.95, 26)], s, z))
    for pts, s, z in bs:
        pts = [u_ * -660 + f * z * 30] + pts; w.part = "great boughs"; T.stem(w, W.resample(pts, 30), lambda v: 54 - 38 * v, 9, 30, second, thick=12)
    tm = [(-2.02, 1), (-2.52, 2), (-3.05, 3), (-3.57, 4), (-4.10, 5), (-4.62, 6), (-5.14, 7), (-5.66, 8), (-6.20, 9), (-6.72, 10), (-7.30, 0)]      # everybody hung on it in a gold frame
    for n, (q, kd) in enumerate(tm):
        R0 = 846 if n % 2 else 800; c = ar(q) * R0 + f * 40; fx, fy = r_, u_; HX, HY = 112, 140; back = kd == 5
        rod_([ar(q) * 585, ar(q + 0.05) * 650, ar(q) * (R0 - 150)], 26, 24, second, "great twigs", 36)
        for rr, wd, dz in ((1.0, 27, 18), (0.83, 15, 28)):
            rod_([c + (fx * math.cos(a) * HX + fy * math.sin(a) * HY) * rr + f * dz * (-1 if back else 1) for a in np.linspace(0, math.tau, 25)], wd, 26, subject, "great frames", 30)
        for i in range(-3, 4):
            for j in range(-4, 5):
                if (i * 30 / (HX - 22)) ** 2 + (j * 30 / (HY - 22)) ** 2 < 1:
                    w.part = "great backs"; w.plate(c + fx * i * 30 + fy * j * 30 - f * 4, f, fy, (28, 10, 28), leaf_ if not back else second)
        if back:                                                # turned to the wall
            rod_([c + f * 34 - fx * 80 + fy * 30, c + f * 40 + fy * 74, c + f * 34 + fx * 80 + fy * 30], 13, 13, leaf_, "great string", 34); continue
        h = c + f * 44 - fy * 6; P9 = lambda x, y, z=0: h + fx * x + fy * y + f * z; w.part = "great faces"
        if kd == 0:                                             # the one at the very bottom is a fish
            solid(P9(-8, 0), (fx, fy, f), (62, 38, 30), 26, (24, 14, 24), lambda e: second, "great faces"); w.part = "great faces"
            for e in (-1, 1):
                w.plate(P9(66, e * 20), f, W.unit(fx + 0.8 * e * fy), (22, 13, 48), second)
            w.plate(P9(-40, 8, 34), f, fy, (17, 14, 17), subject); w.plate(P9(-6, 48, 0), f, fx, (26, 13, 50), second); w.plate(P9(-72, -6, 8), f, fx, (13, 14, 22), subject); continue
        solid(P9(0, 0), (fx, fy, f), (46, 56, 38), 34, (25, 14, 26), lambda e: second, "great faces"); w.part = "great faces"
        for e in (-1, 1):                                       # everybody has the same nose
            w.plate(P9(e * 18, 14, 48), f, fy, (15, 14, 15), subject)
        w.part = "great noses"; w.plate(P9(0, -6, 60), f, fy, (20, 34, 40), subject); w.part = "great dress"
        if kd in (1, 2):                                        # it gets hairy
            for m in range(16):
                a = math.tau * m / 16; w.plate(P9(math.cos(a) * 58, math.sin(a) * 70, 0), f, fx * math.cos(a) + fy * math.sin(a), (20, 12, 34 if kd == 1 else 26), second)
            if kd == 1:
                for e in (-1, 1):
                    w.plate(P9(e * 64, 10, 14), f, fy, (26, 13, 34), subject)
        elif kd in (3, 8):                                      # him with the hat
            w.plate(P9(0, 54, 26), fy, fx, (60, 13, 128), subject); w.plate(P9(0, 88, 10), f, fx, (58, 20, 72), subject)
        elif kd in (4, 9):                                      # a great beauty
            for m in range(11):
                a = -0.25 + (math.pi + 0.5) * m / 10; w.plate(P9(math.cos(a) * 62, 6 + math.sin(a) * 74, 0), f, fx * math.cos(a) + fy * math.sin(a), (28, 16, 30), subject)
        elif kd in (6, 10):                                     # the uncles
            for e in (-1, 1):
                w.plate(P9(e * 24, -30, 50), f, W.unit(fx * e + 0.35 * fy), (17, 13, 46), subject)
            if kd == 10:
                for m in range(5):
                    w.plate(P9((m - 2) * 19, -66 - 12 * (2 - abs(m - 2)), 22), f, fy, (17, 13, 44), subject)
        else:                                                   # a bun
            for m in range(7):
                a = 0.2 + (math.pi - 0.4) * m / 6; w.plate(P9(math.cos(a) * 54, 4 + math.sin(a) * 62, 4), f, fx * math.sin(a) - fy * math.cos(a), (18, 16, 27), subject)
            solid(P9(0, 88), (fx, fy, f), (24, 22, 22), 9, (18, 12, 18), lambda e: subject, "great dress")
    for i in range(150):                                        # leaves
        pts, s, z = bs[i % 4]; j = int(3 + (len(pts) - 4) * ((i * 0.7549) % 1)); p = pts[j]; o = W.unit(p); a = 2.4 * i; tg = W.unit(pts[j] - pts[j - 1]); d = W.unit(0.4 * o + math.cos(a) * np.cross(o, tg) + 0.7 * tg * (1 if i % 2 else -1)); b = p + W.unit(np.cross(o, tg)) * math.copysign(48, math.cos(a)) + o * 26
        for v in range(3):
            w.part = "great leaves"; w.plate(b + d * 34 * (v + 0.6), W.unit(np.cross(d, np.cross(o, d))), d, ((36, 56, 28)[v], 11, 33), leaf_)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1130, d, W.BED)
    first(w, "great noses", "great faces", "great dress")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, 60, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-700, 140, 840).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 800, 700).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(420, -420, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Neutralexpression", "membrane": "Wildwest", "cytoplasm": ("Key", "even"), "sky": "Twilight"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "BeardLichen", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Lemur", "Time"), ("Owl", "Space"), ("Alucita", "Mass"),
    ("Silverfish", "Charge"), ("Moth", "Space"), ("Weevil", "Time"))]
HIVES = []
