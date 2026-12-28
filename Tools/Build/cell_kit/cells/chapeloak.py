"""A very old, very fat oak with a stair going round and round the outside of it to a door half way up, and another door above that, and a small roof with a bell on the top. The core is inside, where the chapel is.

It is still in leaf on one side.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "chapeloak"
SEED = 5333
NAME = "There Is a Chapel Upstairs"
DESCRIPTION = "It was hollow. It had been hit by lightning when it was already five hundred, and it burned out from the top down, all the middle, and it did not die, it just had a lot more room in it. And there was a priest, and he looked in, and he said, well. So they put in a floor, and an altar about as big as a tea tray, and then there was still all that up above, so they put in another one. And they needed a stair. And it goes round the outside, and it leans, and it creaks, and you hold on. Two people can get married up there if they do not bring anybody. It has got wooden tiles where the bark has come off, like a man with patches on his elbows. It has got a pole to lean on. There is a bell. And in April it does it again, on the left hand side, a lot of small green leaves, as if nobody had told it that it was a building. Fly in at the bottom step, twice round with the stair, in at the top door, once past the light, and out by the bell. One at a time."
ORIGIN = {
    "maker": "a hole that a priest looked into",
    "today": "a flora has been christened four hundred times by accident",
    "needs": "a flora is on the side that is still a tree",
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
    def crown(lumps, n, plate, dom, tag):                       # leaves on the outside only
        for i, (c, r) in enumerate(lumps):
            near = [q for k, q in enumerate(lumps) if k != i and np.linalg.norm(q[0] - c) < q[1] + r]
            for e in W.fibonacci(int(n * (r / 150) ** 2) + 6):
                e = np.asarray(e); p = c + e * r
                if ok(p) and all(np.linalg.norm(p - a) > b * 0.93 for a, b in near):
                    w.part = tag; w.plate(p, W.unit(e + 0.22 * np.array([math.sin(p[0]), math.sin(p[1]), math.sin(p[2])])), T.round_about(W.unit(e), p[0]), plate, dom)
    def folk(g, up, f, k, a, b, Q=1.0):                         # somebody, standing about
        f = W.unit(f - up * (f @ up)); sd = np.cross(up, f); solid(g + up * 58 * Q, (sd, up, f), (27 * Q, 52 * Q, 22 * Q), 24, (19 * Q, 12, 23 * Q), a, "small people"); solid(g + up * 132 * Q, (sd, up, f), (22 * Q, 23 * Q, 22 * Q), 14, (16 * Q, 11, 17 * Q), b, "small people")
        for e in (-1, 1):
            h = (70, 128, 40)[(k + (e > 0)) % 3]; rod_([g + up * 88 * Q + sd * e * 26 * Q, g + up * (66 + h * 0.2) * Q + sd * e * 52 * Q + f * 16 * Q, g + up * h * Q + sd * e * 50 * Q + f * 44 * Q], 13, 12, a, "small people", 28)
    X = -S; at = lambda x, y, z: X * x + U * y + G * z; ring = lambda v: X * math.cos(v) + G * math.sin(v)
    def rad(y):
        return 500 + 150 * max(0, (-y - 250) / 420) ** 1.8 - (0 if y < 330 else 0.62 * (y - 330)) + 14 * math.sin(y / 70)
    def door(v, y):                                             # one door, and another one above that
        d = (math.degrees(v) + 180) % 360 - 180
        return (abs((d - 90 + 180) % 360 - 180) < 27 and -330 < y < 270) or (abs((d - 215 + 180) % 360 - 180) < 21 and -120 < y < 330) or (abs((d + 25 + 180) % 360 - 180) < 21 and -420 < y < 60)
    for i in range(27):
        y = -660 + 48 * i; r0 = rad(y); M = int(math.tau * r0 / 56)
        for m in range(M):
            v = math.tau * (m + 0.5 * (i % 2)) / M; r = r0 + 22 * math.sin(7 * v + 0.004 * y) + 10 * math.sin(13 * v); p = ring(v) * r + U * y
            if door(v, y) or not 440 < np.linalg.norm(p) < 1100:
                continue
            patch = math.sin(3 * v + 1.3) + math.sin(y / 120 + 2 * v) > 0.95; w.part = "great patches" if patch else "great trunk"; w.plate(p, W.unit(ring(v) + (0.25 * U if patch else 0.10 * math.sin(5 * m) * U)), U, (math.tau * r0 / M * 0.90, 14, 45), leaf_ if patch else second)
    N = 74; t0 = 1.15; TU = 2.25
    st = lambda t: (t0 + math.tau * TU * t, -640 + 1060 * t)
    for i in range(N):                                          # it goes round the outside, and it leans, and it creaks
        v, y = st(i / (N - 1)); r = rad(y) + 105; o = ring(v); f = np.cross(o, U); p = o * r + U * y
        if not np.linalg.norm(p) < 1090:
            continue
        w.part = "great stair"; w.plate(p, U, o, (math.tau * TU * r / N * 0.88, 13, 128), subject)
        if i % 2 == 0:
            w.part = "great rail"; w.plate(o * (r + 58) + U * (y + 52), o, U, (12, 12, 86), subject)
        if i % 5 == 0:                                          # and you hold on
            w.part = "great props"; a, b = o * (r + 30) + U * (y - 14), o * (r - 70) + U * (y - 130); w.plate((a + b) / 2, W.unit(np.cross(a - b, f)), W.unit(a - b), (18, 16, 140), subject)
    rl = []
    for i in range(N * 2):
        v, y = st(i / (2 * N - 1)); p = ring(v) * (rad(y) + 163) + U * (y + 104); rl.append(p)
    rod_([p for p in rl if np.linalg.norm(p) < 1098], 20, 16, subject, "great rail", 46)
    for i in range(6):                                          # wooden tiles
        y = 640 + 52 * i; r = 330 * (1 - i / 6.6); M = max(6, int(math.tau * r / 62))
        for m in range(M):
            v = math.tau * (m + 0.5 * (i % 2)) / M; o = ring(v); p = o * r + U * y
            if np.linalg.norm(p) < 1096:
                w.part = "great roof"; w.plate(p, W.unit(o * 0.72 + U * 0.7), W.unit(U * 0.72 - o * 0.7), (math.tau * r / M * 0.93, 13, 66), leaf_)
    for i in range(8):
        v = math.tau * i / 8; w.part = "small bell"; w.plate(U * 1000 + ring(v) * 34, ring(v), U, (24, 11, 46), subject); w.plate(U * 966 + ring(v) * 47, W.unit(ring(v) - 0.5 * U), W.unit(U + 0.5 * ring(v)), (34, 11, 26), subject)
    lumps = []
    for i, (v, y, L, q) in enumerate(((3.05, 330, 300, 118), (3.45, 180, 330, 126), (2.75, 120, 330, 112), (3.75, 420, 270, 104), (3.2, 520, 230, 108), (2.45, 380, 260, 96), (0.05, 470, 270, 84))):       # as if nobody had told it that it was a building
        o = ring(v); a = o * (rad(y) - 10) + U * y; b = o * min(rad(y) + L, 900) + U * (y + 120); w.part = "great boughs"; T.stem(w, [a, (a + b) / 2 - U * 24, b], lambda t: 44 - 20 * t, 7, 44, second, thick=13); lumps += [(b + U * 50, q), (b + np.cross(U, o) * 110 + U * 10, q * 0.8), (b - np.cross(U, o) * 105 + U * 20, q * 0.76)]
    crown([(c, r) for c, r in lumps if np.linalg.norm(c) + r * 0.7 < 1085], 48, (42, 11, 48), leaf_, "great leaves")
    for i in range(9):
        v = math.tau * (i + 0.4) / 9; o = ring(v); w.part = "great roots"; T.stem(w, [o * 640 - U * 640, o * 760 - U * 700, o * 860 - U * 690], lambda t: 44 - 26 * t, 6, 42, second, thick=12)
    v, y = st(0.13); folk(ring(v) * (rad(y) + 105) + U * (y + 10), U, np.cross(ring(v), U) * -1, 0, leaf_, second, 0.95); v, y = st(0.17); folk(ring(v) * (rad(y) + 105) + U * (y + 10), U, np.cross(ring(v), U) * -1, 2, second, leaf_, 0.95); v, y = st(0.62); folk(ring(v) * (rad(y) + 105) + U * (y + 10), U, ring(v), 1, leaf_, second, 0.95)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "small people", "small bell", "great rail")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(30, 60, 1090).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-680, 240, 820).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(420, 860, 560).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(560, -420, 840).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Belfry", "membrane": "Clocktower", "cytoplasm": ("Ringing", "even"), "sky": "Itisforthewinter"}
FLORA = [
    {"species": "OakSprig", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Muguet", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Owl", "Space"), ("Swallow", "Space"), ("Mouse", "Time"), ("Bee", "Charge"), ("Squirrel", "Time"), ("Beetle", "Mass"))]
HIVES = []
