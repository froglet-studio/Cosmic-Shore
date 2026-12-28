"""One piece of broccoli as big as a hill, held up on a fork, with the core in the top of it where the wood ought to be thickest. It has got a path through it, and there is a bite out of one side.

He has been sitting there since half past five.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "broccoli"
SEED = 4451
NAME = "Here Comes the Aeroplane"
DESCRIPTION = "He will not eat it because it is a tree. And she said, it is not a tree, it is broccoli. And he said, look. And she looked. She got her glasses. There is a bench. There are some people having a walk. There is a sign up about dogs. And she has been giving him that twice a week since he had teeth. But she had said it now, she had said you are not getting down until it is finished, and you cannot go back on that, so she did the only thing that you can do. She said, here comes the aeroplane. And all of the people in the wood looked up. Fly in at the bite, round the light, up between the bobbles, and out along the fork. Just the one mouthful. Just the one, for Grandad. And then a yoghurt."
ORIGIN = {
    "maker": "somebody who has got his arms folded",
    "today": "a flora is hiding under a potato",
    "needs": "a flora has been fed to the dog",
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
    X = -S; tl = W.unit(U + 0.20 * X); at = lambda a: X * math.cos(a) + G * math.sin(a); bd = W.unit(G + 0.10 * X + 0.12 * U)
    w.part = "great stalk"; T.stem(w, W.resample([tl * -1040, tl * -880, tl * -700, tl * -575], 30), lambda u: 138 - 26 * math.sin(math.pi * u) + 22 * u, 15, 32, subject, thick=9)
    tips = []
    for i in range(11):                                         # it is a tree
        v = math.tau * (i + 0.5) / 11; d = at(v); fr = d @ G
        if fr > 0.80:
            continue
        pts = [tl * -590 + d * 96, d * 300 + tl * -452, d * 455 + tl * -190, d * (505 + 14 * math.sin(3 * i)) + tl * (40 + 40 * math.sin(2 * i))]
        w.part = "great branches"; T.stem(w, W.resample(pts, 30), lambda u: 50 - 18 * u, 7, 32, subject, thick=7)
    k = 0
    for i in range(74):                                         # up between the bobbles
        e = np.asarray(W.fibonacci(74)[i]); d = e[0] * X + e[1] * tl + e[2] * G; c = math.acos(max(-1.0, min(1.0, float(d @ bd))))
        if d @ tl < -0.06 or c < 0.64:
            continue
        k += 1; R = 128 + 26 * math.sin(2.7 * i); r0 = 610 + 40 * math.sin(1.9 * i) + 70 * max(0.0, d @ tl); C = d * r0; ax = d
        for m, z in enumerate(W.fibonacci(64)):
            z = np.asarray(z); n = z[0] * X + z[1] * U + z[2] * G
            if n @ ax < -0.05:
                continue
            p = C + n * R * (1 + 0.05 * math.sin(5 * m)); w.part = "great bobbles"; w.plate(p, W.unit(n + 0.25 * T.round_about(n, 2 * m)), T.round_about(n, 1.3 * m), (33, 9, 33), leaf_)
    F0 = tl * -720; fd = W.unit(X * 0.86 + U * 0.10 + G * 0.50); fw = W.unit(np.cross(fd, U)); fw = fw if fw @ G > 0 else -fw; fn = np.cross(fw, fd)      # and a fork
    pos = lambda x, y, z: F0 + fd * x + fw * y + fn * z
    for j in range(4):
        y = -132 + 88 * j; rod_([pos(-300, y * 0.82, 14), pos(-150, y * 0.94, 10)], 34, 26, second, "great fork", 34); rod_([pos(150, y, 0), pos(280, y * 1.03, -14), pos(400, y, -40)], 42, 32, second, "great fork", 34)
    for h in (-16, 16):
        w.part = "great fork"; T.sheet(w, lambda u, v, h=h: pos(424 + 190 * u, v * (166 - 128 * u ** 1.5), -44 + h - 26 * math.sin(math.pi * u) - 30 * (1 - v * v)), np.linspace(0, 1, 8), np.linspace(-1, 1, 11), second, thick=14)
    w.part = "great fork"; T.stem(w, W.resample([pos(626, 0, -46), pos(700, 0, -30), pos(790, 0, 4)], 30), lambda u: 37 + 5 * u, 8, 32, second, thick=14)
    b = W.unit(0.72 * tl + 0.45 * G - 0.52 * X); h = b * 800 + tl * 50; Q = 0.62; person(h, U, W.unit(G - 0.3 * X), Q, (((-90, 120, 10), (-60, 210, 10)), ((90, 60, 10), (60, 10, 30))), (((-26, -88, 4), (-30, -165, 0)), ((26, -88, 4), (30, -165, 0))), subject, True, subject, second, second, "great walker")
    pl = -1096
    for i in range(26):
        e = np.asarray(W.fibonacci(60)[2 * i + 4]); d = e[0] * X + e[1] * tl + e[2] * G; d = W.unit(d + tl * 0.8); w.sow(d * 850, d, W.BED)
    first(w, "great walker")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-40, 20, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-760, 60, 780).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 900, 560).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(640, -560, 680).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Gnome", "membrane": "Restaurant", "cytoplasm": ("Krill", "even"), "sky": "Pantry"}
FLORA = [
    {"species": "Fiddlehead", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gallus", "Time"), ("Grasshopper", "Space"), ("Ladybird", "Mass"),
    ("Butterfly", "Charge"), ("Weevil", "Space"), ("Ant", "Time"))]
HIVES = []
