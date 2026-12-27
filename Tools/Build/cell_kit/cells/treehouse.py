"""A tree house, made out of a door and some fence and the side of a shed, high up in an old oak with the core sitting inside it. There is a rope ladder down from the front, and a bucket on a string, and a flag.

Somebody is looking out of the window to see who it is.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "treehouse"
SEED = 4561
NAME = "No Grown-Ups"
DESCRIPTION = "It took all of the Easter holidays. There is a door in it, and that is the floor. There is a road sign, and nobody is going to say anything about the road sign. It has been up for one winter and it only leans. There are rules, they are on a bit of card. No grown-ups. No spitting. No Kevin, and that has been crossed out, because he has got a torch. And you have to be hauled up, or you have to do the ladder, and you have to say the word, and the word is changed on Tuesdays. And last night when it was all quiet somebody went out in his slippers to get them in for their tea, and there was nobody in it. They had gone in. And he looked at it. He looked at the ladder. Fly in where the door ought to be, round the light, up through the hole in the roof, and down by the bucket. He is up there now. He has pulled the ladder up."
ORIGIN = {
    "maker": "three children, forty nails, and somebody who held the ladder",
    "today": "a flora has been made to wait at the bottom",
    "needs": "a flora knows what the word is and is going to tell",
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
    X = -S; at = lambda a: X * math.cos(a) + G * math.sin(a); FY = -470; WY = 300
    for i, (a, k) in enumerate(((-0.35, 1.0), (0.95, 0.8), (2.35, 0.9), (3.55, 1.0), (4.7, 1.05))):      # an old oak
        d = at(a); d = d if not 0.6 < a < 2.6 else W.unit(at(a) - 0.0 * G); o = at(a); side = np.cross(U, o)
        pts = [-U * 1090 + o * 60, -U * 900 + o * 150, -U * 690 + o * 480, -U * 420 + o * 830 + side * 40, -U * 60 + o * 900 + side * 70, U * 300 + o * 890, U * 620 + o * 790 - side * 50]
        if 0.6 < a < 2.6:                                       # the two at the front keep low
            pts = [-U * 1090 + o * 60, -U * 900 + o * 170, -U * 760 + o * 480, -U * 690 + o * 800, -U * 560 + o * 960]
        w.part = "great oak"; T.stem(w, W.resample(pts, 38), lambda s: 104 - 66 * s, 11, 38, second, thick=13)
        for m in range(3 if 0.6 < a < 2.6 else 7):
            q = m * W.GOLDEN; e = np.array(pts[-1]) if m < 3 else np.array(pts[-2 - (m % 2)]); c = e + (o * 0.5 + U * 0.6) * 40 + (side * math.cos(q) + U * math.sin(q)) * (0 if m == 0 else 150) + o * 60 * math.cos(2 * q)
            c = W.unit(c) * min(1030, max(880, np.linalg.norm(c))); solid(c, (X, U, G), (142, 104, 142), 74, (40, 12, 40), lambda e: leaf_, "great leaves")
    R = 610; N = 8
    for i in range(-7, 8):                                      # there is a door in it, and that is the floor
        x = 88 * i; l = math.sqrt(max(0.0, 660 ** 2 - x * x)); L = l + 34 * math.sin(3 * i)
        for a0, a1 in ((-L, L * 0.02), (L * 0.05, L)):
            rod_([X * x + G * a0 + U * FY, X * x + G * (a0 + a1) / 2 + U * FY, X * x + G * a1 + U * FY], 78, 17, subject, "great floor", 62)
    for z in (-300, 60, 420):
        rod_([X * x + G * z + U * (FY - 44) for x in (-560, 0, 560)], 34, 30, second, "great floor beams", 60)
    walls = []
    for k in range(6):                                          # some fence and the side of a shed
        a0 = math.pi / 2 + 0.62 + (math.tau - 1.24) * k / 6; a1 = a0 + (math.tau - 1.24) / 6; p0, p1 = at(a0) * R, at(a1) * R; n = W.unit((p0 + p1) / 2); t = W.unit(p1 - p0); L = np.linalg.norm(p1 - p0); m = 7
        for i in range(m):
            c = p0 + (p1 - p0) * (i + 0.5) / m; top = WY + 34 * math.sin(5 * i + 3 * k); wd = L / m * 0.90; tm = subject if (i * 3 + k * 5) % 7 else second
            for y0, y1 in (((FY + 24, -110), (150, top)) if (2 <= i <= 4 and k in (0, 2, 3, 5)) else ((FY + 24, -60), (-52, top))):
                rod_([c + U * y0, c + U * (y0 + y1) / 2, c + U * y1], 17, wd, tm, "great walls", 58) if False else None
                nn = max(1, int((y1 - y0) // 58))
                for j in range(nn):
                    y = y0 + (y1 - y0) * (j + 0.5) / nn; w.part = "great walls"; w.plate(c + U * y, n, U, (wd, 15, (y1 - y0) / nn * 0.95), tm)
        for y in (-400, 240):
            rod_([p0 + n * 30 + U * y, (p0 + p1) / 2 + n * 30 + U * (y + 8), p1 + n * 30 + U * y], 26, 22, second, "great battens", 44)
    for s in (-1, 1):                                           # and a hole in the roof
        for i in range(11):
            z = -620 + 124 * i; l0, l1 = 30, 700; y = lambda r: 668 - 0.46 * r
            for j in range(9):
                r = l0 + (l1 - l0) * (j + 0.5) / 9
                if s == 1 and 2 <= j <= 4 and 5 <= i <= 6:
                    continue
                w.part = "great roof"; w.plate(X * s * r + G * z + U * (y(r) + 14 * (i % 2)), W.unit(U + X * s * 0.46), W.unit(X * s - U * 0.46), (112, 14, 68), leaf_ if (i // 3 + j // 4) % 2 else subject)
    for z in (-640, 640):
        for s in (-1, 1):
            rod_([X * s * r + G * z * 0.99 + U * (706 - 0.46 * r) for r in (12, 360, 700)], 30, 24, second, "great battens", 48)
    pf = X * 250 + G * -420 + U * 600                            # a flag
    rod_([pf, pf + U * 170, pf + U * 340], 22, 20, second, "great flagpole", 36); w.part = "great flag"; T.sheet(w, lambda u, v: pf + U * (215 + 110 * v) + X * (14 + 250 * u) + G * 26 * math.sin(7 * u) , np.linspace(0, 1, 9), np.linspace(0, 1, 5), subject, thick=12)
    for s in (-1, 1):                                           # you have to do the ladder
        rod_([X * (-150 + 62 * s) + G * (706 + 60 * u + 26 * math.sin(5 * u)) + U * (FY + 6 - 470 * u) for u in np.linspace(0, 1, 11)], 19, 17, leaf_, "great ladder", 40)
    for k in range(9):
        u = (k + 0.7) / 9.3; w.part = "great ladder"; w.plate(X * -150 + G * (706 + 60 * u + 26 * math.sin(5 * u)) + U * (FY + 6 - 470 * u), G, X, (22, 20, 104), second)
    bk = X * 330 + G * 740; rod_([bk + U * y for y in (-440, -540, -640)], 15, 14, leaf_, "great bucket rope", 40); w.part = "great bucket"; T.sheet(w, lambda q, v: bk + U * (-770 + 110 * v) + at(q) * (48 + 20 * v), np.linspace(0, math.tau, 15), np.linspace(0, 1, 4), subject, thick=12)
    Q = 1.25; hp = at(math.pi / 2 - 0.40) * 690 + U * (FY + 30 + 172 * Q)      # to see who it is
    person(hp, U, W.unit(G + 0.2 * X), Q, (((-80, 90, 60), (-40, 170, 110)), ((84, 60, 10), (100, -10, 40))), (((-26, -88, 4), (-30, -165, 0)), ((26, -88, 4), (30, -165, 0))), leaf_, True, leaf_, subject, second, "great child")
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1060, d, W.BED)
    first(w, "great child", "great flag")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, 60, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-840, 200, 700).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 980, 500).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(640, -260, 860).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Sandcastle", "membrane": "Fourseasons", "cytoplasm": ("Dart", "even"), "sky": "Treehouses"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Fiddlehead", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Lemur", "Time"), ("Macaw", "Space"), ("StagBeetle", "Mass"),
    ("Gecko", "Charge"), ("SugarGlider", "Space"), ("Butterfly", "Time"))]
HIVES = []
