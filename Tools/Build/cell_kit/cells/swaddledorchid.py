"""One swaddled baby orchid, a hood and a blanket wound round and round, lying in its petals, and the core for a face.

Only just gone off. If you must fly in, fly in quietly.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "swaddledorchid"
SEED = 3079
NAME = "Only Just Gone Off"
DESCRIPTION = "It is an orchid, from the Andes, and when it opens there is a baby in it. A whole baby, in a white blanket, with the hood up, and the blanket tucked in all the way down to the feet. Nobody has come for it. It has been fed and it has been winded and it has been walked up and down the mountain, and it has only just gone off, only this minute, and everybody on this hill is standing on one leg not breathing. There are nine more. If one of them wakes, they all wake. Shut that. Take your boots off. Fly in under the hood, round the face, and down inside the blanket to where the toes are, and do not, whatever you do, touch the sides."
ORIGIN = {
    "maker": "a wet mountain, a long evening, and somebody humming",
    "today": "a flora puts its leaves out and leaves them out",
    "needs": "a flora that wraps its own leaves round what it is keeping, one over the next, and loosens them again if anybody is noisy",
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


def baby(w, c, k, ax, face, shawl, hem, big=True):
    """A hood, open at the face, and a blanket that goes round and round to the feet. ax runs from the feet to the head."""
    face = W.unit(face - ax * (face @ ax))
    s = np.cross(ax, face)
    ok = (lambda p: 446 < np.linalg.norm(p) < 1104 and clear(p, 190)) if big else (lambda p: 440 < np.linalg.norm(p) < 1104)
    part = w.part
    na, nv = (44, 40) if big else (8, 7)
    A, V = np.linspace(0, math.tau, na + 1), np.linspace(0, 1, nv + 1)
    def f(a, v):                                                # the toes at 0, the top of the hood at 1
        h = -1060 + 1660 * v
        if h > -60:
            r = 590 * math.sqrt(max(0.0, 1 - ((h + 60) / 665) ** 2)) + 12
        else:
            r = 170 + 420 * math.sin(math.pi / 2 * min(1.0, (h + 1060) / 1000)) ** 0.85
        r *= 1 + 0.035 * math.sin(3 * a + 9 * v)
        return c + (face * math.cos(a) + s * math.sin(a) + 0) * r * k + ax * h * k
    mid = lambda B, i: (B[i] + B[i + 1]) / 2
    def turn(a, v):                                             # which turn of the blanket this is, and how far across it
        z = v * 6.2 + 0.85 * math.sin(a - 0.6)
        return z - math.floor(z)
    def gone(a, v):
        h = -1060 + 1660 * v
        x, y = math.sin(a) * 590, h
        if math.cos(a) > 0 and (x / 385) ** 2 + ((y - 40) / 400) ** 2 < 1:
            return True                                         # the face
        return big and h < 40 and turn(a, v) < 0.16              # and a gap where the blanket laps
    w.part = part + " shawl"
    T.sheet(w, f, A, V, (lambda i, j: hem if -1060 + 1660 * mid(V, j) < 40 and 0.16 <= turn(mid(A, i), mid(V, j)) < 0.32 else shawl) if big else shawl, thick=15 if big else 11,
            skip=lambda i, j: gone(mid(A, i), mid(V, j)) or not ok(f(mid(A, i), mid(V, j))))
    if big:
        w.part = part + " frill"                                # round the face, crimped
        n = 40
        for i in range(n):
            a = math.tau * i / n
            x, y = 400 * math.cos(a), 40 + 415 * math.sin(a)
            r = 590 * math.sqrt(max(0.05, 1 - ((y + 60) / 665) ** 2)) if y > -60 else 590
            z = math.sqrt(max(90.0 ** 2, r * r - x * x))
            o = W.unit(s * math.cos(a) + ax * math.sin(a) + face * (0.75 + 0.35 * (-1) ** i))
            p = c + s * x + ax * y + face * z
            if ok(p + o * 30) and np.linalg.norm(p + o * 104) < 1100:
                w.plate(p + o * 58, W.unit(face - o * (face @ o)), o, (50, 13, 92), hem)
        w.part = part + " lashes"                               # shut, thank heaven
        def on(x, y, r=650):
            return c + s * x + ax * y + face * math.sqrt(r * r - x * x - y * y)
        for m in (-1, 1):
            arc = [on(m * 158 + 92 * math.cos(b), 62 - 58 * math.sin(b)) for b in np.linspace(0.12, math.pi - 0.12, 14)]
            w.rod(W.resample(arc, 33), 50, 15, 31, hem, normal=face)
            for b in (0.5, 1.1, 1.75, 2.4):
                p = on(m * 158 + 92 * math.cos(b), 62 - 58 * math.sin(b))
                o = W.unit(s * math.cos(b) - ax * math.sin(b))
                w.plate(p + o * 52, face, o, (22, 13, 50), hem)
        w.part = part + " mouth"
        w.rod(W.resample([on(62 * math.cos(b), -150 - 30 * math.sin(b)) for b in np.linspace(0.1, math.pi - 0.1, 8)], 30), 40, 14, 28, hem, normal=face)
    w.part = part


def build(w):
    leaf_, hem, shawl = W.TEAMS
    ax = W.unit(-S * 0.50 + U * 0.84 - G * 0.12)
    face = W.unit(G * 0.98 + U * 0.16)
    w.part = "great"
    baby(w, U * 0, 1.0, ax, face, shawl, hem)
    first(w, "great lashes", "great mouth", "great frill")
    w.part = "cradle"                                           # the outside petals, under it and up behind
    f2 = W.unit(face - ax * (face @ ax)); s_ = np.cross(ax, f2)
    if s_ @ U > 0:
        s_ = -s_
    for q, (a0, L, wd) in enumerate(((-0.10, 1500, 330), (0.95, 1500, 300), (2.1, 1480, 300))):
        o = s_ * math.cos(a0) - f2 * math.sin(a0)
        side = np.cross(ax, o)
        def g(v, t, o=o, side=side, L=L, wd=wd):
            h = -960 + L * t
            wide = wd * math.sin(math.pi * (0.06 + 0.90 * t)) ** 0.8
            return ax * h + o * (330 + 420 * math.sin(math.pi * min(1, 0.15 + 0.62 * t)) + 60 * v * v) + side * wide * v
        us, vs = np.linspace(-1, 1, 10), np.linspace(0, 1, 26)
        T.sheet(w, g, us, vs, leaf_, thick=13, skip=lambda i, j, g=g: not (500 < np.linalg.norm(g((us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2)) < 1100 and clear(g((us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2), 200)))
    w.part = "the others"                                       # nine of them, all off, touch wood
    for q, (s, u, g, k) in enumerate(((560, 540, 480, 0.20), (330, 760, -330, 0.22), (-420, 720, 420, 0.17), (860, 260, -240, 0.21), (-860, -60, 380, 0.17), (-800, 200, -480, 0.20), (40, 560, -780, 0.21), (820, -240, 420, 0.16), (-330, -640, 640, 0.13), (640, -300, -640, 0.18))):
        c = P(s, u, g)
        if not clear(c, 330) or not 690 < np.linalg.norm(c) < 940:
            continue
        a2 = W.unit(U * 0.9 + 0.55 * T.round_about(U, 1.9 * q))
        fc = W.unit(G - 0.35 * P(s, 0, g) / 900 + 0.05 * U)
        baby(w, c, k, a2, fc, shawl, hem, big=False)
        foot = P(s * 0.96, max(land(s * 0.96, g * 0.96), u - 620), g * 0.96)
        run = [p for p in W.resample([c - a2 * 1130 * k, (c + foot) / 2 + S * 22, foot], 60) if 540 < np.linalg.norm(p) < 1110]
        if len(run) > 2:
            w.rod(run, 14, 13, 58, leaf_)
        for m in (-1, 1):                                       # a petal each side, folded up
            o = W.unit(np.cross(a2, fc) * m)
            T.leaf(w, c - a2 * 1000 * k + o * 120 * k, W.unit(a2 + 0.35 * o), o, 1500 * k, 420 * k, leaf_, fold=0.25, thick=11)

    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, hem, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(60, 120, 1110).tolist(), "target": P(20, 0, 0).tolist(), "fov": 122},
    "side": {"pos": P(860, 190, 730).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "above": {"pos": P(-330, 830, 700).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "low": {"pos": P(-420, -400, 960).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Flowerpot", "membrane": "Twentymattresses", "cytoplasm": ("Newarrival", "even"), "sky": "Bothways"}
FLORA = [
    {"species": "StarMoss", "element": "Mass", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "Haircap", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wisp", "Time"), ("Butterfly", "Mass"), ("Beetle", "Time"), ("Wisp", "Space"), ("Ant", "Mass"), ("Butterfly", "Space"))]
HIVES = []
