"""A great wooden horse on wheels, left at the edge of a wood with a very polite note.

Whatever it was built to get into has been a wood for three thousand years. The hatch is open. They got out.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "woodenhorse"
SEED = 1663
NAME = "No Obligation"
DESCRIPTION = "It was a present, and nobody asked for what. The city it was wheeled up to has gone, the army has gone home, and the core has moved into the belly, where there is room for forty with their knees up. Go up the ladder and in at the hatch, round the core past the ribs, and out where the planks have sprung. Then fly up the neck and look it in the eye."
ORIGIN = {
    "maker": "an army, in three days, out of its own ships",
    "today": "what a thing carries inside it is hidden until it is broken open",
    "needs": "a dead flora that looks like a creature, with room in it for creatures that look like nothing at all",
}
U = W.unit(np.array([0.03, 0.99, 0.07]))
G = W.unit(np.array([0.72, 0.0, 0.69]) - U * (np.array([0.72, 0.0, 0.69]) @ U))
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



def build(w):
    leaf_, rope, wood = W.TEAMS
    w.part = "belly"
    n, m = 26, 17
    def prof(t):
        a = math.pi * (0.10 + 0.80 * t)
        return 566 * math.sin(a) ** 0.42, -640 * math.cos(a) / math.cos(0.10 * math.pi)
    fx, fy = W.tangent_pair(S)
    def low(i):                                                 # how nearly a stave is on the underside
        a = math.tau * (i + 0.5) / n
        d = fx * math.cos(a) + fy * math.sin(a)
        return d @ U, d @ G
    def gone(i, j):
        u, g = low(i)
        if u < -0.86 and 6 <= j <= 10:                          # the hatch
            return True
        if g > 0.80 and 5 <= j <= 11 and (i + (j > 8)) % 2 == 0:  # sprung planks, on the side you come to
            return True
        return (i * 5 + j * 7) % 41 == 0
    T.turned(w, P(0, 0, 0), S, prof, n, m, wood, skip=gone, thick=13)
    w.part = "bands"
    for t in (0.07, 0.29, 0.71, 0.93):
        r, h = prof(t)
        k_ = round(math.tau * r / 62)
        for k in range(k_):
            o = T.round_about(S, math.tau * k / k_)
            w.plate(S * h + o * (r + 24), o, np.cross(S, o), (40, 20, math.tau * r / k_ * 0.94), rope)
    # legs, the cart, the wheels
    w.part = "legs"
    for s in (-400, 400):
        for z in (-1, 1):
            a, b = P(s, -330, z * 330), P(s * 1.10, -810, z * 350)
            T.stem(w, [a + (b - a) * t for t in np.linspace(0, 1, 8)], lambda t: 88 - 44 * min(1, 1.5 * t) + 26 * max(0, t - 0.86) * 6, 8, 62, wood, thick=14)
    w.part = "cart"
    for z in (-1, 1):
        w.rod([P(s, -846, z * 350) for s in np.linspace(-680, 680, 19)], 74, 44, 72, wood, normal=U)
    for s in np.linspace(-640, 640, 12):
        w.plate(P(s, -846, 0), U, G, (62, 26, 600), wood)
    w.part = "wheels"
    for s in (-500, 500):
        for z in (-1, 1):
            c = P(s, -850, z * 440)
            for k in range(20):
                o = T.round_about(G, math.tau * k / 20)
                if np.linalg.norm(c + o * 150) < 1165:
                    w.plate(c + o * 150, o, np.cross(G, o), (46, 30, 43), rope)
            for k in range(8):
                o = T.round_about(G, math.tau * k / 8)
                if np.linalg.norm(c + o * 110) < 1140:
                    w.plate(c + o * 82, G, o, (24, 24, 94), wood)
            T.turned(w, c + G * z * 10, G * z, lambda t: (34 - 12 * t, 50 * t), 7, 2, rope, thick=12)
    # the neck and the head, which somebody who knew horses was allowed to do
    w.part = "neck"
    bend = [P(450, 290, 0), P(560, 410, 0), P(640, 520, 0), P(685, 610, 0), P(690, 680, 0)]
    wide = [262, 226, 192, 166, 142]
    rows = []
    for t in np.linspace(0, 1, 13):
        x = t * 4
        i = min(3, int(x))
        rows.append((bend[i] + (bend[i + 1] - bend[i]) * (x - i), wide[i] + (wide[i + 1] - wide[i]) * (x - i)))
    def neck(u, a):
        i = min(11, int(u * 12))
        f = u * 12 - i
        c, r = rows[i][0] + (rows[i + 1][0] - rows[i][0]) * f, rows[i][1] + (rows[i + 1][1] - rows[i][1]) * f
        d = W.unit(rows[min(12, i + 1)][0] - rows[max(0, i - 1)][0])
        e = W.unit(np.cross(G, d))
        return c + e * r * 1.18 * math.cos(a) + G * r * 0.66 * math.sin(a)
    T.sheet(w, neck, np.linspace(0, 1, 11), np.linspace(0, math.tau, 17), wood, thick=13)
    w.part = "head"
    a, b = P(650, 705, 0), P(990, 370, 0)
    d = W.unit(b - a)
    e = W.unit(np.cross(G, d))
    if e @ U < 0:
        e = -e
    def face(u, v):
        r = 152 - 70 * u + 26 * math.exp(-((u - 0.92) / 0.10) ** 2) - 16 * math.exp(-((u - 0.55) / 0.2) ** 2)
        return a + (b - a) * u + e * r * math.cos(v) + G * r * 0.70 * math.sin(v)
    T.sheet(w, face, np.linspace(0, 1, 9), np.linspace(0, math.tau, 15), wood, thick=13)
    for z in (-1, 1):
        c = a + (b - a) * 0.24 + e * 34 + G * z * 100
        w.ring(c, G, 34, 18, 26, 9, rope)
        w.plate(c + G * z * 8, G, U, (28, 16, 28), leaf_)
        T.leaf(w, a + e * 104 + G * z * 44, W.unit(e + G * z * 0.35 - d * 0.3), G * z, 104, 62, wood, fold=0.4, thick=13)
        for t, q in ((0.86, 0), (0.30, 1)):                     # the bridle
            w.rod([a + (b - a) * t + e * (112 - 40 * q) * math.cos(v) * (0.92 if q else 0.86) + G * z * (88 if q else 72) * math.sin(v) for v in np.linspace(0.1, 3.0, 9)], 20, 15, 30, rope)
        w.rod([a + (b - a) * 0.84 + G * z * 78 + (P(330, 350, z * 350) - a - (b - a) * 0.84 - G * z * 78) * t - U * 190 * math.sin(math.pi * t) for t in np.linspace(0, 1, 14)], 17, 16, 46, rope)
    w.part = "mane"
    for k in range(16):
        c, r = rows[min(12, int(k * 0.8))]
        d_ = W.unit(rows[min(12, int(k * 0.8) + 1)][0] - rows[max(0, int(k * 0.8) - 1)][0])
        o = W.unit(np.cross(d_, G))
        o = o if o @ S < 0 else -o
        for q in range(4):
            w.plate(c + o * (r * 1.18 + 24 + 40 * q) - U * 9 * q * q + G * 14 * (-1) ** k, G, W.unit(o - U * 0.24 * q), (42 - 5 * q, 15, 39), rope)
    w.part = "tail"
    for q in range(9):
        o = T.round_about(S, math.tau * q / 9)
        w.rod([P(-640 - 210 * math.sin(1.5 * t), 120 - 720 * t * t, 0) + o * (26 + 66 * math.sin(math.pi * min(1, t * 1.02))) for t in np.linspace(0, 1, 10)], 24, 20, 78, rope)
    w.part = "ladder"                                           # let down through the hatch
    for z in (-1, 1):
        w.rod([P(40 * t + z * 74, -500 - 420 * t, 90 + 260 * t) for t in np.linspace(0, 1, 8)], 20, 18, 62, rope)
    for k in range(7):
        t = (k + 0.5) / 7
        w.plate(P(40 * t, -500 - 420 * t, 90 + 260 * t), G, S, (20, 16, 130), rope)
    w.part = "vines"
    for q in range(8):
        a0 = 0.5 + 0.8 * q
        r = lambda t: prof(min(1, max(0, 0.12 + 0.76 * t)))
        path = [S * r(t)[1] + T.round_about(S, a0 + 2.0 * t) * (r(t)[0] + 46) for t in np.linspace(0, 1, 20)]
        path = [p for p in path if p @ G < 330]
        w.rod(path, 15, 14, 60, leaf_)
        for k, p in enumerate(path):
            o = W.unit(p - S * (p @ S))
            for z in (-1, 1):
                T.leaf(w, p + o * 20, W.unit(np.cross(S, o) * z + S * 0.4), o, 84, 58, leaf_, fold=0.3, thick=12)
    w.part = "ground"
    floor(w, leaf_, 520, 0.2)
    w.part = "ferns"
    for k in range(18):
        a_ = 2.4 * k
        s, g = 790 * math.cos(a_), (700 + 200 * abs(math.sin(k))) * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1090 and clear(p, 260):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 160, leaf_)
    w.part = "trees"
    for k, (a_, H) in enumerate(((3.9, 1250), (4.6, 1300), (5.3, 1150))):
        s, g = 990 * math.cos(a_), 990 * math.sin(a_)
        tree(w, P(s, land(s, g), g), H, 48, rope, leaf_, k, low=0.4, n=22, L=210)
    for d in T.spread(14, 283, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(520, 100, 1010).tolist(), "target": P(400, 90, 0).tolist(), "fov": 114},
    "eye": {"pos": P(1010, 130, 520).tolist(), "target": P(330, 180, 0).tolist(), "fov": 108},
    "hatch": {"pos": P(-330, -640, 830).tolist(), "target": P(0, -200, 0).tolist(), "fov": 108},
    "tail": {"pos": P(-960, 420, 330).tolist(), "target": P(0, 0, 0).tolist(), "fov": 106},
}
PARTS = {"nucleus": "Carousel", "membrane": "Windingthemoon", "cytoplasm": ("Gallop", "layers"), "sky": "Merrygorounds"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Beetle", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Gecko", "Time"), ("Hummingbird", "Mass"))]
HIVES = []
