"""A wooden boy who has said something that is not true. His nose has gone right round the core and is on its way round again, and it has got leaves on it, and a nest, and some woodpeckers who have come a long way.

He was only asked if he had been to school.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "longnosewood"
SEED = 5509
NAME = "I Was at School"
DESCRIPTION = "All that she said was, did you go to school today. And he said, yes. And it went out by about that much. And she looked at it, and he looked at it, he had to go a bit cross-eyed, and she said, and what did you learn. And he said, sums. And it had a twig on it. And he ought to have stopped there, anybody would have. But he said that the teacher had said that he was the best at sums, and there had been a prize, and the prize was a horse. And it went out of the window. And it went round the church. He could feel things landing on it. And she said, a horse. And he said, yes, it is outside. It has got blossom on it now. There is a family of something in the third fork, and he cannot turn round without knocking the lady at number nine off her steps. All he has got to do is to say it. Fly in past his ear, out along the top of it, mind the nest, right round the light, and sit on the very end. Tell him that it does not show."
ORIGIN = {
    "maker": "a boy, a school and a prize that was a horse",
    "today": "a flora came out when he said sums",
    "needs": "a flora is living on the third lie",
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
    hd = at(-560, 130, 430); f = W.unit(X * 0.62 + G * 0.70 + U * 0.02); up = W.unit(U - f * (f @ U)); sd = np.cross(up, f)
    solid(hd, (sd, up, f), (150, 172, 158), 190, (48, 13, 50), subject, "great head")
    for i in range(16):                                         # a paper hat
        for j in range(5): a = math.tau * (i + 0.5 * (j % 2)) / 16; u = (j + 0.5) / 5; o = sd * math.cos(a) + f * math.sin(a); p = hd + up * (108 + 300 * u) + o * 150 * (1 - u) - f * 60 * u; w.part = "great hat"; ok(p) and i % (1 + (j == 4)) == 0 and w.plate(p, W.unit(o + up * 0.45), W.unit(up - o * 0.45), (56 * (1 - u) + 5, 12, 60), second)
    for s in (-1, 1):
        w.part = "small eyes"; [w.plate(hd + f * 160 + sd * s * 62 + up * 44 + (sd * math.cos(a) + up * math.sin(a)) * 17, f, sd * math.cos(a) + up * math.sin(a), (17, 16, 30), leaf_) for a in (0.3, 1.87, 3.44, 5.01)]; w.plate(hd + f * 150 + sd * s * 66 + up * 96, f, W.unit(sd - up * 0.3 * s), (14, 16, 60), second)
        solid(hd + sd * s * 158, (sd, up, f), (18, 44, 34), 16, (24, 11, 28), subject, "small ears")
    w.part = "small mouth"; [w.plate(hd + f * 152 - up * (74 + 5 * abs(k)) + sd * 26 * k, f, sd, (15, 16, 24), second) for k in (-2, -1, 0, 1, 2)]
    b = hd - up * 330 + f * -40; solid(b, (sd, up, f), (104, 128, 92), 84, (44, 12, 46), leaf_, "great jacket"); [w.plate(hd - up * 196 + (sd * math.cos(a) + f * math.sin(a)) * 74, W.unit(up * 0.8 + (sd * math.cos(a) + f * math.sin(a)) * 0.6), sd * math.cos(a) + f * math.sin(a), (42, 11, 66), subject) for a in np.arange(0, 6.2, 0.785)]
    for s in (-1, 1): rod_([b + sd * s * 108 + up * 74, b + sd * s * 170 - up * 40 + f * 40, b + sd * s * 90 - up * 60 + f * 130], 40, 36, leaf_ if s < 0 else leaf_, "great jacket arms", 46); solid(b + sd * s * 84 - up * 62 + f * 150, (sd, up, f), (30, 30, 30), 14, (24, 12, 26), subject, "great hands")
    n0 = hd + f * 160; pts = [n0, n0 + f * 90 - U * 40]; a0 = 0.62; tilt = lambda v: 0.34 * math.sin(v - 0.4)      # it was only sums
    for i in range(1, 40):
        u = i / 39; v = math.radians(118) - math.radians(560) * u; r_ = 640 + 190 * u; y = -10 - (330 + 60 * u) * math.sin(v) + 90 * u
        q = ring(v) * r_ * 1.0 + U * y
        if i > 2: pts.append(q)
    pts = [p if 540 < np.linalg.norm(p) < 1050 else p * (min(1050, max(540, np.linalg.norm(p))) / np.linalg.norm(p)) for p in pts]
    run = W.resample(pts, 24); n = len(run); k0 = int(n * 0.22); w.part = "great nose"; T.stem(w, run[:k0], lambda t: 52 - 8 * t, 9, 44, subject, thick=9); w.part = "great nose bark"; T.stem(w, run[k0 - 1:], lambda t: 44 - 28 * t, 8, 46, second, thick=8, furrow=0.10)
    for i in range(58):                                         # and there had been a prize
        k = int(n * (0.17 + 0.82 * i / 57)); k = min(k, n - 2); c = run[k]; t = W.unit(run[k + 1] - run[k - 1]); a = i * W.GOLDEN; x_ = W.unit(np.cross(t, U)); o = W.unit(x_ * math.cos(a) + U * (0.45 + 0.8 * abs(math.sin(a))) + 0.35 * t); L = 90 + 90 * ((i * 0.618) % 1); e = c + o * L
        if not 470 < np.linalg.norm(e) < 1070: continue
        rod_([c + o * 24, (c + e) / 2 + U * 8, e], 13, 12, second, "great twigs", 36); s_ = W.unit(np.cross(o, t))
        for j in range(3):
            for s in (-1, 1): p = c + o * L * (0.45 + 0.24 * j) + s_ * s * 28; w.part = "great leaves"; ok(p) and w.plate(p, W.unit(np.cross(o, s_) + 0.3 * s * s_), W.unit(o + s_ * s * 0.9), (27, 9, 54), leaf_)
        if i % 5 == 2: [w.plate(e + (s_ * math.cos(q) + np.cross(o, s_) * math.sin(q)) * 17 + o * 8, W.unit(o + 0.3 * s_), s_ * math.cos(q) + np.cross(o, s_) * math.sin(q), (18, 9, 26), subject) for q in np.arange(0, 6.2, 1.257)]
    c = run[int(n * 0.55)] + U * 62                             # mind the nest
    for k in range(3):
        for i in range(11): v = math.tau * (i + 0.5 * k) / 11; p = c + ring(v) * (56 + 13 * k) + U * 18 * k; w.part = "small nest"; ok(p) and w.plate(p, ring(v), W.unit(np.cross(U, ring(v)) + U * 0.25 * (-1) ** i), (15, 12, 40), second)
    for v in (0.4, 2.5, 4.6): solid(c + ring(v) * 24 + U * 50, (X, U, G), (19, 30, 19), 12, (17, 11, 20), subject, "small birds")
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "small eyes", "small mouth", "small nest", "small birds", "great twigs")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(30, 20, 1095).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-560, 300, 880).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(200, 880, 600).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(560, -280, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Rootball", "membrane": "Score", "cytoplasm": ("Shaving", "even"), "sky": "Gauze"}
FLORA = [
    {"species": "Willow", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.6},
    {"species": "Muguet", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Dryocopus", "Charge"), ("Swallow", "Space"), ("Squirrel", "Time"), ("Bee", "Charge"), ("Mouse", "Mass"), ("Beetle", "Mass"))]
HIVES = []
