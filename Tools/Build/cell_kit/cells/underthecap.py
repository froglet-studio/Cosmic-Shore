"""A toadstool as big as a bus shelter in the pouring rain, with a frog, a mouse, a snail and a very large toad all standing under it, not talking.

The core is the light. It comes on at dusk.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "underthecap"
SEED = 3989
NAME = "It Is Only a Shower"
DESCRIPTION = "It came on ever so suddenly. And the mouse ran for it, and there was already a frog. And the frog said, there is plenty of room, although he did not move. And then there was the snail, who had in fact brought his own, and everybody thought that but nobody said it. And they are all looking at the rain. And one of them says, it is only a shower. And one of them says, the garden needs it. And then there is quite a long time. And then there was a sort of a plop, and a plop, and a plop, and it was the toad. And he is a good deal bigger than was mentioned. And he said, budge up. And now the mouse is standing on one leg, and there is a drip that goes exactly down the back of the frog. And nobody can go first now, because it would look rude. Fly in out of the wet, round the light, up into the gills, and out down a drip. It has stopped, you know. It stopped ages ago."
ORIGIN = {
    "maker": "a wet afternoon, a wood, and manners",
    "today": "a flora stands out in the rain",
    "needs": "a flora that stands out in the rain, so that four people do not have to",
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
    st = P(0, 0, -590); gy = land(st @ S, st @ G); ys = np.arange(gy + 24, 400, 40); w.part = "great stalk"
    T.stem(w, [st + U * y + G * 50 * math.sin((y + 560) / 330) for y in ys], lambda t: 118 - 40 * t + 70 * max(0, 0.18 - t) * 5, 16, 40, second, thick=6)
    ax = W.unit(P(0.06, 0.94, -0.30)); c0 = P(0, 420, -60); x = W.unit(np.cross(ax, G)); z = np.cross(x, ax)
    def cap(u, v):                                              # there is plenty of room
        b = math.tau * v; r = 690 * math.sin(math.pi / 2 * u) ** 0.9; h = 400 * math.cos(math.pi / 2 * u) ** 1.15 - 70 * u ** 6; return c0 + (x * math.cos(b) + z * math.sin(b)) * r * (1 + 0.03 * math.sin(5 * b) * u) + ax * h
    spots = [(0.93 * math.sqrt((i + 0.6) / 17), (i * W.GOLDEN / math.tau) % 1, 46 + 26 * ((i * 0.5698) % 1)) for i in range(17)]; w.part = "great cap"
    def far(p):
        return ok(p) and np.linalg.norm(p) < 1085
    for i in range(17):
        u = (i + 0.5) / 17; m = max(8, int(math.tau * 690 * math.sin(math.pi / 2 * u) / 62))
        for j in range(m):
            v = (j + 0.5 * (i % 2)) / m; p = cap(u, v); a, b = cap(min(1, u + 0.02), v), cap(max(0, u - 0.02), v); d = W.unit(a - b); s = W.unit(cap(u, v + 0.01) - cap(u, v - 0.01))
            if far(p):
                w.plate(p, W.unit(np.cross(d, s)), d, (57, 13, 46), subject)
    for u, v, r in spots:
        p = cap(u, v); d = W.unit(cap(min(1, u + 0.02), v) - cap(max(0, u - 0.02), v)); s = W.unit(cap(u, v + 0.01) - cap(u, v - 0.01)); n = W.unit(np.cross(d, s)); n = n if n @ ax > 0 else -n; w.part = "great spots"
        for m in range(7):
            b = math.tau * m / 6; e = (d * math.cos(b) + s * math.sin(b)) * (r * 0.72 if m < 6 else 0); q = p + e + n * 26
            if far(q):
                w.plate(q, n, W.unit(e) if m < 6 else d, (r * 0.62, 20, r * 0.62), leaf_)
    for m in range(54):                                         # up into the gills
        b = math.tau * m / 54; o = x * math.cos(b) + z * math.sin(b); pts = [c0 + o * (330 if m % 2 else 250) + ax * 46, c0 + o * 480 + ax * 36, c0 + o * 640 - ax * 40]; w.part = "great gills"
        for a, q in zip(W.resample(pts, 60), W.resample(pts, 60)[1:]):
            p = (a + q) / 2; d = W.unit(q - a)
            if far(p):
                w.plate(p, np.cross(o, ax), d, (74, 9, np.linalg.norm(q - a) * 0.94), second)
    for i in range(150):                                        # it is only a shower
        a = i * W.GOLDEN; q = (i * 0.7549) % 1; r = 740 + 290 * ((i * 0.5698) % 1); p = P(math.cos(a) * r, 620 - 1130 * q, math.sin(a) * r)
        if far(p) and p @ U > land(p @ S, p @ G) + 60:
            w.part = "rain"; w.plate(p, W.unit(P(p @ S, 0, p @ G)), U, (11, 11, 78), leaf_)
    for i in range(22):
        b = math.tau * i / 22; p = c0 + (x * math.cos(b) + z * math.sin(b)) * 716 - ax * 96
        for m in range(3):
            q = p - U * (34 + (62 + 26 * (i % 3)) * m)
            if far(q):
                w.part = "drips"; w.plate(q, W.unit(P(q @ S, 0, q @ G) + S), U, (15 + 7 * (m == 2), 15 + 7 * (m == 2), 34), leaf_)
    def on(s, g, up=0):
        return P(s, land(s, g) + up, g)
    def eye(c, f, k, tag, half=False):
        u = W.unit(U - f * (U @ f)); xx = np.cross(u, f); solid(c, (xx, u, f), (26 * k, 26 * k, 26 * k), 18, (22 * k, 13, 22 * k), leaf_, tag); w.part = tag; w.plate(c + f * 33 * k - u * (9 * k if half else 0), f, xx, (13 * k, 14, 30 * k), second)
    f = W.unit(P(0.12, 0, 1)); xx = np.cross(U, f); k = 1.35; c = on(-120, 760, 150)     # there was already a frog
    solid(c, (xx, W.unit(U + 0.5 * f), W.unit(f - 0.5 * U)), (92 * k, 100 * k, 84 * k), 78, (40, 26, 42), second, "great frog"); hd = c + U * 118 * k + f * 40 * k; solid(hd, (xx, U, f), (92 * k, 46 * k, 72 * k), 56, (38, 24, 40), second, "great frog")
    for s in (-1, 1):
        eye(hd + U * 58 * k + xx * s * 52 * k + f * 20 * k, W.unit(f + 0.2 * U), 1.25 * k, "great frog eyes", True); rod_([c + xx * s * 86 * k - U * 10, c + xx * s * 150 * k + U * 10 + f * 30, c + xx * s * 104 * k - U * 92 * k + f * 96 * k], 46, 40, second, "great frog", 42); rod_([c + xx * s * 56 * k + f * 60 * k + U * 20, c + xx * s * 62 * k + f * 100 * k - U * 84 * k], 28, 26, second, "great frog", 40)
    rod_([hd + xx * a * 74 * k + f * (78 - 26 * a * a) * k - U * (8 + 12 * abs(a)) * k for a in np.linspace(-1, 1, 7)], 14, 15, leaf_, "great frog mouth", 30)
    f = W.unit(P(-0.35, 0, 1)); xx = np.cross(U, f); k = 1.15; c = on(210, 800, 175)      # standing on one leg
    solid(c, (xx, U, f), (62 * k, 92 * k, 56 * k), 58, (32, 22, 34), subject, "great mouse"); hd = c + U * 124 * k + f * 26 * k; solid(hd, (xx, U, W.unit(f + 0.1 * U)), (48 * k, 46 * k, 66 * k), 44, (28, 18, 30), subject, "great mouse")
    for s in (-1, 1):
        for m in range(8):
            b = math.tau * m / 8; w.part = "great mouse ears"; w.plate(hd + U * 70 * k + xx * s * 58 * k + (xx * math.cos(b) + U * math.sin(b)) * 34 * k, f, W.unit(-xx * math.sin(b) + U * math.cos(b)), (24, 16, 27), subject)
        w.part = "great mouse face"; w.plate(hd + f * 58 * k + xx * s * 30 * k + U * 16 * k, W.unit(f + 0.5 * s * xx), U, (16, 14, 20), leaf_); rod_([hd + f * 64 * k + xx * s * 20 * k - U * 8, hd + f * 60 * k + xx * s * 92 * k - U * 14], 7, 7, leaf_, "great mouse face", 40); rod_([c + U * 40 + xx * s * 58 * k + f * 20, c + U * 14 + xx * s * 24 * k + f * 70 * k], 18, 17, subject, "great mouse arms", 34)
    w.part = "great mouse face"; w.plate(hd + f * 76 * k, f, U, (18, 18, 18), leaf_); rod_([c - U * 84 * k + xx * 18, c - U * 146 * k + xx * 18, c - U * 150 * k + xx * 18 + f * 44], 22, 20, subject, "great mouse legs", 32); rod_([c - U * 80 * k - xx * 22, c - U * 100 * k - xx * 34 + f * 60, c - U * 130 * k - xx * 40 + f * 50], 22, 20, subject, "great mouse legs", 32)
    rod_([c - f * 60 * k - U * 60, c - f * 130 * k - U * 130, c - f * 180 * k - U * 110 + xx * 70, c - f * 170 * k - U * 60 + xx * 130], 14, 13, subject, "great mouse tail", 32)
    f = W.unit(P(0.7, 0, 0.72)); xx = np.cross(U, f); c = on(-430, 640, 60)               # who had in fact brought his own
    solid(c, (xx, U, f), (44, 34, 170), 52, (30, 18, 40), leaf_, "great snail"); rod_([c + f * 130, c + f * 180 + U * 60, c + f * 200 + U * 96], 48, 44, leaf_, "great snail", 34); q0 = c + U * 150 - f * 26; w.part = "great shell"
    for m in range(44):
        a = 0.30 * m; r = 128 * math.exp(-0.052 * m); q = q0 + (f * math.cos(a) + U * math.sin(a)) * r; w.plate(q, xx, W.unit(-f * math.sin(a) + U * math.cos(a)), (r * 0.30 + 12, 120 * math.exp(-0.035 * m), 0.30 * r * 0.92), second if m % 4 else subject)
    for s in (-1, 1):
        rod_([c + f * 200 + U * 118 + xx * s * 14, c + f * 220 + U * 186 + xx * s * 34], 13, 13, leaf_, "great snail horns", 34); w.part = "great snail horns"; w.plate(c + f * 222 + U * 204 + xx * s * 38, f, U, (27, 26, 27), subject)
    f = W.unit(P(-0.86, 0, 0.45)); xx = np.cross(U, f); k = 1.9; c = on(600, 560, 185)    # a good deal bigger than was mentioned
    solid(c, (xx, U, f), (118 * k, 82 * k, 112 * k), 128, (50, 32, 52), second, "great toad"); hd = c + U * 84 * k + f * 66 * k; solid(hd, (xx, U, f), (98 * k, 50 * k, 72 * k), 70, (46, 28, 48), second, "great toad")
    for s in (-1, 1):
        eye(hd + U * 56 * k + xx * s * 56 * k + f * 14 * k, W.unit(f + 0.1 * U), 1.0 * k, "great toad eyes", True); rod_([c + xx * s * 80 * k + f * 74 * k, c + xx * s * 96 * k + f * 104 * k - U * 70 * k], 52, 46, second, "great toad", 44)
    rod_([hd + xx * a * 82 * k + f * (76 - 28 * a * a) * k - U * (4 + 20 * abs(a) ** 2) * k for a in np.linspace(-1, 1, 9)], 18, 18, leaf_, "great toad mouth", 34)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great frog eyes", "great frog mouth", "great toad eyes", "great toad mouth", "great mouse face", "great mouse ears", "great mouse arms", "great mouse legs", "great snail horns", "great shell", "great spots", "great mouse", "great snail", "great frog", "great toad")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-60, -40, 1098).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-900, -120, 600).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(330, 890, 520).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(220, -330, 1020).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Cloudynine", "membrane": "Oneumbrella", "cytoplasm": ("Pond", "streams"), "sky": "Owlposts"}
FLORA = [
    {"species": "Haircap", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Midge", "Time"), ("Moth", "Space"), ("Beetle", "Mass"), ("Wisp", "Charge"), ("Moth", "Time"), ("Midge", "Space"))]
HIVES = []
