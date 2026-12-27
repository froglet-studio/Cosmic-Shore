"""A white oak that owns itself. A man left it to itself in writing, with the ground for eight feet all round, and here it is signing for it. The core is the seal on the paper.

It has not been in any trouble.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "ownsitself"
SEED = 5281
NAME = "It Has Got It in Writing"
DESCRIPTION = "There was a colonel, and there was a tree in his garden, and he had been very happy under it when he was small. And he got old, and he thought, I am going to have to leave it to somebody. And everybody that he could think of had an axe. So he got out a pen, and he wrote, for and in consideration of the great love I bear this tree, I leave it to itself. And the land, for eight feet on all sides. And it is still there. It is in the middle of a road, and the road goes round. It does not pay any tax. It has been in the paper. It has never once been late with anything, or had people in after eleven. Lawyers go and look at it, and they say, it does not count, a tree cannot sign for it, and then they look up. And it got blown down in the end, and somebody had planted one of its acorns, and they put that in the hole. So that is its son. He has got all of it now. He is being very good about the leaves. Fly in under the arm, along what it says, round the seal, and up the feather. Do not lean on the fence."
ORIGIN = {
    "maker": "something that a man said to a tree when he was eight",
    "today": "a flora would like it to be known that this is private",
    "needs": "a flora has asked if it could have the eight feet next door",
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
    X = -S; at = lambda x, y, z: X * x + U * y + G * z
    bend = lambda x, y: -500 + 150 * ((x - 160) / 640) ** 2 + 80 * (abs(y) / 760) ** 4 * (1 if y > 0 else 1.6)
    def page(x, y, h=0):
        gx = 300 * (x - 160) / 640 ** 2; n = W.unit(at(-gx, 0, 1)); return at(x, y, bend(x, y)) + n * h, n, W.unit(at(1, 0, gx))
    for i in range(24):                                         # he got out a pen
        for j in range(27):
            x, y = -480 + 56 * i, -756 + 57 * j; p, n, t = page(x, y)
            if 470 < np.linalg.norm(p) < 1100:
                w.part = "great paper"; w.plate(p, n, t, (53, 12, 52), leaf_)
    for j in range(12):                                         # for and in consideration of
        y = 640 - 104 * j; x = -400 + (70 if j % 4 == 0 else 0); end = 760 - (260 if j % 4 == 3 else 30 * (j % 3)); i = 0
        while x < end:
            L = 46 + 34 * abs(math.sin(3.7 * i + j)); hh = 15 * math.sin(2.3 * i + 1.7 * j); p, n, t = page(x + L / 2, y + hh, 34)
            if 505 < np.linalg.norm(p) < 1100 and not (y < -430 and x > 300):
                w.part = "great writing"; w.plate(p, n, W.unit(t + 0.42 * math.sin(2.3 * i) * U), (24, 13, L), subject)
            x += L + (12 if i % 4 else 34); i += 1
    sig = [page(330 + 21 * k, -600 + 62 * math.sin(k * 1.05) * (1 - k / 26) - 1.2 * k, 40)[0] for k in range(18)]; rod_(sig, 22, 15, subject, "great signature", 30)
    root = at(-690, -690, 330); w.part = "great trunk"
    T.stem(w, [root, at(-700, -480, 340), at(-680, -200, 350), at(-660, 60, 350), at(-600, 280, 330)], lambda t: 116 - 40 * t, 13, 46, second, thick=15)
    for i in range(6):
        v = math.tau * i / 6; o = X * math.cos(v) + G * math.sin(v); T.stem(w, [root + U * 90, root + U * 20 + o * 100, root - U * 20 + o * 180], lambda t: 34 - 18 * t, 6, 40, second, thick=12)
    T.stem(w, [at(-660, -20, 380), at(-560, -270, 470), at(-330, -480, 420), at(0, -610, 220), at(270, -620, -60), at(400, -570, -300)], lambda t: 62 - 34 * t, 9, 44, second, thick=13)
    T.stem(w, [at(-650, 90, 330), at(-830, 120, 400), at(-930, 10, 440), at(-900, -130, 470)], lambda t: 38 - 18 * t, 7, 42, second, thick=13)
    lumps = [(at(-540 + 330 * math.cos(2.39 * i) * math.sqrt((i + 0.5) / 26), 560 + 190 * math.sin(3.1 * i), 290 + 330 * math.sin(2.39 * i) * math.sqrt((i + 0.5) / 26)), 140 + 24 * math.sin(1.7 * i)) for i in range(26)]
    crown(lumps, 42, (48, 11, 56), subject, "great crown")
    for c, r in ((at(-900, -190, 470), 72), (at(-200, -500, 470), 60)):
        crown([(c, r)], 60, (30, 11, 34), subject, "small twigs")
    q0, q1 = at(410, -590, -330), at(850, 120, -40); ax = W.unit(q1 - q0); L = np.linalg.norm(q1 - q0); sd = W.unit(np.cross(ax, G)); rod_([q0 - ax * 20, q1], 17, 17, second, "great quill", 40)      # up the feather
    for i in range(18):
        t = 0.24 + 0.74 * i / 17; ww = 128 * math.sin(math.pi * min(1, 0.12 + 0.86 * (t - 0.2) / 0.8)) ** 0.7; p = q0 + ax * L * t
        for s in (-1, 1):
            if (i * 5 + (s > 0)) % 13 == 4:
                continue
            for k in range(2):
                e = W.unit(sd * s * 0.86 + ax * 0.5); w.part = "great quill"; w.plate(p + e * ww * (0.30 + 0.46 * k), W.unit(G + 0.25 * s * sd), e, (33, 11, ww * 0.44), subject)
    for i in range(18):                                         # do not lean on the fence
        v = math.tau * i / 18; o = X * math.cos(v) + G * math.sin(v); p = root + o * 236 - U * 40
        if np.linalg.norm(p + U * 50) < 1085:
            w.part = "small fence"; w.plate(p + U * 40, o, U, (24, 22, 92), leaf_); w.plate(p + U * 62 + np.cross(U, o) * 40, o, np.cross(U, o), (14, 11, 56), second)
    for i in range(26):
        t = i * W.GOLDEN; R = 210 * math.sqrt((i + 0.5) / 26); p = root - U * 60 + (X * math.cos(t) + G * math.sin(t)) * R
        if np.linalg.norm(p) < 1100 and R > 90:
            w.part = "small ground"; w.plate(p, U, T.round_about(U, t), (52, 13, 52), leaf_)
    folk(at(-300, -800, 420), U, at(-1, 0, 0.3), 1, leaf_, second, 1.0); folk(at(-160, -780, 520), U, at(-1, 0, 0), 0, second, leaf_, 1.0)       # they say it does not count, and then they look up
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "small people", "small fence", "small twigs", "great signature")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(20, 40, 1085).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-420, 300, 960).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(200, 980, 480).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(420, -420, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Shields", "membrane": "Script", "cytoplasm": ("Acorn", "even"), "sky": "Pencil"}
FLORA = [
    {"species": "OakSprig", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Squirrel", "Time"), ("Owl", "Space"), ("Beetle", "Mass"), ("Firefly", "Charge"), ("Moth", "Space"), ("Hedgehog", "Mass"))]
HIVES = []
