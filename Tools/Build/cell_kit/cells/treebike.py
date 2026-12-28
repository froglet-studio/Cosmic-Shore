"""One old tree that has eaten a bicycle, with a wheel sticking out each side, the handlebars above one and the saddle above the other, and the core in the hollow of the trunk.

Somebody only leaned it there for a minute.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "treebike"
SEED = 3581
NAME = "He Was Only Going to Be a Minute"
DESCRIPTION = "There was a boy, and he leaned his bicycle on a tree. And he went in for something. I do not know what it was, it might have been his tea. And it was nineteen fourteen. And the tree went on. That is what they do, they are not being rude. It came up against the crossbar, and it had a think, and it went round. It took about ten years to do the crossbar. And it has got the pedals now, and the chain, and the lamp. It is about up to the saddle. And it is five feet off the ground, you would need steps. And people come and take their photograph with it, and they laugh. And I looked at it, and it is a very careful piece of work. There is not a scratch on it. It has been holding it up for him, all this time. In case he wants it. Fly in at the hollow, round the light, over the crossbar, and out past the bell. You may ring it. Once."
ORIGIN = {
    "maker": "a green by a school, a gatepost with no room, and a hundred and some summers",
    "today": "a flora grows straight up",
    "needs": "a flora that was asked to hold something and has not liked to put it down",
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
    burr = lambda a, y: 26 * math.sin(3 * a + 0.006 * y) + 16 * math.sin(7 * a - 0.004 * y)
    rr = lambda a, y: 560 + 150 * max(0, (-y - 380) / 420) ** 1.6 + 40 * max(0, (y - 420) / 400) + burr(a, y)
    f = lambda a, y: P(rr(a, y) * math.cos(a), y, rr(a, y) * math.sin(a))
    def hollow(a, y):                                           # there is room in there
        d = (a - math.pi / 2 + math.pi) % math.tau - math.pi
        return (d / 0.80) ** 2 + ((y - 10) / 470) ** 2
    A, Y = np.linspace(0, math.tau, 61), np.linspace(-800, 800, 31)
    w.part = "great trunk"
    T.sheet(w, f, A, Y, leaf_, thick=5, skip=lambda i, j: hollow(mid(A, i), mid(Y, j)) < 1.0 or not ok(f(mid(A, i), mid(Y, j))))
    w.part = "great bark"
    for i in range(52):
        a = math.tau * (i + 0.5) / 52
        y = -760 + 60 * ((i * 0.7549) % 1)
        while y < 800:
            L = 90 + 90 * abs(math.sin(2.7 * i + y * 0.013)); p = f(a, y + L / 2); o = P(math.cos(a), 0, math.sin(a))
            if ok(p + o * 34) and hollow(a, y + L / 2) > 1.35:
                w.plate(p + o * 27, o, U, (34, 12, L), leaf_)
            y += L + 26
    w.part = "great lips"                                       # it had a think, and it went round
    for ring, (k, up_) in enumerate(((1.0, 14), (1.16, 34), (1.32, 14))):
        n = 62
        for i in range(n):
            t = math.tau * i / n
            a = math.pi / 2 + 0.80 * math.sqrt(k) * math.cos(t); y = 10 + 470 * math.sqrt(k) * math.sin(t)
            a2 = math.pi / 2 + 0.80 * math.sqrt(k) * math.cos(t + 0.05); y2 = 10 + 470 * math.sqrt(k) * math.sin(t + 0.05)
            o = P(math.cos(a), 0, math.sin(a)); p = f(a, y) + o * up_
            if ok(p):
                w.plate(p, W.unit(o + (P(-math.sin(a), 0, math.cos(a)) * math.cos(t) * -1 + U * math.sin(t)) * (ring - 1) * 0.7), W.unit(f(a2, y2) - f(a, y)), (44, 18, 56), second)
    # and here is the bicycle, there is not a scratch on it
    gz = 150
    def tube(a, b, r, tag, dom=subject):
        w.part = tag
        run = [a + (b - a) * t for t in np.linspace(0, 1, max(3, int(np.linalg.norm(b - a) / 20)))]
        run = [p for p in W.resample(run, 34) if ok(p) and np.linalg.norm(p) > 452]
        for x, y in zip(run, run[1:]):
            if np.linalg.norm(y - x) < 60:
                d = W.unit(y - x); h = T.round_about(d, 0.4)
                w.plate((x + y) / 2, h, d, (r, r, np.linalg.norm(y - x) * 0.96), dom)
    for z, tag in ((1, "great front wheel"), (-1, "great back wheel")):
        c = P(z * 770, -270, gz); R_ = 292
        w.part = tag
        for i in range(44):
            t = math.tau * i / 44; h = P(math.cos(t), math.sin(t), 0); p = c + h * R_
            if ok(p) and abs(p[0]) > 480:
                w.plate(p, h, P(-math.sin(t), math.cos(t), 0), (62, 46, 40), subject)
                w.plate(c + h * (R_ - 44), h, P(-math.sin(t), math.cos(t), 0), (24, 18, 34), second)
        for i in range(18):
            t = math.tau * (i + 0.5) / 18; h = P(math.cos(t), math.sin(t), 0)
            w.part = tag + " spokes"
            run = [c + h * s for s in (62, 104, 146, 188, 226)]
            if all(abs(p[0]) > 560 for p in run):
                w.rod(run, 11, 11, 38, second)
        w.part = tag + " hub"
        for i, e in enumerate(W.fibonacci(14)):
            e = P(*e); w.plate(c + e * P(34, 34, 50), e, T.round_about(e, i), (28, 14, 28), subject)
        w.part = tag + " guard"                                 # keeps it off his trousers
        for i in range(17):
            t = (0.12 + 0.62 * i / 16) * math.pi if z > 0 else (0.26 + 0.62 * i / 16) * math.pi
            h = P(math.cos(t), math.sin(t), 0); p = c + h * (R_ + 58)
            if ok(p):
                w.plate(p, h, P(-math.sin(t), math.cos(t), 0), (74, 13, 66), second)
    head, seat = P(640, 330, gz), P(-560, 330, gz)
    tube(P(770, -270, gz + 66), P(655, 260, gz + 40), 26, "great fork")
    tube(P(770, -270, gz - 66), P(655, 260, gz - 40), 26, "great fork")
    tube(P(655, 250, gz), P(610, 450, gz), 44, "great fork")
    tube(P(630, 330, 470), P(-590, 330, 470), 44, "great crossbar")   # about ten years, the crossbar
    tube(P(640, 330, gz), P(640, 330, 470), 40, "great crossbar"); tube(P(-590, 330, 470), P(-590, 330, gz), 40, "great crossbar")
    tube(P(-770, -270, gz + 60), P(-590, 330, gz + 40), 24, "great stays"); tube(P(-590, 300, gz), P(-625, 480, gz), 36, "great stays")
    w.part = "great saddle"
    for i in range(9):
        t = i / 8; c = P(-740 + 260 * t, 520 - 16 * math.sin(math.pi * t), gz); wd = 150 * (1 - t) ** 0.8 + 40
        w.plate(c, W.unit(U + 0.1 * S), S, (wd, 34, 34), subject)
    w.part = "great handlebars"
    for z in (-1, 1):
        run = [P(605 + 10 * math.sin(3 * t) - 130 * max(0, t - 0.5) * 2, 470 + 60 * math.sin(math.pi * 0.7 * t), gz + z * 250 * min(1, 1.6 * t)) for t in np.linspace(0, 1, 16)]
        run = [p for p in W.resample(run, 32) if ok(p)]
        for k, (x, y) in enumerate(zip(run, run[1:])):
            d = W.unit(y - x); r = 44 if k > len(run) - 6 else 26
            w.plate((x + y) / 2, T.round_about(d, 0.3), d, (r, r, np.linalg.norm(y - x) * 0.96), second if r == 44 else subject)
    w.part = "great bell"                                       # once
    c = P(585, 575, gz + 130)
    for i, e in enumerate(W.fibonacci(26)):
        e = P(*e)
        if e[1] > -0.2:
            w.plate(c + e * 52, e, T.round_about(e, i), (28, 13, 28), second)
    w.part = "great lamp"
    c = P(850, 330, gz)
    T.turned(w, c - S * 70, S, lambda v: (34 + 44 * v, 110 * v), 10, 4, second, thick=11)
    w.part = "boughs"
    for q in range(7):
        a = math.tau * (q + 0.35) / 7; o = P(math.cos(a), 0, math.sin(a)); sd = np.cross(U, o)
        run = [o * (430 + 440 * t) + U * (820 + 60 * math.sin(math.pi * t) - 330 * t * t) + sd * 130 * math.sin(2 * t + q) for t in np.linspace(0, 1, 18)]
        run = [p * min(1, 1060 / np.linalg.norm(p)) for p in run]
        run = [p for p in W.resample(run, 42) if ok(p) and clear(p, 290)]
        if len(run) < 4:
            continue
        w.part = "boughs"
        T.stem(w, run, lambda t: 78 - 48 * t, 8, 42, second, thick=12)
        w.part = "leaves"
        for k in range(2, len(run) - 1):
            for z in (-1, 1):
                h = W.unit(sd * z + o * 0.6 - U * (0.2 + 0.3 * math.sin(3 * k + q)))
                if ok(run[k] + h * 190) and clear(run[k] + h * 120, 280):
                    T.leaf(w, run[k] + h * 60, h, W.unit(U - h * (U @ h)), 130, 44, subject if (k + q) % 2 else second, fold=0.15, thick=22)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great bell", "great lamp", "great handlebars", "great saddle", "great crossbar", "great fork", "great stays", "great front wheel hub", "great back wheel hub", "great front wheel", "great back wheel")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(700, 260, 820).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(40, 100, 1104).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(640, 560, 700).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-330, -330, 1000).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Pennyfarthings", "membrane": "Nineintheair", "cytoplasm": ("Harvest", "streams"), "sky": "Highwheelers"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Squirrel", "Mass"), ("Owl", "Charge"), ("Siskin", "Time"), ("Ladybird", "Space"), ("Butterfly", "Space"), ("Wisp", "Charge"))]
HIVES = []
