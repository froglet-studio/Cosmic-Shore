"""A cricket match with a tree on the pitch. It was there first, so they left it where it was and made up a rule. Somebody has just hit the ball straight up into it, and the core is the ball, and everybody is looking up.

If it hits the tree it counts as four.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "pitchtree"
SEED = 5449
NAME = "If It Hits the Tree It Is Four"
DESCRIPTION = "It is a lime. It was already there. They laid out the ground all round, very green, very flat, and there was a tree standing on it, inside the rope, and somebody said, well, that will have to come down. And there was a silence. So it is in the rules. If it hits the tree it is four. It does not matter if it hits a leaf or goes over the top. If it gets stuck in the tree, that has not been decided, there was a meeting about it in 1910 and they had tea. Three people have ever hit it clean over. And it blew down one night, in the winter, when it was a hundred and eighty, and in the morning there was a little one next to it, that somebody had been growing in secret for six years, just in case. Look. He has hit that one very well. He is not even running. Fly in over the rope, across the grass, up with the ball, and into the leaves. Nobody has got it. Somebody shout something."
ORIGIN = {
    "maker": "a tree that was there first and a very long meeting",
    "today": "a flora counts as four",
    "needs": "a flora has been grown in secret for six years, just in case",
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
    gy = -640
    for i in range(760):                                        # very green, very flat
        v = i * W.GOLDEN; r = 850 * math.sqrt((i + 0.5) / 760); x, z = r * math.cos(v), r * math.sin(v); p = at(x, gy, z)
        if abs(x + 40) < 62 and abs(z - 300) < 262 or not ok(p): continue
        w.part = "great grass"; w.plate(p, U, X, (56, 7, 50), leaf_ if int((x + 2000) / 150) % 2 else second)
    for i in range(9):
        for j in (-1, 0, 1): w.part = "small pitch"; w.plate(at(-40 + 38 * j, gy + 2, 68 + 58 * i), U, G, (35, 12, 54), subject)
    for i in range(110):
        v = math.tau * i / 110; w.part = "small rope"; w.plate(ring(v) * 880 + U * (gy + 4), U, np.cross(U, ring(v)), (17, 17, 46), subject)
    b = at(-560, gy, -330)                                      # it was there first
    w.part = "great trunk"; T.stem(w, [b, b + at(10, 260, 10), at(-560, -60, -330), at(-520, 260, -330), at(-420, 520, -300)], lambda t: 92 - 46 * t, 11, 46, second, thick=15)
    for i in range(6): v = math.tau * i / 6; w.part = "great roots"; T.stem(w, [b + U * 50 + ring(v) * 80, b + U * 16 + ring(v) * 170, b + U * 6 + ring(v) * 250], lambda t: 30 - 18 * t, 5, 42, second, thick=11)
    lumps = []
    for x, y, z, r in ((-620, 330, -120, 160), (-700, 120, -420, 160), (-380, 660, -260, 172), (-640, 560, -330, 165), (-60, 760, -330, 172), (240, 700, -420, 150), (-340, 720, 160, 160), (-20, 830, 40, 158), (280, 720, 40, 140), (-620, 480, 200, 142), (-180, 430, -640, 170), (180, 420, -680, 150), (-480, 230, -640, 160), (-760, -60, -180, 124), (470, 540, -330, 120), (-880, 260, -120, 120)):
        c = at(x, y, z); lumps.append((c, r)); a = at(-540, min(420, max(-60, y - 260)), -330); m_ = (a + c) / 2; m_ = m_ * max(1, 640 / np.linalg.norm(m_)); w.part = "great boughs"; T.stem(w, [a, m_, c], lambda t: 40 - 24 * t, 7, 46, second, thick=12)
    crown(lumps, 42, (50, 7, 54), leaf_, "great leaves")
    def man(g, f, q, up_=True, bat=False, pads=False):           # everybody is looking up
        sd = np.cross(U, f); solid(g + U * 120 * q, (sd, U, f), (33 * q, 56 * q, 25 * q), 34, (23 * q, 13, 27 * q), subject, "small players"); hd = g + U * 200 * q - f * 6 * q; solid(hd, (sd, U, f), (24 * q, 26 * q, 24 * q), 18, (18 * q, 12, 19 * q), second, "small players"); w.part = "small caps"; w.plate(hd + U * 27 * q, W.unit(U - f * 0.3), f, (36 * q, 13, 36 * q), leaf_); w.plate(hd + U * 30 * q + f * 32 * q, W.unit(U - f * 0.5), f, (30 * q, 10, 22 * q), leaf_)
        for s in (-1, 1): rod_([g + U * 78 * q + sd * s * 15 * q, g + U * 40 * q + sd * s * 24 * q, g + U * 4 * q + sd * s * 28 * q], (30 if pads else 20) * q, 18, subject, "small players", 36)
        if bat:
            h = g + U * 214 * q + sd * 62 * q + f * 40 * q
            for s in (-1, 1): rod_([g + U * 156 * q + sd * s * 32 * q, h + sd * (s - 1) * 6 * q], 15 * q, 14, subject, "small players", 34)
            d = W.unit(U * 0.75 + sd * 0.75 - f * 0.2); rod_([h, h + d * 60 * q], 13 * q, 13, second, "small bat", 28)
            for k in range(4):
                for e in (-1, 1): w.part = "small bat"; w.plate(h + d * (80 + 38 * k) * q + np.cross(d, f) * e * 14 * q, f, d, (25 * q, 17, 35 * q), second)
        else:
            for s in (-1, 1): rod_([g + U * 156 * q + sd * s * 32 * q, g + U * (180 if up_ else 120) * q + sd * s * 62 * q + f * 18 * q, g + U * (246 if up_ else 80) * q + sd * s * 40 * q + f * 44 * q], 15 * q, 14, subject, "small players", 34)
    T_ = lambda x, z: W.unit(at(-x, 0, -z) + 1e-3 * G)
    man(at(-40, gy + 8, 540), W.unit(-G * 0.9 + X * 0.3), 1.35, bat=True, pads=True); man(at(-150, gy + 8, 90), W.unit(G), 1.1, False, pads=True)
    for x, z, q, u_ in ((330, 420, 1.35, True), (560, 90, 1.25, True), (-430, 480, 1.35, True), (-700, 220, 1.2, False), (270, -200, 1.15, True), (640, -350, 1.15, False), (-60, -420, 1.1, True), (120, 760, 1.3, True), (-300, 740, 1.25, False), (-20, 690, 0.0, True)):
        if q: man(at(x, gy + 8, z), T_(x, z), q, u_)
    for z in (64, 590):
        for j in (-1, 0, 1): rod_([at(-40 + 24 * j, gy + 8, z), at(-40 + 24 * j, gy + 104, z)], 11, 11, subject, "small wickets", 34)
    for i in range(13):                                         # he has hit that one very well
        u = i / 12; p = at(20, -350, 500) * (1 - u) + at(120, -170, 455) * u
        if ok(p): w.part = "small dashes"; i % 2 or w.plate(p, G, W.unit(at(100, 180, -45)), (13, 13, 34), subject)
    for m in range(6):                                          # that somebody had been growing in secret
        a = m * W.GOLDEN; b2 = at(-800, gy + 8, 60); w.part = "small new tree"; w.plate(b2 + U * (46 + 22 * m) + ring(a) * 24, W.unit(U + ring(a) * 0.4), ring(a), (26, 10, 44), leaf_)
    rod_([at(-800, gy + 4, 60), at(-800, gy + 180, 60)], 12, 12, second, "small new tree", 36)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "small players", "small bat", "small caps", "small wickets")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(60, -60, 1095).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-740, -260, 760).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(330, 960, 420).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(420, -460, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Mowing", "membrane": "Fourseasons", "cytoplasm": ("Rally", "even"), "sky": "Jugglers"}
FLORA = [
    {"species": "OakSprig", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Muguet", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Space"), ("Bee", "Charge"), ("Mouse", "Time"), ("Squirrel", "Time"), ("Hare", "Time"), ("Beetle", "Mass"))]
HIVES = []
