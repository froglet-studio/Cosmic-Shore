"""The oldest tree there is. It is on top of a mountain, and it is nearly all dead, and it has been like that for four thousand years. It has gone round and round the core in great bare silver ribbons, with one strip of bark still going, up the one side, and at the end of that there are some needles.

Nobody will say where it is.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "oldestwood"
SEED = 4889
NAME = "Do Not Tell Anybody Where It Is"
DESCRIPTION = "There used to be a sign. And then there was one that was older, just along a bit, and a man wanted to know how old. So he had a drill, and his drill got stuck. So he asked if he could cut it down to get his drill back. And they said yes. And he counted, and he had a sit down, and he counted again. So there is not a sign now. If you ask they say oh, up there somewhere. It has never been in a hurry. It puts on about one hair in a year. When it was small they were building the pyramids, and it was not told. All of the soft weather went to other trees. It got the wind, and it turned round to see what that was, and it has kept on turning. There is one strip that is alive, and it is about as wide as you are. It is doing all of this for that. Fly in between the ribbons at the bottom, go round with them, the way that they go, up and round the light, and out at the top where it broke, in about the time of the Romans. You have not seen it."
ORIGIN = {
    "maker": "bad soil, a great deal of wind, and nobody to talk to",
    "today": "a flora is nine, and has been told that it has got its whole life in front of it",
    "needs": "a flora is one of the needles, and they last for forty years",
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
    X = -S; at = lambda x, y, z=0: X * x + U * y + G * z; NB = 6; TW = 2.7
    ys = np.array([-1010, -900, -760, -560, -300, 0, 260, 480, 660, 800], float); rs_ = np.array([620, 420, 370, 440, 560, 600, 540, 400, 270, 200], float); R = lambda y: float(np.interp(y, ys, rs_))
    def RB(k, u, v, d=0.0):                                     # ribbon k, u across it, v up it
        top = 800 - 90 * (0.5 + 0.5 * math.sin(2.6 * k)); y = -960 + (top + 960) * v; a = math.tau * k / NB + TW * v ** 1.15 + 0.10 * math.sin(5 * v + k); hw = (0.25 + 0.06 * math.sin(2.1 * k + 4 * v)) * (1 + 0.12 * math.sin(9 * v + 2 * k)) * (1.0 if v < 0.86 else 1 - 0.65 * (v - 0.86) / 0.14)
        b = a + hw * u; r = R(y) * (1 + 0.06 * math.sin(2 * a + 1)) + 32 * (1 - u * u) + 17 * math.sin(3.4 * u + 2 * k) + d; return (X * math.cos(b) + G * math.sin(b)) * r + U * y
    LV = 2                                                      # the one that is alive
    for k in range(NB):
        us = np.linspace(-1, 1, 7); vs = np.linspace(0, 1, 43); w.part = "great bark" if k == LV else "great ribbons"
        T.sheet(w, lambda u, v: RB(k, u, v), us, vs, subject if k == LV else second, None if k == LV else (lambda i, j: math.sin(12.9 * i + 7.3 * j + 3 * k) > 0.94), thick=20 if k == LV else 7)
        for m, u in enumerate((-0.98, -0.36, 0.38, 0.98)):      # the grain of it
            if k == LV and m in (1, 2):
                continue
            pts = [RB(k, u + 0.06 * math.sin(11 * v + m), v, 21) for v in np.linspace(0.02, 0.985, 60)]; rod_(pts, 23 if m in (0, 3) else 14, 26 if k == LV else 15, subject if k == LV else leaf_ if m in (1, 2) else second, "great grain", 56)
    for k in range(NB):                                         # out at the top, where it broke
        e0 = RB(k, 0, 0.99); d = W.unit(RB(k, 0, 1.0) - RB(k, 0, 0.94) + U * 40 + 0.4 * W.unit(e0 - U * (e0 @ U))); q = [e0 - d * 30]; L = 150 + 160 * (0.5 + 0.5 * math.sin(3.7 * k))
        for j in range(1, 6):
            q.append(e0 + d * L * j / 5 + X * 24 * math.sin(2 * j + k) + G * 24 * math.cos(1.7 * j + k))
        q = [z for z in q if np.linalg.norm(z) < 1120]
        if len(q) > 3:
            w.part = "great snags"; T.stem(w, W.resample(q, 24), lambda s: 46 - 37 * s, 8, 24, subject if k == LV else second, thick=8)
    def spray(b0, d, L, m):                                     # needles, like a fox tail
        g = W.unit(np.cross(d, U + 0.3 * X)); h = np.cross(d, g); q = [b0 + d * L * t + U * 0.0009 * (L * t) ** 2 for t in np.linspace(0, 1, 9)]
        if max(np.linalg.norm(z) for z in q) > 1115 or min(np.linalg.norm(z) for z in q) < 470:
            return
        rod_(q[:4], 17, 17, subject, "live twigs", 36)
        for j in range(2, 9):
            t = W.unit(q[j] - q[j - 1])
            for i in range(6):
                a = math.tau * i / 6 + 0.52 * j + m; o = g * math.cos(a) + h * math.sin(a); n_ = W.unit(o * 0.8 + t * 0.65); w.part = "great needles"; w.plate(q[j] + n_ * 27, W.unit(np.cross(n_, np.cross(t, o))), n_, (17, 11, 46), leaf_)
    for i in range(40):
        v = 0.42 + 0.56 * ((i + 0.5) / 40); u = 0.85 * math.sin(2.4 * i); p = RB(LV, u, v, 26); o = W.unit(p - U * (p @ U)); d = W.unit(o + 0.55 * U * math.sin(1.9 * i) + 0.8 * np.cross(U, o) * math.cos(2.7 * i) + 0.25 * U); spray(p, d, 170 + 70 * math.sin(3 * i) ** 2, i)
    e0 = RB(LV, 0, 0.99)
    for i in range(16):
        a = i * W.GOLDEN; d = W.unit(U * 0.35 + X * math.cos(a) + G * math.sin(a)); spray(e0 + U * (20 + 9 * i), d, 170 + 50 * math.sin(2 * i), i)
    for i in range(54):                                         # not much of a mountain, only the top
        a = i * W.GOLDEN; v = (i * 0.7549) % 1; r = 120 + 580 * math.sqrt(v); y = -900 - 40 * math.sin(2.1 * i) + 0.00012 * r * r; p = at(r * math.cos(a), y, r * math.sin(a)); z = 60 + 34 * math.sin(3.3 * i) ** 2
        if np.linalg.norm(p) < 1090 and abs(r - R(y)) > 95:
            w.part = "great rocks"; w.plate(p, W.unit(U + 0.6 * math.sin(3 * i) * X + 0.6 * math.cos(2 * i) * G), W.unit(X + math.sin(i) * G), (z, z * 0.6, z * 1.3), leaf_)
    b = 1.12; r = 700; p = at(r * math.cos(b), -640, r * math.sin(b)); f = W.unit(-p + U * (p @ U))
    s_ = np.cross(U, f); solid(p, (s_, U, f), (38, 58, 34), 32, (24, 13, 26), lambda e: leaf_, "small ranger"); solid(p + U * 94, (s_, U, f), (32, 34, 32), 18, (21, 12, 22), lambda e: second, "small ranger head"); w.part = "small hat"; w.plate(p + U * 130, U, f, (108, 12, 108), subject); w.plate(p + U * 152, U, f, (54, 30, 54), subject)
    for e in (-1, 1):
        rod_([p - U * 52 + s_ * e * 18, p - U * 96 + s_ * e * 20, p - U * 142 + s_ * e * 22 + f * 16], 23, 23, second, "small legs", 34)
    rod_([p + U * 36 + s_ * 44, p + U * 30 + s_ * 80 + f * 24, p + U * 84 + f * 58 + s_ * 26], 18, 18, leaf_, "small arms", 28); rod_([p + U * 36 - s_ * 44, p + U * 10 - s_ * 66, p - U * 30 - s_ * 52], 18, 18, leaf_, "small arms", 28)      # sh
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1130, d, W.BED)
    first(w, "small hat", "small ranger", "small ranger head", "small arms", "small legs")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, 60, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-760, 240, 760).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 940, 540).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(420, -440, 880).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Skullgarden", "membrane": "Constellation", "cytoplasm": ("Shaving", "even"), "sky": "Well"}
FLORA = [
    {"species": "ReindeerLichen", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hummingbird", "Time"), ("Vulture", "Space"), ("Ram", "Mass"), ("Ladybird", "Charge"), ("Swift", "Space"), ("Beetle", "Time"))]
HIVES = []
