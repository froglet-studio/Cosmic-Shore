"""A hedge that somebody has clipped into a teapot as big as a church, with a spout and a handle and a lid with a bobble on it, and a way in at the front where he went too far. The core is in the pot.

He is up the ladder. He is having another look at it.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "hedgepot"
SEED = 4549
NAME = "He Was Only Going to Tidy It Up"
DESCRIPTION = "It was a hedge. It was a perfectly good hedge. And there was a bit that stuck out on the left, so he had it off, and then there was a bit that stuck out on the right. And you have to stand back, with a hedge, you have to get down and go right back to the shed and put your head on one side. And from the shed it had got a bit of a handle. He did not mean it to have a handle. But you cannot have a handle and no spout. And they have been coming out from the village to look at it, and there is a lady who wants one, and he has said to every single one of them, yes, it is a teapot, it was always going to be a teapot. It was going to be a hedge. Fly in at the front where he went too far, round the light, up under the lid, and out by the spout. He is just going to do that one bit there. He is just going to even it up."
ORIGIN = {
    "maker": "a man with a pair of shears who cannot leave it alone",
    "today": "a flora has had its hat taken off",
    "needs": "a flora would like to be a duck, please, if he is doing them",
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
    X = -S; at = lambda a: X * math.cos(a) + G * math.sin(a); f = W.unit(G + 0.12 * U); dl = np.array
    rad = lambda d: 640 - 95 * abs(d @ U) ** 2.2 + 16 * math.sin(9 * (d @ X)) * math.sin(8 * (d @ G) + 7 * (d @ U))
    th = np.linspace(0, math.tau, 73); ph = np.linspace(-1.12, 1.02, 31); dr = lambda q, v: at(q) * math.cos(v) + U * math.sin(v)
    door = lambda d: (d @ G) > 0 and ((d @ X) / 0.60) ** 2 + ((d @ U + 0.02) / 0.62) ** 2 < 1
    w.part = "great hedge"; T.sheet(w, lambda q, v: dr(q, v) * rad(dr(q, v)), th, ph, leaf_, skip=lambda i, j: door(dr((th[i] + th[i + 1]) / 2, (ph[j] + ph[j + 1]) / 2)), thick=7)
    for i in range(900):                                        # it is a hedge; it has got leaves on
        d = dl(W.fibonacci(900)[i]); d = d[0] * X + d[1] * U + d[2] * G
        if door(d * 0.98) or not -0.88 < d @ U < 0.83 or ((d @ X) / 0.68) ** 2 + ((d @ U + 0.02) / 0.70) ** 2 < 1 and d @ G > 0:
            continue
        n = W.unit(d + 0.75 * W.unit(np.cross(d, at(2.4 * i) + 0.2 * U))); w.part = "great leaves"; w.plate(d * (rad(d) + 36), n, W.unit(np.cross(n, d)), (30, 7, 46), leaf_)
    rim = [W.unit(X * 0.62 * math.cos(q) + U * (0.64 * math.sin(q) - 0.02) + G * math.sqrt(max(0.05, 1 - (0.62 * math.cos(q)) ** 2 - (0.64 * math.sin(q) - 0.02) ** 2))) for q in np.linspace(0, math.tau, 53)]; rod_([d * (rad(d) + 26) for d in rim], 42, 34, second, "great edge", 40)
    w.part = "great spout"; T.stem(w, W.resample([X * 650 - U * 190, X * 800 - U * 130, X * 890 + U * 60, X * 960 + U * 260, X * 1060 + U * 330], 32), lambda s: 150 - 92 * s + 26 * max(0, s - 0.85) / 0.15, 16, 32, leaf_, thick=7)
    w.part = "great handle"; T.stem(w, W.resample([-X * (730 + 305 * math.sin(q)) + U * (40 + 325 * math.cos(q)) for q in np.linspace(-0.25, math.pi + 0.18, 25)], 32), lambda s: 62 - 10 * math.sin(math.pi * s), 11, 32, leaf_, thick=7)
    w.part = "great lid"; T.sheet(w, lambda q, v: at(q) * 400 * math.sin(1.45 * v) + U * (600 + 158 * math.cos(1.45 * v)), np.linspace(0, math.tau, 49), np.linspace(0.06, 1, 11), leaf_, thick=7)
    rod_([at(q) * 424 + U * 606 for q in np.linspace(0, math.tau, 61)], 40, 34, second, "great edge", 42)
    solid(U * 852, (X, U, G), (84, 80, 84), 64, (32, 14, 32), lambda e: subject, "great bobble")
    gy = -790                                                   # and all of the clippings
    w.part = "great stem"; T.stem(w, W.resample([U * -1000, U * -780, U * -610], 34), lambda s: 82 - 14 * math.sin(math.pi * s), 11, 34, second, thick=13)
    w.part = "great lawn"; T.sheet(w, lambda q, v: at(q) * (110 + 640 * v) + U * (gy - 60 * v * v + 8 * math.sin(4 * q)), np.linspace(0, math.tau, 73), np.linspace(0, 1, 13), second, skip=lambda i, j: (j // 2 + i // 6) % 2 == 0 and j > 8 and i % 6 == 0, thick=7)
    for i in range(300):
        a = i * W.GOLDEN; r = 200 + 520 * math.sqrt((i * 0.7549) % 1); n = W.unit(U + 0.6 * at(2.3 * i)); w.part = "great clippings"; w.plate(at(a) * r + U * (gy + 28 - 60 * ((r - 110) / 640) ** 2 + 10 * (i % 3)), n, W.unit(np.cross(n, at(1.7 * i))), (38, 19, 58), subject)
    o = at(math.pi / 2 - 0.62); t = W.unit(np.cross(U, o)); fo = o * 850 + U * (gy - 30); tp = o * 690 + U * 40; ld = W.unit(tp - fo)      # he is up the ladder
    for s in (-1, 1):
        rod_([fo + t * 66 * s, (fo + tp) / 2 + t * 58 * s, tp + t * 50 * s], 23, 21, subject, "great ladder", 40)
    for k in range(1, 13):
        w.part = "great ladder"; w.plate(fo + (tp - fo) * k / 13, o, t, (18, 17, 112), subject)
    Q = 1.12; hip = tp + o * 78 + U * 96; person(hip, U, -o, Q, (((-70, 118, 60), (-44, 150, 128)), ((70, 118, 60), (44, 150, 128))), (((-26, -88, 6), (-28, -160, 0)), ((26, -88, 20), (30, -130, 10))), subject, False, second, subject, second, "great man")
    for s in (-1, 1):
        c = hip + U * 172 - o * 170; rod_([c + o * 30 + t * 44 * s, c - o * 60 - t * 40 * s + U * 10, c - o * 130 - t * 62 * s + U * 16], 24, 14, second, "great shears", 34)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1010, d, W.BED)
    first(w, "great man", "great shears")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(400, 140, 1010).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-800, 260, 700).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 900, 560).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(760, 60, 780).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Swings", "membrane": "Factory", "cytoplasm": ("Overthethird", "even"), "sky": "Glasshouse"}
FLORA = [
    {"species": "Rose", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hedgehog", "Time"), ("Ladybird", "Space"), ("Siskin", "Mass"),
    ("Bee", "Charge"), ("Cinder", "Space"), ("Butterfly", "Time"))]
HIVES = []
