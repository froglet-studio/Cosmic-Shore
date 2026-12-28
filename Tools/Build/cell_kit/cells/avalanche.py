"""Half a mountain of snow coming down through a pine wood, curling over the core like a wave, with three people on skis going a great deal faster than they meant to.

Somebody shouted hello.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "avalanche"
SEED = 4099
NAME = "It Was Only a Small Hello"
DESCRIPTION = "Somebody said hello. That was all it was. They got to the top, and it was so lovely, and there was nobody for miles, and they said, hello. And the mountain said hello. And then the mountain said something else, quite low down, it said it for rather a long time. And everything on that side has decided to come and see who it was. It is not cross. It is only snow. It has been sitting up there since November with nobody to talk to. And it has picked up a shed. And it has got a fence, and it has got a goat, and the goat is on the top and is having the best day of its whole life. And the trees are bending over and going, after you, after you. And there are three people in front of it on six thin bits of wood, and one of them is saying sorry. Fly in along under the curl, round the light, up through the spray, and out past the goat. Do not say anything. Wave."
ORIGIN = {
    "maker": "one hello, and a mountain that had been waiting for one",
    "today": "a flora bows",
    "needs": "a flora that bows very low, and gets up in April",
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
    def wave(u, v, k=0):                                        # it is only snow
        z = 900 * (2 * u - 1); lip = 0.30 * math.sin(2.1 * math.pi * u) + 0.10 * math.sin(7 * u); a = -0.55 + v * (3.05 + lip); r = 660 + 40 * math.sin(5 * u + 3 * v) - 70 * max(0, v - 0.7) + k; s = -math.cos(a) * r - 60; y = math.sin(a) * r * 1.02 - 40; q = math.sqrt(max(0.0, 1080 ** 2 - z * z)); f = min(1.0, q / max(1.0, math.hypot(s, y))); return P(s * f, y * f, z)
    w.part = "great wave"; T.sheet(w, wave, np.linspace(0.04, 0.96, 38), np.linspace(0, 1, 36), lambda i, j: subject if (i * 2 + j) % 9 else leaf_, thick=15)
    for i in range(170):                                        # up through the spray
        u = 0.06 + 0.88 * ((i * 0.7549) % 1); a = i * W.GOLDEN; e = wave(u, 1.0); d = W.unit(wave(u, 1.0) - wave(u, 0.92)); L = 250 * ((i * 0.5698) % 1) ** 1.3; p = e + d * (40 + L) + T.round_about(d, a) * (24 + 0.55 * L)
        if ok(p) and np.linalg.norm(p) < 1088:
            k = 44 - 0.10 * L; w.part = "great spray"; w.plate(p, W.unit(T.round_about(d, 2 * a) + d), T.round_about(U, a), (k, k * 0.6, k), second)
    for i in range(34):                                         # great lumps of it, rolling
        z = 820 * (2 * ((i * 0.7549) % 1) - 1); s = -330 + 470 * ((i * 0.5698) % 1); rr = 34 + 32 * ((i * 0.31) % 1); p = P(s, 0, z); p = p + U * (land(s, z) + rr + 26)
        if ok(p):
            solid(p, (S, U, G), (rr, rr, rr), 12, (rr * 0.95, 14, rr * 0.95), second, "great lumps")
    def skier(p, d, Q, a, hat, body, tag, wild):
        up = W.unit(U - 0.25 * d); d = W.unit(d - up * (d @ up)); hip = p + up * 118 * Q; at = person(hip, W.unit(up - 0.30 * d if not wild else up + 0.5 * d), d, Q, (((-96, 70, 30), (-140, 130, 10)), ((96, 70, 30), (140, 130, 10))) if not wild else (((-110, 160, 0), (-150, 250, 20)), ((110, 160, 0), (150, 250, -20))), (((-34, -50, 62), (-34, -112, 6)), ((34, -50, 62), (34, -112, 6))), hat, True, body, second, second, tag); x = np.cross(up, d)
        for s in (-1, 1):
            e = p + x * s * (34 if not wild else 60) * Q - up * 12; rod_([e - d * 150 * Q, e + d * 130 * Q, e + d * 190 * Q + up * 50 * Q], 24, 15, leaf_, tag + " skis", 46); h = hip + x * s * 142 * Q + up * (128 if not wild else 245) * Q; rod_([h, h - d * 130 * Q - up * 80 * Q], 11, 11, leaf_, tag + " skis", 44)
    skier(P(300, land(300, 700) + 56, 700), P(0.45, 0, 0.75), 1.25, 0, leaf_, second, "great skier", False); skier(P(560, land(560, 380) + 60, 380), P(0.7, 0, 0.5), 1.05, 0, leaf_, second, "great second skier", True)
    e = wave(0.60, 0.80); nn = W.unit(e); d = W.unit(P(0.75, 0.0, 0.5)); d = W.unit(d - nn * (d @ nn)); x = np.cross(nn, d); c = e + nn * 106                      # and it has got a goat
    solid(c, (x, nn, d), (40, 44, 74), 40, (30, 18, 32), second, "great goat"); h = c + d * 100 + nn * 66; solid(h, (x, nn, d), (26, 30, 42), 24, (23, 15, 25), second, "great goat"); rod_([c + d * 60 + nn * 20, h - d * 16], 34, 30, second, "great goat", 30)
    for s in (-1, 1):
        [rod_([c + x * s * 26 + d * z - nn * 34, c + x * s * 30 + d * z - nn * 84], 16, 16, second, "great goat", 26) for z in (-48, 48)]; rod_([h + x * s * 14 + nn * 28, h + x * s * 26 + nn * 78 - d * 20, h + x * s * 40 + nn * 90 - d * 66], 15, 15, leaf_, "great horns", 30)
    e = wave(0.30, 0.62); nn = W.unit(e); x = T.round_about(nn, 0.4); z = np.cross(nn, x); c = e + nn * 84          # it has picked up a shed
    for i in range(4):
        for j in range(3):
            for s in (-1, 1):
                w.part = "great shed"; w.plate(c + x * 42 * (i - 1.5) + nn * 42 * (j - 1) + z * s * 66, z, nn, (39, 15, 39), leaf_ if not (s > 0 and i == 1 and j < 2) else second)
    for i in range(5):
        for s in (-1, 1):
            w.part = "great shed"; w.plate(c + x * 42 * (i - 2) + nn * 96 + z * s * 40, W.unit(nn + s * 0.8 * z), x, (84, 15, 39), second)
    keep_ = []
    for i in range(64):                                         # after you, after you
        a = i * W.GOLDEN; r = 470 + 480 * math.sqrt((i * 0.7549) % 1); b = P(math.cos(a) * r, 0, math.sin(a) * r)
        if b @ S < 60 or (b @ G > 200 and b @ S < 760) or any(np.linalg.norm(b - q) < 250 for q in keep_):
            continue
        g0 = land(b @ S, b @ G); H = 520 + 220 * ((i * 0.5698) % 1); keep_.append(b); bend = lambda t: b + U * (g0 + 20 + H * t * (1 - 0.18 * t)) + S * H * 0.42 * t * t; trk = [bend(t) for t in np.arange(0, 0.92, 46 / H)]
        if len(trk) > 2:
            w.part = "pine trunks"; T.stem(w, trk, lambda t: 40 - 26 * t, 8, 46, second, thick=16)
        for k in range(6):
            t = 0.26 + 0.125 * k; q = H * 0.29 * (1 - 0.14 * k); m = 9 - k; c = bend(t); up = W.unit(bend(t + 0.05) - bend(t - 0.05)); x = T.round_about(up, i); z = np.cross(up, x)
            for j in range(m):
                v = math.tau * (j + 0.5 * (k % 2)) / m; o = x * math.cos(v) + z * math.sin(v); e = c + o * q * 0.62
                if ok(e) and np.linalg.norm(e) < 1090:
                    w.part = "pines"; w.plate(e, W.unit(up * 0.75 + o * 0.66), W.unit(o * 0.75 - up * 0.66), (math.tau * q / m * 0.62, 12, q * 0.9), leaf_)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great skier face", "great skier hat", "great skier hands", "great skier arms", "great skier legs", "great skier body", "great skier skis", "great second skier face", "great second skier hat", "great second skier hands", "great second skier arms", "great second skier legs", "great second skier body", "great second skier skis", "great horns", "great goat", "great shed")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(120, 40, 1094).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(880, 60, 620).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-60, 700, 840).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(330, -330, 990).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Bendyourknees", "membrane": "Greatwave", "cytoplasm": ("Snowmen", "clumps"), "sky": "Itisnotaboutsize"}
FLORA = [
    {"species": "CottonGrass", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Haircap", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Wisp", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Siskin", "Space"), ("Moth", "Time"))]
HIVES = []
