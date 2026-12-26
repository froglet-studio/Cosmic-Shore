"""A plant that has been in the same pot for eleven years, the roots gone round and round the core inside it and the pot coming off in six pieces.

It did say to repot it.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "potbound"
SEED = 4261
NAME = "It Did Say to Repot It"
DESCRIPTION = "It was a present. It was only so big. And there was a little stick in it, and on the stick it said, repot in spring. And it did not say which one. So it has gone round. It got to the side, and it thought, right, and it went round again. It has been round four hundred times, it is like a person looking for their glasses. And it never made a fuss. It put out a leaf every now and then to be polite. And there was a sort of creak, last Tuesday, in the night. And then there was a tink. And there is a root out of the hole in the bottom, and it has got hold of the radiator. Fly in at the crack, round the light, round and round and round with the rest of it, and out at the top, where the leaves are. There was a bigger pot. It was in the shed. It was in the shed the whole time."
ORIGIN = {
    "maker": "somebody who was going to do it on Sunday",
    "today": "a flora has run out of round",
    "needs": "a flora that is quite all right, thank you, and could you pass the radiator",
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
    ys = np.array([-640, -600, -420, -200, 0, 200, 360, 470, 560], float); rr = np.array([250, 420, 500, 560, 612, 664, 690, 560, 250], float); rad = lambda y: np.interp(y, ys, rr); d_ = lambda a: S * math.cos(a) + G * math.sin(a)
    for k in range(21):                                         # it got to the side, and it went round again
        hv = 1 if k % 3 else -1; q = []; T_ = 0.62 + 0.13 * (k % 4)
        for t in np.linspace(0, 1, 44):
            y = 540 - 1165 * (t + 0.035 * math.sin(9 * t + k)); a = math.tau * (k / 21 + hv * T_ * t) + 0.16 * math.sin(7 * t + 2 * k); q.append(d_(a) * (rad(y) - 18 + (30 if hv < 0 else -8) + 12 * math.sin(11 * t + k)) + U * y)
        q = [p for p in W.resample(q, 44) if 452 < np.linalg.norm(p) < 1090]; w.part = "great roots"; T.stem(w, q, lambda t, k=k: (30 if k % 2 else 23) * (1 - 0.35 * t), 5, 44, subject if k % 3 else second, thick=14)
    for k in range(3):                                          # and round, at the bottom, and there is one out of the hole
        rod_([d_(a) * (430 - 74 * k + 14 * math.sin(3 * a)) + U * (-628 - 22 * k) for a in np.linspace(0.3 * k, 6.1 + 0.3 * k, 60)], 34, 26, subject, "great roots", 42)
    w.part = "great roots"; T.stem(w, W.resample([U * -690, U * -760 + S * 30, U * -850 - S * 40, U * -930 + S * 60, U * -960 + S * 200, U * -930 + S * 330], 40), lambda t: 26 - 12 * t, 6, 40, subject, thick=14)
    def wob(a, y):
        return 0.10 * math.sin(y / 47.0 + 2 * a) + 0.05 * math.sin(y / 19.0)
    six = [0.80, 1.95, 2.75, 3.95, 4.80, 5.80]                  # and the pot coming off in six pieces
    for i, a0 in enumerate(six):
        a1 = six[(i + 1) % 6] + (math.tau if i == 5 else 0); am = (a0 + a1) / 2; out = 96 + 34 * (i % 3); tilt = 0.10 * (1 if i % 2 else -0.6)
        rows = [(y, 47) for y in np.arange(-610, 330, 49)]
        for y, h in rows:
            r = rad(y) + 62; n_ = max(2, round(r * (a1 - a0) / 54))
            for j in range(n_):
                a = a0 + (a1 - a0) * (j + 0.5) / n_; e = d_(a)
                if a < a0 + 0.07 + wob(a0, y) or a > a1 - 0.07 + wob(a1, y) or i == 0 and y > -210 + 120 * math.sin(3 * a):
                    continue
                p = e * r + U * y + d_(am) * out + U * (-40 * (i % 2) + 22 * (i % 3)) + d_(am) * tilt * y; sl = W.unit(U + e * 0.21); w.part = "great pot"; w.plate(p, np.cross(np.cross(U, e), sl), sl, (r * (a1 - a0) / n_ * 0.92, 24, h * 0.93), leaf_ if y < 230 else second)
                if y > 230 and i != 0:
                    w.part = "great rim"; w.plate(p + e * 34, e, U, (r * (a1 - a0) / n_ * 0.92, 26, h * 0.93), second)
    for k in range(9):                                          # it puts out a leaf every now and then to be polite
        a = math.tau * k / 9 + 0.18; e = d_(a); L = 1 - 0.12 * (k % 3); q = [U * 560 + e * 70, U * (760 + 30 * (k % 3)) + e * 170 * L, U * (850 - 40 * (k % 2)) + e * 400 * L, U * (730 - 60 * (k % 2)) + e * 640 * L, U * (520 - 90 * (k % 3)) + e * 790 * L]
        run = W.resample(q, 40); n_ = len(run); s = np.cross(U, e); fr = lambda t: run[0] * 0 + np.array([np.interp(t * (n_ - 1), range(n_), [p[c] for p in run]) for c in range(3)])
        rod_(run[:max(3, n_ // 4)], 30, 26, second, "great leaf stalks", 40)
        wid = lambda t: 118 * math.sin(math.pi * min(1, max(0, (t - 0.16) / 0.84)) ** 0.8) ** 0.8 * L
        w.part = "great leaves"; T.sheet(w, lambda u, v: fr(u) + s * v * wid(u) + U * 34 * abs(v) * (1 if wid(u) > 20 else 0), np.linspace(0.2, 0.985, 17), np.linspace(-1, 1, 7), lambda i, j: leaf_, skip=lambda i, j, k=k: (i + k) % 5 == 4 and j in (0, 5), thick=11)
    b = d_(1.05) * 640 + U * 400; rod_([b, b + U * 150 + d_(1.05) * 30], 20, 16, second, "great label", 38); c = b + U * 235 + d_(1.05) * 46; f = W.unit(d_(1.05) - 0.2 * U); x = np.cross(U, f); up = np.cross(f, x)          # it did say
    for i in range(4):
        for j in range(3):
            w.part = "great label"; w.plate(c + x * 44 * (i - 1.5) + up * 44 * (j - 1), f, up, (42, 14, 42), second)
    for j in range(3):
        for i in range(3 - (j == 2)):
            w.part = "great label words"; w.plate(c + f * 20 + x * (52 * (i - 1)) - up * 40 * (j - 1), f, x, (13, 10, 42), subject)
    for i in range(9):
        a = math.tau * (i + 0.2) / 9; w.sow(d_(a) * 640 + U * 420, W.unit(U + 0.4 * d_(a)), W.BED)
    first(w, "great label words", "great label", "great leaf stalks", "great leaves", "great rim", "great roots", "great pot")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-40, 0, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-820, 120, 700).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(260, 1000, 330).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(340, -660, 720).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Radiolarian", "membrane": "Stitches", "cytoplasm": ("Grain", "even"), "sky": "Overhang"}
FLORA = [
    {"species": "Haircap", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Time"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Moth", "Space"), ("Beetle", "Time"))]
HIVES = []
