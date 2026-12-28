"""One broad bean in a jam jar on a windowsill, held against the glass by a roll of blotting paper, with its root going down, its shoot coming up, and the core in the middle of the roll.

It has got a name on it, on a label.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "beanjar"
SEED = 3607
NAME = "It Is on the Windowsill"
DESCRIPTION = "Everybody had one. You had a jam jar, and you had a piece of blotting paper, and you rolled it up and put it in, and you put a bean down the side so that you could see it. And you wrote your name on. And then you had to wait. And you came in every morning in your coat, and you looked, and it was a bean. And on the Thursday it had split. And there was a little white thing. And everybody was called over. And it went down, and it had a look round, and then another bit came out and went up, and it had never been told which was which. You could turn the jar over, and it would think about it, and turn round. And mine was the biggest. I am only telling you what the ruler said. I took it home on the bus, and I held it all the way. Fly in over the rim, down inside the roll, round the light, and out past the bean. Mind the label. It is a bit wet."
ORIGIN = {
    "maker": "a sunny windowsill, a wet roll of blotting paper, and thirty names",
    "today": "a flora starts in the dark, on its own",
    "needs": "a flora that did it in front of the whole class",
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
    R_ = 700
    glass = lambda a, y, k=0: P((R_ + k) * math.cos(a), y, (R_ + k) * math.sin(a))
    w.part = "great glass"                                      # you have to be able to see
    for i in range(26):
        a = math.tau * (i + 0.5) / 26
        run = [glass(a, y) for y in np.linspace(-640, 560, 22)]
        run = [p for p in run if ok(p) and clear(p, 260)]
        for x, y in zip(run, run[1:]):
            if np.linalg.norm(y - x) < 70 and i % 2 == 0:
                w.plate((x + y) / 2, W.unit(P(x[0], 0, x[2])), U, (16, 10, np.linalg.norm(y - x) * 0.9), second)
    for y, k, wd in ((-660, -10, 60), (-560, 6, 26), (470, 8, 26), (560, 20, 44), (625, 24, 44), (690, 10, 40)):
        for i in range(72):                                     # and a screw at the top, for the lid
            a = math.tau * i / 72; p = glass(a, y + (18 * math.sin(a) if 540 < y < 650 else 0), k)
            if ok(p):
                w.plate(p, P(math.cos(a), 0, math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (wd, 9, 58), second)
    w.part = "great paper"                                      # pink, and quite wet
    def roll(s, y):
        a = 2.35 + 5.3 * s; r = 500 + 110 * s + 9 * math.sin(9 * a)
        return P(r * math.cos(a), y - 20 * math.sin(5 * s), r * math.sin(a))
    ss, ys = np.linspace(0, 1, 60), np.linspace(-560, 500, 22)
    T.sheet(w, roll, ss, ys, leaf_, thick=5, skip=lambda i, j: not ok(roll(mid(ss, i), mid(ys, j))) or (i + 2 * j) % 17 == 0)
    # the bean, down the side, where everybody can see
    c = P(-120, -150, 640); ax = W.unit(P(0.86, 0.50, 0.0)); up = W.unit(P(-0.50, 0.86, 0.0))
    w.part = "great bean"
    def skin(e, s=1.0):
        x, y, z = e
        return c + ax * x * 190 * s + up * (y * 124 + 46 * (1 - x * x) - 22) * s + G * z * 56 * s
    for i, e in enumerate(W.fibonacci(150)):
        e = P(*e)
        if abs(e[0] - 0.12) < 0.09 and e[1] < 0.55:
            continue                                            # it had split, on the Thursday
        p = skin(e)
        n_ = W.unit(ax * e[0] / 190 + up * e[1] / 124 + G * e[2] / 56)
        if ok(p):
            w.plate(p, n_, T.round_about(n_, i), (36, 34, 36), subject)
    w.part = "great eye"                                        # where it was joined on
    for m in range(5):
        b = -0.5 + 0.25 * m; p = c + ax * (196 + 6 * math.cos(3 * b)) + up * (60 * b * 1.6 + 10) + G * 20
        w.plate(p, W.unit(ax + 0.4 * G), up, (30, 16, 26), leaf_)
    o0 = c + ax * 20 - up * 120 + G * 20
    w.part = "great root"                                       # it had a look round
    run = [o0 + P(50 * math.sin(3.4 * t) - 40 * t, -330 * t, 14 * math.sin(4 * t)) for t in np.linspace(0, 1, 18)]
    run = [p for p in W.resample(run, 30) if ok(p)]
    T.stem(w, run, lambda t: 38 - 28 * t, 8, 30, second, thick=11)
    for k in range(2, len(run) - 1):
        for z in (-1, 1):
            for m in range(3):
                h = W.unit(P(z, -0.35 - 0.12 * k % 0.4, 0.12 * m)); p = run[k] + h * (52 + 34 * m) - U * 8 * m * m
                if ok(p) and k % 2:
                    w.part = "great root hairs"; w.plate(p, G, h, (9, 9, 32), second)
    w.part = "great shoot"                                      # and then another bit came out and went up
    run = [P(-40, -110, 700), P(70, -40, 742), P(150, 160, 756), P(140, 420, 748), P(170, 640, 700), P(270, 800, 600), P(390, 780, 540)]
    pts = []
    for q in range(len(run) - 1):
        p0, p1, p2, p3 = run[max(0, q - 1)], run[q], run[q + 1], run[min(len(run) - 1, q + 2)]
        for t in np.linspace(0, 1, 8, endpoint=False):
            pts.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    run = [p for p in W.resample(pts, 34) if ok(p)]
    T.stem(w, run, lambda t: 44 - 10 * t, 8, 34, subject, thick=26)
    w.part = "great first leaves"
    tip = run[-1]
    for q in range(5):
        h = W.unit(P(0.55 + 0.3 * math.cos(1.3 * q), -0.55 + 0.42 * q, 0.35 * math.sin(2.2 * q))); L = 230 - 18 * abs(q - 2)
        if ok(tip + h * L * 0.9):
            T.leaf(w, tip + h * 16, h, W.unit(G + 0.3 * U - h * (h @ (G + 0.3 * U))), L, 66, subject, fold=0.2, thick=26)
    w.part = "great label"                                      # you wrote your name on
    for i in range(6):
        for j in range(3):
            a = math.pi / 2 - 0.92 + 0.085 * i; p = glass(a, 160 + 66 * j, 26)
            if ok(p):
                w.plate(p, P(math.cos(a), 0, math.sin(a)), U, (60, 14, 62), leaf_)
    for i in range(9):
        a = math.pi / 2 - 0.90 + 0.052 * i; p = glass(a, 226 + 22 * math.sin(2.4 * i), 48)
        w.part = "great name"
        if ok(p):
            w.plate(p, P(math.cos(a), 0, math.sin(a)), W.unit(U + (0.7 if i % 2 else -0.7) * P(-math.sin(a), 0, math.cos(a))), (12, 10, 66), subject)
    w.part = "sill"
    for i in range(-10, 11):
        for j in range(-5, 7):
            p = P(i * 100, -790 + 4 * ((i * 7 + j * 3) % 5), j * 92)
            if ok(p) and clear(p, 240):
                w.plate(p, U, S, (86, 10, 95), second)
    for q, (s, g_) in enumerate(((-960, -230), (930, -250), (-820, -560), (800, -570))):   # everybody had one
        cc = P(s, -560, g_); w.part = "others"
        for y in (-190, -80, 40, 150):
            for i in range(16):
                a = math.tau * i / 16; p = cc + P(120 * math.cos(a), y, 120 * math.sin(a))
                if ok(p):
                    w.plate(p, P(math.cos(a), 0, math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (22, 12, 44), second)
        st = [cc + P(20 * math.sin(3 * t), -120 + (300 + 90 * q) * t, 40) for t in np.linspace(0, 1, 9)]
        st = [p for p in st if ok(p)]
        if len(st) > 2:
            w.rod(st, 34, 34, 34, subject)
            for z in (-1, 1):
                h = W.unit(P(z, 0.5, 0.2)); w.plate(st[-1] + h * 50, W.unit(np.cross(h, G)), h, (54, 26, 90), subject)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great name", "great label", "great eye", "great bean", "great root", "great shoot", "great first leaves")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-50, 120, 1100).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-560, 420, 850).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(420, 900, 440).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(330, -260, 1030).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Potterswheel", "membrane": "Threeturnsandstop", "cytoplasm": ("Glowflies", "layers"), "sky": "Pantry"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Haircap", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ladybird", "Charge"), ("Midge", "Space"), ("Wisp", "Time"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Bee", "Time"))]
HIVES = []
