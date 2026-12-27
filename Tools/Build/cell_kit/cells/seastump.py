"""A great oak stump standing upside down on a beach with its roots in the air, and fifty-five split oak posts in a ring round it. The core is held up in the roots. The sea covered it over four thousand years ago and has just uncovered it.

Nobody has any idea.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "seastump"
SEED = 5273
NAME = "Somebody Put It in Upside Down"
DESCRIPTION = "The tide went out one morning, and it went out a bit further than usual, and there was a ring of posts. And in the middle was a tree the wrong way up. It has got its feet in the air. It is four thousand years old, and they know when, they know that it was the spring, they could tell from the rings, and they know that it was the year that somebody had just got fifty different axes. And they still do not know why. Everybody has got an idea. It was so that you could lie in it, and birds could come. It was so that the tree could grow down, into the other place, for somebody who was there. It was a mistake, and they all stood back, and nobody liked to say. And all of the posts have got the bark on the outside, so when you go in, it is like going in a tree. So you squeeze in at the gap, sideways. And there it is, holding something up. Fly in at the gap in the posts, under the roots, up between the fingers, and round on the wet sand before it comes back in. It does come back in."
ORIGIN = {
    "maker": "a thing that fifty people did in one week in the spring",
    "today": "a flora has been holding its breath for four thousand years",
    "needs": "a flora thinks that it was the right way up all along",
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
    for i in range(7):                                          # the wrong way up
        y = -790 + 46 * i; r = 200 + 9 * math.sin(i) + (24 if i == 6 else 0)
        for m in range(20):
            v = math.tau * (m + 0.5 * (i % 2)) / 20; p = at(0, y, 0) + ring(v) * (r + 7 * math.sin(5 * v)); w.part = "great stump"; w.plate(p, ring(v), U, (56, 16, 42), subject)
    K = 13
    for i in range(K):                                          # it has got its feet in the air
        v = math.tau * (i + 0.75) / K; o = ring(v); sd = np.cross(U, o); q = 1 + 0.16 * math.sin(2.7 * i); wob = 60 * math.sin(3.1 * i)
        low = i % 3 == 0; pts = [at(0, -560, 0) + o * 170, at(0, -500, 0) + o * 300, at(0, -330, 0) + o * 470 + sd * wob * 0.4, at(0, -40, 0) + o * 580 + sd * wob, at(0, 230 * q, 0) + o * 590 + sd * wob * 1.3, at(0, 420 * q, 0) + o * (560 if low else 700) + sd * wob * 0.7, at(0, 560 * q, 0) + o * (430 if low else 820) + sd * wob * 0.2]
        if low:
            pts = [p if np.linalg.norm(p) > 540 else W.unit(p) * 540 for p in pts[1:]]
        w.part = "great roots"; T.stem(w, pts, lambda t: 66 * (1 - t) ** 0.8 + 12, 8, 44, subject, thick=14)
        for k, (j, side) in enumerate(((3, 1), (4, -1), (4, 1))):
            b = pts[min(j, len(pts) - 2)]; e = W.unit(o * 0.7 + sd * side + U * (0.5 - 0.3 * k)); T.stem(w, [b, b + e * 90, b + e * 170 + U * 50, b + e * 215 + U * 120], lambda t: 25 - 13 * t, 5, 38, subject, thick=11)
    N = 47
    for i in range(N):                                          # so when you go in, it is like going in a tree
        v = math.tau * i / N + 0.03; f = math.degrees(math.atan2(math.sin(v - 1.95), math.cos(v - 1.95)))
        if abs(f) < 5:
            continue
        R = 895 + 12 * math.sin(4 * i); H = 330 + 60 * math.sin(2.3 * i) + 40 * math.sin(0.9 * i); H = 220 + 0.35 * H if math.sin(v) > 0.45 else H; o = ring(v); sd = np.cross(U, o); lean = 0.05 * math.sin(3 * i)
        for j in range(int(H / 52)):
            y = -585 + 52 * j; c = at(0, y, 0) + o * R + sd * lean * 52 * j
            if np.linalg.norm(c) < 1096:
                w.part = "great posts"; w.plate(c + o * 26, o, U, (74, 16, 49), second); w.plate(c + o * 2 + sd * 42, W.unit(sd + o * 0.4), U, (34, 13, 49), second); w.plate(c + o * 2 - sd * 42, W.unit(-sd + o * 0.4), U, (34, 13, 49), second); w.part = "great pale sides"; w.plate(c - o * 18, -o, U, (62, 12, 49), leaf_)
    for i in range(230):                                        # on the wet sand
        t = i * W.GOLDEN; R = math.sqrt(0.07 + 0.93 * (i + 0.5) / 230) * 850; p = at(R * math.cos(t), -612 + 7 * math.sin(R / 26), R * math.sin(t))
        if 470 < np.linalg.norm(p) < 1096:
            w.part = "great sand"; w.plate(p, W.unit(U + 0.14 * math.cos(R / 26) * ring(t)), np.cross(U, ring(t)), (43, 11, 68), leaf_)
    for i in range(4):                                          # before it comes back in
        for j in range(40):
            v = math.tau * j / 40; R = 960 + 34 * i + 12 * math.sin(5 * v + i); p = at(R * math.cos(v), -470 + 30 * i - 60, R * math.sin(v))
            if np.linalg.norm(p) < 1106 and 1 < (j + i) % 5:
                w.part = "great tide"; w.plate(p, W.unit(U - 0.4 * ring(v)), np.cross(U, ring(v)), (24, 10, 100), leaf_)
    for k, (v, R) in enumerate(((2.05, 760), (0.9, 740), (1.35, 770), (4.4, 760))):
        folk(ring(v) * R - U * 596, U, -ring(v), k, (second, leaf_)[k % 2], (subject, second)[k % 2], 0.95)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "small people", "great tide", "great pale sides")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(20, 420, 1000).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-640, 260, 830).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(120, 1045, 280).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-250, -330, 700).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Antlers", "membrane": "Downbelow", "cytoplasm": ("Whelk", "even"), "sky": "Well"}
FLORA = [
    {"species": "Bladderwrack", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Marram", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gull", "Space"), ("Crab", "Mass"), ("Heron", "Time"), ("Egret", "Space"), ("Eel", "Charge"), ("Hopper", "Time"))]
HIVES = []
