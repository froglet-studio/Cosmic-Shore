"""A painting of a wood, in a gold frame as big as a cathedral window, and the wood has started to come out of it. The grass has come over the bottom edge and down, with pines on it, and the core has got out already.

The man on the door has not noticed yet.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "framewood"
SEED = 4523
NAME = "Please Do Not Touch the Trees"
DESCRIPTION = "It is number forty one. It is called A Wood, it is by nobody, it was given by a lady in 1911 and nobody has liked to say anything. It is on the stairs. And on Monday there was a bit of moss on the frame. He thought it was a sandwich. He picked it off. And on Tuesday there was a squirrel in the cloakroom. Well, it is a funny old building. And it is Thursday, and the grass has come out over the bottom and down on to the carpet, and there are trees on it, there are proper trees, and a school has walked straight past all that to see the mummy. He has put up a notice. Fly in under the gold, round the light, in between the trees that are paint and out between the ones that are not. He does not know where you go to complain. He has written to the lady."
ORIGIN = {
    "maker": "somebody with a very big brush and no signature",
    "today": "a flora was in the corner of it, very small, and is not now",
    "needs": "a flora has gone the other way and wants a look at the back",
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
    X = -S; at = lambda a: X * math.cos(a) + G * math.sin(a); f = W.unit(G + 0.16 * X); x = W.unit(np.cross(U, f)); x = x if x @ X > 0 else -x; pt = lambda a, b, c: x * a + U * b + f * c
    HW, HH = 640, 500; z0 = -120
    def loop(o, wide, thick, z, tag, tm, step=36, wig=0):
        for (a0, b0, a1, b1) in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)):
            p0 = np.array([a0 * (HW + o), b0 * (HH + o)]); p1 = np.array([a1 * (HW + o), b1 * (HH + o)]); n = max(2, int(np.linalg.norm(p1 - p0) // step)); d = pt(*(p1 - p0), 0); d = W.unit(d); L = np.linalg.norm(p1 - p0) / n
            for k in range(n):
                c = p0 + (p1 - p0) * (k + 0.5) / n; w.part = tag; w.plate(pt(c[0], c[1], z + wig * math.sin(1.2 * k)), f, d, (wide, thick, L * 0.9), tm)
    loop(14, 26, 26, z0 + 34, "great frame", subject); loop(52, 44, 22, z0 + 6, "great frame", subject); loop(100, 46, 30, z0 + 26, "great frame", subject); loop(140, 26, 34, z0 + 52, "great frame", subject, 44); loop(76, 13, 20, z0 + 64, "great beading", second, 30)
    for sx in (-1, 1):                                          # gold leaves on the corners of it
        for sy in (-1, 1):
            for k in range(7):
                q = (k - 3) * 0.42; d = W.unit(pt(sx * math.cos(q + 0.785 * 1.0) , sy * math.sin(q + 0.785), 0)); w.part = "great corners"; w.plate(pt(sx * (HW + 70), sy * (HH + 70), z0 + 92) + d * (58 + 26 * (k % 2)), W.unit(f + 0.35 * d), d, (34, 17, 96), subject)
            solid(pt(sx * (HW + 70), sy * (HH + 70), z0 + 96), (x, U, f), (36, 36, 26), 14, (24, 12, 24), lambda e: second, "great corners")
    for sx, sy in ((0, 1), (-1, 0), (1, 0)):
        for k in range(5):
            q = (k - 2) * 0.5; o = pt(sx, sy, 0); t = pt(-sy, sx, 0); d = W.unit(o * math.cos(q) + t * math.sin(q)); w.part = "great corners"; w.plate(o * (HH + 70 if sy else HW + 70) + f * (z0 + 92) + d * 52, W.unit(f + 0.3 * d), d, (30, 16, 84), subject)
    for k, (z, h, tm) in enumerate(((-560, 60, leaf_), (-470, -60, second), (-390, -190, leaf_))):      # the trees that are paint
        hy = lambda a, h=h, k=k: h + 70 * math.sin(a / 170 + 1.9 * k) + 36 * math.sin(a / 74 + k); sq = 0.93 - 0.05 * k
        w.part = "great painted hills"; T.sheet(w, lambda u, v: pt(u * HW * sq, -HH * 0.86 + (hy(u * HW) + HH * 0.86) * v, z), np.linspace(-1, 1, 31), np.linspace(0, 1, 7), tm, thick=8)
        for i in range(9):
            a = -HW * 0.84 + HW * 1.68 * (i + 0.3 * math.sin(4 * i + k)) / 8; b = hy(a); H = 150 + 40 * math.sin(3 * i + k)
            if b + H > HH * 0.95:
                H = max(60, HH * 0.95 - b)
            for m in range(4):
                w.part = "great painted pines"; w.plate(pt(a, b + H * (0.22 + 0.22 * m), z + 24), f, x, (H * 0.20, 8, H * (0.62 - 0.14 * m)), second if tm == leaf_ else leaf_)
    mo = pt(-330, 330, -640); solid(mo, (x, U, f), (74, 74, 22), 30, (28, 10, 28), lambda e: subject, "great painted moon", keep=lambda e: e[2] > 0.1)
    def gr(u, v):                                               # and out between the ones that are not
        z = -330 + 1130 * v; wd = 520 + 150 * max(0, v - 0.2) + 40 * math.sin(6 * v); y = -HH + 46 - 60 * v - 330 * max(0.0, v - 0.24) ** 1.35 + 18 * math.sin(3 * u + 5 * v) - 40 * u * u * (v > 0.25); return pt(u * wd, y, z)
    w.part = "great grass"; T.sheet(w, gr, np.linspace(-1, 1, 33), np.linspace(0, 0.98, 27), leaf_, skip=lambda i, j: j > 22 and (i * 7 % 5) < j - 22, thick=11)
    for i in range(17):
        v = 0.30 + 0.62 * ((i * 0.7549 + 0.1) % 1); u = (-1 if i % 2 else 1) * (0.42 + 0.50 * ((i * 0.5698) % 1)); p = gr(u, v)
        if np.linalg.norm(p) > 1000:
            continue
        n = W.unit(U + 0.10 * f); H = 270 + 170 * v; T.stem(w, [p + n * 8, p + n * H * 0.13, p + n * H * 0.26], lambda s: 13, 5, 30, subject, thick=11)
        for y, r in ((0.20, 0.27), (0.42, 0.21), (0.63, 0.14)):
            w.part = "great pines"; T.sheet(w, lambda q, s: p + n * H * (y + 0.34 * (1 - s)) + (X * math.cos(q) + G * math.sin(q)) * H * r * (0.10 + 0.90 * s) * (1 + 0.09 * s * math.cos(7 * q)), np.linspace(0, math.tau, 13), np.linspace(0, 1, 4), second, thick=9)
    p = gr(0.16, 0.93); Q = 1.2; person(p + U * (30 + 172 * Q), U, W.unit(f + 0.2 * x), Q, (((-70, 100, -40), (-20, 60, -70)), ((70, 100, -40), (20, 60, -70))), (((-28, -88, 0), (-34, -165, 0)), ((28, -88, 0), (34, -165, 0))), second, False, second, subject, second, "great man")
    for s in (-1, 1):                                           # he has put up a notice
        rod_([p + x * (150 + 40 * s) + U * 14, p + x * (150 + 26 * s) + U * 170], 17, 15, subject, "great notice", 34)
    w.part = "great notice"; w.plate(p + x * 150 + U * 216, W.unit(f + 0.2 * U), U, (150, 13, 84), subject)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 960, d, W.BED)
    first(w, "great man")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-40, 120, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-800, 260, 700).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 900, 560).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(520, -160, 930).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Lefthandsideup", "membrane": "Dragonhoard", "cytoplasm": ("Confetti", "even"), "sky": "Steeples"}
FLORA = [
    {"species": "Rose", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Foxglove", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Argusianus", "Time"), ("Peafowl", "Space"), ("Butterfly", "Mass"),
    ("LeafInsect", "Charge"), ("Scarab", "Space"), ("Lacewing", "Time"))]
HIVES = []
