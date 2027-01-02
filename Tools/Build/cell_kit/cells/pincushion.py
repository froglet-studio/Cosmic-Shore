"""A robin pincushion, the ball of red moss that a very small wasp talks a wild rose into growing, broken open on one side to show the rooms, with the core in the middle.

Nobody has told the rose.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "pincushion"
SEED = 3697
NAME = "The Rose Thinks It Was Her Idea"
DESCRIPTION = "She is about as big as a comma. She came in May, and she walked up and down on a bud for a bit, and she put an egg in it. That is all she did. She did not build anything. She had a word with the rose. And nobody knows what the word is, they have tried to find out. But the rose stopped what it was doing. It had been going to make a leaf. And it made this. It has got rooms, and the walls are good to eat, and each of the rooms has somebody in it who has not got a name. And it has put red moss all over the outside, and the rose cannot make moss, it does not know how, it has never done it before or since. And if you asked it, it would say, I just felt like it. And people used to put one under the pillow to help them sleep. Forty people were asleep in it already. Fly in through the moss, round the light, past the rooms, and out along the briar. Keep your voice down."
ORIGIN = {
    "maker": "a wild rose, a wasp the size of a comma, and one word in its ear",
    "today": "a flora makes leaves, and knows how",
    "needs": "a flora that was asked very nicely for something it had never made",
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
    front = W.unit(G * 0.95 + S * 0.22 + U * 0.16); R = 610
    gone = lambda d: d @ front > 0.66 + 0.05 * math.sin(6 * math.atan2(d @ U, d @ S))
    w.part = "great wall"                                       # and the walls are good to eat
    for i, d in enumerate(W.fibonacci(1250)):
        d = np.asarray(d); r = R - 60 + 14 * math.sin(7 * d[0]) * math.sin(6 * d[1] + 1)
        if not gone(d):
            w.plate(d * r, d, T.round_about(d, i), (54, 14, 50), second)
    ra, rb = W.tangent_pair(front)
    for q in range(11):                                         # rooms, along the broken edge
        b = math.tau * q / 11; d = W.unit(front * 0.60 + (ra * math.cos(b) + rb * math.sin(b)) * 0.80); c = d * (R + 26); t = np.cross(front, W.unit(ra * math.cos(b) + rb * math.sin(b)))
        y = W.unit(d - front * (d @ front)); z = front
        for m in range(16):
            v = math.tau * m / 16; p = c + (t * math.cos(v) + y * math.sin(v)) * 84 + z * 10
            w.part = "great rooms"
            if ok(p):
                w.plate(p, W.unit(t * math.cos(v) + y * math.sin(v)), z, (32, 17, 84), second)
        solid(c + z * 6, (t, y, z), (48, 36, 34), 40, (24, 13, 24), leaf_, "great somebody")          # who has not got a name
        w.part = "great somebody asleep"
        for s in (-1, 1):
            w.plate(c + z * 48 + t * s * 15 + y * 5, z, W.unit(t + y * 0.3 * s), (9, 12, 19), subject)
    w.part = "great moss"                                       # it does not know how
    n = 620
    for i, d in enumerate(W.fibonacci(n)):
        d = np.asarray(d)
        if d @ front > 0.42:
            continue
        side = T.round_about(d, 2.1 * i); L = 210 + 120 * ((i * 0.7549) % 1); cv = 0.55 + 0.4 * math.sin(1.7 * i)
        run = [d * (R - 36 + L * t) + side * cv * L * 0.55 * t * t for t in np.linspace(0, 1, 5)]
        for k, (a, b) in enumerate(zip(run, run[1:])):
            m = (a + b) / 2; h = W.unit(b - a)
            if ok(m):
                w.plate(m, W.unit(np.cross(h, side)), h, (13, 11, np.linalg.norm(b - a) * 0.94), subject)
            if k > 0:                                           # with bits on the bits
                for z in (-1, 1):
                    e = W.unit(h * 0.75 + z * W.unit(np.cross(h, d + 0.01 * U)) * 0.8); p = b + e * 25
                    if ok(p) and k < 4:
                        w.plate(p, W.unit(np.cross(h, e)), e, (9, 9, 40), subject)
    briar = lambda t: P(-980 + 1960 * t, -590 - 130 * math.sin(math.pi * t) + 300 * (t - 0.5) ** 2, -330 + 260 * math.sin(2.2 * t))
    run = [p for p in W.resample([briar(t) for t in np.linspace(0, 1, 70)], 36) if ok(p)]
    w.part = "great briar"; T.stem(w, run, lambda t: 44, 9, 36, leaf_, thick=13)
    for i in range(3, len(run) - 3, 3):
        d = T.round_about(W.unit(run[i + 1] - run[i]), 2.4 * i); w.part = "great thorns"
        for m in range(3):
            p = run[i] + d * (56 + 25 * m) - W.unit(run[i + 1] - run[i]) * 7 * m * m
            if ok(p):
                w.plate(p, W.unit(run[i + 1] - run[i]), d, (34 - 11 * m, 30 - 9 * m, 26), leaf_)
    for q, (c, n_) in enumerate(((P(700, 330, 420), W.unit(P(0.15, 0.25, 0.95))), (P(-790, 440, 80), W.unit(P(-0.1, 0.35, 0.9))), (P(560, 790, -120), W.unit(P(0, 0.5, 0.85))))):   # what it usually does
        x, y = W.tangent_pair(n_); L = 165
        w.part = "canes"; w.rod(W.resample([briar(0.16 if q == 1 else 0.86), (briar(0.16 if q == 1 else 0.86) + c) / 2 + W.unit(c - U * (c @ U)) * 210, c - n_ * 40], 40), 24, 24, 38, leaf_)
        for v in range(5):
            b = math.tau * v / 5 + 0.3 * q; h = x * math.cos(b) + y * math.sin(b); k = np.cross(n_, h); w.part = "great rose"
            for m, (r, wd) in enumerate(((0.36, 70), (0.62, 118), (0.88, 128))):
                for z in ((-1, 1) if m else (0,)):
                    p = c + h * L * r + k * z * wd * 0.25 + n_ * (30 * r * r + (6 if m == 2 else 0))
                    if ok(p):
                        w.plate(p, W.unit(n_ - h * 0.45 * r), h, (wd * (0.47 if m else 0.9), 11, L * 0.25), second)
        w.part = "great rose eye"
        for i in range(16):
            r = 40 * math.sqrt((i + 0.4) / 16); b = i * W.GOLDEN; w.plate(c + (x * math.cos(b) + y * math.sin(b)) * r + n_ * 26, n_, x, (17, 24, 17), subject)
    for i in range(2, len(run) - 2, 5):                         # ordinary leaves
        d = W.unit(T.round_about(W.unit(run[i + 1] - run[i]), 1.9 * i) + U * 0.5); w.part = "leaves"; e = W.unit(np.cross(d, W.unit(run[i + 1] - run[i])))
        w.rod([run[i] + d * r for r in np.linspace(50, 250, 6)], 11, 11, 30, leaf_)
        for m in range(3):
            for z in (-1, 1):
                p = run[i] + d * (105 + 58 * m) + e * z * 46
                if ok(p):
                    w.plate(p, W.unit(np.cross(d, e)), W.unit(e * z + d * 0.5), (46, 10, 70), second)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great somebody asleep", "great somebody", "great rooms", "great rose eye", "great rose")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(180, 150, 1086).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-700, 320, 810).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(420, 900, 440).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(300, -340, 1010).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Hive", "membrane": "Knitting", "cytoplasm": ("Buzzerbeater", "even"), "sky": "Forthebirds"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Barley", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Mass"), ("Bee", "Time"), ("Moth", "Space"), ("Midge", "Charge"), ("Wisp", "Time"), ("Beetle", "Mass"))]
HIVES = []
