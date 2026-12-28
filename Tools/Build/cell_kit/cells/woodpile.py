"""A round woodpile as tall as a house, split logs laid like spokes round and round with a cap of bark on top, and one side left open with the core inside in the dry.

It warms you twice. Three times, if you count stacking it.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "woodpile"
SEED = 3719
NAME = "It Warms You Three Times"
DESCRIPTION = "There is a right way. He told me while I was doing it the wrong way. You lay them in a ring, all pointing in, and the thin end goes to the middle. And then you put another ring on. And another one. And every so often you put one crossways, so it leans in and not out. And you do not hurry, because it can tell. And it warms you when you chop it, and it warms you when you stack it, and then it warms you. And he had a look at mine. He walked round it. And he took hold of one, about half way up, and he gave it a little push with his hand, like you would do to a cow. And he did not say anything. And he went in. And I was so pleased I could not eat. There is a wren in it, and she did not ask. And it will be right by next winter, or the one after that. Fly in where the door is, round the light in the dry, up the middle, and out under the bark. Do not pull one out. Not that one."
ORIGIN = {
    "maker": "one ash tree that came down on its own, an axe, and an uncle who does not say much",
    "today": "a flora is as tall as it is ever going to be",
    "needs": "a flora that has been put away tidily, and is looking forward to it",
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
    front = lambda a: abs((a - math.pi / 2 - 0.10 + math.pi) % math.tau - math.pi)
    rows = 17; ro = 830; y0 = -560; hh = 74
    for j in range(rows):
        y = y0 + hh * j; R = ro - 5.5 * j - (0 if j < 11 else 15 * (j - 11)) + 9 * math.sin(2.3 * j); m = 44; ri = max(560 if abs(y) < 470 else 0, math.sqrt(max(0, 500 ** 2 - y * y)) + 22, 470)
        door = 0.60 * math.sqrt(max(0, 1 - ((y + 80) / 560) ** 2)) if abs(y + 80) < 560 else 0
        for i in range(m):
            a = math.tau * (i + 0.5 * (j % 2)) / m; o = P(math.cos(a), 0, math.sin(a)); sd = np.cross(U, o); r1 = R + 26 * math.sin(4.1 * i + 2.7 * j)
            if front(a) < door:
                continue
            wd = math.tau * R / m * 0.90; e = o * r1 + U * (y + 5 * math.sin(3 * i + j)); kind = (i * 5 + j * 3) % 7; tl = 0.10 * math.sin(5 * i + 3 * j)
            w.part = "great ends"                               # split, so three corners
            up = W.unit(U + sd * tl)
            if np.linalg.norm(e) > 1100:
                continue
            if kind < 5:
                z = 1 if kind % 2 else -1
                for k, (h, f) in enumerate(((-24, 0.86), (0, 0.60), (22, 0.32))):
                    w.plate(e + up * h * z, o, W.unit(np.cross(o, up)), (21, 14, wd * f), subject)
            else:                                               # and some that were too small to split
                for (x, h, L) in ((0, 19, 0.52), (0, -19, 0.52), (0, 0, 0.72)):
                    w.plate(e + up * h, o, W.unit(np.cross(o, up)), (17, 14, wd * L), subject)
            w.part = "great logs"
            L = r1 - 12 - ri
            for k in range(max(1, int(L / 90))):
                r = r1 - 16 - 90 * (k + 0.5); p = o * r + U * y
                if ok(p):
                    w.plate(p, up, o, (min(wd, math.tau * r / m * 0.88), 18, 84), leaf_ if (i + j) % 3 else second)
    top = y0 + hh * rows; w.part = "great bark"                 # a cap of bark on
    for k in range(8):
        r = 660 - 84 * k; y = top - 22 + 26 * k; m = max(5, int(math.tau * r / 92))
        for i in range(m):
            a = math.tau * (i + 0.5 * (k % 2)) / m; o = P(math.cos(a), 0, math.sin(a)); p = o * r + U * y
            if 446 < np.linalg.norm(p) < 1100:
                w.plate(p, W.unit(U + 0.34 * o), W.unit(o - 0.34 * U), (84, 15, 104), second)
    w.part = "great door"                                       # stood on end, to hold the rest back
    for z in (-1, 1):
        for y in np.arange(-560, 430, 40):
            d_ = 0.60 * math.sqrt(max(0, 1 - ((y + 80) / 560) ** 2)) if abs(y + 80) < 560 else 0
            if d_ > 0.05:
                a = math.pi / 2 + 0.10 + z * (d_ - 0.05); p = P(math.cos(a), 0, math.sin(a)) * 846 + U * y
                if ok(p):
                    w.plate(p, P(math.cos(a), 0, math.sin(a)), U, (34, 26, 37), second)
    c = P(560, land(560, 760) + 20, 760); w.part = "great block"
    if clear(c, 200):
        run = [c + U * x for x in np.linspace(0, 130, 5)]; T.stem(w, run, lambda t: 84, 13, 32, leaf_, thick=14, furrow=0.15); ce = c + U * 150
        for r, m in ((14, 3), (42, 8), (68, 13)):
            for i in range(m):
                b = math.tau * i / m; w.plate(ce + P(math.cos(b) * r, 0, math.sin(b) * r), U, P(-math.sin(b), 0, math.cos(b)), (23, 13, math.tau * r / m * 0.88), second)
        w.part = "great axe"; d = W.unit(P(0.55, 0.80, 0.10)); hd = ce + U * 40
        w.rod([hd + d * x for x in np.linspace(24, 300, 9)], 22, 20, 34, leaf_)
        for m in range(4):
            w.plate(hd + d * 14 + W.unit(P(-0.8, -0.55, 0)) * (26 * m - 22) + U * 10, G, W.unit(P(-0.8, -0.55, 0)), (58 + 14 * m, 26 - 5 * m, 25), subject)
    w.part = "chips"
    for i in range(120):
        a, r = i * W.GOLDEN, 180 * math.sqrt((i * 0.7549) % 1) + 60; s, g_ = 560 + r * math.cos(a), 760 + r * math.sin(a); p = P(s, land(s, g_) + 32, g_)
        if ok(p) and r > 105:
            w.plate(p, W.unit(U + 0.5 * T.round_about(U, i)), T.round_about(U, 3 * i), (22, 10, 40), subject if i % 2 else second)
    b = P(-250, 470, 760); f = W.unit(P(0.3, 0.1, 1)); x = np.cross(U, f)          # she did not ask
    b = P(-430, -40, 760); w.part = "great wren"
    solid(b, (x, W.unit(U + 0.2 * f), f), (34, 34, 46), 44, (24, 12, 25), leaf_, "great wren"); solid(b + U * 32 + f * 34, (x, U, f), (24, 23, 24), 22, (20, 11, 20), leaf_, "great wren")
    for m in range(3):
        w.plate(b - f * (48 + 6 * m) + U * (30 + 22 * m), x, W.unit(U - 0.25 * f), (18, 12, 26), leaf_)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great wren", "great axe", "great door", "great ends")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(60, 120, 1100).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-700, 330, 810).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(420, 900, 440).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(300, -340, 1010).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Acorns", "membrane": "Woodgrain", "cytoplasm": ("Cartload", "even"), "sky": "Hollowtree"}
FLORA = [
    {"species": "Haircap", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.5},
    {"species": "NestFern", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Beetle", "Mass"), ("Moth", "Space"), ("Wisp", "Charge"), ("Ladybird", "Charge"), ("Midge", "Time"))]
HIVES = []
