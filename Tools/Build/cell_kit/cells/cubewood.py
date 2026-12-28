"""A puzzle cube as big as a hill with the core in the middle of it, and woods growing out of every square, pines on some and blossom on some and bare trees on the rest. The top row has been left halfway round.

Somebody has got one side done.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "cubewood"
SEED = 4373
NAME = "He Has Got One Side Done"
DESCRIPTION = "Do not touch it. He has got one side done. He has got the whole of the pine side, look, all nine, it took him from breakfast, and if you turn anything now it goes. That is the trouble with it. You can have the pines right, or you can have the blossom right. And every time that he does the top one, a whole lot of squirrels end up in the winter. There is a boy at number six who can do it in forty seconds, behind his back. Nobody likes to be there when he does it. It all goes round and round and you hang on to a tree, and it stops, and it is spring everywhere. It is ever so clever. It is a bit much. Fly in where a square is missing, round the light, out along the crack while the top is half turned, and off over the pines. They are done. Do not touch them."
ORIGIN = {
    "maker": "somebody whose uncle peeled the stickers off",
    "today": "a flora has moved house four times since dinner",
    "needs": "a flora is holding on to the corner",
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
    X = -S; cy, sy = math.cos(0.36), math.sin(0.36); a0 = X * cy + G * sy; c0 = -X * sy + G * cy; cp, sp = math.cos(0.24), math.sin(0.24); b1 = U * cp + c0 * sp; c1 = -U * sp + c0 * cp; H = 482; T3 = 2 * H / 3
    tw = 0.50; A2 = a0 * math.cos(tw) + c1 * math.sin(tw); C2 = -a0 * math.sin(tw) + c1 * math.cos(tw)
    def frame(lay):
        return (A2, b1, C2) if lay == 2 else (a0, b1, c1)
    kinds = {}
    def square(n, x, y, mid, kind, seed):                       # one square of it, with its wood on
        dom = (leaf_, subject, second)[kind]; h = T3 / 2 - 15
        w.part = "great squares"; T.sheet(w, lambda u, v: mid + x * u + y * v + n * (9 - 24 * max(0.0, max(abs(u), abs(v)) - h * 0.75) / (h * 0.25)), np.linspace(-h, h, 7), np.linspace(-h, h, 7), dom, thick=12)
        w.part = "great undersides"; T.sheet(w, lambda u, v: mid + x * u + y * v - n * 26, np.linspace(-h + 8, h - 8, 4), np.linspace(-h + 8, h - 8, 4), second, thick=9)
        for m in range(3):
            v = math.tau * m / 3 + seed; q = mid + (x * math.cos(v) + y * math.sin(v)) * 74 + n * 22; Q = 1 + 0.25 * math.sin(5 * m + seed)
            if kind == 0:
                pine(q, n, x, 168 * Q, 56, m + seed, leaf_, second)
            elif kind == 1:
                w.part = "blossom trunks"; w.plate(q + n * 34, x, n, (17, 17, 70), second); c = q + n * 112 * Q
                for k, e in enumerate(W.fibonacci(20)):
                    e = np.asarray(e); e = e[0] * x + e[1] * n + e[2] * y; w.part = "blossom"; w.plate(c + e * 46 * Q, W.unit(e + 0.3 * T.round_about(e, k)), T.round_about(e, 2 * k), (27, 12, 32), subject)
            else:
                rod_([q, q + n * 82 * Q], 19, 17, second, "bare trees", 40)
                for k in range(4):
                    z = 1.57 * k + seed + m; d = x * math.cos(z) + y * math.sin(z); rod_([q + n * (62 + 8 * k) * Q, q + n * (126 + 12 * k) * Q + d * 52], 14, 13, second, "bare trees", 38)
    s = 0
    for f in range(6):
        for i in range(3):
            for j in range(3):
                if i == 1 and j == 1:                           # where a square is missing
                    continue
                s += 1; sg = 1 if f % 2 else -1; ax = f // 2; cc = [0, 0, 0]; cc[ax] = sg; o = [q for q in range(3) if q != ax]; cc[o[0]] = i - 1; cc[o[1]] = j - 1
                F = frame(cc[1] + 1); n = F[ax] * sg; mid = sum(F[q] * cc[q] * (H if q == ax else T3) for q in range(3)) + b1 * (16 if cc[1] == 1 else 0)
                kind = 0 if f == 5 else (s * 7 + s // 3 + f) % 3; square(n, F[o[0]], F[o[1]], mid, kind if f != 5 else 0, 1.3 * s)
    Q = 0.72; h = b1 * (H + 40 + 172 * Q) + A2 * -90 + C2 * 110; person(h, b1, W.unit(C2 + A2), Q, (((-70, 90, 20), (-30, 170, 10)), ((70, 40, 30), (40, 10, 70))), (((-26, -88, 4), (-30, -170, 0)), ((26, -88, 4), (30, -170, 0))), leaf_, False, subject, second, second, "great puzzler")
    for i in range(26):
        a = i * W.GOLDEN; r = 420 * math.sqrt((i * 0.7549) % 1); w.sow(b1 * (H + 46) + A2 * math.cos(a) * r + C2 * math.sin(a) * r, b1, W.BED)
    first(w, "great puzzler")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-40, 20, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-700, 160, 820).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 900, 560).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(420, -700, 720).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Scaffold", "membrane": "Zellige", "cytoplasm": ("Salt", "even"), "sky": "Bounceandagain"}
FLORA = [
    {"species": "Lithops", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Harlequin", "Time"), ("Gecko", "Space"), ("Alucita", "Mass"),
    ("Dungbeetle", "Charge"), ("Shieldbug", "Space"), ("Ladybird", "Time"))]
HIVES = []
