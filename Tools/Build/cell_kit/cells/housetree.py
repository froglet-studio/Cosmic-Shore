"""A house with the whole front off, like a dolls house, and a tree growing up through every floor of it and out of the roof, with the core where the landing used to be.

They have been asked about it and they have decided to keep it.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "housetree"
SEED = 4351
NAME = "We Have Decided to Keep It"
DESCRIPTION = "It came up behind the sofa. It was about so big, and it had two leaves on, and she said, oh, leave it. And they went on holiday. And now it is in the front room, and the back bedroom, and the back bedroom of the people upstairs, who turned out to be them. The bath has got a branch in it. The bath has got him in it as well, and they have come to an arrangement. You cannot shut the landing. You cannot find the landing. In the autumn you do the stairs with a rake. And a man came round from the council with a form, and there was a box for loft, and a box for conservatory, and he stood and looked up for a long time, and he put his pen away, and he said, is that a woodpecker. Fly in at the front, there is no front, round the light, up past the bath, and out through the roof with the rest of it. Wipe your feet."
ORIGIN = {
    "maker": "a man in the bath",
    "today": "a flora has the small room at the top",
    "needs": "a flora that pays rent",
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
    X = -S; B = -430; WX = 780; Z0, Z1 = -470, 210; fl = (-640, -150, 330)
    near = lambda p, r: np.linalg.norm(p) < r
    def slab(f, us, vs, dom, th, tag):                          # floors and walls, with a bite out of them
        w.part = tag; T.sheet(w, f, us, vs, dom, lambda i, j: near(f((us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2), 505 + 34 * math.sin(3 * i + 2 * j)), th)
    for k, y in enumerate(fl):
        slab(lambda u, v, y=y: X * u + G * v + U * y, np.linspace(-WX, WX, 25), np.linspace(Z0, Z1, 11), lambda i, j: second, 15, "great floors")
    for s in (-1, 1):
        slab(lambda u, v: X * s * WX + G * u + U * v, np.linspace(Z0, Z1, 10), np.linspace(-640, 400, 15), lambda i, j: subject, 14, "great walls")
        slab(lambda u, v: X * s * (890 - 800 * v) + G * u + U * (372 + 440 * v), np.linspace(Z0 - 40, Z1 + 40, 11), np.linspace(0, 0.80 if s < 0 else 0.62, 12), lambda i, j: subject, 14, "great roof")
    slab(lambda u, v: X * u + G * Z0 + U * v, np.linspace(-WX, WX, 23), np.linspace(-640, 400, 15), lambda i, j: subject if (j // 1) % 7 and i % 8 != 3 else second, 12, "great back wall")
    NL = 9
    def limb(pts, r0, r1, tag="great limbs"):
        q = W.resample(pts, 30); q = [p if np.linalg.norm(p) > 455 else W.unit(p) * 455 for p in q]; T.stem(w, np.array(q), lambda u: r0 + (r1 - r0) * u, 6, 32, second, thick=8)
    w.part = "great trunk"; T.stem(w, W.resample([U * -1060 + X * 20, U * -900 - X * 10, U * -660, U * -500], 30), lambda u: 150 - 70 * math.sin(math.pi * u) + 20 * u, 14, 32, second, thick=13)
    ends = []
    for i in range(NL):                                         # it came up behind the sofa
        v = math.tau * (i + 0.5) / NL; d = X * math.cos(v) + G * math.sin(v) * 0.92; tw = 0.35 * math.sin(2 * i); d2 = X * math.cos(v + tw) + G * math.sin(v + tw)
        w.part = "great limbs"; e = d2 * (330 + 60 * math.sin(3 * i)) + U * (690 + 60 * math.sin(2 * i + 1)); limb([d * 90 - U * 500, d * 330 - U * 360, d * 470 + U * 0, d2 * 400 + U * 300, d2 * 220 + U * 520, e], 30, 15); ends.append(e)
        if i % 2 == 0 and abs(math.cos(v)) > 0.3:                    # and the back bedroom
            o = math.copysign(1, math.cos(v)); p0 = d * 470 + U * 20; ee = X * o * (900 if i % 4 else 640) + G * 60 + U * (150 + 60 * math.sin(i)); w.part = "great limbs"; limb([p0, (p0 + ee) / 2 + U * 50, ee], 20, 12)
            for k in range(26):
                z = np.asarray(W.fibonacci(26)[k]); p = ee + (z[0] * X + z[1] * U + z[2] * G) * 70; w.part = "leaves"; w.plate(p, W.unit(p - ee + 20 * T.round_about(W.unit(p - ee), k)), T.round_about(W.unit(p - ee), 2 * k), (30, 11, 38), leaf_)
    for i, e in enumerate(ends + [U * 860]):                    # and out of the roof
        for k, z in enumerate(W.fibonacci(96)):
            z = np.asarray(z); r = 172 if i < NL else 190; ce = e + W.unit(e) * 70 if i < NL else e; p = ce + (z[0] * X + 0.8 * z[1] * U + z[2] * G) * r * (1 + 0.1 * math.sin(4 * k + i)); n = W.unit(p - ce)
            if 520 < np.linalg.norm(p) < 1110 and not any(np.linalg.norm(p - q - W.unit(q) * 70) < 150 for j, q in enumerate(ends) if j != i):
                w.part = "great leaves"; w.plate(p, W.unit(n + 0.3 * T.round_about(n, 2.1 * k)), T.round_about(n, 2.1 * k + 1), (36, 12, 46), leaf_)
    def box(x, y, z, a, b, c, dom, tag):
        w.part = tag; p = X * x + U * (y + b / 2 + 14) + G * z; solid(p, (X, U, G), (a / 2, b / 2, c / 2), max(8, int((a * b + b * c + a * c) / 1500)), (34, 12, 34), lambda e: dom, tag)
    bx, by = -620, fl[1] + 14                                   # they have come to an arrangement
    w.part = "great bath"; T.sheet(w, lambda u, v: X * (bx + (128 - 22 * (1 - v)) * math.cos(u)) + G * (40 + (74 - 20 * (1 - v)) * math.sin(u)) + U * (by + 26 + 84 * v), np.linspace(0, math.tau, 21), np.linspace(0, 1, 4), leaf_, thick=11)
    person(X * (bx - 30) + G * 40 + U * (by + 88), U, X, 0.80, (((-70, 80, 40), (-40, 160, 60)), ((74, 20, 50), (90, 10, 110))), (((-26, 10, 90), (-26, -20, 150)), ((26, 40, 80), (26, 60, 150))), subject, True, subject, subject, subject, "great bather")
    box(630, fl[1], -60, 230, 60, 330, leaf_, "beds"); box(630, fl[1] + 60, -190, 180, 34, 70, subject, "pillows")
    box(-610, fl[0], -20, 260, 70, 130, leaf_, "sofas"); box(-610, fl[0] + 66, -80, 260, 80, 40, leaf_, "sofas")
    w.part = "tables"; w.plate(X * 600 + U * (fl[0] + 122) + G * 20, U, X, (190, 13, 230), leaf_)
    for sx in (-1, 1):
        for sz in (-1, 1):
            w.plate(X * (600 + 90 * sx) + U * (fl[0] + 66) + G * (20 + 70 * sz), X, U, (17, 17, 88), second)
    h = X * 470 + G * 120 + U * (fl[0] + 14 + 176 * 0.8); person(h, U, W.unit(-X + 0.6 * G), 0.8, (((-60, 60, 60), (-40, 40, 130)), ((60, 60, 60), (40, 40, 130))), (((-26, -88, 4), (-30, -172, 0)), ((26, -88, 4), (30, -172, 0))), leaf_, True, subject, second, second, "great raker")
    for i in range(26):
        a = i * W.GOLDEN; w.sow(X * math.cos(a) * 640 * ((i * 0.7549) % 1) ** 0.5 + G * (math.sin(a) * 300 - 100) + U * (fl[i % 2] + 30), U, W.BED)
    first(w, "tables")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-40, 20, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-760, 60, 780).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 900, 560).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(420, -560, 860).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Stairwell", "membrane": "Rooftops", "cytoplasm": ("Leaf", "even"), "sky": "Notbythehair"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "StarMoss", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Time"), ("Squirrel", "Space"), ("Owl", "Mass"),
    ("Silverfish", "Charge"), ("Moth", "Space"), ("Duliticola", "Time"))]
HIVES = []
