"""A bare tree with the core stuck in the top of it and everything that has been thrown up to get it down, a shoe, the other shoe, a frisbee, a football, an umbrella, a stick and a chair.

There is also a boy.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "stuckup"
SEED = 3727
NAME = "That Was to Get the Other One Down"
DESCRIPTION = "The ball was an accident. The shoe was to get the ball down. And it was a good shot, it hit it, and the ball went up a bit. And the shoe stayed there. So the other shoe was to get the shoe. And then I had no shoes on. So I threw a stick. You would think a tree would give you back a stick. And Tom had a frisbee, and he said watch this. And then Tom's mum's umbrella. And then there was a sort of a gap, while we thought, and then we did the chair. And it had all gone quite quiet up there. It looked nice. It looked like it had been shopping. And then Tom said he would go up. And he has been up there for some time. And I have been to get a bigger thing. Fly in through the branches, round the light, past the chair, and out by Tom. He says he is not stuck. He says he likes it."
ORIGIN = {
    "maker": "a playing field, one tree, and one bad kick",
    "today": "a flora lets go of everything by November",
    "needs": "a flora that has not given anything back since nineteen eighty four",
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
    tw = []
    def limb(p0, d, L, r, dep, seed):
        """It forks, and the forks fork."""
        d = W.unit(d); side = T.round_about(d, 2.4 * seed); pts = []
        for t in np.linspace(0, 1, 12):
            p = p0 + d * L * t + side * 34 * math.sin(3 * t + seed) * t + U * 40 * t * t; k = np.linalg.norm(p); pts.append(p * max(1, 545 / k) if dep else p)
        run = [p for p in W.resample(pts, 34) if ok(p) and np.linalg.norm(p) < 1085]
        if len(run) < 3:
            return
        w.part = "great limbs" if dep < 2 else "twigs"
        if dep < 2:
            T.stem(w, run, lambda t: r * (1 - 0.35 * t), 8 if dep == 0 else 6, 34, leaf_, thick=4)
        else:
            w.rod(run, r * 0.95, r * 0.95, 32, second, taper=lambda t: 1.1 - 0.5 * t)
        tw.append((run[-1], dep))
        if dep < 3:
            for z in range(3 if dep else 2):
                a = 2.4 * z + 1.3 * seed; u, v = W.tangent_pair(d); h = u * math.cos(a) + v * math.sin(a); o = W.unit(run[-1])
                limb(run[-1 - (z % 2) * min(2, len(run) - 2)], d * 0.75 + h * 0.75 + U * 0.25 + o * 0.25, L * 0.66, r * 0.60, dep + 1, seed * 1.7 + z + 1)
    w.part = "great trunk"
    tr = [P(0, y, -30) for y in np.arange(land(0, 0) + 20, -480, 34)]; tr = [p for p in tr if ok(p)]
    if len(tr) > 2:
        T.stem(w, tr, lambda t: 120, 14, 34, leaf_, thick=5, furrow=0.14)
    for q in range(6):
        a = math.pi / 2 + math.tau * (q + 0.5) / 6; o = P(math.cos(a), 0, math.sin(a)); pts = []
        for t in np.linspace(0, 1, 30):
            b = -1.35 + 1.25 * t; pts.append((o * math.cos(b) + U * math.sin(b)) * (535 + 20 * t))
        run = [p for p in W.resample(pts, 34) if ok(p)]; w.part = "great boughs"; T.stem(w, run, lambda t: 62 - 20 * t, 9, 34, leaf_, thick=5, furrow=0.1)
        limb(run[-1], U * 0.8 + o * 0.7, 270, 36, 0, q + 1.0)
        limb(run[int(len(run) * 0.6)], o * 1.0 + U * 0.35, 215, 28, 1, q + 9.0)
    def shoe(c, f, up, k):
        up = W.unit(up); f = W.unit(f - up * (f @ up)); x = np.cross(up, f); w.part = "great shoes"
        for m in range(8):
            z = -88 + 25 * m; wd = 40 + 14 * math.sin(math.pi * (m + 1) / 8.5)
            w.plate(c + (f * z - up * 34) * k, up, f, (wd * 1.9 * k, 14, 23 * k), second)
            h = 74 if m < 3 else (74 - 13 * (m - 2)); w.part = "great shoes"
            for s in (-1, 1):
                w.plate(c + (f * z + x * s * wd * 0.8 + up * (h / 2 - 20)) * k, x * s, up, (23 * k, 24, h * 0.8 * k), subject)
            if m > 2:
                w.plate(c + (f * z + up * (h - 18)) * k, W.unit(up + 0.4 * f), x, (24 * k, 13, wd * 1.3 * k), subject if m % 2 else second)
    shoe(P(470, 560, 330), P(1, -0.35, 0.5), P(0.35, 1, -0.2), 1.25)
    shoe(P(-520, 640, 210), P(-0.8, 0.5, 0.7), P(-0.4, -0.3, 0.9), 1.25)
    solid(P(-690, 250, 330), (S, U, G), (84, 84, 84), 104, (30, 27, 30), lambda e: second if (int(6 * abs(math.atan2(e[0], e[2]))) + int(5 * e[1] + 9)) % 3 == 0 else subject, "great football")
    c = P(640, 180, 480); n_ = W.unit(P(0.45, 0.55, 0.75)); x, y = W.tangent_pair(n_); w.part = "great frisbee"
    for r, m, k in ((30, 5, 10), (66, 10, 8), (102, 15, 0), (122, 18, -20)):
        for i in range(m):
            h = x * math.cos(math.tau * i / m) + y * math.sin(math.tau * i / m); w.plate(c + h * r + n_ * k, W.unit(n_ + h * (1.2 if r > 110 else 0)), np.cross(n_, h), (31, 24, math.tau * r / m * 0.88), subject)
    c = P(60, 905, -60); ax = W.unit(P(-0.45, -0.75, 0.55)); x, y = W.tangent_pair(ax); w.part = "great umbrella"   # Tom's mum's
    c = P(150, 800, 170)
    for q in range(8):
        for m in range(4):
            r = 40 + 50 * m; b = math.tau * (q + 0.5) / 8; h = x * math.cos(b) + y * math.sin(b); p = c - ax * (90 - 0.0024 * r * r) + h * r
            if ok(p) and np.linalg.norm(p) < 1092:
                w.plate(p, W.unit(-ax + h * 0.004 * r), h, (math.tau * r / 8 * 0.84, 24, 47), subject if q % 2 else second)
    w.rod([c + ax * t for t in np.linspace(-80, 150, 9)], 13, 13, 26, leaf_)
    c = P(-250, 690, 470); f = W.unit(P(-0.5, 0.35, 0.8)); up = W.unit(P(0.55, 0.75, 0.05) - f * (P(0.55, 0.75, 0.05) @ f)); x = np.cross(up, f); w.part = "great chair"   # and then we did the chair
    for i in range(4):
        w.plate(c + f * (34 * i - 51), up, x, (30, 26, 142), subject)
    for s in (-1, 1):
        for z in (-1, 1):
            w.rod([c + x * s * 62 + f * z * 58 - up * h for h in (18, 58, 98, 138)], 17, 17, 36, subject)
        w.rod([c + x * s * 62 - f * 66 + up * h for h in (18, 58, 98, 138, 170)], 17, 17, 36, subject)
    for h in (80, 118, 156):
        w.plate(c - f * 66 + up * h + f * 14, f, x, (24, 13, 118), subject)
    w.part = "great stick"; w.rod([P(-560 + 300 * t, 330 + 60 * t, 520 + 30 * math.sin(3 * t)) for t in np.linspace(0, 1, 10)], 22, 22, 32, subject)
    # Tom, who likes it
    c = P(610, 520, -110); f = W.unit(P(0.45, 0, 0.9)); x = np.cross(U, f)
    solid(c, (x, U, f), (54, 84, 44), 80, (29, 26, 30), subject, "great Tom"); hd = c + U * 134; solid(hd, (x, U, f), (50, 54, 50), 70, (26, 13, 26), lambda e: leaf_ if e[1] > 0.35 or e[2] < -0.3 else second, "great Tom head")
    for s in (-1, 1):
        w.part = "great Tom eyes"; w.plate(hd + x * s * 19 + U * 6 + f * 59, f, U, (11, 12, 15), leaf_)
        w.part = "great Tom limbs"
        for run, dm in (([c + x * s * 58 + U * 46, c + x * s * 128 + U * 76 + f * 10, c + x * s * 142 + U * 168 + f * 6], subject), ([c + x * s * 30 - U * 76 + f * 14, c + x * s * 40 - U * 84 + f * 118, c + x * s * 42 - U * 196 + f * 128], leaf_)):
            r_ = W.resample(run, 28)
            for a, b in zip(r_, r_[1:]):
                w.plate((a + b) / 2, W.unit(np.cross(b - a, x) + 0.01 * U), W.unit(b - a), (28, 26, 27), dm)
        w.plate(c + x * s * 42 - U * 212 + f * 150, U, f, (34, 26, 72), second)
    w.part = "great Tom eyes"; w.plate(hd - U * 20 + f * 57, f, x, (9, 12, 26), leaf_)
    w.part = "leaves"
    for i, (p, dep) in enumerate(tw):
        if dep == 3 and i % 2 == 0 and ok(p):
            for m in range(3):
                h = T.round_about(W.unit(p), 2.1 * m + i); w.plate(p + h * 30, W.unit(p + 0.01 * U), h, (30, 9, 48), second)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great Tom eyes", "great Tom limbs", "great Tom head", "great Tom", "great chair", "great umbrella", "great football", "great frisbee", "great stick", "great shoes")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, 330, 1050).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-660, 480, 740).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(420, 900, 440).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(260, -300, 1030).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Bootcaught", "membrane": "Foam", "cytoplasm": ("Horology", "streams"), "sky": "Sincethursday"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Siskin", "Space"), ("Bee", "Charge"), ("Wisp", "Mass"), ("Ladybird", "Mass"), ("Butterfly", "Space"))]
HIVES = []
