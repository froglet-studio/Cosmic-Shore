"""One tree in a jumper, knitted on in the night, roll neck, ribbed cuffs on two of its boughs and a pattern across the chest, with a hole in the front where the core shows, and the needles still in the ball.

Nobody saw her do it.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "treejumper"
SEED = 3733
NAME = "She Thought It Looked Cold"
DESCRIPTION = "She had done all of us. She had done my dad, and she had done the dog, and she did one for the teapot. And there was wool left. And she could see it from the window, stood out there with nothing on since October. And she did not say anything to anybody. But we could hear her going, in the evenings, tick, tick, tick, and it was getting longer and longer, and I said who is that for, and she said, somebody with long arms. And in the morning it had it on. It had a roll neck. It had a pattern across the front with the snow on, and it fitted. She had been out there at night with a tape measure and a stepladder. And people came. And the man from the council came, and he had a form. And he looked at it for a while, and he asked her if she did hats. Fly in at the hole in the front, round the light, up inside, and out of the neck. Leave the hole. She is coming back to do that."
ORIGIN = {
    "maker": "a cold snap, a grandmother with wool left over, and a stepladder",
    "today": "a flora gives up all its clothes just when it needs them",
    "needs": "a flora that somebody noticed",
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
    R = lambda a, y: 610 + 26 * math.sin(2 * a) + 46 * max(0, (-300 - y) / 300) + 10 * math.sin(0.02 * y)
    ax = lambda a: P(math.cos(a), 0, math.sin(a)); hole = lambda a, y: ((((a - math.pi / 2 + math.pi) % math.tau - math.pi) * 610 / 335) ** 2 + ((y + 10) / 375) ** 2)
    ns = 66; hy = 43; j0, j1 = -15, 15
    def shade(i, j):                                            # with the snow on
        y = hy * j
        if j < j0 + 4 or j > j1 - 3:
            return leaf_ if i % 2 else second
        jj = j - 11
        if -2 <= jj <= 1 or j in (-9, -8):
            return subject if (i + j) % 4 in (0, 1) else second
        if -7 <= j + 0 <= 7:
            k = (i % 11) - 5; v = j; f = (abs(k) == abs(v % 11 - 5)) or k == 0 or v % 11 == 5
            return subject if f and abs(k) < 5 else leaf_
        return leaf_
    w.part = "great jumper"                                     # tick, tick, tick
    for j in range(j0, j1 + 1):
        for i in range(ns):
            a = math.tau * (i + 0.5) / ns; y = hy * j; h = hole(a, y)
            if h < 1:
                continue
            o = ax(a); t = np.cross(U, o); r = R(a, y) + (12 if (j < j0 + 4) and i % 2 else 0); p = o * r + U * y
            if not ok(p):
                continue
            wd = math.tau * r / ns; dm = shade(i, j)
            for z in (-1, 1):                                   # every stitch a little V
                w.plate(p + t * z * wd * 0.245, W.unit(o + 0.22 * t * z), W.unit(U + t * z * 0.42), (wd * 0.36, 15, hy * 1.02), dm)
    w.part = "great loose ends"                                 # leave the hole
    for q in range(15):
        b = math.tau * q / 15; a = math.pi / 2 + 335 / 610 * math.cos(b) * 0.97; y = -10 + 375 * math.sin(b) * 0.97; o = ax(a); L = 60 + 34 * math.sin(3.1 * q); d = W.unit(-(np.cross(U, o)) * -math.cos(b) * 0.7 - U * math.sin(b) * 0.8 - U * 0.5)
        run = [o * (R(a, y) + 26 + 18 * math.sin(3 * t)) + U * y + d * L * t for t in np.linspace(0, 1, 5)]
        if all(ok(p) for p in run):
            w.rod(run, 13, 13, 22, subject)
    w.part = "great neck"                                       # a roll neck
    for k in range(7):
        b = math.pi * (k / 6.0) ; y = 735 + 64 * math.sin(b) - 34 * (k > 3); r = 415 + 118 * (1 - math.cos(b)) / 2
        for i in range(48):
            a = math.tau * i / 48; p = ax(a) * r + U * y
            if ok(p) and np.linalg.norm(p) < 1095:
                w.plate(p, W.unit(U * math.sin(b) + ax(a) * -math.cos(b) + 0.01 * U), W.unit(np.cross(np.cross(U, ax(a)), U * math.sin(b) - ax(a) * math.cos(b)) + 0.001 * U), (math.tau * r / 48 * 0.80, 17, 40), leaf_ if i % 2 else second)
    w.part = "great shoulders"
    for k in range(5):
        y = 672 + 17 * k; r = 604 - 42 * k
        for i in range(ns):
            a = math.tau * (i + 0.5) / ns; p = ax(a) * r + U * y
            if ok(p):
                w.plate(p, W.unit(U + 0.4 * ax(a)), W.unit(ax(a) - 0.4 * U), (math.tau * r / ns * 0.82, 15, 40), leaf_ if k % 2 else subject)
    for z in (-1, 1):                                           # somebody with long arms
        arm = lambda t: P(z * (655 + 250 * t), 250 + 420 * t - 90 * t * t, 130 + 70 * math.sin(2 * t)); run = [p for p in W.resample([arm(t) for t in np.linspace(0, 1, 40)], 34) if ok(p) and np.linalg.norm(p) < 1085]; L = len(run); cut = int(L * 0.66)
        w.part = "great sleeves"; T.stem(w, run[:cut], lambda t: 112 - 20 * t, 15, 34, lambda k, i, cut=cut: (leaf_ if i % 2 else second) if k > cut - 5 else (subject if k % 6 in (2, 3) and (i + k) % 3 else leaf_), thick=15)
        w.part = "great hands"; T.stem(w, run[cut - 1:], lambda t: 58 - 14 * t, 9, 34, second, thick=13, furrow=0.1)
        for q in range(5):
            d = W.unit(W.unit(run[-1] - run[-3]) + 0.75 * T.round_about(W.unit(run[-1] - run[-3]), 1.26 * q)); tw = [run[-1 - q % 3] + d * (40 + 150 * t) + U * 26 * t * t for t in np.linspace(0, 1, 7)]
            w.part = "fingers"
            for a_, b_ in zip(tw, tw[1:]):
                if ok((a_ + b_) / 2) and np.linalg.norm(b_) < 1092:
                    w.plate((a_ + b_) / 2, G, W.unit(b_ - a_), (19, 17, 24), second)
    w.part = "great feet"                                       # it goes in at the ground with nothing on
    for q in range(8):
        a = math.tau * q / 8 + 0.2; run = [P(math.cos(a) * r, land(math.cos(a) * r, math.sin(a) * r) + 36, math.sin(a) * r) for r in np.linspace(560, 860, 9)]; run = [p for p in W.resample(run, 34) if ok(p) and clear(p, 200)]
        if len(run) > 3:
            T.stem(w, run, lambda t: 46 - 28 * t, 8, 34, second, thick=12)
    c = P(430, land(430, 800) + 118, 800); w.part = "great wool"
    for k in range(3):                                          # and the needles still in it
        n_ = W.unit((P(0.2, 1, 0.3), P(1, 0.2, 0.5), P(-0.5, 0.35, 1))[k]); x, y = W.tangent_pair(n_)
        for h in (-52, 0, 52):
            r = math.sqrt(104 ** 2 - h * h) + 9 * k; m = int(math.tau * r / 40)
            for i in range(m):
                d = x * math.cos(math.tau * i / m) + y * math.sin(math.tau * i / m); p = c + n_ * h + d * r
                if ok(p):
                    w.plate(p, d, np.cross(n_, d), (24, 14, 37), subject)
    for z in (-1, 1):
        d = W.unit(P(0.55 * z, 0.85, 0.1)); w.part = "great needles"; w.rod([c + d * t for t in np.linspace(128, 330, 8)], 15, 15, 28, second); solid(c + d * 348, (S, U, G), (20, 20, 20), 12, (20, 11, 20), leaf_, "great needles")
    w.part = "great yarn"; a = math.pi / 2 - 0.20; e = ax(a) * 690 - U * 395; run = W.resample([c + P(-60, 20, -110), P(330, land(330, 740) + 40, 660), P(200, land(200, 720) + 34, 720), e], 28)
    for a_, b_ in zip(run, run[1:]):
        if ok((a_ + b_) / 2):
            w.plate((a_ + b_) / 2, U, W.unit(b_ - a_), (14, 14, 26), subject)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great needles", "great wool", "great yarn", "great loose ends")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(90, 170, 1095).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-740, 360, 740).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(420, 900, 440).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(300, -340, 1010).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Longneck", "membrane": "Cloudrepairs", "cytoplasm": ("Needles", "streams"), "sky": "Snowmen"}
FLORA = [
    {"species": "Haircap", "element": "Space", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "CottonGrass", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Moth", "Space"), ("Wisp", "Time"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Flittermouse", "Space"))]
HIVES = []
