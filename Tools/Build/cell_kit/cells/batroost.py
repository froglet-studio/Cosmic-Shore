"""A dead tree in the middle of the day with two hundred fruit bats asleep in it. They are hanging up by their feet with their wings folded round them, and the core is hanging up with them. One has woken up and is stretching.

They have all got faces like small foxes.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "batroost"
SEED = 5393
NAME = "Keep Your Voice Down, They Were Out All Night"
DESCRIPTION = "They got in at five. They had been twenty miles, for figs, and there had been a bit of trouble about the figs. And now it is the middle of the day, and it is hot, and they are all hung up in the tree like umbrellas. There are two hundred. It is not quiet. One of them says that one is on his foot. One of them has got a baby inside, under the wing, and every so often a very small face comes out, and has a look, and goes back in. They fan themselves. They have got such nice faces, they have got faces like small foxes who have heard something sad. And now and then one opens one wing, all the way, right out, and you can see the sun through it, and all the bones, it is a hand, it is just a very long hand. And then it folds itself up again, one finger at a time. Fly in low, come up between two of them, slide under the big wing, round the light, and out over the top branch. Do not wake up the one on the end. He is the one who screams."
ORIGIN = {
    "maker": "a night of figs, twenty miles each way",
    "today": "a flora has been trying to sleep underneath them",
    "needs": "a flora was a fig once and does not want to talk about it",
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
    bows = [([at(-710, -720, -170), at(-700, -300, -200), at(-560, 200, -210), at(-330, 580, -160), at(0, 700, -60), at(420, 720, 60), at(860, 560, 160)], 84, 40),
            ([at(-330, 580, -160), at(-240, 700, 160), at(-60, 740, 460), at(260, 690, 700)], 56, 26), ([at(-560, 200, -210), at(-740, 380, 60), at(-820, 470, 360), at(-700, 480, 640)], 56, 26),
            ([at(0, 700, -60), at(160, 860, -280), at(420, 800, -520), at(640, 620, -640)], 52, 24), ([at(420, 720, 60), at(620, 880, 20), at(580, 880, -60)], 36, 14), ([at(-240, 700, 160), at(-420, 900, 260), at(-500, 980, 200)], 34, 14), ([at(-700, -300, -200), at(-860, -100, -420), at(-800, 200, -640), at(-560, 380, -780)], 54, 24)]
    for p, a, b in bows:
        w.part = "great boughs" if a < 80 else "great trunk"; T.stem(w, p, lambda t: a - (a - b) * t, 11 if a > 80 else 8, 45, second, thick=9)
    def head(c, dn, f, q, dom):                                 # a face like a small fox who has heard something sad
        sd = np.cross(dn, f); solid(c, (sd, dn, f), (30 * q, 32 * q, 32 * q), 26, (20 * q, 12, 21 * q), dom, "small bat faces"); solid(c + f * 40 * q + dn * 5 * q, (sd, dn, f), (14 * q, 14 * q, 24 * q), 10, (13 * q, 11, 16 * q), dom, "small bat faces")
        for s in (-1, 1):
            w.part = "small ears"; w.plate(c + dn * 38 * q + sd * s * 20 * q, f, W.unit(dn + sd * s * 0.3), (17 * q, 10, 30 * q), second); w.part = "small bat eyes"; w.plate(c + f * 31 * q + sd * s * 14 * q + dn * -4 * q, W.unit(f + sd * s * 0.4), dn, (11 * q, 11, 11 * q), leaf_)
    def bat(top, f, q, look=0.0):                                # hung up like an umbrella
        dn = -U; sd = np.cross(dn, f)
        for s in (-1, 1): rod_([top + sd * s * 10 * q, top + dn * 40 * q + sd * s * 14 * q], 11 * q, 11, subject, "small feet", 24)
        for i in range(6):
            y = 48 + 34 * i; r = (22, 40, 50, 54, 50, 40)[i]; M = 9
            for m in range(M):
                v = math.tau * (m + 0.5 * (i % 2)) / M; o = sd * math.cos(v) + f * math.sin(v); p = top + dn * y * q + o * r * q
                if ok(p): w.part = "great wings"; w.plate(p, W.unit(o - dn * 0.5 * (-1 if i > 3 else 1) * 0.3), dn, (math.tau * r * q / M * 0.92, 10, 32 * q), leaf_)
        head(top + dn * 262 * q, dn, W.unit(f + sd * look), q, subject)
    n = 0
    for bi, (p, a, b) in enumerate(bows):
        if bi in (4, 5): continue
        run = W.resample(p, 172)
        for i, c in enumerate(run[1:]):
            q = (0.95, 1.2, 1.05, 1.3)[n % 4]; top = c - U * (a - 20) if bi else c - U * 60; o = W.unit((c - U * (c @ U)) + 0.01 * G); f = W.unit(o * 0.4 + G * 0.8 + X * 0.6 * math.sin(2.3 * n)); f = W.unit(f - U * (f @ U)); lo = top - U * 300 * q
            if np.linalg.norm(lo) > 470 and np.linalg.norm(top - U * 150 * q) > 500 and c @ U > 100: bat(top, f, q, 0.4 * math.sin(3 * n))
            n += 1
    c = at(560, 40, 330); f = W.unit(G * 0.9 + X * 0.3); sd = np.cross(-U, f); q = 1.75; top = at(560, 640, 300)      # one opens one wing, all the way
    for s in (-1, 1): rod_([top + sd * s * 16, c + U * 130 * q + sd * s * 20], 17, 15, subject, "small feet", 34)
    solid(c + U * 40 * q, (sd, U, f), (40 * q, 92 * q, 36 * q), 70, (26 * q, 13, 28 * q), subject, "small bat body"); head(c - U * 96 * q, -U, W.unit(f - X * 0.3), q * 1.15, subject)
    for s, k in ((-1, 1.0), (1, 0.62)):
        o = X * s * 1.0; sh = c - U * 30 * q + o * 40 * q; wr = sh - U * 120 * q * k + o * 130 * q * k; tips = [wr + W.unit(o * a - U * b_) * L * q * k for a, b_, L in ((0.5, 1.0, 190), (1.0, 0.45, 260), (1.0, -0.15, 270), (0.75, -0.8, 260))]; ends = tips + [c + U * 130 * q + o * 26 * q]
        rod_([sh, wr], 24, 20, subject, "small fingers", 34)
        for t_ in tips: rod_([wr, (wr + t_) / 2 + f * 12, t_], 15, 13, subject, "small fingers", 36)
        for a, b_ in zip(ends, ends[1:]):
            for i in range(7):
                for j in range(6):
                    u, v = (i + 0.5) / 7, (j + 0.5) / 6
                    if u + 0.0 > 1 - 0.16 * math.sin(math.pi * v): continue
                    p = wr + ((a - wr) * (1 - v) + (b_ - wr) * v) * u
                    if ok(p): w.part = "great open wing"; w.plate(p - f * 8, f, W.unit(p - wr), (np.linalg.norm(a - b_) * u / 6 * 0.86, 9, np.linalg.norm(a - wr) / 7 * 0.86), leaf_)
    for i, (x, y, z) in enumerate(((-300, 900, 260), (120, 960, -60), (780, 520, -400), (-840, 560, -160))):       # there had been a bit of trouble about the figs
        solid(at(x, y, z), (X, U, G), (34, 38, 34), 22, (22, 13, 24), subject, "small figs")
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "small bat eyes", "small ears", "small figs")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-60, 20, 1100).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-840, 100, 700).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(240, 1010, 440).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(300, -640, 830).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Sixtyfoursixtyfive", "membrane": "Goodevening", "cytoplasm": ("Catacomb", "streams"), "sky": "Itranatme"}
FLORA = [
    {"species": "CottonGrass", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Muguet", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Duskbat", "Space"), ("Bee", "Charge"), ("Swallow", "Space"), ("Gecko", "Time"), ("Beetle", "Mass"), ("Mouse", "Time"))]
HIVES = []
