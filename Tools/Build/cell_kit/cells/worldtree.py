"""The ash tree that holds everything up, with the core in the middle of its trunk. There is an eagle at the top of it and a dragon at the bottom, and they have never met, and there is a squirrel.

The squirrel runs up and down all day telling each of them what the other one said.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "worldtree"
SEED = 5351
NAME = "I Am Only Telling You What He Said"
DESCRIPTION = "It goes all the way up and it goes all the way down. There is an eagle on the top, and he has been there from the start. And there is a dragon at the bottom, chewing on a root, and he has been there from the start as well. And they have never met. They would probably have got on. But there is a squirrel. And the squirrel comes down, and he is out of breath, and he says, I do not like to say this, I really do not, but he called you a worm. And the dragon says, he said what. And the squirrel says, I am only telling you what he said. And up he goes. He has not got a nut. Nobody has ever asked him what he does all winter. And it is all resting on this, you understand, the sea, and the ice, and the giants, and us. It has been shaking a bit lately. Fly in where the trunk divides, once round the light, up with the squirrel to the big bird, and then all the way down to the teeth. And if either of them says anything to you, do not pass it on."
ORIGIN = {
    "maker": "two very large animals and one small one who talks",
    "today": "a flora has heard both sides",
    "needs": "a flora thinks that they would probably get on",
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
    for s, z, k in ((-1, 60, 0), (1, 60, 1), (0, -590, 2)):      # it divides to let the light through
        o = X * s; z_ = -1 if s == 0 else 0; q = o * 590 + G * z_ * 600
        w.part = "great trunk"; T.stem(w, [U * -760 + o * 70 + G * z_ * 60, U * -560 + q * 0.55, U * -250 + q * 1.02, q * 1.06 + U * 60, U * 340 + q * 0.80, U * 560 + q * 0.36, U * 690 + q * 0.12], lambda t: 108 - 40 * abs(2 * t - 1) ** 2, 13, 46, second, thick=15)
    roots = []
    for i in range(6):                                          # and it goes all the way down
        v = math.tau * (i + 0.5) / 6; o = ring(v); path = [U * -700 + o * 60, U * -765 + o * 260, U * -760 + o * 520, U * -690 + o * (760 if i % 2 else 800)]; roots.append(path); w.part = "great roots"; T.stem(w, path, lambda t: 76 - 46 * t, 9, 45, second, thick=13)
    lumps = []
    for i in range(26):                                         # a very great deal of leaves
        v = i * W.GOLDEN; R = 830 * math.sqrt((i + 0.4) / 26); y = 850 - 420 * (R / 830) ** 2; c = ring(v) * R + U * y
        w.part = "great boughs"; T.stem(w, [U * 640 + ring(v) * 40, U * (y - 60) + ring(v) * R * 0.55, c - U * 40], lambda t: 44 - 22 * t, 7, 46, second, thick=12); lumps.append((c, 176 - 0.03 * R))
    crown([(c, r) for c, r in lumps], 38, (60, 12, 64), leaf_, "great leaves")
    c = at(-150, 880, 560); f = W.unit(X * 0.45 + G * 0.9); sd = np.cross(U, f)     # there is an eagle on the top
    E = lambda p: np.linalg.norm(p) < 1100
    w.part = "small eagle"
    for i, e in enumerate(W.fibonacci(46)):
        e = np.asarray(e); p = c + sd * e[0] * 44 + U * e[1] * 74 + f * e[2] * 50
        if E(p): w.plate(p, W.unit(sd * e[0] / 44 + U * e[1] / 74 + f * e[2] / 50), W.unit(U + 0.01 * f), (28, 12, 34), subject)
    for s in (-1, 1):                                           # with his wings up, about something
        for i in range(9):
            a = 0.10 + 0.115 * i; b = c + U * 22 + sd * s * (40 + 34 * i) + U * 60 * math.sin(a * 1.5); d = W.unit(sd * s * (0.25 + 0.10 * i) - U * (1.0 - 0.07 * i) - f * 0.2); L = 120 - 5 * i; p = b + d * L * 0.4
            if E(p): w.part = "small eagle wings"; w.plate(p, W.unit(f + 0.3 * U), d, (33, 11, L), subject)
    # and there is a dragon at the bottom
    N = 96; body = []
    for i in range(N):
        t = i / (N - 1); v = 0.75 - 4.75 * t; R = 800 + 40 * math.sin(3 * v); y = -560 + 70 * math.sin(3 * v) + 330 * max(0, (t - 0.72) / 0.28) ** 1.5; body.append(ring(v) * R + U * y)
    run = W.resample(body, 42)
    for i in range(1, len(run) - 1):
        p = run[i]; t = W.unit(run[i + 1] - run[i - 1]); n0 = W.unit(U - t * (U @ t)); b0 = np.cross(t, n0); u = i / len(run); r = 78 * min(1, u * 5) ** 0.7
        for m in range(9):
            v = math.tau * (m + 0.5 * (i % 2)) / 9; o = n0 * math.cos(v) + b0 * math.sin(v); q = p + o * r
            if ok(q): w.part = "great dragon"; w.plate(q, W.unit(o - t * 0.35), W.unit(t + o * 0.35), (math.tau * r / 9 * 0.92 + 3, 13, 48), subject)
        if i % 2 == 0 and ok(p + n0 * (r + 30)):
            w.part = "great dragon spines"; w.plate(p + n0 * (r + 28), b0, W.unit(n0 - t * 0.5), (38, 12, 62), subject)
    h = run[-1]; t = W.unit(run[-1] - run[-6]); t = W.unit(t - U * (t @ U)); f = W.unit(X * 0.9 - U * 0.28 + G * 0.25); sd = W.unit(np.cross(U, f)); up_ = np.cross(f, sd)
    solid(h + f * 40, (sd, up_, f), (84, 72, 110), 74, (36, 14, 40), subject, "great dragon head"); 
    for s, dy in ((1, 34), (-1, -62)):                           # chewing
        for i in range(7):
            for m in (-1, 0, 1):
                w.part = "great dragon head"; w.plate(h + f * (140 + 36 * i) + U * (dy + s * 5 * i) + sd * m * (46 - 4 * i), W.unit(U * s + sd * m * 0.6), f, (44 - 3 * i, 14, 34), subject)
            for m in (-1, 1):
                w.part = "small teeth"; w.plate(h + f * (146 + 36 * i) + U * (dy + s * 5 * i - s * 26) + sd * m * (52 - 5 * i), sd * m, U, (19, 11, 34), leaf_)
    for m in (-1, 1):
        w.part = "small dragon eyes"; w.plate(h + f * 82 + U * 66 + sd * m * 56, W.unit(sd * m + U * 0.6 + f * 0.5), f, (36, 14, 30), leaf_); rod_([h + U * 70 + sd * m * 40, h + U * 140 + sd * m * 70 - f * 60, h + U * 170 + sd * m * 90 - f * 140], 24, 20, subject, "great dragon horns", 40)
    q = 1.75; b = at(700, 190, 190); up = W.unit(U * 0.9 - X * 0.25); f = W.unit(-up); o = W.unit(G * 0.75 + X * 0.6); o = W.unit(o - up * (o @ up)); sd = np.cross(o, up)       # and a squirrel, on his way down
    solid(b, (sd, up, o), (42 * q, 74 * q, 40 * q), 60, (26 * q, 13, 28 * q), leaf_, "small squirrel"); solid(b + f * 98 * q + o * 14 * q, (sd, up, o), (32 * q, 38 * q, 30 * q), 34, (20 * q, 12, 21 * q), leaf_, "small squirrel head")
    for s in (-1, 1):
        w.part = "small squirrel ears"; w.plate(b + f * 74 * q + o * 50 * q + sd * s * 18 * q, sd, W.unit(o - f * 0.5), (14 * q, 11, 28 * q), subject); w.part = "small squirrel eyes"; w.plate(b + f * 106 * q + o * 42 * q + sd * s * 18 * q, W.unit(o + sd * s * 0.7), up, (12 * q, 12, 12 * q), subject)
        rod_([b + f * 50 * q + sd * s * 30 * q, b + f * 84 * q + sd * s * 66 * q - o * 24 * q], 15 * q, 14, leaf_, "small squirrel arms", 30); rod_([b + up * 44 * q + sd * s * 32 * q, b + up * 30 * q + sd * s * 74 * q - o * 24 * q], 18 * q, 14, leaf_, "small squirrel arms", 30)
    tl = [b + up * 66 * q, b + up * 130 * q + o * 30 * q, b + up * 180 * q + o * 80 * q, b + up * 170 * q + o * 140 * q, b + up * 120 * q + o * 140 * q]
    for i, p in enumerate(W.resample(tl, 26)):
        for m in range(8):
            v = math.tau * m / 8 + i; o2 = sd * math.cos(v) + W.unit(o + up) * math.sin(v)
            if ok(p + o2 * 34 * q): w.part = "small squirrel tail"; w.plate(p + o2 * 34 * q, W.unit(o2), W.unit(up + o * 0.3), (22 * q, 11, 34 * q), leaf_)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "small squirrel", "small teeth", "small eagle")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(60, 90, 1090).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-820, -300, 640).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(320, 860, 600).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(380, -420, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Storybook", "membrane": "Firestation", "cytoplasm": ("Herebe", "even"), "sky": "Treehouses"}
FLORA = [
    {"species": "OakSprig", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Muguet", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Owl", "Space"), ("Kestrel", "Charge"), ("Squirrel", "Time"), ("Bee", "Charge"), ("Mouse", "Time"), ("Beetle", "Mass"))]
HIVES = []
