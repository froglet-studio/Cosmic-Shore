"""A wood cut out of one long folded sheet of paper with a pair of kitchen scissors, standing round the core in a zigzag with every tree holding the next one's hand.

The scissors have not been put away.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "paperwood"
SEED = 4133
NAME = "They Have to Hold Hands or They Fall Over"
DESCRIPTION = "You fold it, and you fold it, and you fold it again, and it gets fat. And you draw half a tree. Only half. And you cut it out, and it is ever so stiff, and your tongue has to be sticking out or it will not work. And you must not cut the hands. Everybody cuts the hands. And then you pull. And out it comes, and there is not a tree, there is a wood, there is a whole wood that was all standing inside each other. And it stands up, as long as it is a bit bent. And they are all the same, except for the one with the bite out of it, and that was the cat. And the wind gets up, just a bit, somebody has opened a door. And the whole wood breathes in. And up there are the scissors, and they are open, and somebody has said that they would like a longer one. Fly in between two of the folds, round the light, along behind everybody, and out over their heads. No running. It is only paper."
ORIGIN = {
    "maker": "one long sheet, folded nine times, and somebody with a tongue out",
    "today": "a flora is folded in half",
    "needs": "a flora that is only ever drawn as half of itself, and trusts you with the rest",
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
    def fold(N, rad, amp, y0, C_, H_, shape, colours, tag, tilt, bite):
        ax = W.unit(U + tilt); x = T.round_about(ax, 0.4); z = np.cross(ax, x); cr = [(x * math.cos(math.tau * i / N) + z * math.sin(math.tau * i / N)) * (rad + (amp if i % 2 else -amp)) for i in range(N)]
        for i in range(N):                                      # and out it comes
            a, b = cr[i], cr[(i + 1) % N]; L = np.linalg.norm(b - a); d = (b - a) / L; nn = W.unit(np.cross(d, ax)); cw = L / C_
            for c in range(C_):
                for r in range(H_):
                    u = abs((c + 0.5) / C_ * 2 - 1); v = (r + 0.5) / H_
                    if not shape(u, v) or (bite == i and (u - 0.5) ** 2 + (v - 0.55) ** 2 < 0.05 and c > C_ / 2):
                        continue
                    p = a + d * cw * (c + 0.5) + ax * (y0 + cw * 1.04 * r)
                    if ok(p) and np.linalg.norm(p) < 1095 and p @ U > land(p @ S, p @ G) + 26:
                        w.part = tag; w.plate(p, nn, ax, (cw * 0.95, 13, cw * 0.99), colours[i % len(colours)])
    fir = lambda u, v: (u < 0.12 and v < 0.14) or any(lo <= v < hi and u < wd * (1 - (v - lo) / (hi - lo)) + 0.06 for lo, hi, wd in ((0.14, 0.52, 0.98), (0.40, 0.76, 0.72), (0.66, 1.0, 0.48))) or (0.14 < v < 0.20)
    oak = lambda u, v: (u < 0.13 and v < 0.42) or (u / 0.90) ** 2 + ((v - 0.68) / 0.30) ** 2 < 1 or (0.64 < v < 0.71)
    heart = lambda u, v: (u < 0.13 and v < 0.5) or (0.30 < v and (u - 0.42) ** 2 / 0.27 + (v - 0.70) ** 2 / 0.075 < 1) or (0.22 < v < 0.62 and u < 0.95 * (v - 0.22) / 0.40) or (0.6 < v < 0.72)
    fold(12, 760, 84, -545, 13, 21, fir, (subject, subject, subject, subject), "great paper wood", P(0, 0, 0), 5)
    fold(12, 580, 60, 110, 9, 14, oak, (second, second), "great small wood", W.unit(P(0.3, 0, -1)) * 0.20, -1)
    fold(24, 940, 34, -520, 9, 11, heart, (leaf_, leaf_), "great little wood", P(0, 0, 0), -1)
    PV = P(470, 420, 740); n_ = W.unit(P(0.18, -0.12, 1)); ld = W.unit(P(-0.86, -0.10, 0.12)); ld = W.unit(ld - n_ * (ld @ n_)); sd = np.cross(n_, ld)     # and they are open
    for s in (-1, 1):
        c, q = math.cos(0.33 * s), math.sin(0.33 * s); d = ld * c + sd * q; o = np.cross(n_, d) * s; off = n_ * 13 * s
        for k in range(9):
            wd = 74 * (1 - k / 9.6); p = PV + d * (30 + 44 * k) - o * (wd * 0.28) + off
            if ok(p) and np.linalg.norm(p) < 1095:
                w.part = "great blades"; w.plate(p, n_, d, (wd, 17, 42), second)
        h = [PV - d * 34 + off, PV - d * 120 + off]; rod_(h, 44, 20, second, "great blades", 42); hc = PV - d * 205 - o * 34 + off
        for j in range(15):
            v = math.tau * j / 15; e = d * math.cos(v) * 92 + o * math.sin(v) * 66; e2 = W.unit(-d * math.sin(v) * 92 + o * math.cos(v) * 66)
            if np.linalg.norm(hc + e) < 1095:
                w.part = "great handles"; w.plate(hc + e, n_, e2, (30, 28, 32), leaf_)
    w.part = "great screw"; w.plate(PV + n_ * 42, n_, ld, (32, 20, 32), leaf_)
    for i in range(130):                                        # and there are bits all over the floor
        a = i * W.GOLDEN; r = 250 + 680 * math.sqrt((i * 0.7549) % 1); p = P(math.cos(a) * r, 0, math.sin(a) * r); hgt = 34 + (330 * ((i * 0.31) % 1) if i % 4 == 0 else 0); p = p + U * (land(p @ S, p @ G) + hgt)
        if ok(p) and np.linalg.norm(p) < 1095:
            w.part = "snippets"; w.plate(p, W.unit(U + (0.9 if i % 4 == 0 else 0.25) * T.round_about(U, 3 * a)), T.round_about(U, a), (24 + 20 * (i % 3), 11, 30 + 9 * (i % 4)), (subject, second)[i % 2])
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great screw", "great blades", "great handles", "great paper wood", "great small wood")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-150, 120, 1086).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-880, 330, 540).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(120, 850, 660).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(300, -330, 980).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Treehouse", "membrane": "Paperdolls", "cytoplasm": ("Haircut", "layers"), "sky": "Saplings"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Haircap", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Siskin", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Butterfly", "Space"), ("Moth", "Time"))]
HIVES = []
