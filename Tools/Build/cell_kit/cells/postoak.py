"""An oak tree with its own address. People write to it. There is a round hole half way up, with the core in it, and the letters go in there, and anybody who likes can climb the ladder and take one out and answer it.

The post has just been.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "postoak"
SEED = 4967
NAME = "Dear Tree"
DESCRIPTION = "It has got a number, and a street, and a postman. He is the only postman in the country with a ladder. It started with two people who were not allowed to talk, so they left notes in the hole, and in the end her father gave up, and they were married underneath it. And then somebody else wrote. They write from all over. Dear Tree, I am forty one and I like walking. Dear Tree, I am in a town where there is nobody. He puts them in at a quarter to twelve. And you go up the ladder, and you have a rummage, and you read some, and the ones that are not for you, you put back. That is the only rule that there is. There have been a hundred weddings. The tree has not written one word, and everybody says how good it is to talk to. It has been on its own for five hundred years. It did not like to say. Fly in with the letters, round and round, in at the hole, once round the light, and out at the back with a good one. Do write back."
ORIGIN = {
    "maker": "five hundred years, and a ladder",
    "today": "a flora has had a card, and is keeping it for now",
    "needs": "a flora is at the wrong address, and quite happy",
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
    NN = 34; rows = 34                                          # the trunk, which is mostly hole
    for i in range(rows):
        y = -900 + 1390 * (i + 0.5) / rows; R = 545 + 70 * math.exp(-((y + 900) / 210) ** 1) - 50 * max(0, y / 480) ** 2 + 0
        R = min(R, math.sqrt(1090 ** 2 - y * y))
        for j in range(NN):
            a = math.tau * (j + 0.5 * (i % 2)) / NN; lob = 1 + 0.035 * math.sin(5 * a + 1) + 0.03 * math.sin(9 * a + y / 300); o = X * math.cos(a) + G * math.sin(a); p = o * R * lob + U * y; hole = math.hypot(p @ X, y - 20)
            if (o @ G > 0 and hole < 395) or (o @ G < 0 and hole < 300):
                continue
            w.part = "great trunk"; w.plate(p, W.unit(o + 0.10 * math.sin(5 * j) * np.cross(U, o)), U, (math.tau * R / NN * (0.84 if j % 2 else 0.90), 17 if j % 2 else 10, 1390 / rows * 0.94), second)
    for k, r in enumerate((432, 474, 510)):                     # the lip of it, all worn
        n = 40; q = [at(r * math.cos(b), 20 + r * math.sin(b), 0) + G * (math.sqrt(max(0, 600 ** 2 - (r * math.cos(b)) ** 2)) + 26 - 12 * k) for b in np.linspace(0, math.tau, n + 1)]; q = [p for p in q if 440 < np.linalg.norm(p) < 1120]; rod_(q, 40, 36, subject, "great lip", 44)
    for k in range(9):                                          # roots
        a = math.tau * k / 9 + 0.2; o = X * math.cos(a) + G * math.sin(a); q = [at(0, -640, 0) + o * 600, at(0, -780, 0) + o * 660, at(0, -850, 0) + o * 720]; q = [p for p in q if np.linalg.norm(p) < 1110]
        if len(q) > 1:
            w.part = "great roots"; T.stem(w, W.resample(q, 30), lambda s: 62 - 30 * s, 8, 30, second, thick=14)
    for k in range(10):                                         # boughs, and leaves
        a = math.tau * k / 10 + 0.25; o = X * math.cos(a) + G * math.sin(a); L = 1 + 0.10 * math.sin(3 * k); q = [at(0, 480, 0) + o * 380, at(0, 590, 0) + o * 520, at(0, 660 + 30 * math.sin(k), 0) + o * 660 * L, at(0, 640 + 60 * math.sin(2 * k), 0) + o * 780 * L]; w.part = "great boughs"; T.stem(w, W.resample(q, 30), lambda s: 78 - 46 * s, 8, 30, subject, thick=12)
    for i in range(300):
        d = np.asarray(W.fibonacci(520)[i]); d = np.array([d[0], abs(d[1]), d[2]]); b = 1 + 0.06 * math.sin(6 * math.atan2(d[2], d[0]) + 5 * d[1]); p = at(d[0] * 900 * b, 560 + d[1] * 480 * b, d[2] * 900 * b)
        if np.linalg.norm(p) > 1125:
            p = p * 1115 / np.linalg.norm(p)
        v = W.unit(at(d[0], d[1] * 1.4, d[2])); w.part = "great leaves"; w.plate(p, W.unit(v + 0.3 * math.sin(i) * X + 0.3 * math.cos(1.7 * i) * G), T.round_about(v, 2.1 * i), (78, 15, 80), leaf_)
    n = 96                                                      # the post has just been
    for i in range(n):
        v = i / (n - 1); a = -1.1 + 8.4 * v; r = 470 - 150 * v + 90 * math.sin(math.pi * v); z = 1010 - 370 * v; p = at(r * math.cos(a) * (0.75 + 0.5 * (1 - v)), 10 + r * math.sin(a) * 0.95 - 90 * (1 - v), z)
        if not 470 < np.linalg.norm(p) < 1125:
            continue
        f = W.unit(G + 0.6 * math.sin(2.3 * i) * X + 0.5 * math.cos(1.9 * i) * U); s_ = W.unit(np.cross(U + 0.3 * math.sin(i) * X, f)); u_ = np.cross(f, s_); w.part = "great letters"; w.plate(p, f, s_, (52, 16, 78), subject if i % 3 else leaf_); w.part = "small stamps"; w.plate(p + f * 17 + s_ * 22 + u_ * 12, f, s_, (13, 8, 14), leaf_ if i % 3 else subject)
    foot, top = at(330, -880, 700), at(300, -330, 610); lz = W.unit(top - foot)                      # the only postman with a ladder
    for e in (-1, 1):
        rod_([foot + X * 48 * e + (top - foot) * s for s in np.linspace(0, 1, 17)], 22, 22, leaf_, "great ladder", 42)
    for m in range(12):
        c = foot + (top - foot) * (m + 0.6) / 12.3; rod_([c - X * 34, c, c + X * 34], 17, 17, leaf_, "great ladder", 38)
    c = at(306, -470, 716); f = -G; sd = X; solid(c, (sd, U, f), (46, 66, 36), 36, (28, 14, 28), lambda e: subject, "small postman"); solid(c + U * 106, (sd, U, f), (37, 38, 37), 22, (24, 13, 25), lambda e: leaf_, "small head"); w.part = "small cap"; w.plate(c + U * 150, U, X, (76, 20, 76), subject); w.plate(c + U * 142 - G * 48, U, X, (62, 10, 40), subject)
    for e in (-1, 1):
        rod_([c - U * 56 + sd * e * 20, c - U * 118 + sd * e * 22 + f * 12], 26, 26, subject, "small legs", 40)
    rod_([c + U * 36 - X * 46, c + U * 96 - X * 88 - G * 20, c + U * 168 - X * 116 - G * 40], 20, 20, subject, "small arms", 34); w.part = "small bag"; w.plate(c + X * 68 - U * 34, X, U, (62, 34, 72), leaf_)
    rc = at(-330, -800, 690); f = W.unit(G + 0.5 * X); sd = np.cross(U, f); solid(rc, (sd, U, f), (48, 60, 44), 34, (28, 14, 28), lambda e: leaf_, "small reader"); solid(rc + U * 98, (sd, U, f), (36, 38, 36), 22, (24, 13, 25), lambda e: subject, "small head"); w.part = "small bag"; w.plate(rc + f * 78 + U * 30, W.unit(f - 0.7 * U), sd, (64, 9, 80), subject)
    for i in range(130):
        a = i * W.GOLDEN; r = 560 + 330 * ((i * 0.7549) % 1); p = at(r * math.cos(a), -920 + 0.00018 * r * r, r * math.sin(a))
        if np.linalg.norm(p) < 1125:
            w.part = "great ground"; w.plate(p, W.unit(U + 0.1 * math.sin(i) * X), W.unit(X + math.sin(i) * G), (88, 13, 88), leaf_)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1130, d, W.BED)
    first(w, "small postman", "small head", "small cap", "small arms", "small bag", "small reader", "small legs", "small stamps", "great letters")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, -60, 1110).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-660, 60, 880).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 1000, 420).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(160, -420, 1000).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Pillarbox", "membrane": "Treetown", "cytoplasm": ("Scriptorium", "even"), "sky": "Longgrass"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Foxglove", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Drongo", "Time"), ("Squirrel", "Space"), ("Hedgehog", "Mass"), ("Ladybird", "Charge"), ("Owl", "Space"), ("Butterfly", "Time"))]
HIVES = []
