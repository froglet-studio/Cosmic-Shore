"""An old whale asleep in a ring round the core, so old that a wood has grown on its back. Some sailors have landed on it, and hung up their socks, and they have just lit a fire to do the soup.

The island has opened one eye.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "whalewood"
SEED = 4603
NAME = "They Have Lit a Fire on It"
DESCRIPTION = "It was not on the map. That was the first thing. And the captain said, well then, it is ours, and they put a flag in it. It is a very nice island. It has got trees, and it has got a spring that goes up all by itself every quarter of an hour. It is a bit warm underfoot. It is a bit smooth. One of them has said that it was not here on Tuesday. One of them has said that it was a bit further left. And they have got the soup on, and it wants another log, and the cook has just put another log on, and there is a noise, it comes up through your boots, it is like a door a very long way down. They have all stopped. The cook has still got the spoon. Fly in over the socks, round the light, along the wood to where it goes thin, and under the great pleats of the bottom of it, and up past the eye. Do not wave."
ORIGIN = {
    "maker": "a whale that sat still for four hundred years",
    "today": "a flora was on it before the trees were and has not said",
    "needs": "a flora is holding on, just in case",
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
    X = -S; nn = W.unit(0.86 * U + 0.42 * G + 0.12 * X); a_ = W.unit(np.cross(nn, G)); a_ = a_ if a_ @ X > 0 else -a_; b_ = np.cross(a_, nn); b_ = b_ if b_ @ G > 0 else -b_; at = lambda a: a_ * math.cos(a) + b_ * math.sin(a)
    Qu = lambda u: 2.15 - 4.95 * u; C = lambda u: at(Qu(u)) * (790 + 20 * math.sin(5 * u)) + nn * (-40 + 60 * math.sin(3.0 * u) + 190 * max(0, u - 0.72) ** 1.2 * 3)
    rad = lambda u: 205 * min(1.0, (u / 0.12)) ** 0.42 * (1 - 0.86 * (max(0, u - 0.34) / 0.66) ** 1.25)
    bd = lambda u, a, k=0: C(u) + (at(Qu(u)) * math.cos(a) * 0.98 + nn * math.sin(a) * 0.92) * (rad(u) + k)
    us = np.concatenate([np.linspace(0.004, 0.10, 6), np.linspace(0.125, 0.985, 74)])
    w.part = "great whale"; T.sheet(w, lambda a, u: bd(u, a), np.linspace(-0.30, math.pi + 0.30, 19), us, second, thick=9)
    w.part = "great belly"; T.sheet(w, lambda a, u: bd(u, a, 9 * math.cos(13 * a) * min(1, 6 * u) * max(0, 1 - u)), np.linspace(math.pi + 0.36, math.tau - 0.36, 20), us, subject, thick=11)
    e0 = bd(0.985, math.pi / 2, 0) - nn * rad(0.985); fw = -W.unit(np.cross(nn, at(Qu(1.0)))); fw = fw if fw @ (C(0.99) - C(0.95)) > 0 else -fw; sd = at(Qu(1.0))
    for s in (-1, 1):                                           # and the end of it
        w.part = "great flukes"; T.sheet(w, lambda v, c: e0 + fw * (10 + 80 * v ** 0.6 + 60 * math.sin(math.pi * v) + (c - 0.5) * 150 * (1 - v) ** 0.7 + 50 * v) + sd * s * 250 * v + nn * 70 * v * v, np.linspace(0.02, 0.97, 9), np.linspace(0, 1, 5), second, thick=17)
    for s, L in ((1, 300), (-1, 170)):                          # flippers
        r0 = bd(0.30, -0.35 if s > 0 else math.pi + 0.35, 14); o = at(Qu(0.30)); g = W.unit(C(0.34) - C(0.30)); dr = W.unit(0.72 * s * o - 0.75 * nn + 0.45 * g)
        w.part = "great flippers"; T.sheet(w, lambda v, c: r0 + dr * L * v + g * (c - 0.5) * 135 * (math.sin(math.pi * (0.22 + 0.74 * v)) ** 0.7), np.linspace(0.04, 1, 9), np.linspace(0, 1, 5), second, thick=17)
    ue = 0.105; ec = bd(ue, 0.42, 22); eo = W.unit(at(Qu(ue)) + 0.46 * nn); eg = W.unit(C(ue + 0.02) - C(ue)); ev = np.cross(eo, eg)      # the island has opened one eye
    for r, m, tm in ((0, 1, second), (24, 7, second), (47, 13, leaf_), (68, 18, leaf_)):
        for j in range(m):
            v = math.tau * j / m; w.part = "great eye"; w.plate(ec + eo * (16 - 0.10 * r) + (eg * math.cos(v) + ev * math.sin(v)) * r, eo, eg * -math.sin(v) + ev * math.cos(v), (20, 16, 22), tm)
    rod_([ec + eo * 14 + (eg * math.cos(v) * 104 + ev * math.sin(v) * 92) for v in np.linspace(0.25, math.pi - 0.25, 13)] if ev @ nn > 0 else [ec + eo * 14 + (eg * math.cos(v) * 104 - ev * math.sin(v) * 92) for v in np.linspace(0.25, math.pi - 0.25, 13)], 26, 24, subject, "great lid", 27)
    bh = bd(0.165, math.pi / 2, 12)                             # a spring that goes up all by itself
    for k in range(9):
        v = math.tau * k / 9 + 0.2; o = at(Qu(0.165)) * math.cos(v) + W.unit(C(0.18) - C(0.16)) * math.sin(v); rod_([bh + nn * (20 + 330 * s - 210 * s * s * (1 + 0.2 * (k % 2))) + o * (14 + 150 * s ** 1.5) for s in np.linspace(0, 1, 9)], 16, 14, leaf_, "great spring", 30)
    FU = 0.335; done = []
    for i in range(260):                                        # a wood has grown on its back
        u = 0.215 + 0.66 * ((i * 0.7549) % 1); a = math.pi / 2 + 1.25 * (2 * ((i * 0.5698) % 1) - 1); p = bd(u, a, 14)
        if abs(u - FU) < 0.062 or any(np.linalg.norm(p - z) < 58 + 50 * (1 - u) for z in done):
            continue
        done.append(p); up = W.unit(nn + 0.45 * W.unit(p - C(u))); g = W.unit(C(u + 0.01) - C(u)); g = W.unit(g - up * (g @ up)); HH = (215 + 75 * math.sin(2.3 * i)) * (1 - 0.55 * u); y2 = np.cross(up, g)
        w.part = "pine trunks"; T.stem(w, W.resample([p, p + up * HH * 0.24], 20), lambda s: 13, 5, 20, subject, thick=11)
        for y, r in ((0.20, 0.32), (0.44, 0.25), (0.68, 0.17)):
            w.part = "pines"; T.sheet(w, lambda b, v: p + up * HH * (y + 0.34 - 0.36 * v) + (g * math.cos(b) + y2 * math.sin(b)) * HH * r * (0.12 + 0.9 * v) * (1 + 0.09 * v * math.cos(7 * b)), np.linspace(0, math.tau, 11), np.linspace(0, 1, 3), leaf_, thick=9)
    fp = bd(FU, math.pi / 2, 14); g = W.unit(C(FU + 0.01) - C(FU)); o = np.cross(nn, g)     # they have just lit a fire
    for j in range(7):
        v = math.tau * j / 7; d = g * math.cos(v) + o * math.sin(v); w.part = "great logs"; w.plate(fp + d * 26 + nn * 12, nn, W.unit(d + 0.3 * nn), (15, 14, 44), second)
    for j in range(9):
        v = 2.4 * j; d = g * math.cos(v) + o * math.sin(v); w.part = "great fire"; w.plate(fp + d * (8 + 3.2 * j) + nn * (74 - 4 * j), d, W.unit(nn - 0.25 * d), (22, 13, 66 - 3 * j), subject)
    for s in (-1, 1):
        rod_([fp + g * s * 84 + nn * y for y in (0, 80, 178)], 14, 14, second, "great pot", 40)
    rod_([fp + g * x + nn * 186 for x in (-92, 0, 92)], 14, 14, second, "great pot", 40); solid(fp + nn * 138, (g, nn, o), (40, 32, 40), 20, (26, 12, 26), lambda e: second, "great pot")
    for k, (du, da, tm) in enumerate(((-0.036, 0.36, subject), (0.036, 0.30, leaf_), (-0.030, -0.42, leaf_))):
        q0 = bd(FU + du, math.pi / 2 + da, 14); f_ = W.unit(fp - q0 - nn * ((fp - q0) @ nn)); Q = 0.92; person(q0 + nn * (4 + 172 * Q), nn, f_, Q, (((-74, 100, 24), (-90, 40, 56)), ((74, 104, 30), (60, 90, 100))), (((-26, -88, 4), (-30, -165, 0)), ((26, -88, 4), (32, -165, 6))), second if tm == leaf_ else leaf_, True, tm, subject if tm != subject else leaf_, second, "great sailors")
    fl = bd(0.262, math.pi / 2, 14); rod_([fl + nn * y for y in range(0, 300, 40)], 15, 15, second, "great flag", 38)    # they put a flag in it
    for j in range(3):
        for k in range(2):
            w.part = "great flag"; w.plate(fl + nn * (262 - 38 * k) + g * (30 + 42 * j) + o * 10 * (j % 2), o, g, (36, 12, 41), subject)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1120, d, W.BED)
    first(w, "great eye", "great fire", "great pot")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-120, 330, 1040).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-860, 240, 640).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 980, 420).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(560, -420, 860).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Nobodybreatheout", "membrane": "Museum", "cytoplasm": ("Plankton", "even"), "sky": "Flukes"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Fregata", "Time"), ("Gull", "Space"), ("Flyingfish", "Mass"),
    ("Skua", "Charge"), ("Crab", "Space"), ("Krill", "Time"))]
HIVES = []
