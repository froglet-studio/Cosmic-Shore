"""A very fat old oak with nobody left in the middle of it, a front door on, two windows and a chimney, and a round table inside laid for tea with the core for the lamp.

It seats fifteen.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "hollowoak"
SEED = 3803
NAME = "It Has Had a Door Put On"
DESCRIPTION = "It is a thousand years old, and it is not there. I mean the middle is not there. It went, about the time of the Armada, and the tree did not seem to mind, they only use the outside. And somebody looked in and thought, well, that is a room. And they put a door on. And there was a table, and there was a bench that went all the way round, and fifteen people had their dinner in it, and there was a man who kept his pig in it, not at the same time. And they found a cannonball in the wall. And a king hid in it, but a king hid in all of them, he cannot have done anything else. And every spring it puts its leaves out as if nothing had happened. And I sat in there out of the rain. And I could hear it. It is not quiet. It goes, very slightly, like a ship. Fly in at the door, round the lamp, up where the roof was, and out by the chimney. Knock first. It is only manners."
ORIGIN = {
    "maker": "an acorn, a thousand years, and a carpenter with a sense of humour",
    "today": "a flora is solid all the way through",
    "needs": "a flora that lost the whole of its inside, and asked people in",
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
    front = lambda a, c=math.pi / 2 + 0.06: (a - c + math.pi) % math.tau - math.pi
    ro = lambda a, y: 640 + 34 * math.sin(5 * a + 0.004 * y) + 24 * math.sin(9 * a - 1) + 14 * math.sin(17 * a + 0.01 * y) + 190 * max(0, (-250 - y) / 420) ** 1.7 + 40 * max(0, (y - 330) / 300)
    at = lambda a, y, k=0.0: P(math.cos(a) * (ro(a, y) + k), y, math.sin(a) * (ro(a, y) + k))
    dw, dt, db = 245, 180, -590                                 # the door, with a round top
    def door(a, y, g=0.0):
        x = front(a) * 650
        return abs(x) < dw + g and y < dt + math.sqrt(max(0, (dw + g) ** 2 - x * x))
    wins = [(math.pi / 2 + 1.04, 90), (math.pi / 2 - 0.92, 120), (-math.pi / 2, 60)]
    win = lambda a, y, g=0.0: any((front(a, c) * 650) ** 2 + (y - h) ** 2 < (92 + g) ** 2 for c, h in wins)
    top = lambda a: 560 + 90 * math.sin(3 * a + 1) + 60 * math.sin(7 * a)
    w.part = "great bark"
    n = 78
    for i in range(n):                                          # ridges, running up it
        a0 = math.tau * i / n; y = -640 + 17 * (i % 3)
        while y < top(a0):
            a = a0 + 0.035 * math.sin(0.008 * y + 1.3 * i); L = 74 + 14 * math.sin(3 * i + y); yc = y + L / 2; y += L + 6
            if door(a, yc, 30) or win(a, yc, 24):
                continue
            p = at(a, yc); q = at(a, yc + 20); o = P(math.cos(a), 0, math.sin(a))
            if ok(p) and np.linalg.norm(p) < 1090:
                w.plate(p, W.unit(o + 0.4 * (1 if i % 2 else -1) * np.cross(U, o)), W.unit(q - p), (math.tau * ro(a, yc) / n * 0.90, 10, L), leaf_)
    w.part = "great frame"
    for g, dm, tag, k in ((14, second, "great frame", 26), (52, second, "great frame", 26)):
        pts = [(-dw - g, y) for y in np.arange(db, dt, 34)] + [(-(dw + g) * math.cos(t), dt + (dw + g) * math.sin(t)) for t in np.linspace(0, math.pi, 26)] + [(dw + g, y) for y in np.arange(dt, db, -34)]
        run = [at(math.pi / 2 + 0.06 + x / 650, y, k) for x, y in pts]
        for a, b in zip(run, run[1:]):
            if ok((a + b) / 2):
                w.plate((a + b) / 2, W.unit((a + b) / 2 - U * ((a + b) @ U) / 2), W.unit(b - a), (32, 24, np.linalg.norm(b - a) * 0.93), second)
    for c, h in wins:                                           # two windows, and one for the pig
        for r, dm in ((104, second),):
            run = [at(c + r * math.cos(t) / 650, h + r * math.sin(t), 24) for t in np.linspace(0, math.tau, 19)]; w.part = "great windows"
            for a, b in zip(run, run[1:]):
                w.plate((a + b) / 2, W.unit((a + b) / 2), W.unit(b - a), (28, 26, np.linalg.norm(b - a) * 0.92), dm)
        for q in range(2):
            run = W.resample([at(c + (0 if q else x) / 650, h + (x if q else 0), 14) for x in (-88, 0, 88)], 30); w.part = "great windows"
            for a, b in zip(run, run[1:]):
                w.plate((a + b) / 2, W.unit((a + b) / 2), W.unit(b - a), (14, 16, 28), second)
    hg = at(math.pi / 2 + 0.06 + (dw + 10) / 650, 0, 40); hx = P(hg @ S, 0, hg @ G); d = W.unit(P(-0.62, 0, 0.78)); n_ = np.cross(U, d)    # the door, open
    for i in range(6):
        x = 44 + 80 * i; ytop = dt + math.sqrt(max(0, dw ** 2 - min(dw, abs(x - dw)) ** 2)) * 0.98
        for y in np.arange(db + 24, ytop, 70):
            p = hx + d * x + U * (y + 14); w.part = "great door"
            if ok(p) and np.linalg.norm(p) < 1092 and clear(p, 150):
                w.plate(p, n_, U, (74, 20, 66), subject)
    for y in (-380, 60):
        w.part = "great hinges"
        for i in range(5):
            p = hx + d * (40 + 74 * i) + U * y
            for s in (-1, 1):
                if ok(p) and clear(p, 150) and np.linalg.norm(p) < 1092:
                    w.plate(p + n_ * s * 24, n_, d, (34 - 5 * i, 11, 70), leaf_)
    w.part = "great knob"; solid(hx + d * 430 - U * 190 + n_ * 44, (d, U, n_), (24, 24, 24), 18, (20, 12, 20), second, "great knob") if clear(hx + d * 430, 150) else None
    ty = -500                                                   # laid for tea
    for r, m in ((60, 6), (140, 14), (220, 22), (292, 29)):
        for i in range(m):
            b = math.tau * (i + 0.5) / m; p = P(math.cos(b) * r, ty, math.sin(b) * r); w.part = "great table"
            if ok(p):
                w.plate(p, U, P(math.cos(b), 0, math.sin(b)), (math.tau * r / m * 0.88, 17, 72), subject)
    for q in range(9):
        b = math.tau * q / 9 + 0.2; c = P(math.cos(b) * 252, ty + 17, math.sin(b) * 252); w.part = "great cups"
        for i in range(7):
            v = math.tau * i / 7; o = P(math.cos(v), 0, math.sin(v)); w.plate(c + o * 25 + U * 24, W.unit(o - 0.3 * U), U, (20, 9, 34), second)
        for i in range(8):
            v = math.tau * i / 8; o = P(math.cos(v), 0, math.sin(v)); w.plate(c + o * 41 + U * 4, U, np.cross(U, o), (17, 8, 28), second)
    for i in range(44):                                         # it seats fifteen
        b = math.tau * i / 44
        if abs(front(b)) > 0.52:
            for r in (500, 540):
                p = P(math.cos(b) * r, -470, math.sin(b) * r); w.part = "great bench"; w.plate(p, U, P(-math.sin(b), 0, math.cos(b)), (37, 18, math.tau * r / 44 * 0.92), second)
    for q in range(8):                                          # as if nothing had happened
        a = math.tau * (q + 0.35) / 8; o = P(math.cos(a), 0, math.sin(a)); p0 = at(a, top(a) - 70, -20); e = W.unit(o * 0.8 + U * 0.75); L = min(330, 1060 - np.linalg.norm(p0)); run = [p0 + e * L * t + np.cross(U, o) * 60 * math.sin(3 * t + q) * t for t in np.linspace(0, 1, 14)]; run = [p for p in W.resample(run, 34) if np.linalg.norm(p) < 1060]
        if len(run) < 4:
            continue
        w.part = "great limbs"; T.stem(w, run, lambda t: 84 - 48 * t, 10, 34, leaf_, thick=8, furrow=0.2)
        for k in range(16):
            c = run[int(len(run) * (0.35 + 0.6 * ((k * 0.7549) % 1)))]; h = T.round_about(e, 2.4 * k + q); p = c + h * (96 + 60 * ((k * 0.5698) % 1)); w.part = "great leaves"
            for m in range(3):
                l = W.unit(h + 0.9 * T.round_about(h, 2.1 * m + k)); z = p + l * 34
                if ok(z) and np.linalg.norm(z) < 1090:
                    w.plate(z, T.round_about(l, k), l, (38, 10, 62), subject)
    ch = at(math.pi / 2 - 1.35, 470, 34); w.part = "great chimney"; cu = W.unit(U + 0.16 * W.unit(ch))
    for k in range(9):
        c = ch + cu * 32 * k
        if np.linalg.norm(c) < 1070:
            for i in range(8):
                b = math.tau * (i + 0.5 * (k % 2)) / 8; h = S * math.cos(b) + G * math.sin(b); w.plate(c + h * 54, h, np.cross(U, h), (29, 16, 40), second)
    for i in range(34):                                         # the tree did not seem to mind
        a = math.tau * i / 34; r = 850 + 60 * math.sin(3 * i); p = P(math.cos(a) * r, 0, math.sin(a) * r); p = P(p @ S, land(p @ S, p @ G) + 30, p @ G)
        if ok(p) and clear(p, 220):
            w.part = "acorns"; solid(p + U * 6, (S, U, G), (20, 27, 20), 14, (19, 11, 21), subject, "acorns")
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great hinges", "great knob", "great cups", "great frame", "great windows", "great chimney")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(90, 170, 1095).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-740, 340, 750).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(420, 900, 440).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(300, -340, 1010).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Itisawoodenone", "membrane": "Cathedralworks", "cytoplasm": ("Oakfall", "even"), "sky": "Itisforthewinter"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Beetle", "Mass"), ("Moth", "Space"), ("Wisp", "Charge"), ("Flittermouse", "Space"), ("Ladybird", "Charge"))]
HIVES = []
