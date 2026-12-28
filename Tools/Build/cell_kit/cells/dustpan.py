"""A wood being swept up. The core is in a dustpan as big as a church, in a heap of pines and one cottage and one gate, and the brush is coming back for the rest.

It was not in the way of anybody.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "dustpan"
SEED = 4423
NAME = "Lift Your Feet Up"
DESCRIPTION = "She does it on a Friday. She does the stairs and then she does the wood. She says, lift your feet up, and you lift your feet up, and it all goes past underneath, the trees and the bracken and a man called Colin. And you say, I was looking at that. And she says, you can look at it in the pan. It gets everywhere, wood. You think that you have got it all, and you move the sofa, and there is a copse. And there is always that one last line of it, on the edge of the pan, that will not go in. You go back a bit. You do it again. There is still a line. It is a smaller line. It is eleven saplings. In the end you just look round, and you do it with your foot. Fly in over the edge of it, round the light, over the top of the heap, and out before the brush. Colin is all right. He has gone in the green bin."
ORIGIN = {
    "maker": "somebody with a scarf on and the radio going",
    "today": "a flora has been under the sofa since the spring",
    "needs": "a flora lifts its feet up",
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
    def pine(b, n, x, H, Wd, k, dom, trunk):                    # one small pine, standing whichever way `n` is
        z = np.cross(n, x); w.part = "pine trunks"
        for i in range(2):
            w.plate(b + n * (H * 0.10 + H * 0.17 * i), x, n, (15, 15, H * 0.16), trunk)
        for i in range(3):
            c = b + n * H * (0.36 + 0.22 * i); q = Wd * (1 - 0.27 * i)
            for j in range(5):
                v = math.tau * (j + 0.5 * (i % 2)) / 5 + k; o = x * math.cos(v) + z * math.sin(v); w.part = "pines"; w.plate(c + o * q * 0.52, W.unit(n * 0.8 + o * 0.6), W.unit(o * 0.8 - n * 0.6), (math.tau * q / 5 * 0.62, 9, q * 0.86), dom)
        w.part = "pines"; w.plate(b + n * H * 0.97, x, n, (15, 15, H * 0.15), dom)
    def hut(b, n, x, L):                                        # and one cottage, with the lamp lit
        z = np.cross(n, x); w.part = "cottage"
        for s in (-1, 1):
            for i in range(2):
                w.plate(b + x * s * L * 0.42 + z * L * 0.36 * (i - 0.5) * 2 * 0.62 + n * L * 0.26, x, n, (L * 0.42, 11, L * 0.46), leaf_); w.plate(b + z * s * L * 0.46 + x * L * 0.40 * (i - 0.5) + n * L * 0.26, z, n, (L * 0.36, 11, L * 0.46), leaf_)
            w.part = "cottage roof"
            for i in range(3):
                w.plate(b + z * s * L * 0.30 + x * L * 0.36 * (i - 1) + n * L * 0.70, W.unit(z * s * 0.7 + n * 0.72), W.unit(n * 0.7 - z * s * 0.72), (L * 0.34, 12, L * 0.80), second)
            w.part = "cottage"
        w.part = "cottage roof"; w.plate(b + x * L * 0.3 + n * L * 1.10, x, n, (L * 0.16, L * 0.16, L * 0.4), second)
    X = -S; yw = 0.62; e1 = X * math.cos(yw) - G * math.sin(yw); e3 = X * math.sin(yw) + G * math.cos(yw); FY = -520    # e1 across the pan, e3 out of the front of it
    q = lambda x, y, z: e1 * x + U * y + e3 * z
    fy = lambda z: FY - 66 * max(0.0, (z - 260) / 300) ** 1.5
    WX = lambda z: 560 + 0.17 * (z + 480)
    w.part = "great pan"; T.sheet(w, lambda u, z: q(u * WX(z), fy(z), z), np.linspace(-1, 1, 23), np.linspace(-480, 560, 19), lambda i, j: second if (j == 17 or i in (3, 7, 11, 14, 18) and 2 < j < 16) else subject, thick=11)
    for s in (-1, 1):
        w.part = "great pan"; T.sheet(w, lambda z, v: q(s * (WX(z) + 40 * v), fy(z) + (330 - 0.30 * (z + 480)) * v, z), np.linspace(-480, 560, 19), np.linspace(0, 1, 7), lambda i, j: subject, thick=11)
    w.part = "great pan"; T.sheet(w, lambda u, v: q(u * (560 + 40 * v), FY + 330 * v, -480 - 30 * v), np.linspace(-1, 1, 23), np.linspace(0, 1, 7), lambda i, j: subject, thick=11)
    w.part = "great pan"; T.sheet(w, lambda u, z: q(u * (600 + 0.10 * z), FY + 338 - 0.05 * z, -510 + z), np.linspace(-1, 1, 23), np.linspace(0, 210, 5), lambda i, j: subject, thick=11)
    w.part = "great pan handle"; T.stem(w, W.resample([q(0, FY + 210, -505), q(0, FY + 300, -640), q(0, FY + 400, -820), q(0, FY + 440, -960)], 32), lambda u: 44 + 12 * math.sin(math.pi * u), 8, 34, second, thick=12)
    hp = 0
    for i in range(50):                                         # you can look at it in the pan
        a = i * W.GOLDEN; r = 470 * math.sqrt((i + 0.5) / 50); x, z = math.cos(a) * r * 1.12, math.sin(a) * r - 40; top = FY + 40 + 150 * max(0.0, (r - 200) / 300); p = q(x, top + 40 * ((i * 0.7549) % 1), z)
        if np.linalg.norm(p) < 450:
            p = W.unit(p) * 450; p = p if p @ U > FY + 26 else p + U * (FY + 26 - p @ U)
        d = W.unit(q(math.cos(a), 0, math.sin(a)) * (0.7 + 0.5 * math.sin(3 * i)) + U * (0.5 + 0.5 * math.cos(2 * i)) + e1 * 0.5 * math.sin(5 * i)); hp += 1
        if i == 31:
            hut(p + U * 30, W.unit(U + 0.5 * e1), e3, 120); continue
        pine(p, d, W.unit(np.cross(d, G + 0.1 * X)), 290 + 60 * math.sin(4 * i), 122, i, leaf_, second)
    for i in range(11):                                         # that will not go in
        x = -470 + 94 * i; p = q(x, FY - 96, 640 + 16 * math.sin(3 * i)); pine(p, W.unit(U + 0.5 * e1 * math.sin(2 * i) + 0.3 * e3), e1, 190, 76, i, leaf_, second)
    bz = 800; tilt = W.unit(U * 0.92 - e3 * 0.40); fr = np.cross(e1, tilt); BO = q(150, FY + 300, bz - 20); bb = lambda x, y, z: BO + e1 * x + tilt * y + fr * z      # and the brush is coming back for the rest
    w.part = "great brush"
    for y in (0, 62):
        T.sheet(w, lambda x, z: bb(x, y, z), np.linspace(-430, 330, 17), np.linspace(-62, 62, 4), lambda i, j: second, thick=12)
    for z in (-70, 70):
        T.sheet(w, lambda x, y: bb(x, y, z), np.linspace(-430, 330, 17), np.linspace(6, 56, 2), lambda i, j: second, thick=12)
    for i in range(20):
        for k in range(4):
            x = -418 + 38.6 * i; z = -51 + 34 * k; b0 = bb(x, -14, z); sw = -46 - 14 * k + 10 * math.sin(2.2 * i + k); pts = [b0, bb(x + 5 * math.sin(3 * i), -120, z + 0.3 * sw), bb(x + 9 * math.sin(3 * i), -236 - 10 * ((i + k) % 3), z + sw)]; rod_(pts, 15, 13, leaf_ if (i + k) % 2 else subject, "great bristles", 62)
    w.part = "great brush handle"; T.stem(w, W.resample([bb(330, 32, 0), bb(450, 44, 0), bb(600, 70, 0)], 32), lambda u: 34 + 13 * math.sin(math.pi * u), 7, 34, second, thick=12)
    for i in range(26):
        a = i * W.GOLDEN; r = 520 * math.sqrt((i * 0.7549) % 1); w.sow(q(math.cos(a) * r, FY + 26, math.sin(a) * r * 0.9), U, W.BED)
    first(w, "great bristles")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-40, 120, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(760, 260, 740).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 960, 460).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-860, 60, 620).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Youmissedabit", "membrane": "Pawprints", "cytoplasm": ("Oakfall", "stairs"), "sky": "Bears"}
FLORA = [
    {"species": "FallFern", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "StarMoss", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Kitten", "Time"), ("Duliticola", "Space"), ("Earwig", "Mass"),
    ("Silverfish", "Charge"), ("Moth", "Space"), ("Isopod", "Time"))]
HIVES = []
