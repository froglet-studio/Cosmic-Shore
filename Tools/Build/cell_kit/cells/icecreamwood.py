"""An ice cream cone as high as a cathedral with two scoops of pine wood in it, a log stuck in the top, and the core inside the big scoop, where somebody has had a bite.

It is going down his sleeve.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "icecreamwood"
SEED = 4447
NAME = "That One Is Pistachio"
DESCRIPTION = "He asked what the green one was. And she said pistachio. And it is not pistachio. It has got a path in it. It has got a sort of a cold, fresh, slightly muddy taste, and then something runs over your tongue, and that will be a squirrel. He has had one bite and he does not like to say anything. There are eleven people behind him. And it is a hot day, so it is going, it has got to the edge of the cone, there is a bit of stream coming down his wrist with a duck on it. And he said to her, is there a wafer. And she said, there is a log. Fly in at the bite, round the light, up between the scoops, and out past the log. You have to eat it from the bottom, his gran says. You bite the end off, and you suck, and the whole wood comes down. Do not listen to her. Look at her cardigan."
ORIGIN = {
    "maker": "a man with a van and no licence",
    "today": "a flora wanted the strawberry",
    "needs": "a flora has been told that it can have a lick",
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
    X = -S; at = lambda a: X * math.cos(a) + G * math.sin(a); AP = -1130; YT = -318; RT = 452
    cone = lambda a, y, d=0.0: at(a) * (RT * (y - AP) / (YT - AP) + d) + U * y
    w.part = "great cone"; T.sheet(w, lambda a, y: cone(a, y), np.linspace(0, math.tau, 49), np.linspace(AP + 60, YT, 21), lambda i, j: second, thick=11)
    for s in (-1, 1):                                           # the waffle on it
        for k in range(12):
            rod_([cone(math.tau * k / 12 + s * 1.5 * u, AP + 110 + (YT - AP - 120) * u, 20) for u in np.linspace(0, 1, 26)], 17, 15, subject, "great waffle", 40)
    for k in range(2):
        rod_([cone(a, YT + 14 + 30 * k, 26 - 14 * k) for a in np.linspace(0, math.tau, 61)], 26, 22, second, "great rim", 46)
    bd = W.unit(G + 0.18 * X + 0.22 * U); be = W.unit(np.cross(bd, U)); bf = np.cross(be, bd)
    def bite(p, R):                                             # he has had one bite
        d = W.unit(p); c = math.acos(max(-1.0, min(1.0, float(d @ bd)))); v = math.atan2(d @ bf, d @ be); return c < R + 0.085 * abs(math.sin(3.5 * v))
    big = lambda a, e, r=0.0: (at(a) * math.cos(e) + U * math.sin(e)) * (520 + r + 15 * math.sin(4 * a + 5 * e) + 9 * math.sin(7 * a - 3 * e))
    A = np.linspace(0, math.tau, 65); E = np.linspace(-0.62, 1.44, 26)
    w.part = "great scoop"; T.sheet(w, lambda a, e: big(a, e), A, E, lambda i, j: leaf_, lambda i, j: bite(big((A[i] + A[i + 1]) / 2, (E[j] + E[j + 1]) / 2), 0.66), 12)
    w.part = "great inside"; T.sheet(w, lambda a, e: big(a, e, -46), np.linspace(0, math.tau, 49), np.linspace(-0.55, 1.3, 19), lambda i, j: subject, lambda i, j: bite(big(math.tau * (i + 0.5) / 48, -0.55 + 1.85 * (j + 0.5) / 18), 0.70), 9)
    c2 = U * 742 - X * 40; R2 = 232
    small = lambda a, e, r=0.0: c2 + (at(a) * math.cos(e) + U * math.sin(e) * 0.92) * (R2 + r + 8 * math.sin(4 * a + 4 * e))
    w.part = "great small scoop"; T.sheet(w, lambda a, e: small(a, e), np.linspace(0, math.tau, 37), np.linspace(-0.8, 1.42, 14), lambda i, j: subject, thick=12)
    for k in range(11):                                         # and it is going
        a = math.tau * k / 11 + 0.15 * math.sin(3 * k); L = 90 + 190 * ((k * 0.7549) % 1)
        for u in range(int(L / 26)):
            y = YT + 6 - 26 * u; wd = 74 - 40 * u / (L / 26) if u < int(L / 26) - 1 else 50; p = cone(a, y, 44); w.part = "great drips"; w.plate(p, W.unit(at(a)), U, (wd, 15, 24), leaf_)
    for i in range(54):                                         # it has got a path in it
        e = -0.36 + 1.62 * ((i * 0.7549) % 1); a = i * W.GOLDEN; p = big(a, e, 12); n = W.unit(p)
        if bite(p, 0.80) or n @ U > 0.86:
            continue
        up = W.unit(n + 0.45 * U); H = 170 + 40 * math.sin(3 * i); pine(p, up, W.unit(np.cross(up, at(a + 1.1))), H, 74, i, leaf_, second)
    for i in range(17):
        e = -0.15 + 1.2 * ((i * 0.7549) % 1); a = i * W.GOLDEN + 0.6; p = small(a, e, 10); n = W.unit(p - c2); up = W.unit(n + 0.4 * U)
        if np.linalg.norm(p + up * 130) < 1130:
            pine(p, up, W.unit(np.cross(up, at(a + 1.1))), 118, 52, i, subject, second)
    l0 = c2 + X * 90 + U * 150; ld = W.unit(X * 0.75 + U * 0.52 - G * 0.15); w.part = "great log"; T.stem(w, W.resample([l0, l0 + ld * 130, l0 + ld * 262], 30), lambda u: 44 + 3 * math.sin(9 * u), 8, 32, second, thick=12)
    for r in (12, 32):
        for k in range(1 if r < 20 else 6):
            z = math.tau * k / 6; b1 = W.unit(np.cross(ld, G)); b2 = np.cross(ld, b1); w.part = "great log"; w.plate(l0 + ld * 276 + (b1 * math.cos(z) + b2 * math.sin(z)) * (0 if r < 20 else 32), ld, b1 * math.cos(z) + b2 * math.sin(z), (24, 11, 22), subject)
    for i in range(26):
        e = -0.2 + 1.3 * ((i * 0.7549) % 1); a = i * W.GOLDEN + 0.3; p = big(a, e, 24); w.sow(p, W.unit(p), W.BED)
    first(w, "great log")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-40, 20, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-760, 60, 780).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 900, 560).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(560, -520, 800).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Beaverlodge", "membrane": "Withastraw", "cytoplasm": ("Promenade", "even"), "sky": "Witheverything"}
FLORA = [
    {"species": "Snowdrop", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gull", "Time"), ("Wasp", "Space"), ("Penguin", "Mass"),
    ("Ladybird", "Charge"), ("Butterfly", "Space"), ("Midge", "Time"))]
HIVES = []
