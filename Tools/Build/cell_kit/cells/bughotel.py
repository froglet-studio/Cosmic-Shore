"""A bug hotel, a small wooden house with a pitched roof and every room stuffed with something different, canes, cones, drilled logs, straw and bricks, with the core in the best room in the middle.

There is a waiting list.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "bughotel"
SEED = 3761
NAME = "The Best Room Has Been Taken"
DESCRIPTION = "It is made out of what was left over from everything. It has got a proper roof on, that was the old gate. And there is a room with canes in, and they are all let, every one of them, you can see where they have put the mud up and gone to bed. And there is a room with cones in, that is lacewings, they are no trouble. There is a log with holes in, that is a man on his own, with a very small saw. And the straw is earwigs, and I know what you are thinking, but the mothers sit on the eggs all winter and lick them. And there are nineteen ladybirds in the corner of the roof, all in a heap, and they came separately. And nobody has ever complained about the noise. And every spring it all goes quiet, and I think, oh, that is it then, they did not like it. And then one of the little mud doors falls out. Fly in at the front, round the light in the best room, up behind the cones, and out under the eaves. Wipe your feet. All of them."
ORIGIN = {
    "maker": "what was left over, a Saturday, and somebody who had read a leaflet",
    "today": "a flora has whoever turns up",
    "needs": "a flora in the shape of a house, taken to bits and put back for people with six legs",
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
    X0, Y0, Y1, F, B_ = 640, -590, 430, 520, -470; roof = lambda x: Y1 + (1 - abs(x) / 760) * 470
    def beam(a, b, wd, th, dom, tag, nm):
        w.part = tag; a, b = np.asarray(a, float), np.asarray(b, float); n = max(1, int(round(np.linalg.norm(b - a) / 42)))
        for i in range(n):
            p = a + (b - a) * (i + 0.5) / n
            if np.linalg.norm(p) > 452 and np.linalg.norm(p) < 1100:
                w.plate(p, nm, W.unit(b - a), (wd, th, np.linalg.norm(b - a) / n * 0.94), dom)
    for z in (-1, 1):                                           # the frame, front and back
        for g_ in (F, B_):
            beam(P(z * X0, Y0, g_), P(z * X0, Y1, g_), 52, 9, leaf_, "great frame", G)
            for q in (-1, 1):
                beam(P(0, roof(0) + 10 - 30 * (q > 0), g_), P(z * 745, roof(745) - 6 - 30 * (q > 0), g_), 40, 8, leaf_, "great frame", G)
    for y in (Y0, Y1):
        for g_ in (F, B_):
            beam(P(-X0, y, g_), P(X0, y, g_), 48, 9, leaf_, "great frame", G)
    w.part = "great roof"                                       # that was the old gate
    for z in (-1, 1):
        d = W.unit(P(760 * z, -470, 0)); nm = W.unit(P(470 * z, 760, 0))
        for i in range(9):
            for g_ in np.arange(B_ - 60, F + 90, 66):
                p = P(0, roof(0) + 34, 0) + d * (48 + 97 * i) + G * g_ + nm * (12 if i % 2 else 0)
                if ok(p) and np.linalg.norm(p) < 1100:
                    w.plate(p, nm, G, (92, 12, 62), subject if (i + int(g_ // 66)) % 7 else second)
    w.part = "great back"
    for x in np.arange(-X0 + 40, X0, 80):
        for y in np.arange(Y0 + 40, Y1 + 360, 78):
            if y < roof(x) - 60:
                w.plate(P(x, y, B_ - 30), G, U, (74, 3, 73), leaf_)
    cols, rws = (-X0, -300, 300, X0), (Y0, -330, 250, Y1); w.part = "great shelves"
    for x in (-430, 430):
        beam(P(x, Y0, F - 10), P(x, Y1, F - 10), 30, 34, second, "great shelves", G)
    for y in (-420, 300):
        for q in (-1, 1):
            beam(P(q * X0, y, F - 10), P(q * (430 if abs(y) < 0 else 0), y, F - 10), 30, 34, second, "great shelves", G)
    def tubes(x0, x1, y0, y1, r, tag, let, sq=False):
        """Canes, end on. The ones with mud in are let."""
        k = 0; st = r * 2.15
        for j, y in enumerate(np.arange(y0 + r + 6, y1 - r, st * 0.9)):
            for x in np.arange(x0 + r + 6 + (st / 2 if j % 2 else 0), x1 - r, st):
                k += 1; g_ = F - 26 + 26 * math.sin(2.7 * k); w.part = tag
                for i in range(6):
                    b = math.tau * i / 6; o = P(math.cos(b), math.sin(b), 0)
                    w.plate(P(x, y, g_) + o * r * 0.86, o, G, (r * 0.86, 26, 66), subject)
                if let(k):
                    w.part = tag + " mud"; w.plate(P(x, y, g_ + 26), G, U, (r * 1.05, 10, r * 1.05), second)
    tubes(-622, -446, -400, 282, 27, "great canes", lambda k: k % 3)
    def cone(c, r, k):
        for j in range(6):
            y = -r + 2 * r * (j + 0.4) / 6; q = r * math.sin(math.pi * (j + 0.8) / 7); m = max(4, int(math.tau * q / 30))
            for i in range(m):
                b = math.tau * (i + 0.5 * (j % 2)) / m; o = P(math.cos(b), 0, math.sin(b)); w.plate(c + U * y + o * q * 0.86, W.unit(o * 0.55 + U * 0.85), W.unit(o - 0.5 * U), (27, 28, 34), second if k % 2 else subject)
    w.part = "great cones"
    for j in range(5):
        for i in range(2):
            cone(P(490 + 92 * i, -350 + 138 * j + 40 * (i % 2) , F - 40), 58, i + j)
    for q, (x, y, r) in enumerate(((-540, -508, 74), (-372, -506, 76), (-204, -508, 74))):   # a man on his own, with a very small saw
        w.part = "great logs"
        for i in range(12):
            b = math.tau * i / 12; o = P(math.cos(b), math.sin(b), 0)
            for g_ in (F - 60, F - 5):
                w.plate(P(x, y, g_) + o * r, o, G, (math.tau * r / 12 * 0.9, 8, 50), leaf_)
        for i, (a_, b_) in enumerate(((0, 0), (34, 14), (-32, 20), (10, -38), (-18, -30), (4, 42), (40, -24))):
            w.part = "great holes"
            for m in range(5):
                v = math.tau * m / 5; w.plate(P(x + a_ + 12 * math.cos(v), y + b_ + 12 * math.sin(v), F + 8), W.unit(P(math.cos(v), math.sin(v), 0)), G, (12, 7, 34), second if i != 1 else subject)
    w.part = "great straw"                                      # and lick them
    for i in range(120):
        x = -90 + 330 * ((i * 0.7549) % 1); y = -572 + 126 * ((i * 0.5698) % 1); w.plate(P(x, y, F - 30 + 34 * math.sin(1.9 * i)), G, W.unit(P(math.cos(0.5 * math.sin(3 * i)), 0.4 * math.sin(3 * i), 0.5 * math.sin(5 * i))), (17, 17, 92), subject)
    for j in range(2):                                          # bricks
        for i in range(4):
            c = P(292 + 92 * i, -550 + 74 * j, F - 20); w.part = "great bricks"
            for z in (-1, 1):
                w.plate(c + U * z * 25, U, S, (76, 13, 80), second); w.plate(c + S * z * 36, S, U, (76, 13, 36), second)
            w.plate(c, S, U, (76, 11, 34), second)
    w.part = "great twigs"                                      # over the best room, under the eaves
    for i in range(150):
        x = -640 + 1280 * ((i * 0.7549) % 1); y = Y1 + 40 + (roof(x) - Y1 - 90) * ((i * 0.5698) % 1)
        if roof(x) - Y1 > 130:
            w.plate(P(x, y, F - 40 + 34 * math.sin(2.3 * i)), W.unit(P(math.sin(i), math.cos(i), 0)), W.unit(G + 0.25 * T.round_about(G, i)), (17, 8, 104), leaf_ if i % 3 else second)
    tubes(-410, -130, 312, 412, 23, "great reeds", lambda k: k % 4 == 1); tubes(130, 410, 312, 412, 23, "great reeds", lambda k: k % 4 == 1)
    def bug(c, n_, f, k):                                       # nineteen, and they came separately
        n_ = W.unit(n_); f = W.unit(f - n_ * (f @ n_)); x = np.cross(n_, f)
        solid(c + n_ * 12 * k, (x, n_, f), (30 * k, 24 * k, 34 * k), 30, (21 * k, 13, 21 * k), lambda e: leaf_ if abs(e[0]) < 0.12 or e[2] > 0.72 else subject, "great ladybirds", keep=lambda e: e[1] > -0.3)
    for i in range(19):
        a = i * W.GOLDEN; r = 34 * math.sqrt(i + 0.4); bug(P(r * math.cos(a), 615 + r * 0.72 * math.sin(a), F + 42), G, T.round_about(G, i), 0.92)
    bug(P(-250, 300, F + 40), G, S, 1.3); bug(P(-520, -60, F + 60), G, U, 1.3); bug(P(330, -400, F + 40), G, -S, 1.2)
    w.part = "great step"
    beam(P(-330, Y0 - 34, F + 70), P(330, Y0 - 34, F + 70), 120, 4, leaf_, "great step", U)
    w.part = "great post"
    for z in (-1, 1):
        for g_ in (F, B_):
            beam(P(z * 540, land(z * 540, g_) + 16, g_), P(z * 540, Y0 - 20, g_), 56, 10, leaf_, "great post", G)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great ladybirds", "great canes mud", "great holes", "great bricks", "great cones", "great canes", "great logs")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(0, 120, 1100).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-640, 300, 850).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(420, 560, 840).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(280, -330, 1015).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Itsaiddonotopen", "membrane": "Goodevening", "cytoplasm": ("Toadwood", "streams"), "sky": "Allpoints"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Bee", "Time"), ("Ladybird", "Charge"), ("Beetle", "Mass"), ("Moth", "Space"), ("Midge", "Time"), ("Wisp", "Charge"))]
HIVES = []
