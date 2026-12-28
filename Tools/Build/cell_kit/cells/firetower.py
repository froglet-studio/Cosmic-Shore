"""A fire lookout tower standing over miles of pine, four long legs with the core between them, stairs going round and round, and a cabin on the top with a walkway and one person in it.

There is nothing to report.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "firetower"
SEED = 3833
NAME = "Nothing to Report"
DESCRIPTION = "I had the summer. It is a hundred and twelve steps, and everything you want you carry up. And there is a bed, and a stove, and there is a stool with glass feet, and you stand on it when there is lightning. And you look. That is what it is. You look all the way round, and then you do it again. And at six o'clock you pick up the radio, and you say, nothing to report. And she says, thank you, nothing to report. And that was the only person I spoke to. And it was all trees. And you think you would get sick of it, and about the third week I did, and then it went. And I noticed there was a bit that went blue before the rest. And there was an eagle who was underneath me. And one night the moon came up out of the trees and I thought it was a fire, I had my hand on the radio. And I did not say. And I said, nothing to report. And it was the biggest lie I ever told. Fly in between the legs, round the light, up with the stairs, and once round the walkway. All the way round. Then do it again."
ORIGIN = {
    "maker": "a hill in the middle of nine hundred miles of pine, a dry summer, and somebody who did not mind",
    "today": "a flora cannot see itself",
    "needs": "a flora that has somebody watching over it, all day, with their hand on the radio",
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
    yt = 610; leg = lambda sx, sz, y: P(sx * (610 - 0.235 * (y + 480)), y, sz * (610 - 0.235 * (y + 480)))
    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    def beam(a, b, wd, th, dom, tag, nm=None, st=38):
        w.part = tag; run = W.resample([a, b], st)
        for x, y in zip(run, run[1:]):
            p = (x + y) / 2
            if ok(p) and np.linalg.norm(p) < 1096:
                w.plate(p, W.unit(p) if nm is None else nm, W.unit(y - x), (wd, th, np.linalg.norm(y - x) * 0.94), dom)
    for sx, sz in corners:
        b = leg(sx, sz, -480); gy = land(b @ S, b @ G); beam(leg(sx, sz, max(gy + 20, -700)), leg(sx, sz, yt - 14), 56, 48, leaf_, "great legs")
    lv = [-470, -200, 80, 350, yt - 20]
    for k, (y0, y1) in enumerate(zip(lv, lv[1:])):              # braced, each side
        for (ax, az), (bx, bz) in zip(corners, corners[1:] + corners[:1]):
            if az == 1 and bz == 1 and k in (0, 1, 2):          # leave the way in
                if k == 2:
                    beam(leg(ax, az, y1), leg(bx, bz, y1), 38, 28, second, "great braces")
                continue
            beam(leg(ax, az, y1), leg(bx, bz, y1), 38, 28, second, "great braces"); beam(leg(ax, az, y0), leg(bx, bz, y1), 26, 20, second, "great braces"); beam(leg(bx, bz, y0) + W.unit(leg(bx, bz, y0)) * 30, leg(ax, az, y1) + W.unit(leg(ax, az, y1)) * 30, 26, 20, second, "great braces")
    n = 112; pts = []                                           # a hundred and twelve steps
    sq = lambda t, r: (lambda q, f: P(*[(c0 + (c1 - c0) * f) * r if i != 1 else 0 for i, (c0, c1) in enumerate(zip((corners[q][0], 0, corners[q][1]), (corners[(q + 1) % 4][0], 0, corners[(q + 1) % 4][1])))]))(int(t) % 4, t % 1)
    for i in range(n):
        t = 1.12 + 7.0 * i / n; y = -520 + (yt + 470) * i / n; r = 610 - 0.235 * (y + 480) + 96; p = sq(t, r) + U * y; nx = sq(t + 0.02, r) + U * y; d = W.unit(nx - p); o = W.unit(np.cross(d, U)); o = o if o @ p > 0 else -o
        if ok(p) and np.linalg.norm(p) < 1096 and (clear(p, 190)):
            w.part = "great steps"; w.plate(p, U, o, (46, 13, 92), subject)
            if i % 3 == 0:
                w.part = "great rail"; w.plate(p + o * 48 + U * 46, o, U, (12, 12, 84), second)
            w.part = "great rail"; w.plate(p + o * 48 + U * 94, o, W.unit(d + U * 0.35), (15, 13, 56), second)
    q0 = 372; w.part = "great deck"                             # once round the walkway
    for x in np.arange(-q0 + 31, q0, 62):
        for z in np.arange(-q0 + 31, q0, 62):
            w.plate(P(x, yt, z), U, G, (57, 17, 57), leaf_)
    for (ax, az), (bx, bz) in zip(corners, corners[1:] + corners[:1]):
        A, B_ = P(ax * q0, yt, az * q0), P(bx * q0, yt, bz * q0); o = W.unit((A + B_) / 2 - U * yt)
        for h in (62, 104):
            beam(A + U * h, B_ + U * h, 15, 13, second, "great rail", o)
        for i in range(8):
            w.part = "great rail"; w.plate(A + (B_ - A) * i / 8 + U * 54, o, U, (14, 14, 92), second)
        c0 = 232; A, B_ = P(ax * c0, yt, az * c0), P(bx * c0, yt, bz * c0); L = np.linalg.norm(B_ - A); t = W.unit(B_ - A)
        for i in range(8):
            for y, hh in ((34, 48), (196, 26)):
                w.part = "great cabin"; w.plate(A + t * L * (i + 0.5) / 8 + U * y, o, t, (hh, 15, L / 8 * 0.93), subject)
        for i in range(5):
            w.part = "great cabin"; w.plate(A + t * L * i / 4 + U * 122, o, U, (20, 18, 120), subject)
        for k in range(5):                                      # a roof with a point on
            r = 300 - 62 * k; m = max(1, 6 - k)
            for i in range(m):
                p = U * (yt + 222 + 30 * k) + o * (r - 20) + t * (2 * r * ((i + 0.5) / m - 0.5)); w.part = "great roof"
                if np.linalg.norm(p) < 1100:
                    w.plate(p, W.unit(U + 0.48 * o), t, (66, 14, 2 * r / m * 0.93), leaf_)
    w.part = "great aerial"; w.rod([P(0, yt + 370 + 20 * i, 0) for i in range(5)], 13, 13, 19, second)
    c = P(120, yt + 78, 304); fz = W.unit(P(0.2, -0.1, 1)); fx = np.cross(U, fz)                 # somebody who did not mind
    solid(c, (fx, U, fz), (42, 66, 34), 56, (27, 14, 28), subject, "great watcher"); solid(c + U * 106, (fx, U, fz), (36, 40, 36), 48, (22, 12, 22), lambda e: leaf_ if e[1] > 0.3 or e[2] < -0.3 else second, "great watcher head")
    for s in (-1, 1):
        w.part = "great watcher arms"
        for a, b in ((c + fx * s * 46 + U * 38, c + fx * s * 72 + U * 60 + fz * 34), (c + fx * s * 72 + U * 60 + fz * 34, c + fx * s * 28 + U * 104 + fz * 62)):
            w.plate((a + b) / 2, fz, W.unit(b - a), (22, 20, np.linalg.norm(b - a) * 0.9), subject)
        w.plate(c + fx * s * 13 + U * 112 + fz * 56, fx, fz, (17, 17, 34), leaf_)
    for i in range(64):                                         # and it was all trees
        a, r = i * W.GOLDEN + 0.3, 420 + 560 * ((i * 0.7549) % 1); s, g_ = r * math.cos(a), r * math.sin(a); H = 170 + 190 * ((i * 0.5698) % 1); b = P(s, land(s, g_) + 20, g_)
        if min(np.linalg.norm(b - leg(x, z, -560)) for x, z in corners) < 130 or not clear(b + U * H, 300) or abs(s) < 200 and g_ > 300:
            continue
        w.part = "pines"
        if np.linalg.norm(b + U * H) > 1080 or not ok(b + U * H):
            continue
        w.rod([b + U * H * t for t in (0, 0.14, 0.28)], 20, 20, H * 0.13, second)
        for k in range(5):
            y = H * (0.24 + 0.155 * k); q = (H * 0.27) * (1 - 0.19 * k); m = 7 - k
            for j in range(m):
                v = math.tau * (j + 0.5 * (k % 2)) / m; o = P(math.cos(v), 0, math.sin(v)); p = b + U * y + o * q * 0.6
                if ok(p):
                    w.plate(p, W.unit(U * 0.75 + o * 0.66), W.unit(o * 0.75 - U * 0.66), (math.tau * q / m * 0.62, 12, q * 0.95), leaf_)
    e = P(-640, 60, 560); fz = W.unit(P(0.8, 0.05, 0.5)); fx = np.cross(U, fz); solid(e, (fx, U, fz), (26, 24, 56), 32, (21, 12, 24), second, "great eagle")      # who was underneath me
    for s in (-1, 1):
        for k in range(6):
            p = e + fx * s * (44 + 36 * k) + U * (8 + 9 * k - 1.4 * k * k) - fz * 3 * k; w.part = "great eagle wings"
            if ok(p):
                w.plate(p, W.unit(U - fx * s * 0.12), W.unit(-fz + fx * s * 0.10 * k), (33, 11, 88 - 5 * k), second if k < 4 else subject)
    w.part = "great eagle wings"; w.plate(e + fz * 66 + U * 4, U, fz, (24, 22, 30), subject); w.plate(e - fz * 76, U, fz, (56, 11, 50), subject)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great watcher head", "great watcher", "great watcher arms", "great cabin", "great eagle wings", "great eagle", "great steps", "great roof")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(100, 130, 1095).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-740, 380, 730).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(440, 900, 420).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(300, -340, 1010).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Mountaintop", "membrane": "Matsatthebottom", "cytoplasm": ("Pinewood", "layers"), "sky": "Redwoods"}
FLORA = [
    {"species": "Haircap", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Barley", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Moth", "Charge"), ("Flittermouse", "Space"), ("Wisp", "Time"), ("Beetle", "Mass"), ("Midge", "Charge"))]
HIVES = []
