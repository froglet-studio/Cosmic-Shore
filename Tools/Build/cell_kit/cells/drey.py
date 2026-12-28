"""A squirrel asleep in the fork of a winter tree, in a ball of twigs and dead leaves as big as a hill, curled right round the core with its own tail over the top for a blanket.

It is snowing. He does not know that it is snowing.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "drey"
SEED = 4513
NAME = "Wake Me When There Are Nuts"
DESCRIPTION = "He has put them somewhere safe. He did it all through October, he was up and down that lawn like a man looking for his glasses, and he put every single one of them somewhere very, very safe, and patted it. And then he made the bed. It took him a day. It looks like something that has blown down out of a tree and it is the other way about, it is the only thing up there that will not come down. And he got in, he turned round three times, he pulled his tail up over his ears. And he thought, now. Where did I put them. And he has gone to sleep on it. Fly in at the top, round the light, along under the tail where it is warm, and out through the twigs without making them click. There are eleven oak trees coming up in that lawn. That is where they are."
ORIGIN = {
    "maker": "one squirrel, with his mouth full of twigs",
    "today": "a flora has come up in the lawn",
    "needs": "a flora is being used as a pillow",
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
    X = -S; F = W.unit(G + 0.42 * U); A = W.unit(np.cross(U, F)); A = A if A @ X > 0 else -A; B = np.cross(F, A); B = B if B @ U > 0 else -B; at = lambda a: A * math.cos(a) + B * math.sin(a); tg = lambda a: -A * math.sin(a) + B * math.cos(a)
    R = 612; dg = math.radians                                  # he turned round three times
    arc = lambda a: at(dg(a)) * R + F * 0
    w.part = "great squirrel"; T.stem(w, W.resample([arc(a) for a in np.linspace(-30, -157, 26)], 30), lambda s: 60 + 92 * math.sin(math.pi * min(1.0, 0.16 + 0.80 * (1 - s) ** 1.15)), 18, 31, subject, thick=12)
    z = dg(-181); h = at(z) * 640 + F * 60; hu = W.unit(at(z) + 0.42 * F); hf = -tg(z); hf = W.unit(hf - hu * (hf @ hu)); hs = np.cross(hf, hu); hs = hs if hs @ F > 0 else -hs      # his nose is under the end of his tail
    pt = lambda e, k=0: h + (hs * e[0] * 112 + hu * e[1] * (112 - 34 * max(0.0, e[2])) + hf * e[2] * 178) + W.unit(hs * e[0] + hu * e[1] + hf * e[2]) * k
    solid(h, (hs, hu, hf), (112, 106, 178), 200, (32, 13, 32), lambda e: subject, "great squirrel")
    for s in (-1, 1):
        ear = h + hu * 92 + hs * s * 58 - hf * (68 + 46 * s)
        for k in range(4):
            q = k / 3; w.part = "great squirrel"; w.plate(ear + hu * (22 + 34 * k) - hf * 7 * k, hs, hu, (84 - 19 * k, 20, 32), subject)
        for k in (-1, 0, 1):
            w.part = "great tufts"; w.plate(ear + hu * 176 - hf * (24 - 20 * k), hs, W.unit(hu - hf * 0.2 + hf * 0.3 * k), (14, 14, 66), second)
        for q in (-1, -0.34, 0.34, 1):                         # both of his eyes shut
            e = np.array(W.unit(P(0, 0, 0) + np.array([s * 0.93, 0.36 - 0.26 * (1 - q * q), 0.22 + 0.36 * q]))); w.part = "great lids"; w.plate(pt(e, 26), hs * s, W.unit(hf + hu * 0.75 * q), (24, 18, 40), second)
        for k in range(3):                                      # and his whiskers
            b = h + hf * 150 + hs * s * 70 + hu * (-20 + 14 * k); d = W.unit(hs * s * 0.8 + hf * 0.5 + hu * (0.35 * k - 0.45)); w.part = "great lids"; w.plate(b + d * 78, hu, d, (13, 13, 96), second)
    solid(h + hf * 172 - hu * 22, (hs, hu, hf), (62, 54, 62), 46, (26, 13, 26), lambda e: second, "great muzzle", keep=lambda e: e[2] > -0.35)
    w.part = "great lids"; w.plate(h + hf * 252 - hu * 4, hf, hs, (34, 22, 44), subject)
    def tail(q, v):                                             # pulled up over his ears
        a = dg(-22 + 150 * v); r = (40 + 122 * math.sin(math.pi * min(1.0, 0.10 + 0.82 * v)) ** 0.8) * (1 + 0.10 * math.cos(7 * q) + 0.05 * math.sin(26 * v + 2 * q)); return at(a) * (R + 40 + r * math.cos(q)) + F * (r * 0.92 * math.sin(q) + 70 * v)
    w.part = "great tail"; T.sheet(w, tail, np.linspace(0, math.tau, 29), np.linspace(0, 1, 40), subject, skip=lambda i, j: (i * 5 + j * 3) % 7 == 0, thick=11)
    for k in range(96):                                         # the long hairs down the outside of it
        v = 0.05 + 0.92 * k / 95; q = (-0.85, 0.0, 0.85)[k % 3]; p = tail(q, v); o = W.unit(at(dg(-22 + 166 * v)) * math.cos(q) + F * math.sin(q)); w.part = "great hairs"; w.plate(p + o * 44, F, W.unit(o + 0.9 * tg(dg(-22 + 166 * v))), (18, 14, 66), second)
    m = W.unit(G * 0.80 + U * 0.72)                             # the only thing up there that will not come down
    for i in range(150):
        e = np.asarray(W.fibonacci(150)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); z = W.unit(np.cross(d, at(2.4 * i) + 0.4 * F)); r0 = 872 + 26 * (i % 4); L = 0.30 + 0.16 * math.sin(3.1 * i)
        pts = [W.unit(d * math.cos(u) + z * math.sin(u)) * (r0 + 10 * math.sin(9 * u + i)) for u in np.linspace(-L, L, 9)]
        pts = [p for p in pts if W.unit(p) @ m < 0.30 + 0.05 * math.sin(5 * i)]
        if len(pts) >= 3:
            rod_(pts, 21, 18, second, "great twigs", 46)
    for i in range(330):                                        # dead leaves, for the draught
        e = np.asarray(W.fibonacci(330)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G)
        if d @ m > 0.30:
            continue
        n = W.unit(d + 0.5 * W.unit(np.cross(d, at(1.9 * i)))); y = W.unit(np.cross(n, at(2.7 * i) + 0.3 * U)); c = d * 826; w.part = "great leaves"; z = np.cross(n, y)
        w.plate(c, n, y, (40, 9, 92), leaf_)
        for s in (-1, 1):
            w.plate(c + z * s * 34 + y * 12, n, W.unit(y + z * s * 0.8), (22, 9, 40), leaf_)
    for k, (a, b, c_) in enumerate(((-0.95, -0.55, 0.0), (0.95, -0.45, -0.2), (0.15, -0.50, -1.0))):      # in the fork of a winter tree
        d = W.unit(X * a + U * b + G * c_); lo = -U * 1130 + d * 60; pts = [lo, -U * 1040 + d * 190, d * 1010 - U * 170, d * 1060 + U * 120, W.unit(d + 0.5 * U) * 1130]
        w.part = "great boughs"; T.stem(w, W.resample(pts, 40), lambda s: 62 - 34 * s, 9, 40, leaf_, thick=13)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 940, d, W.BED)
    first(w, "great lids", "great tufts")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-40, 20, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-760, 500, 700).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 960, 560).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(560, -120, 930).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Itislovelyout", "membrane": "Straightenthestar", "cytoplasm": ("Firwood", "even"), "sky": "Headstones"}
FLORA = [
    {"species": "Mistletoe", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "BeardLichen", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Tarsier", "Time"), ("BarnOwl", "Space"), ("SugarGlider", "Mass"),
    ("MoonMoth", "Charge"), ("Weevil", "Space"), ("Mouse", "Time"))]
HIVES = []
