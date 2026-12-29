"""A forest with the river up to its armpits, seen from underneath, with pink dolphins going in and out between the trunks and a canoe going over the top.

The fish have come for the fruit.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "floodedforest"
SEED = 4057
NAME = "It Comes Up Forty Feet"
DESCRIPTION = "It does it every year. It starts at the bottom, and it is only wet feet, and everybody says it will not come any higher. And then it is up to the knees. And then somebody's front door is a hole in a tree with a fish looking out of it. And the monkeys go upstairs, and the ants all hold hands and make a raft, and the river just comes in and has a look round. And there are dolphins. There are pink ones. And they have got no business in a wood at all, and they are having a lovely time. They go in and out, they are playing it, whoever touches a tree is out. And there is a fish as big as a man, and he only eats figs. He is waiting. He is looking up. And there is a plop. And that up there, that long thing, that is the bottom of a boat, and there is a man in it, and he is picking the flowers off the top of a tree. Fly in under the boat, round the light, in and out of the trees, and up through the roof. You will not need to hold your breath. It is only until June."
ORIGIN = {
    "maker": "a very long river, and six months of somebody else's rain",
    "today": "a flora keeps its feet dry",
    "needs": "a flora that stands in it for half the year and feeds the fish",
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
    WL = 520; big = []
    for i in range(17):                                         # up to the armpits
        a = i * W.GOLDEN + 0.35; r = 470 + 400 * ((i * 0.7549) % 1); b = P(math.cos(a) * r, 0, math.sin(a) * r)
        if (b @ G > 430 and abs(b @ S) < 260) or any(np.linalg.norm(b - q) < 230 for q in big):
            continue
        big.append(b); g0 = land(b @ S, b @ G); R = 46 + 26 * ((i * 0.5698) % 1); e = T.round_about(U, i); tp = math.sqrt(max(0, 1075 ** 2 - r * r)); pts = [b + U * y + e * 30 * math.sin((y + 560) / 260 + i) for y in np.arange(g0 + 24, min(tp, 760), 44)]; w.part = "great trunks"; pts = [p for p in pts if ok(p)]
        if len(pts) < 4:
            continue
        T.stem(w, pts, lambda t: R * (1.1 - 0.35 * t), 9, 44, leaf_, thick=7)
        for m in range(5):                                      # wet feet
            v = math.tau * m / 5 + i; o = P(math.cos(v), 0, math.sin(v)); y0 = 250 + 60 * (m % 3); q = [b + U * (g0 + y0) + o * R * 0.9, b + U * (g0 + y0 * 0.62) + o * (R + 62), b + U * (g0 + 26) + o * (R + 120)]; rod_(q, 24, 22, leaf_, "great stilts", 44)
        for m in range(4):
            v = math.tau * m / 4 + 1.3 * i; o = P(math.cos(v), 0.32, math.sin(v)); y = 40 + 130 * m; q = [b + U * y + o * R, b + U * y + o * (R + 90), b + U * (y + 30) + o * (R + 180)]; rod_(q, 20, 18, leaf_, "boughs", 40)
            for k in range(8):
                p = q[-1] + T.round_about(U, k * 0.785 + i) * 62 + U * 22 * math.sin(3 * k)
                if ok(p):
                    w.part = "drowned leaves"; w.plate(p, W.unit(U + 0.5 * T.round_about(U, k)), T.round_about(U, k * 0.785 + i), (34, 12, 74), second)
            if m > 1 and i % 2:
                [solid(q[-1] - U * 46 + S * 44 * (k - 0.5), (S, U, G), (23, 23, 23), 10, (21, 14, 21), subject, "figs") for k in range(2)]
    for i in range(9):                                          # the roof of it, from underneath
        rr = 130 + 105 * i; m = int(math.tau * rr / 92)
        for j in range(m):
            v = math.tau * (j + 0.5 * (i % 2)) / m; p = P(math.cos(v) * rr, WL + 16 * math.sin(rr / 70 + 2 * v), math.sin(v) * rr)
            if ok(p) and np.linalg.norm(p) < 1090 and min([np.linalg.norm(P(p @ S - b @ S, 0, p @ G - b @ G)) for b in big] + [999]) > 90 and (i + j) % 3:
                w.part = "great water"; w.plate(p, W.unit(U + 0.18 * P(math.cos(v), 0, math.sin(v)) * math.cos(rr / 70)), P(-math.sin(v), 0, math.cos(v)), (26, 10, 74), leaf_ if i % 2 else second)
    c0 = P(-40, WL + 26, 560); cd = W.unit(P(0.95, 0, -0.25)); cx = np.cross(U, cd)                # that is the bottom of a boat
    def hull(u, v):
        a = 2 * u - 1; b = 2 * v - 1; wd = 78 * math.sqrt(max(0, 1 - a * a)) + 5; return c0 + cd * a * 330 + cx * wd * math.sin(b * 1.45) - U * (64 * math.cos(b * 1.45) * (1 - 0.5 * a * a) - 70 * a ** 4)
    w.part = "great canoe"; T.sheet(w, hull, np.linspace(0, 1, 17), np.linspace(0, 1, 7), lambda i, j: subject, thick=17)
    rod_([c0 - cd * 60 + cx * 120 + U * 90, c0 - cd * 90 + cx * 140 - U * 60, c0 - cd * 110 + cx * 150 - U * 150], 17, 16, second, "great paddle", 40); w.part = "great paddle"; w.plate(c0 - cd * 122 + cx * 156 - U * 196, cx, W.unit(U + 0.2 * cd), (48, 14, 78), second)
    ma = c0 + U * 74 + cd * 10; solid(ma, (cx, U, cd), (44, 62, 36), 40, (30, 20, 31), second, "great boatman"); solid(ma + U * 98, (cx, U, cd), (36, 38, 36), 26, (25, 16, 26), leaf_, "great boatman")
    def dolphin(path, k):                                       # they are having a lovely time
        run = W.resample(path, 40 * k); n = len(run) - 1; w.part = "great dolphins"; rad = lambda t: k * (12 + 78 * math.sin(math.pi * min(1, t * 1.02) ** 0.72) ** 1.1)
        T.stem(w, run, rad, 11, 40 * k, subject, thick=16); fr_ = lambda i: (lambda d: (lambda u: (d, u, np.cross(u, d)))(W.unit(U - d * (U @ d))))(W.unit(run[min(n, i + 1)] - run[max(0, i - 1)]))
        d, u, x = fr_(0); h = run[0]; rod_([h - d * 6 - u * 12 * k, h - d * 120 * k - u * 30 * k], 26 * k, 20 * k, subject, "great snouts", 38)
        i = 2; d, u, x = fr_(i)
        for s in (-1, 1):
            w.part = "great dolphin eyes"; w.plate(run[i] + x * s * (rad(i / n) + 15) + u * 8 * k, x * s, d, (17, 14, 20), leaf_); j = int(n * 0.34); d2, u2, x2 = fr_(j); a = run[j] + x2 * s * rad(j / n) * 0.9 - u2 * 30 * k; rod_([a, a + x2 * s * 74 * k - u2 * 40 * k + d2 * 46 * k, a + x2 * s * 116 * k - u2 * 70 * k + d2 * 110 * k], 46 * k, 14, subject, "great flippers", 38)
        j = int(n * 0.52); d2, u2, x2 = fr_(j); a = run[j] + u2 * rad(j / n); rod_([a, a + u2 * 46 * k + d2 * 40 * k], 16, 60 * k, subject, "great flippers", 34); d2, u2, x2 = fr_(n); e = run[n]
        for s in (-1, 1):
            rod_([e, e + d2 * 40 * k + x2 * s * 56 * k, e + d2 * 86 * k + x2 * s * 118 * k], 48 * k, 14, subject, "great flippers", 34)
    dolphin([P(-300, -60, 760), P(-430, 120, 690), P(-520, 250, 560), P(-590, 280, 400), P(-640, 220, 240)], 1.2)
    dolphin([P(560, 300, 470), P(690, 180, 330), P(720, 20, 170), P(660, -120, 20), P(560, -190, -120)], 1.15)
    dolphin([P(-620, -60, -330), P(-690, -160, -150), P(-690, -190, 40), P(-620, -120, 210), P(-540, -10, 330)], 1.0)
    f = W.unit(P(0.62, 0.62, 0.45)); c = P(330, -330, 640); u = W.unit(U - f * (U @ f)); x = np.cross(u, f); solid(c, (x, u, f), (48, 104, 150), 92, (38, 18, 40), second, "great fig fish")                              # he only eats figs
    [rod_([c - f * 140 + u * 10 * s, c - f * 250 + u * 110 * s], 60, 14, second, "great fig fish", 44) for s in (-1, 1)]; rod_([c + u * 100 - f * 40, c + u * 150 - f * 110], 15, 60, second, "great fig fish", 38); w.part = "great fig fish eyes"; [w.plate(c + f * 100 + x * s * 50 + u * 28, x * s, u, (28, 16, 28), leaf_) for s in (-1, 1)]
    for i in range(5):                                          # and there is a plop
        q = c + f * (230 + 46 * i) + U * 20 * i; solid(q, (S, U, G), (20 - i, 20 - i, 20 - i), 8, (17, 13, 17), subject if i == 0 else leaf_, "great plop") if ok(q) else None
    for i in range(60):
        a = i * W.GOLDEN; r = 470 + 480 * ((i * 0.7549) % 1); p = P(math.cos(a) * r, -330 + 780 * ((i * 0.5698) % 1), math.sin(a) * r); d = P(-math.sin(a), 0.1, math.cos(a))
        if ok(p) and np.linalg.norm(p) < 1080:
            w.part = "little fish"; w.plate(p, T.round_about(W.unit(d), 0), W.unit(d), (18, 44, 66), second if i % 3 else subject); w.plate(p - W.unit(d) * 50, T.round_about(W.unit(d), 0), W.unit(d + 0.2 * U), (14, 40, 24), second if i % 3 else subject)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great dolphin eyes", "great snouts", "great flippers", "great dolphins", "great fig fish eyes", "great fig fish", "great boatman", "great paddle", "great canoe", "great plop")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-60, -60, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-930, -120, 560).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(60, 430, 985).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(220, -370, 1010).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Kickfromthehip", "membrane": "Riverbank", "cytoplasm": ("Minnow", "arches"), "sky": "Stagline"}
FLORA = [
    {"species": "CottonGrass", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "NestFern", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wisp", "Time"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Moth", "Time"), ("Wisp", "Space"))]
HIVES = []
