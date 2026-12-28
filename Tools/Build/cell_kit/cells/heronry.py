"""One tree with all of the herons in it. It opens round the core like a candlestick, with a nest on the end of every arm and somebody standing in each of them looking down his nose, and one more is coming in with a stick.

It was a very good stick when he set off.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "heronry"
SEED = 5504
NAME = "Everybody Has Brought a Stick"
DESCRIPTION = "They do not talk to each other all year. You will see one by the river, on his own, with his shoulders up, like a man waiting for a bus that he knows is not coming. And then it is February, and every one of them comes to the same tree. They have been coming to it for about four hundred years. It is the noisiest place you ever heard in your life. It sounds like somebody moving furniture. And he comes in, and he has got a stick, and he gives it to her, and she looks at it. She has a good long look. And then she puts it in, and she takes it out, and she puts it in somewhere else, and he goes and gets another one. They do that about a thousand times. The ones next door pinch them. And there is an old one at the top who has got the best nest, it is as big as a bed, and nobody can remember it not being there. Fly in with your stick, up the trunk, round behind the light, and stop at every nest until somebody takes it. Do not be upset. It is a very nice stick."
ORIGIN = {
    "maker": "a tree, forty herons and a lot of sticks",
    "today": "a flora is holding up the best nest",
    "needs": "a flora has been put in somewhere else",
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
    def beast(g, up, f, Q, L, H, coat, dark, neck=1.0, horns=0, bush=0, kid=0):      # anything with a leg at each corner, seen from the side
        f = W.unit(f - up * (f @ up)); sd = np.cross(up, f); b = g + up * H * Q; th = 0.30 * L
        solid(b, (sd, up, f), (th * 0.72 * Q, th * Q, L * 0.55 * Q), int(16 + L * 0.2), (35 * Q, 12, 44 * Q), coat, "great beasts")
        for e in (-1, 1):
            for s in (-1, 1):
                h = b + f * e * L * 0.40 * Q + sd * s * th * 0.42 * Q - up * th * 0.55 * Q; k = f * (20 if (e * s) > 0 else -20) * Q; rod_([h, (h + g + (h - b - up * ((h - b) @ up))) / 2 + k * 0.4, g + (h - b) - up * ((h - b) @ up) + k], 15 * Q, 15 * Q, dark, "great beast legs", 26)
        n0 = b + f * L * 0.46 * Q + up * th * 0.4 * Q; hd = n0 + f * L * 0.26 * Q + up * L * 0.40 * neck * Q
        rod_([n0, (n0 + hd) / 2 - f * 6 * Q, hd], 34 * Q, 30 * Q, coat, "great beast necks", 26); solid(hd + f * 20 * Q, (sd, up, f), (19 * Q, 22 * Q, 42 * Q), 18, (17 * Q, 11, 22 * Q), coat, "great beast heads")
        for s in (-1, 1):
            w.part = "great beast ears"; w.plate(hd + sd * s * 19 * Q + up * 28 * Q - f * 8 * Q, sd, up, (13 * Q, 9, 32 * Q), dark)
            if horns:
                a = hd + up * 26 * Q + sd * s * 9 * Q; m1 = a + up * 62 * Q - f * 40 * Q + sd * s * 40 * Q; m2 = a + up * 150 * Q - f * 6 * Q + sd * s * 58 * Q; rod_([a, m1, m2], 13 * Q, 12 * Q, dark, "great antlers", 28)
                for u in (0.3, 0.6, 0.85): c = a + (m2 - a) * u - f * 30 * Q * (1 - u) + sd * s * 20 * Q; rod_([c, c + f * 46 * Q + up * 34 * Q], 11 * Q, 10 * Q, dark, "great antlers", 26)
        t = b - f * L * 0.54 * Q + up * th * 0.3 * Q
        if bush: solid(t - f * 52 * Q + up * 2 * Q, (sd, up, f), (20 * Q, 22 * Q, 62 * Q), 20, (18 * Q, 11, 26 * Q), coat, "great beast tails")
        else: w.part = "great beast tails"; w.plate(t - f * 8 * Q, W.unit(-f + up * 0.3), up, (20 * Q, 12, 34 * Q), leaf_)
    def bird(g, up, f, Q, body, trim, neck=((0, 0, 0),), wings=0):                 # a heron, on its own two legs or its own two wings
        f = W.unit(f - up * (f @ up)); sd = np.cross(up, f); v = lambda s, y, l: g + (sd * s + up * y + f * l) * Q
        solid(v(0, 112, -14), (sd, W.unit(up + f * 0.45), W.unit(f - up * 0.45)), (25 * Q, 30 * Q, 66 * Q), 34, (20 * Q, 11, 28 * Q), body, "great herons")
        rod_([v(0, 136, 36), v(0, 176, 62), v(0, 214, 34), v(0, 250, 48)], 17 * Q, 16 * Q, trim, "great heron necks", 22); solid(v(0, 258, 62), (sd, up, f), (13 * Q, 14 * Q, 27 * Q), 12, (13 * Q, 10, 17 * Q), trim, "great heron heads")
        rod_([v(0, 256, 86), v(0, 250, 160)], 12 * Q, 11 * Q, subject, "great heron bills", 26); rod_([v(0, 270, 44), v(0, 262, -20)], 9 * Q, 8 * Q, second, "great heron plumes", 24)
        if not wings:
            for s in (-1, 1): rod_([v(s * 11, 88, -10), v(s * 11, 44, -22), v(s * 11, 2, -8)], 9 * Q, 9 * Q, subject, "great heron legs", 24)
        else:
            rod_([v(0, 96, -60), v(0, 88, -190)], 11 * Q, 10 * Q, subject, "great heron legs", 28)
            for s in (-1, 1):
                for i in range(9): w.part = "great heron wings"; p = v(s * (34 + 27 * i), 126 + 15 * i - 0.9 * i * i, -26 + 2 * i); ok(p) and w.plate(p, W.unit(up - s * sd * 0.3), f, (24 * Q, 10, (104 - 5 * i) * Q), body if i < 5 else trim)
    w.part = "great trunk"; T.stem(w, [at(-20, -1040, 0), at(20, -860, 0), at(0, -680, 0), at(0, -560, -10)], lambda t: 130 - 46 * t + 60 * math.exp(-t * 12), 16, 44, second, thick=5, furrow=0.10)
    for i in range(8): a = math.tau * i / 8 + 0.2; e = at(0, -1040, 0) + ring(a) * 260 + U * 14; e = e if np.linalg.norm(e) < 1070 else e * 1070 / np.linalg.norm(e); w.part = "great roots"; T.stem(w, [at(0, -950, 0) + ring(a) * 90, at(0, -1010, 0) + ring(a) * 170, e], lambda t: 34 - 20 * t, 6, 38, second, thick=8)
    nests = ((-900, -120, 30, 1, 1.0), (900, -60, 0, -1, 1.0), (-640, 330, 60, 1, 1.05), (660, 380, 40, -1, 1.05), (-235, 610, 40, -1, 1.0), (240, 650, 90, -1, 1.12), (-560, -330, 380, 1, 0.9), (560, -300, 400, -1, 0.9), (-330, 420, -560, 1, 0.9), (340, 380, -580, -1, 0.9))
    for m, (x, y, z, d, q) in enumerate(nests):
        s = 1 if x > 0 else -1; R = max(560, math.hypot(math.hypot(x, y), z)); e = at(x, y, z); a0 = at(0, -600, 0); pts = [a0]
        for u in (0.25, 0.5, 0.75):
            p = a0 * (1 - u) + e * u + at(s * 190, -60, 0) * math.sin(math.pi * u) * (1.0 if y < 500 else 2.1); r_ = 560 + (R - 560) * u + 60 * math.sin(math.pi * u); p = p * max(1, r_ / np.linalg.norm(p)); pts.append(p)
        pts.append(e - U * 10); w.part = "great limbs"; T.stem(w, pts, lambda t: 50 - 24 * t, 8, 44, second, thick=3.6, furrow=0.08)
        run = W.resample(pts, 70)
        for i, p in enumerate(run[3:-1]):                       # a few leaves, it is only February
            v = i * W.GOLDEN + m; o = W.unit(ring(v) + U * 0.4); c = p + o * 96
            rod_([p + o * 30, c], 12, 12, second, "small twigs", 34)
            for j in range(3): b_ = W.unit(o + 0.8 * ring(v + 2.1 * j)); p2 = c + b_ * 34; w.part = "great leaves"; ok(p2) and w.plate(p2, W.unit(np.cross(b_, U) + 0.6 * U), b_, (34, 10, 58), leaf_)
        for k in range(3):                                      # a nest, which is all sticks
            for i in range(11): v = math.tau * (i + 0.5 * k) / 11; w.part = "great nests"; p = e + ring(v) * (74 + 17 * k) * q + U * (4 + 20 * k); ok(p) and w.plate(p, W.unit(ring(v) + U * 0.2), W.unit(np.cross(U, ring(v)) + U * 0.28 * (-1) ** i), (17, 13, 58 * q), leaf_)
        bird(e + U * 26, U, W.unit(X * d + G * 0.22), 1.22 * q, subject, subject)
        if m % 3 == 0: [solid(e + ring(v) * 44 + U * 52, (X, U, G), (15, 34, 15), 9, (16, 10, 22), subject, "small chicks") for v in (0.6, 2.8)]
    f = W.unit(X * 0.95 + U * 0.12 + G * 0.1); g = at(-180, 860, 330) - U * 0; bird(g - U * 60, U, f, 1.15, subject, subject, wings=1); rod_([g - U * 60 + f * 190 + U * 280 - G * 120, g - U * 60 + f * 190 + U * 292 + G * 140], 15, 14, second, "great stick", 40)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "great heron bills", "great heron necks", "great heron heads", "great heron legs", "great stick")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(30, 20, 1095).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-620, -300, 840).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(260, 880, 560).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(420, -640, 760).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Dotheycomeinones", "membrane": "Iusuallycutitup", "cytoplasm": ("Saltlake", "clumps"), "sky": "Herons"}
FLORA = [
    {"species": "Reed", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.5},
    {"species": "Iris", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Heron", "Space"), ("Swallow", "Space"), ("Squirrel", "Time"), ("Bee", "Charge"), ("Owl", "Mass"), ("Beetle", "Mass"))]
HIVES = []
