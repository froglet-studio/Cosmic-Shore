"""One birch with a witches broom in it, a great tangle of twigs round the core that the tree grew by accident, and a pair of striped legs and a hat sticking out, and a cat waiting on the bough.

She was only stopping for a minute.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "witchesbroom"
SEED = 3701
NAME = "She Has Parked It"
DESCRIPTION = "It is a thing trees get. It gets something in a bud, and the bud does not know when to stop, and it goes on and on putting out twigs, hundreds of them, in one place, like somebody who has been asked about their holiday. And it does not hurt the tree. And they call it a witches' broom. And people said it was where they left them. They said, do not cut it down, she will want it on Thursday. And nobody ever saw anybody. But I will tell you what I saw. I saw a pair of legs. And they had stripes on. And there was a hat, it was coming out of the top, and it was going slowly up and down. She was asleep. And there was a cat on the bough, sat up straight, with a face like a person in a car waiting for somebody in a shop. And I said good evening. And it said nothing, but it looked at the time. Fly in at the bottom of the twigs, round the light, up through the brim, and out past the cat. It is fine. She is nearly done."
ORIGIN = {
    "maker": "a birch, a bud that did not know when to stop, and a long flight home",
    "today": "a flora puts out one twig where one twig is wanted",
    "needs": "a flora that put out nine hundred, and it turned out that somebody could use them",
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
    foot = P(-60, -540, -30); up = W.unit(P(0.10, 1, 0.06)); xa, ya = W.tangent_pair(up)
    w.part = "great twigs"                                      # like somebody asked about their holiday
    for i in range(470):
        a = i * W.GOLDEN; f = math.sqrt((i + 0.5) / 470); th = 0.42 + 1.02 * f; h = xa * math.cos(a) + ya * math.sin(a)
        if h @ G > 0.45 and f > 0.48 and abs(h @ S) < 0.75 and i % 5:
            continue
        L = 980 + 260 * ((i * 0.7549) % 1) - 260 * f; run = []
        for t in np.linspace(0.05, 1, 15):
            lat = th * min(1, 1.9 * t) * (1 - 0.40 * max(0, t - 0.45)); p = foot + (up * math.cos(lat) + h * math.sin(lat)) * L * t
            r = np.linalg.norm(p); lo = 474 + 90 * ((i * 0.5698) % 1); p = p * max(1, lo / r); run.append(p + T.round_about(up, 3 * i) * 14 * math.sin(7 * t + i))
        run = [p for p in run if ok(p) and np.linalg.norm(p) < 1060]
        if len(run) > 4:
            for a_, b_ in zip(run, run[1:]):
                m = (a_ + b_) / 2; w.plate(m, W.unit(m), W.unit(b_ - a_), (12, 8, np.linalg.norm(b_ - a_) * 0.93), second if i % 5 else leaf_)
    w.part = "great knot"                                       # where it started
    solid(foot - U * 10, (xa, up, ya), (150, 95, 150), 150, (42, 6, 42), leaf_, "great knot")
    tr = [P(-660 + 90 * math.sin(2 * t), -780 + 1640 * t, -330 + 60 * t) for t in np.linspace(0, 1, 60)]; tr = [p for p in W.resample(tr, 36) if ok(p) and np.linalg.norm(p) < 1085]
    w.part = "great birch"
    T.stem(w, tr, lambda t: 96 - 42 * t, 13, 36, lambda k, i: second if (k * 5 + i * 3) % 17 < 2 else leaf_, thick=7)
    bo = lambda t: P(-650 + 1330 * t, -560 - 120 * math.sin(math.pi * t) + 90 * t, -280 + 780 * t)
    bg = [p for p in W.resample([bo(t) for t in np.linspace(0, 1, 60)], 36) if ok(p) and np.linalg.norm(p) < 1085]
    w.part = "great bough"; T.stem(w, bg, lambda t: 62 - 30 * t, 10, 36, leaf_, thick=4)
    # her legs, out of the side
    for z in (-1, 1):
        a = P(430, 250 + 34 * z, 330 + 40 * z); b = P(700, 210 + 30 * z, 520 + 45 * z); c = P(815, -30 + 22 * z, 560 + 60 * z); run = W.resample([a, (a + b) / 2 + U * 16, b, (b + c) / 2 + W.unit(b) * 14, c], 34)
        w.part = "great stockings"
        T.stem(w, run, lambda t: 43 - 13 * t, 10, 34, lambda k, i: subject if k % 2 else second, thick=28)
        f = W.unit(P(0.45, -0.25, 0.85)); u_ = W.unit(np.cross(np.cross(f, U), f)); w.part = "great boots"
        for m in range(6):
            p = c - U * 34 + f * (-22 + 30 * m) + u_ * (0 if m < 4 else 14 * (m - 3) ** 1.5)
            for s in (-1, 1):
                if ok(p):
                    w.plate(p + np.cross(f, u_) * s * (17 - 1.8 * m), W.unit(np.cross(f, u_) * s + 0.5 * u_), f, (54 - 6 * m, 24 - 2 * m, 28), leaf_)
    # and the hat
    hc = P(-90, 700, 150); hu = W.unit(P(-0.16, 1, 0.25)); hx, hy = W.tangent_pair(hu); w.part = "great hat"
    for k, r in enumerate((150, 192, 234)):
        m = int(math.tau * r / 44)
        for i in range(m):
            b = math.tau * (i + 0.5 * (k % 2)) / m; h = hx * math.cos(b) + hy * math.sin(b); p = hc + h * r + hu * (16 * math.sin(2 * b) * k * 0.6)
            if ok(p):
                w.plate(p, hu, h, (41, 32, 40), subject)
    for k in range(9):
        r = 124 * (1 - k / 9.6); y = 24 + 33 * k; m = max(4, int(math.tau * r / 38)); ax = hc + hu * y + hx * 0.9 * max(0, k - 4) ** 2 * 5
        for i in range(m):
            b = math.tau * i / m; h = hx * math.cos(b) + hy * math.sin(b); p = ax + h * r
            if ok(p) and np.linalg.norm(p) < 1095:
                w.plate(p, W.unit(h + 0.38 * hu), W.unit(hu - 0.38 * h), (math.tau * r / m * 0.9, 28, 32), second if k == 1 else subject)
    # and the cat, with a face like a person in a car
    ct = bo(0.79) + U * 48; fz = W.unit(P(0.25, 0, 1)); fx = np.cross(U, fz)
    solid(ct + U * 92, (fx, U, fz), (66, 100, 70), 130, (31, 26, 31), subject, "great cat")
    hd = ct + U * 225 + fz * 26; solid(hd, (fx, U, fz), (72, 60, 60), 104, (28, 24, 28), subject, "great cat head")
    for z in (-1, 1):
        w.part = "great cat ears"
        for m in range(3):
            w.plate(hd + fx * z * (44 + 5 * m) + U * (62 + 23 * m), fz, U, (44 - 15 * m, 15, 24), subject)
        w.part = "great cat eyes"
        w.plate(hd + fx * z * 28 + U * 8 + fz * 71, fz, fx, (26, 14, 36), leaf_); w.plate(hd + fx * z * 28 + U * 8 + fz * 86, fz, U, (9, 12, 26), second)
        w.part = "great cat paws"
        w.plate(ct + fx * z * 26 + fz * 78 + U * 18, U, fz, (36, 24, 52), subject)
        w.part = "great cat whiskers"
        for m in (-1, 0, 1):
            w.plate(hd + fx * z * 96 - U * (18 + 13 * m) + fz * 52, fz, W.unit(fx * z - U * 0.25 * m), (7, 8, 66), second)
    w.part = "great cat eyes"; w.plate(hd - U * 14 + fz * 73, fz, fx, (13, 14, 18), leaf_)
    w.part = "great cat tail"
    run = W.resample([ct + U * 24 - fz * 62, ct - fz * 120 - U * 40, ct - fz * 125 - U * 170, ct - fz * 75 - U * 250, ct - fz * 20 - U * 235], 30)
    for a, b in zip(run, run[1:]):
        if ok((a + b) / 2):
            w.plate((a + b) / 2, fx, W.unit(b - a), (30, 28, np.linalg.norm(b - a) * 0.95), subject)
    for i in range(9):                                          # more birches
        a, r = i * W.GOLDEN + 1.0, 860 + 130 * ((i * 0.7549) % 1); s, g_ = r * math.cos(a), r * math.sin(a); top = math.sqrt(max(0, 1085 ** 2 - r * r)); run = [P(s, y, g_) for y in np.arange(land(s, g_) + 24, top, 40)]
        if len(run) < 5 or not all(clear(p, 330) for p in run) or min(np.linalg.norm(p - q) for p in run for q in tr) < 200:
            continue
        w.part = "birches"; T.stem(w, run, lambda t: 33, 7, 38, lambda k, i: second if (k * 5 + i * 3) % 17 < 2 else leaf_, thick=6)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great cat eyes", "great cat whiskers", "great cat ears", "great cat head", "great cat", "great cat paws", "great cat tail", "great boots", "great stockings", "great hat", "great knot")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(120, 160, 1090).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(720, 330, 790).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-420, 900, 440).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-300, -360, 1000).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Pumpkins", "membrane": "Bats", "cytoplasm": ("Broomcupboard", "streams"), "sky": "Tallclocks"}
FLORA = [
    {"species": "Haircap", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "CottonGrass", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Flittermouse", "Time"), ("Flittermouse", "Space"), ("Moth", "Charge"), ("Wisp", "Mass"), ("Beetle", "Mass"), ("Midge", "Time"))]
HIVES = []
