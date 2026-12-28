"""A dragon fruit cut down the middle, white and full of black pips, in a skin that looks as if it is on fire.

It tastes of hardly anything. It knows that. It put the money into the outside.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "dragonfruit"
SEED = 2647
NAME = "No Dragons Were Used"
DESCRIPTION = "It is the pinkest thing in the shop and it is covered in green flames, and small children step back from it. It grows on a cactus that has climbed a tree. The flower opens for one night, as wide as a dinner plate, and a bat comes. After all of that somebody cuts it in half, and it is white, with a thousand little black dots, like a page that has been full stops all the way down, and it tastes a bit like a pear that has had bad news. Fly in over the cut edge, through the dots, round the core, and out between the flames."
ORIGIN = {
    "maker": "a cactus, one night, and a bat",
    "today": "a flora in a cell has one skin, the same all over",
    "needs": "a flora fruit with scales that stand away from it further as it ripens, so that it can be read from a long way off",
}
U = W.unit(np.array([-0.04, 0.99, -0.05]))
G = W.unit(np.array([-0.68, 0.04, -0.73]) - U * (np.array([-0.68, 0.04, -0.73]) @ U))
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


CUT = W.unit(G * 0.86 + U * 0.42 + S * 0.10)                    # the way that the cut face looks
LONG = W.unit(U - CUT * (U @ CUT) + 0.35 * S)                   # stalk to nose
LONG = W.unit(LONG - CUT * (LONG @ CUT))
WIDE = np.cross(LONG, CUT)


def fruit(w, c, k, cut, lng, wide, skin, flesh, flame, whole=False):
    ok = lambda p: 430 < np.linalg.norm(p) < 1116
    def f(a, b, s=1.0):                                         # b from the nose, a round it with 0 towards the cut
        sb = math.sin(b)
        r = 1 + 0.05 * math.cos(b) - 0.03 * math.cos(2 * b)
        return c + (lng * math.cos(b) * 860 * r + (cut * math.cos(a) + wide * math.sin(a)) * sb * 715 * r) * s * k
    part = w.part
    na, nb = (45, 27) if not whole else (16, 10)
    A = np.linspace(math.pi / 2 + 0.02, 3 * math.pi / 2 - 0.02, na) if not whole else np.linspace(0, math.tau, na)
    B = np.linspace(0.05, math.pi - 0.05, nb)
    w.part = part + " skin"
    T.sheet(w, f, A, B, skin, thick=13 if not whole else 11, skip=lambda i, j: not ok(f((A[i] + A[i + 1]) / 2, (B[j] + B[j + 1]) / 2)) or not clear(f(A[i], B[j]), 150))
    if not whole:
        w.part = part + " flesh"                                # white, hollowed out a little where the spoon would go
        g = lambda a, t: c + (lng * math.cos(a) * 860 * 0.90 + wide * math.sin(a) * 715 * 0.90) * (0.60 + 0.40 * t) * k - cut * (300 * (1 - t) ** 1.3 + 16) * k
        AA = np.linspace(0, math.tau, 61)
        TT = np.linspace(0, 1, 8)
        T.sheet(w, g, AA, TT, flesh, thick=12, skip=lambda i, j: not ok(g((AA[i] + AA[i + 1]) / 2, (TT[j] + TT[j + 1]) / 2)))
        w.part = part + " bowl"
        h = lambda a, b: f(a, b, 0.78)
        T.sheet(w, h, np.linspace(math.pi / 2 + 0.42, 3 * math.pi / 2 - 0.42, 27), np.linspace(0.3, math.pi - 0.3, 20), flesh, thick=11,
                skip=lambda i, j: not ok(h(math.pi / 2 + 0.42 + (math.pi - 0.84) * (i + 0.5) / 26, 0.3 + (math.pi - 0.6) * (j + 0.5) / 19)))
        w.part = part + " dots"
        for i in range(210):
            a = W.GOLDEN * i
            t = 0.06 + 0.88 * ((i * 0.7548) % 1)
            p = g(a, t) + cut * 27 * k
            if ok(p) and np.linalg.norm(p) > 462:
                w.plate(p, cut, T.round_about(cut, 1.7 * i), (17, 13, 25), skin)
    w.part = part + " flames"                                   # and the money went here
    rows = 8 if not whole else 4
    for r in range(rows):
        b = 0.30 + (math.pi - 0.62) * (r + 0.5) / rows
        m = max(4, int((11 if not whole else 6) * math.sin(b) + 1.5))
        for i in range(m):
            u = (i + 0.5 * (r % 2) + 0.25) / m
            a = math.pi / 2 + 0.10 + (math.pi - 0.20) * u if not whole else math.tau * u
            p = f(a, b)
            n = W.unit(p - f(a, b, 0.9))
            if not clear(p, 200):
                continue
            up = W.unit(lng - n * (lng @ n))
            L = (350 if not whole else 330) * k * (0.8 + 0.25 * math.sin(2.3 * i + r))
            sd = np.cross(up, n)
            def fl(v, t, p=p, n=n, up=up, L=L, sd=sd):          # it lies on the skin and then lifts off, and bends back
                return p + n * (24 + 0.92 * L * t ** 1.5) + up * L * (t - 0.18 * t ** 3) + sd * v * L * 0.33 * (1 - t) ** 0.8 * (1 + 0.6 * t)
            if whole:
                pts = [fl(0, t) for t in (0, 0.5, 1)]
                if all(ok(q) for q in pts):
                    w.rod(pts, 30, 11, L * 0.44, flame, taper=lambda t: 1 - 0.7 * t)
            else:
                T.sheet(w, fl, np.linspace(-1, 1, 4), np.linspace(0, 0.96, 8), lambda i, j: skin if j < 4 else flame, thick=11,
                        skip=lambda i, j, fl=fl: not ok(fl(-1 + 2 * (i + 0.5) / 3, 0.96 * (j + 0.5) / 7)))
    if not whole:                                               # and a crown of them round the cut, where they show best
        w.part = part + " crown"
        for i in range(17):
            a = math.tau * (i + 0.5) / 17
            o = lng * math.cos(a) * 860 + wide * math.sin(a) * 715
            n = W.unit(o)
            side = W.unit(np.cross(n, cut))
            lean = side * (0.5 if math.sin(a) < 0 else -0.5) * abs(math.sin(a))
            p = c + (o - cut * 70) * k
            L = 330 + 40 * math.sin(2.9 * i)
            def cr(v, t, p=p, n=n, side=side, lean=lean, L=L):
                q = p + n * (30 + L * t) + lean * L * t ** 1.6 - cut * 120 * t * t + side * v * 92 * (1 - t) ** 0.75 * (1 + 0.8 * t)
                return q
            T.sheet(w, cr, np.linspace(-1, 1, 4), np.linspace(0, 0.97, 9), lambda i, j: skin if j < 5 else flame, thick=11,
                    skip=lambda i, j, cr=cr: not ok(cr(-1 + 2 * (i + 0.5) / 3, 0.97 * (j + 0.5) / 8)))
    w.part = part


def build(w):
    leaf_, pale, pink = W.TEAMS
    w.part = "half"
    fruit(w, U * 0, 1.0, CUT, LONG, WIDE, pink, pale, leaf_)
    w.part = "cactus"                                           # three flat ribs to a stem, flung over anything that will hold it
    for q, pts in enumerate(((P(-860, -420, -330), P(-900, 120, -420), P(-660, 640, -470), P(-260, 880, -420), P(120, 860, -560)),
                             (P(830, -470, -330), P(900, 60, -400), P(740, 560, -460), P(480, 830, -400), P(330, 960, -250)),
                             (P(-300, -560, -760), P(-120, 0, -960), P(80, 420, -900), P(420, 640, -760), P(640, 500, -650)))):
        line = [p for p in W.resample(pts, 40) if 640 < np.linalg.norm(p) < 1085]
        for i in range(1, len(line) - 1):
            d = W.unit(line[i + 1] - line[i - 1])
            x = T.round_about(d, 0.4 + 0.05 * i)
            y = np.cross(d, x)
            for m in range(3):
                a = math.tau * m / 3
                o = x * math.cos(a) + y * math.sin(a)
                wd = 62 + 16 * math.sin(i * 1.25)
                p = line[i] + o * (wd / 2 + 9)
                if clear(p, 230) and np.linalg.norm(p + o * wd / 2) < 1110:
                    w.plate(p, np.cross(d, o), d, (wd, 12, 37), leaf_)
    w.part = "whole ones"
    for q, (s, u, g, k) in enumerate(((-760, 380, -420, 0.16), (740, 330, -480, 0.17), (-420, 660, -560, 0.14), (180, 560, -760, 0.16))):
        c = P(s, u, g)
        if not 700 < np.linalg.norm(c) < 960 or not clear(c, 300):
            continue
        lg = W.unit(-U + 0.25 * S * math.sin(q))
        ct = W.unit(np.cross(lg, S))
        fruit(w, c, k, ct, lg, np.cross(lg, ct), pink, pink, leaf_, whole=True)
    w.part = "night flower"                                     # still open, though it is morning and it ought to have gone
    c = P(620, land(620, 420) + 150, 420)
    if clear(c, 260):
        fa = W.unit(G * 0.5 + U * 0.7 - S * 0.4)
        x = W.unit(np.cross(fa, U)); y = np.cross(fa, x)
        for r, (n2, L, op, dm) in enumerate(((13, 190, 1.15, pink), (11, 170, 0.62, pale))):
            for i in range(n2):
                a = math.tau * (i + 0.5 * r) / n2
                o = x * math.cos(a) + y * math.sin(a)
                d = W.unit(o * math.sin(op) + fa * math.cos(op))
                T.leaf(w, c + o * 26 + fa * 30 * r, d, W.unit(fa - 0.5 * o), L, 40, dm, fold=0.1, thick=11)
        b = P(640, land(640, 380), 380)
        w.rod(list(W.resample([b, (b + c) / 2 - fa * 40, c - fa * 24], 28)), 26, 24, 27, leaf_)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, pale, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 960 or p @ G > 200):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(150, 420, 1050).tolist(), "target": P(0, 0, 0).tolist(), "fov": 122},
    "side": {"pos": P(1050, 330, 330).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "above": {"pos": P(-400, 940, 420).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "low": {"pos": P(-520, -260, 960).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Dragons", "membrane": "Paperdragon", "cytoplasm": ("Spice", "layers"), "sky": "Jackolanterns"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hummingbird", "Time"), ("Wisp", "Charge"), ("Butterfly", "Time"), ("Gecko", "Mass"), ("Butterfly", "Space"), ("Beetle", "Mass"))]
HIVES = []
