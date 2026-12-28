"""One flying duck orchid, a duck in every respect, with the core in its body, its neck out, its wings back, and a stalk.

It has been about to go since September.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "duckorchid"
SEED = 3067
NAME = "Just About to Leave"
DESCRIPTION = "It is a duck. It has got a beak and a neck and a round body and two wings swept back, and it is going at tremendous speed, and it is on the end of a stalk. It is eighteen inches off the ground in some gravel behind a bush in Tasmania. It has been about to go since September. It has had its neck out the whole time. It leans, and it strains, and every so often a small wasp lands on its head, because it thinks it is somebody else, and the head swings right over and shuts the wasp in the duck. And then after a bit it opens, and out he comes, and there it is again, off to Africa. Fly in at the back between the wings, round the core, up the neck, and off the end of the beak."
ORIGIN = {
    "maker": "gravel, a small bush, and one very confused wasp",
    "today": "a flora cannot move the prisms it has laid",
    "needs": "a flora with one hinge, that swings its head over and shuts whatever lands on it in its own body, for a minute",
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


def duck(w, c, k, fwd, up, dark, light, big=True):
    """Body, neck, head, beak, two wings, and feelers for a tail."""
    s = np.cross(fwd, up)
    ok = (lambda p: 446 < np.linalg.norm(p) < 1104 and clear(p, 190)) if big else (lambda p: 440 < np.linalg.norm(p) < 1104)
    at = lambda l, u, o: c + (fwd * l + up * u + s * o) * k
    part = w.part
    w.part = part + " body"                                     # a pouch, open at the back and on top
    ax = W.unit(fwd * 0.95 + up * 0.32)
    x = W.unit(up - ax * (up @ ax)); y = np.cross(ax, x)
    prof = lambda v: (560 * math.sin(math.pi * (0.20 + 0.78 * v)) ** 0.62, -470 + 1080 * v)
    na, nv = (40, 22) if big else (8, 5)
    A, V = np.linspace(0, math.tau, na + 1), np.linspace(0, 1, nv + 1)
    def f(a, v):
        r, h = prof(v)
        return c + ((x * math.cos(a) + y * math.sin(a) * 0.96) * r + ax * h) * k
    mid = lambda B, i: (B[i] + B[i + 1]) / 2
    gape = lambda a, v: abs((a + math.pi) % math.tau - math.pi) < 0.80 * (1 - v) ** 0.35 and v < 0.80
    T.sheet(w, f, A, V, (lambda i, j: light if i % 5 == 0 or j == 0 else dark) if big else dark, thick=15 if big else 11,
            skip=lambda i, j: (big and (gape(mid(A, i), mid(V, j)) or (abs(abs((mid(A, i) + math.pi) % math.tau - math.pi) - 1.75) < 0.62 and 0.22 < mid(V, j) < 0.74))) or not ok(f(mid(A, i), mid(V, j))))
    if big:
        w.part = part + " window"                               # a slot down each flank to see him through
    w.part = part + " neck"
    neck = [at(*p) for p in ((470, 300, 0), (540, 400, 0), (580, 490, 0))]
    neck = [p for p in W.resample(neck, 33 if big else 200 * k) if ok(p)]
    if big:
        T.stem(w, neck, lambda t: 150 - 14 * t, 13, 32, dark, thick=13)
    elif len(neck) > 1:
        w.rod([neck[0], neck[-1]], 100 * k, 90 * k, np.linalg.norm(neck[-1] - neck[0]), dark)
    w.part = part + " head"
    h = W.unit(fwd * 0.86 - up * 0.26)
    p0 = at(430, 690, 0)
    T.turned(w, p0, h, (lambda v: (222 * k * math.sin(math.pi * (0.06 + 0.86 * v)) ** 0.62, 380 * k * v)), 14 if big else 5, 9 if big else 3, dark, thick=13 if big else 11)
    w.part = part + " beak"
    b = p0 + h * 366 * k
    nn = W.unit(up - h * (up @ h))
    if big:
        for z, lift in ((1, 24), (-1, -30)):                    # both halves, a word on the way out
            g = lambda v, t, z=z, lift=lift: b + W.unit(h - nn * (0.18 if z < 0 else -0.04)) * 215 * t + s * (128 - 30 * math.cos(3 * t)) * v * (1 if t < 0.9 else 0.75) + nn * (lift + z * 16 * (1 - v * v))
            us, vs = np.linspace(-1, 1, 5), np.linspace(0.05, 1, 6)
            T.sheet(w, g, us, vs, light, thick=13, skip=lambda i, j, g=g: not ok(g(0, vs[j + 1])))
        w.part = part + " eyes"
        for z in (-1, 1):
            e = p0 + h * 225 + nn * 90 + s * z * 200
            w.plate(e + s * z * 16, W.unit(s * z + 0.4 * nn), h, (78, 20, 78), light)
    else:
        w.plate(b + h * 90 * k, nn, h, (120 * k, 11, 190 * k), light)
    w.part = part + " wings"                                    # swept right back
    for z in (-1, 1):
        r0, tip = np.array([60, 470, 300 * z]), np.array([-640, 760, 480 * z])
        def g(v, t, z=z):
            l = r0 * (1 - t) + tip * t + np.array([0, 170 * math.sin(math.pi * t), 60 * z * math.sin(math.pi * t)])
            wd = 235 * math.sin(math.pi * (0.10 + 0.86 * t)) ** 0.7
            return at(l[0] + wd * v * 0.80, l[1] + wd * v * 0.10 - 0.12 * wd * v * v, l[2] + wd * v * 0.62 * z)
        if big:
            us, vs = np.linspace(-1, 1, 7), np.linspace(0, 1, 20)
            T.sheet(w, g, us, vs, lambda i, j: light if i == 0 or (i + 2 * j) % 11 == 0 else dark, thick=13, skip=lambda i, j, g=g: not ok(g((us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2)))
        else:
            a_, b_ = g(0, 0.05), g(0, 0.98)
            T.leaf(w, a_, W.unit(b_ - a_), up, np.linalg.norm(b_ - a_), 300 * k, dark, fold=0.1, thick=11)
    w.part = part


def build(w):
    leaf_, light, dark = W.TEAMS
    fwd = W.unit(S * 0.975 + G * 0.12 + U * 0.08)
    up = W.unit(U - fwd * (U @ fwd))
    w.part = "great"
    duck(w, U * 0, 1.0, fwd, up, dark, light)
    w.part = "stalk"                                            # and there it is
    b = P(-120, land(-120, -160), -160)
    pts = [-up * 600 - fwd * 40, -up * 760 - fwd * 90, b]
    pts = [p for p in W.resample(pts, 32) if 500 < np.linalg.norm(p) < 1120]
    T.stem(w, pts, lambda t: 46 + 12 * t, 9, 31, leaf_, thick=13)
    T.leaf(w, b + U * 30, W.unit(-S * 0.8 + U * 0.6 + G * 0.2), U, 420, 96, leaf_, fold=0.2, thick=13)
    w.part = "wasp"                                             # who thinks it is somebody else
    c = fwd * 790 + up * 880
    c = c * min(1.0, 1010 / np.linalg.norm(c))
    if clear(c, 220):
        s = np.cross(fwd, up)
        T.turned(w, c - fwd * 44, fwd, lambda v: (20 * math.sin(math.pi * (0.08 + 0.86 * v)) * (0.6 + 0.6 * abs(math.cos(math.pi * v))), 88 * v), 7, 6, light, thick=10)
        for m in (-1, 1):
            for g in (0.2, -0.5):
                T.leaf(w, c + s * m * 20 + up * 10, W.unit(s * m + fwd * g + up * 0.5), up, 90, 28, light, fold=0.05, thick=10)
    w.part = "the others"                                       # formation, on stalks
    for q, (s, u, g, k) in enumerate(((-560, 330, 620, 0.17), (330, 470, 700, 0.15), (-820, 480, 60, 0.18), (-470, 760, -400, 0.20), (100, 700, -650, 0.20), (680, 520, -480, 0.19), (-800, -300, 380, 0.15), (690, -430, 420, 0.15), (-880, -60, -380, 0.17), (880, -160, -300, 0.17), (-240, -650, 640, 0.12), (300, -660, 630, 0.12))):
        c = P(s, u, g)
        if not clear(c, 370) or not 680 < np.linalg.norm(c) < 940:
            continue
        f2 = W.unit(fwd + 0.10 * U * math.sin(q))
        u2 = W.unit(U - f2 * (U @ f2))
        duck(w, c, k, f2, u2, dark, light, big=False)
        foot = P(s * 0.97, max(land(s * 0.97, g * 0.97), u - 640), g * 0.97)
        run = [p for p in W.resample([c - u2 * 640 * k, (c + foot) / 2 + S * 20, foot], 60) if 540 < np.linalg.norm(p) < 1110]
        if len(run) > 2:
            w.rod(run, 13, 12, 58, leaf_)
    w.part = "gravel"
    for i in range(150):
        a, r = i * W.GOLDEN + 0.3, 1010 * math.sqrt((i + 0.5) / 150)
        s, g = r * math.cos(a), r * math.sin(a)
        p = P(s, land(s, g) + 26, g)
        if np.linalg.norm(p) < 1140 and clear(p, 190):
            w.plate(p, W.unit(U + 0.4 * T.round_about(U, i)), T.round_about(U, 2.2 * i), (30 + 9 * (i % 4), 22, 34), light)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, light, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(-120, 160, 1105).tolist(), "target": P(40, 60, 0).tolist(), "fov": 122},
    "side": {"pos": P(900, 100, 700).tolist(), "target": P(0, 80, 0).tolist(), "fov": 120},
    "above": {"pos": P(-700, 760, 500).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
    "low": {"pos": P(-240, -430, 1000).tolist(), "target": P(0, 100, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Hearts", "membrane": "Ducklings", "cytoplasm": ("Noneofthese", "streams"), "sky": "Pleats"}
FLORA = [
    {"species": "StarMoss", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "Haircap", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wisp", "Time"), ("Ant", "Time"), ("Beetle", "Mass"), ("Butterfly", "Charge"), ("Wisp", "Mass"), ("Ant", "Charge"))]
HIVES = []
