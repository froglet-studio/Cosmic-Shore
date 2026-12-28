"""A telephone box in a wood, a long way from the road it was put up beside.

The road was moved. Nobody told the box, or whoever was on the line.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "phonebox"
SEED = 1627
NAME = "Hold the Line"
DESCRIPTION = "The road was moved in 1961 and the box was not. The wood has filled in round it, and the core has got in out of the rain. The receiver is off the hook. The door has rusted shut, so go in through a window with nothing left in it, follow the flex round the core, and come out at any other. The ivy has the number."
ORIGIN = {
    "maker": "a post office, one of seventy thousand, all alike",
    "today": "a call in the open sea carries as far as anybody is listening",
    "needs": "a dead flora that keeps a living voice inside it, and lets it out to the first who asks",
}
U = W.unit(np.array([0.04, 0.99, 0.08]))
G = W.unit(np.array([0.74, 0.0, 0.67]) - U * (np.array([0.74, 0.0, 0.67]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 800.0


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
        w.plate(p, up, T.round_about(U, 1.3 * m), (62, 14, 66), turf)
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
                T.leaf(w, y + h * 12, h, W.unit(U + o * 0.4), 92, 62, leaves, fold=0.3, thick=12)


B, FOOT, HEAD_ = 482.0, -700.0, 470.0


def build(w):
    ivy, red, gold = W.TEAMS
    sides = [(G, S), (S, -G), (-G, -S), (-S, G)]                # which way each side faces, and which way is along it
    at = lambda o, x, y, v, r=B: o * r + x * y + U * v
    w.part = "posts"
    for o, x in sides:
        c = o * (B + 14) + x * (B + 14)
        w.rod([c + U * v for v in np.linspace(FOOT, HEAD_, 19)], 66, 66, 62, red, normal=o)
    def bar(a, b, wide, thick, dom, o):
        n = max(1, round(np.linalg.norm(b - a) / 66))
        for k in range(n):
            w.plate(a + (b - a) * (k + 0.5) / n, o, W.unit(b - a), (wide, thick, np.linalg.norm(b - a) / n * 0.95), dom)
    rows = np.linspace(FOOT + 130, HEAD_ - 30, 9)
    def face(put, o, x, seed, bare, hole):
        """One side: the frame, the glazing bars, and such glass as there is. `put(y, v)` places it."""
        for v in (FOOT + 40, FOOT + 100, HEAD_ - 4):
            bar(put(-B + 60, v), put(B - 60, v), 56, 34, red, o)
        for y in (-B + 82, B - 82):
            bar(put(y, FOOT + 130), put(y, HEAD_ - 30), 52, 30, red, o)
        for y in (-222, 222):
            bar(put(y, FOOT + 130), put(y, HEAD_ - 30), 24, 26, red, o)
        for i, v in enumerate(rows[1:-1]):
            for y0, y1 in ((-B + 110, -238), (-206, 206), (238, B - 110)):
                if y0 != -206 or i not in hole:
                    bar(put(y0, v), put(y1, v), 22, 26, red, o)
        for i in range(8):
            for j, (y, wd) in enumerate(((-300, 110), (0, 360), (300, 110))):
                q = (i * 5 + j * 3 + seed * 7) % 11
                if q >= bare or j == 1 and (i in hole or i - 1 in hole):
                    continue
                v = (rows[i] + rows[i + 1]) / 2
                if j == 1:                                      # what is left of a big pane is in the corners of it
                    for z in (-1, 1):
                        w.plate(put(z * 150, v + z * 22), o, W.unit(U + x * z * 0.4), (54, 10, 62), ivy)
                else:
                    w.plate(put(y, v), o, U, (wd * 0.7, 10, 84), ivy)
    w.part = "sides"
    for q, (o, x) in enumerate(sides):
        face(lambda y, v: at(o, x, y, v), o, x, q, 4, ((3, 4), (2, 3), (4,), (3, 4, 5))[q])
    w.part = "sill"
    for o, x in sides:
        bar(at(o, x, -B, FOOT - 24), at(o, x, B, FOOT - 24), 60, 120, gold, U)
    w.part = "signs"                                            # a lit board over each side, and a crown over that
    for o, x in sides:
        for v in (HEAD_ + 46, HEAD_ + 146):
            bar(at(o, x, -B + 30, v, B + 30), at(o, x, B - 30, v, B + 30), 30, 44, red, o)
        for k in range(9):
            w.plate(at(o, x, -336 + 84 * k, HEAD_ + 96, B + 24), o, U, (62, 56, 70), gold)
        for k in range(-2, 3):
            w.plate(at(o, x, 30 * k, HEAD_ + 226 - 5 * k * k, B - 10), o, W.unit(U + x * 0.16 * k), (20, 20, 62), gold)
        bar(at(o, x, -76, HEAD_ + 186, B - 6), at(o, x, 76, HEAD_ + 186, B - 6), 18, 26, gold, o)
    w.part = "roof"                                             # four shallow curves that meet in a saucer dome
    def dome(p, q):
        r = 1 - max(abs(p), abs(q)) ** 2.4
        return S * p * (B + 30) + G * q * (B + 30) + U * (HEAD_ + 176 + 190 * r * (0.72 + 0.28 * (1 - p * p) * (1 - q * q)))
    e = np.linspace(-1, 1, 15)
    T.sheet(w, dome, e, e, lambda i, j: ivy if (math.sin(0.9 * i) + math.cos(0.8 * j + 0.4 * i)) > 0.75 else red, thick=16, skip=lambda i, j: i in (9, 10) and j in (4, 5))
    # the telephone on the back wall, and the receiver, which nobody put back
    w.part = "telephone"
    o, x = -G, -S
    for i in range(4):
        for j in range(5):
            w.plate(at(o, x, -130 + 87 * i, -120 + 80 * j, B - 24), o, U, (80, 60, 74), gold)
    c = at(o, x, 0, 90, B + 24)
    w.ring(c, o, 74, 22, 40, 14, gold)
    end = P(250, -430, 560)
    pts = [at(o, x, 130, 40, B - 40), P(-420, -160, -260), P(-470, -330, 60), P(-250, -420, 330), P(60, -330, 480), end + U * 110]
    line = []
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
        line += [0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3) for t in np.linspace(0, 1, 9)[:-1]]
    line = [p if np.linalg.norm(p) > 452 else W.unit(p) * 452 for p in line + [pts[-1]]]
    w.part = "flex"
    for k, p in enumerate(W.resample(line, 22)):
        w.plate(p + T.round_about(U, 1.2 * k) * 13, T.round_about(U, 1.2 * k), W.unit(T.round_about(U, 1.2 * k + 1.57) + U * 0.3), (17, 14, 30), gold)
    w.part = "receiver"
    h = W.unit(S * 0.35 + U * 0.94)
    y = W.unit(np.cross(h, G))
    for k in range(9):
        t = (k - 4) / 4
        w.plate(end + h * 118 * t + y * 34 * (1 - t * t), G, W.unit(h - y * 0.5 * t), (38, 40, 29), gold)
    for z in (-1, 1):
        T.turned(w, end + h * 128 * z - y * 30, -y, lambda t: (30 + 26 * t, 50 * t), 9, 2, gold, thick=13)
    # the wood
    w.part = "ivy"
    for q in range(7):
        o, x = sides[(q * 3 + 1) % 4]
        y0 = (-1) ** q * (B - 30 - 70 * (q % 3))
        path = [at(o, x, y0 + 60 * math.sin(4 * t + q), FOOT + 1150 * t * (0.65 + 0.05 * q), B + 62) for t in np.linspace(0, 1, 18)]
        w.rod(path, 16, 15, 58, ivy)
        for k, p in enumerate(path):
            for z in (-1, 1):
                h = W.unit(x * z + U * 0.5 * math.sin(k + q) - U * 0.2)
                T.leaf(w, p + o * 24 + h * 16, h, W.unit(o + U * 0.3), 80, 66, ivy, fold=0.25, thick=11)
    w.part = "ground"
    floor(w, ivy, 460, 0.3)
    w.part = "ferns"
    for k in range(17):
        a = 2.4 * k
        r = 790 + 130 * abs(math.sin(k))
        s, g = r * math.cos(a), r * math.sin(a)
        if clear(P(s, -640, g), 240):
            fern(w, P(s, land(s, g) + 12, g), W.unit(U - P(s, 0, g) / 2600), k, 190, ivy)
    w.part = "bramble"
    for q in range(11):
        a0 = math.tau * q / 11
        f = lambda t: P(math.cos(a0 + 0.7 * t), 0, math.sin(a0 + 0.7 * t)) * (830 + 70 * math.sin(math.pi * t)) + U * (-770 + (230 + 90 * math.sin(2 * q)) * math.sin(math.pi * t))
        path = [p for p in (f(t) for t in np.linspace(0, 1, 15)) if np.linalg.norm(p) < 1130 and clear(p, 260)]
        if len(path) > 4:
            w.rod(path, 24, 22, 50, red)
            for k, p in enumerate(path[1:]):
                o = T.round_about(W.unit(p), 2.4 * k)
                w.plate(p + o * 30, np.cross(o, W.unit(p)), o, (13, 12, 44), gold)
    w.part = "trees"
    for k, (a, H) in enumerate(((3.3, 1150), (4.1, 1250), (4.9, 1200))):
        s, g = 960 * math.cos(a), 960 * math.sin(a)
        tree(w, P(s, land(s, g), g), H, 46, gold, ivy, k, low=0.45, n=20, L=210)
    for d in T.spread(14, 271, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(330, 90, 1080).tolist(), "target": P(-20, -60, 0).tolist(), "fov": 112},
    "flex": {"pos": P(-420, -430, 930).tolist(), "target": P(0, -90, 0).tolist(), "fov": 108},
    "ivy": {"pos": P(980, -190, -420).tolist(), "target": P(0, -40, 0).tolist(), "fov": 106},
    "roof": {"pos": P(-640, 830, 420).tolist(), "target": P(0, 40, 0).tolist(), "fov": 106},
}
PARTS = {"nucleus": "Sidecar", "membrane": "Exactchange", "cytoplasm": ("Key", "layers"), "sky": "Fourways"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("LeafInsect", "Time"), ("Hummingbird", "Mass"))]
HIVES = []
