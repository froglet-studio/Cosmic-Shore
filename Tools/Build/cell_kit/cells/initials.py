"""One old beech with a heart cut in it, big enough to fly through, with the core inside, and two letters and a plus sign that have stretched with the bark.

They are both grandparents now.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "initials"
SEED = 3617
NAME = "They Are Both Grandparents Now"
DESCRIPTION = "He did it with a penknife. It took all afternoon, and he cut his thumb, and she said that it was wicked to do that to a tree, and then she had a look, and she did not say anything else. And it was about that big. And they went off, and they had a house, and they had a Hillman, and there were some years that were not very good. And the tree went on. And when it goes on it does not take you up with it, people think that, but you stay exactly where you were. You only get wider. So it is still at the height of a boy of seventeen, and it is as wide as a door. You can hardly read it, close to. You have to stand back. And they come on a Sunday, sometimes, with a flask. And he says, that was a good knife. Fly in through the heart, round the light, and out round the back, where somebody else has written Kevin. Stand back a bit. There."
ORIGIN = {
    "maker": "a beech wood on a Sunday, a penknife, and nobody about",
    "today": "a flora heals over whatever is done to it",
    "needs": "a flora that was asked to keep something, and has kept it, and made it bigger",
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
    rr = lambda a, y: 590 + 170 * max(0, (-y - 430) / 400) ** 1.5 * (1 + 0.4 * math.sin(5 * a)) + 30 * max(0, (y - 500) / 300) + 9 * math.sin(4 * a + 0.004 * y)
    f = lambda a, y: P(rr(a, y) * math.cos(a), y, rr(a, y) * math.sin(a))
    def heart(a, y):                                            # inside when it is under nought
        d = ((a - math.pi / 2 + math.pi) % math.tau - math.pi) * 590 / 430; v = (y - 10) / 400
        return d * d + (v - 0.62 * math.sqrt(abs(d) + 1e-6) + 0.12) ** 2 - 0.86
    A, Y = np.linspace(0, math.tau, 77), np.linspace(-800, 800, 37)
    back = lambda a, y: abs((a + math.pi / 2 + math.pi) % math.tau - math.pi) < 0.34 and abs(y - 90) < 250
    w.part = "great trunk"                                      # grey, and as smooth as an elephant
    T.sheet(w, f, A, Y, leaf_, thick=6, skip=lambda i, j: heart(mid(A, i), mid(Y, j)) < 0.02 or back(mid(A, i), mid(Y, j)) or not ok(f(mid(A, i), mid(Y, j))))
    def on(a, y, k=0.0):
        o = P(math.cos(a), 0, math.sin(a)); return f(a, y) + o * k, o, P(-math.sin(a), 0, math.cos(a))
    edge = []
    for i in range(150):                                        # the heart, all the way round
        t = math.tau * i / 150; x = 0.927 * math.cos(t); v = 0.927 * math.sin(t) + 0.62 * math.sqrt(abs(x)) - 0.12
        edge.append((math.pi / 2 + x * 430 / 590, 10 + 400 * v))
    w.part = "great heart"
    for ring, k in enumerate((16, 44)):
        run = W.resample([on(math.pi / 2 + (a - math.pi / 2) * (1 + 0.11 * ring), 10 + (y - 10) * (1 + 0.11 * ring), k)[0] for a, y in edge + edge[:1]], 46)
        for x, y in zip(run, run[1:]):
            c = (x + y) / 2
            if ok(c) and np.linalg.norm(y - x) < 90:
                w.plate(c, W.unit(P(c[0], 0, c[2])), W.unit(y - x), (54, 74, np.linalg.norm(y - x) * 0.96), subject)
    def cut(strokes, a0, y0, sz, tag, dom):
        """Letters, with a penknife."""
        w.part = tag
        for line in strokes:
            run = W.resample([on(a0 - x * sz / 590, y0 + y * sz, 30)[0] for x, y in line], 34)
            for x, y in zip(run, run[1:]):
                c = (x + y) / 2
                if ok(c) and np.linalg.norm(y - x) < 70:
                    w.plate(c, W.unit(P(c[0], 0, c[2])), W.unit(y - x), (38, 30, np.linalg.norm(y - x) * 0.96), dom)
    lin = lambda *p: [((1 - t) * np.array(a, float) + t * np.array(b, float)) for a, b in zip(p, p[1:]) for t in np.linspace(0, 1, 6)]
    cur = lambda cx, cy, r, a, b, sy=1.0: [np.array((cx + r * math.cos(t), cy + r * sy * math.sin(t))) for t in np.linspace(a, b, 16)]
    cut([lin((0.0, 1.0), (0.0, 0.0)), cur(0.0, 0.74, 0.40, math.pi / 2, -math.pi / 2, 0.65), lin((0.12, 0.46), (0.46, 0.0))], math.pi / 2 + 0.42, -610, 190, "great letters", second)
    cut([lin((0.0, 0.5), (0.5, 0.5)), lin((0.25, 0.76), (0.25, 0.24))], math.pi / 2 + 0.10, -580, 150, "great letters", second)
    cut([lin((0.0, 0.0), (0.0, 1.0), (0.30, 0.45), (0.60, 1.0), (0.60, 0.0))], math.pi / 2 - 0.20, -610, 190, "great letters", second)
    w.part = "great bark"                                       # stretched a bit
    for i in range(210):
        a = (i * 0.7549 % 1) * math.tau; y = -720 + 1480 * ((i * 0.5698) % 1); p, o, t_ = on(a, y, 18)
        if ok(p) and heart(a, y) > 0.55 and not back(a, y) and abs((a - math.pi / 2 + math.pi) % math.tau - math.pi) > (1.75 if -140 < y < 420 else 0.9):
            w.plate(p, o, t_, (13, 16, 80 + 60 * math.sin(3 * i)), second)
    w.part = "roots"
    for q in range(8):
        a = math.tau * (q + 0.4) / 8; o = P(math.cos(a), 0, math.sin(a)); sd = np.cross(U, o)
        run = [o * (720 + 300 * t) + U * (-600 - 150 * t ** 0.7) + sd * 60 * math.sin(3 * t + q) for t in np.linspace(0, 1, 12)]
        run = [p for p in W.resample(run, 44) if ok(p) and clear(p, 300)]
        if len(run) > 3:
            T.stem(w, run, lambda t: 92 - 54 * t, 8, 44, second, thick=14)
    for q in range(8):
        a = math.tau * (q + 0.1) / 8; o = P(math.cos(a), 0, math.sin(a)); sd = np.cross(U, o)
        run = [o * (500 + 420 * t) + U * (800 + 110 * math.sin(math.pi * 0.8 * t) - 260 * t * t) + sd * 110 * math.sin(2 * t + q) for t in np.linspace(0, 1, 16)]
        run = [p * min(1, 1060 / np.linalg.norm(p)) for p in run]
        run = [p for p in W.resample(run, 42) if ok(p) and clear(p, 300)]
        if len(run) < 4:
            continue
        w.part = "boughs"
        T.stem(w, run, lambda t: 80 - 52 * t, 8, 42, second, thick=14)
        w.part = "leaves"
        for k in range(2, len(run) - 1):
            for z in (-1, 1):
                h = W.unit(sd * z + o * 0.5 - U * 0.35)
                if ok(run[k] + h * 180) and clear(run[k] + h * 110, 290):
                    T.leaf(w, run[k] + h * 56, h, W.unit(U - h * (U @ h)), 124, 46, subject if (k + q) % 3 == 0 else second, fold=0.15, thick=10)
    w.part = "bench"                                            # with a flask
    c = P(-660, land(-660, 640) + 150, 620); fx = W.unit(P(-0.55, 0, -0.55) * -1); sx = np.cross(U, fx)
    for m in range(3):
        for k in range(5):
            w.plate(c + fx * (-60 + 56 * m) + sx * (-160 + 80 * k), U, sx, (48, 16, 76), second)
            if m < 2:
                w.plate(c - fx * 96 + U * (60 + 56 * m) + sx * (-160 + 80 * k), fx, sx, (46, 16, 76), second)
    for z in (-1, 1):
        for m in (-1, 1):
            for k in range(2):
                w.plate(c + sx * 150 * z + fx * (m * 52) - U * (44 + 52 * k), sx, U, (24, 24, 50), second)
    T.turned(w, c + sx * 60 + U * 14, U, lambda v: (24 if v < 0.75 else 17, 104 * v), 7, 4, subject, thick=10)
    w.part = "fallen"
    for i in range(170):
        a, r = i * W.GOLDEN, 420 + 620 * ((i * 0.7549) % 1); s, g_ = r * math.cos(a), r * math.sin(a); p = P(s, land(s, g_) + 38, g_)
        if ok(p) and clear(p, 230):
            w.plate(p, W.unit(U + 0.5 * T.round_about(U, 1.7 * i)), T.round_about(U, i), (44, 30, 66), subject)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great letters", "great heart", "bench")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, 60, 1106).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-640, 300, 840).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(640, 560, 700).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-300, -330, 1005).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Acorns", "membrane": "Toadstools", "cytoplasm": ("Luck", "clumps"), "sky": "Bookpiles"}
FLORA = [
    {"species": "Haircap", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Muguet", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Squirrel", "Mass"), ("Siskin", "Time"), ("Owl", "Charge"), ("Butterfly", "Space"), ("Wisp", "Time"), ("Beetle", "Space"))]
HIVES = []
