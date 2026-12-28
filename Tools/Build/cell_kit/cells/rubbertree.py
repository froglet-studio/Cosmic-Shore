"""One rubber tree tapped before it got light, with the cut winding down round the trunk like the stripe on a barber pole and the core shining out of it, and the milk running along the cut to a cup.

It only wants a cupful.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "rubbertree"
SEED = 3671
NAME = "It Only Wants a Cupful"
DESCRIPTION = "He comes before it is light. He has got a lamp on his head, and a knife with a hook on it, and he does four hundred of them before breakfast. And he takes off a sliver, as thin as the peel of an apple, all the way down and round. He does not go too deep. He can feel it. If he goes too deep it does not get better. And it comes out white, and it runs along the line, and round, and down, and there is a little tin spout, and there is half a coconut on a wire. And he goes and does the next one. And by the time he has got round to the end, the first one has stopped. It has shut itself. It says, that is your lot. And he comes back the next day and does it a hair lower down. And that is your boots, and that is the ball, and that is the tyres on the aeroplane. Fly in through the cut, round the light, and follow it down to the cup. It has been going for thirty years. It is always just a cupful."
ORIGIN = {
    "maker": "a hot wet hill, a man with a lamp on his head, and a very light touch",
    "today": "a flora keeps its milk in",
    "needs": "a flora that lets somebody have a little, every other day, because he is careful",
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
    pitch = 640; wide = 215
    rad = lambda a, y: 640 + 44 * math.sin(2 * a + 0.6) + 26 * math.sin(3 * a + 0.004 * y) + 130 * max(0, (-560 - y) / 300) ** 1.5
    at = lambda a, y, k=0.0: (S * math.cos(a) + G * math.sin(a)) * (rad(a, y) + k) + U * y
    off = lambda a, y: (y - pitch * a / math.tau + 250) % pitch   # how far above the cut
    na = 88; ys = np.arange(-860, 900, 38)
    w.part = "great bark"
    for y in ys:
        for i in range(na):
            a = math.tau * (i + 0.5 * ((y // 38) % 2)) / na; h = off(a, y); p = at(a, y)
            if h < wide or not ok(p):
                continue
            o = W.unit(S * math.cos(a) + G * math.sin(a))
            w.plate(p, o, U, (44, 12, 35), leaf_ if h < pitch - 150 or h > pitch else second)   # he has been here before
    ang = lambda t: math.tau * t
    for k, h, dm, sz, tag in ((26, -8, second, (54, 34), "great lip"),):
        pts = []
        for t in np.linspace(-1.6, 2.3, 420):
            y = pitch * t - 250 + h
            if -840 < y < 880:
                pts.append(at(ang(t), y, k))
        line(pts, 40, sz[0], sz[1], dm, tag)
    end = -1.08                                                 # and round, and down
    milk = [at(ang(t), pitch * t - 250 + 22, 34) for t in np.linspace(2.2, end + 0.02, 420) if -900 < pitch * t - 250 < 850]
    line(milk, 34, 46, 26, subject, "great milk")
    t0 = 0.27 - 0.0; a0 = ang(t0); y0 = pitch * t0 - 250          # a little tin spout, on the side you can see
    o = W.unit(S * math.cos(a0) + G * math.sin(a0)); s_ = np.cross(U, o); q = at(a0, y0 - 6, 40)
    w.part = "great spout"
    for m in range(4):
        for z in (-1, 1):
            w.plate(q + o * (22 + 34 * m) - U * 11 * m + s_ * z * 15, W.unit(U + s_ * z * -0.7), W.unit(o - 0.32 * U), (30, 11, 32), subject)
    c = q + o * 128 - U * 235
    w.part = "great drip"
    for m in range(4):
        p = q + o * 140 - U * (58 + 34 * m); w.plate(p, o, U, (18, 16, 25), subject)
    solid(c, (s_, U, o), (112, 118, 112), 190, (34, 15, 33), second, "great cup", keep=lambda e: e[1] < 0.12)
    solid(c - U * 4, (s_, U, o), (84, 20, 84), 60, (32, 16, 32), subject, "great cupful", keep=lambda e: e[1] > 0.2)
    ring = [c + U * 22 + (s_ * math.cos(b) + o * math.sin(b)) * 122 for b in np.linspace(0, math.tau, 40)]
    line(ring, 26, 16, 16, leaf_, "great wire")
    for i in range(12):                                         # four hundred of them
        a, r = i * W.GOLDEN + 0.5, 850 + 150 * ((i * 0.7549) % 1); s, g_ = r * math.cos(a), r * math.sin(a); top = math.sqrt(max(0, 1090 ** 2 - r * r)); b0 = land(s, g_) + 24
        run = [P(s, y, g_) for y in np.arange(b0, top, 40)]
        if len(run) < 5 or not all(clear(p, 330) for p in run):
            continue
        w.part = "the others"
        T.stem(w, run, lambda t: 36, 7, 38, leaf_, thick=11)
        for m in range(11):
            b = 0.55 * m; w.plate(P(s + 47 * math.cos(b), b0 + 130 + 22 * m, g_ + 47 * math.sin(b)), P(math.cos(b), 0, math.sin(b)), W.unit(P(-math.sin(b), 0.75, math.cos(b))), (13, 10, 30), subject)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great cupful", "great cup", "great spout", "great drip", "great milk", "great wire", "great lip")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(160, 170, 1088).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-800, 260, 700).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(420, 900, 440).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(300, -420, 960).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Hesqueaks", "membrane": "Baobab", "cytoplasm": ("Waterside", "streams"), "sky": "Redwoods"}
FLORA = [
    {"species": "NestFern", "element": "Time", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Monstera", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Time"), ("Beetle", "Mass"), ("Flittermouse", "Space"), ("Wisp", "Charge"), ("Ladybird", "Charge"), ("Midge", "Time"))]
HIVES = []
