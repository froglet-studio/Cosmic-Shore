"""One great tree that fell in a river, and lay there for two hundred million years, and is stone now. It has cracked into seven drums, right round the core, as neat as if somebody had sawn it, and every one of them is full of crystals.

People take a bit home. They always send it back.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "stonewood"
SEED = 4861
NAME = "Sorry, I Have Put It Back"
DESCRIPTION = "It says on the sign. It says it quite big. But it was only a small one, and it was red, and there were such a lot of them. So it went in a pocket. And on the way home the car went. And then the washing machine, and then it was his knee, and then his brother-in-law came to stay. And one night he got up, and he found an envelope. There are thousands of these. Dear sir, please find enclosed. Dear trees, I am so sorry. They cannot put them back, because nobody knows where they go, so there is a heap, and the heap has got a name. The tree does not mind. It has been wood, and it has been mud, and there was a time when it was standing next to something with a neck. It has never been posted before. Fly in between the drums where it cracked, look at the ends of it, all the rings are there, you can count them, and round the light, and down over the letters, and out. Check your pockets."
ORIGIN = {
    "maker": "a river, some ash, and two hundred million years",
    "today": "a flora is trying to be a stone, and keeps being caught flowering",
    "needs": "a flora has written a letter, and only has to find a stamp",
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
    def rod_(pts, wd, th, dom, tag, st=30):
        w.part = tag; run = W.resample([np.asarray(p, float) for p in pts], st)
        for a, b in zip(run, run[1:]):
            m = (a + b) / 2
            if ok(m):
                t = W.unit(b - a); nm = W.unit(m - t * (m @ t)); w.plate(m, nm, t, (wd, th, np.linalg.norm(b - a) * 0.93), dom)
    def person(hip, up, f, Q, arms, legs, hat, mouth, body, skin, trous, tag, hatkind=0):
        """arms, legs: pairs of (across, up, along) from the hip, in the person's own frame, before Q."""
        up = W.unit(up); f = W.unit(f - up * (f @ up)); x = np.cross(up, f); at = lambda v: hip + (x * v[0] + up * v[1] + f * v[2]) * Q
        solid(at((0, 66, 0)), (x, up, f), (54 * Q, 86 * Q, 42 * Q), 44, (31 * Q, 26, 33 * Q), body, tag + " body")
        c = at((0, 198, 8)); solid(c, (x, up, f), (46 * Q, 50 * Q, 46 * Q), 44, (26 * Q, 15, 27 * Q), skin, tag + " head")
        w.part = tag + " hat"
        if hatkind == 0:
            solid(c + up * 14 * Q, (x, up, f), (57 * Q, 60 * Q, 57 * Q), 44, (33 * Q, 16, 33 * Q), hat, tag + " hat", keep=lambda e: e[1] > 0.32)
        else:
            for m in range(12):
                b = math.tau * m / 12; o = x * math.cos(b) + f * math.sin(b); w.part = tag + " hat"; w.plate(c + up * 40 * Q + o * 74 * Q, up, o, (34 * Q, 15, 50 * Q), hat); w.plate(c + up * 72 * Q + o * 42 * Q, o, up, (20 * Q, 15, 46 * Q), hat)
        w.part = tag + " face"
        for s in (-1, 1):
            w.plate(c + f * 54 * Q + x * s * 17 * Q + up * 6 * Q, f, up, (15 * Q, 14, 18 * Q), hat)
        w.plate(c + f * 54 * Q - up * 20 * Q, f, up, (24 * Q, 14, (24 if mouth else 9) * Q), hat)
        for s, (el, hd) in zip((-1, 1), arms):
            rod_([at((52 * s, 122, 0)), at(el), at(hd)], 27 * Q, 25 * Q, body, tag + " arms", 40); w.part = tag + " hands"; w.plate(at(hd) + W.unit(at(hd) - at(el)) * 22 * Q, f, up, (32 * Q, 30, 34 * Q), skin)
        for s, (kn, ft) in zip((-1, 1), legs):
            rod_([at((30 * s, -4, 0)), at(kn), at(ft)], 34 * Q, 31 * Q, trous, tag + " legs", 42); d = W.unit(at(ft) - at(kn)); w.part = tag + " boots"; w.plate(at(ft) + d * 16 + f * 22 * Q, d, f, (34 * Q, 30, 66 * Q), hat)
        return at
    def pine(b, n, x, H, Wd, k, dom, trunk):                    # one small pine, standing whichever way `n` is
        z = np.cross(n, x); w.part = "pine trunks"
        for i in range(2):
            w.plate(b + n * (H * 0.10 + H * 0.17 * i), x, n, (15, 15, H * 0.16), trunk)
        for i in range(3):
            c = b + n * H * (0.36 + 0.22 * i); q = Wd * (1 - 0.27 * i)
            for j in range(5):
                v = math.tau * (j + 0.5 * (i % 2)) / 5 + k; o = x * math.cos(v) + z * math.sin(v); w.part = "pines"; w.plate(c + o * q * 0.52, W.unit(n * 0.8 + o * 0.6), W.unit(o * 0.8 - n * 0.6), (math.tau * q / 5 * 0.62, 9, q * 0.86), dom)
        w.part = "pines"; w.plate(b + n * H * 0.97, x, n, (15, 15, H * 0.15), dom)
    def hut(b, n, x, L):                                        # and one cottage, with the lamp lit
        z = np.cross(n, x); w.part = "cottage"
        for s in (-1, 1):
            for i in range(2):
                w.plate(b + x * s * L * 0.42 + z * L * 0.36 * (i - 0.5) * 2 * 0.62 + n * L * 0.26, x, n, (L * 0.42, 11, L * 0.46), leaf_); w.plate(b + z * s * L * 0.46 + x * L * 0.40 * (i - 0.5) + n * L * 0.26, z, n, (L * 0.36, 11, L * 0.46), leaf_)
            w.part = "cottage roof"
            for i in range(3):
                w.plate(b + z * s * L * 0.30 + x * L * 0.36 * (i - 1) + n * L * 0.70, W.unit(z * s * 0.7 + n * 0.72), W.unit(n * 0.7 - z * s * 0.72), (L * 0.34, 12, L * 0.80), second)
            w.part = "cottage"
        w.part = "cottage roof"; w.plate(b + x * L * 0.3 + n * L * 1.10, x, n, (L * 0.16, L * 0.16, L * 0.4), second)
    X = -S; at = lambda x, y, z=0: X * x + U * y + G * z; ND = 7; CR = 760; TB = 205
    TL = 0.30; Y = W.unit(U * math.cos(TL) - G * math.sin(TL)); Z = W.unit(G * math.cos(TL) + U * math.sin(TL))
    for k in range(ND):
        a0 = math.tau * k / ND + 0.42; hw = 0.315; jt = Z * (46 * math.sin(2.4 * k)) ; tw = 0.10 * math.sin(3.1 * k); ca = X * math.cos(a0) + Y * math.sin(a0); ta = W.unit(-X * math.sin(a0) + Y * math.cos(a0) + Z * tw); c = ca * (CR + 26 * math.sin(1.7 * k)) + jt
        nn = W.unit(np.cross(ta, ca)); oo = np.cross(nn, ta); H = CR * hw            # a straight drum: along ta, round oo and nn
        R = lambda b: TB * (1 + 0.055 * math.sin(5 * b + k) + 0.03 * math.sin(11 * b))
        SK = lambda b, s, d=0.0: c + ta * (H * s) + (oo * math.cos(b) + nn * math.sin(b)) * (R(b) - d)
        fb = math.atan2(G @ nn, G @ oo); wedge = 0.62 if k % 2 == 0 else 0.0
        inw = lambda b: wedge and abs((b - fb + math.pi) % math.tau - math.pi) < wedge
        NB = 38; bb = np.linspace(0, math.tau, NB + 1); ss = np.linspace(-1, 1, 9)
        w.part = "stone bark"; T.sheet(w, lambda b, s: SK(b, s), bb, ss, second, lambda i, j: inw((bb[i] + bb[i + 1]) / 2) and 0 < j < 7, thick=11)
        for i in range(0, NB, 3):                               # ridges
            b = bb[i]
            if not inw(b):
                rod_([SK(b, s, -17 - 5 * math.sin(4 * s + i)) for s in np.linspace(-0.92, 0.92, 9)], 24, 17, second, "stone ridges", 52)
        if wedge:                                               # a piece has come off, and you can see in
            for m in range(9):
                b = fb + wedge * 1.05 * (m - 4) / 4.0; w.part = "stone grain"
                for j in range(8):
                    s = -0.78 + 0.22 * j + 0.03 * math.sin(m); w.plate(SK(b, s, 58 + 8 * math.cos(3 * m)), oo * math.cos(b) + nn * math.sin(b), ta, (27, 14, 44), subject if (m + j // 3) % 3 else leaf_)
        for e in (-1, 1):                                       # all the rings are there
            for q, r in enumerate((178, 146, 114, 82, 50)):
                n_ = max(6, int(math.tau * r / 36)); w.part = "stone rings"
                for i in range(n_):
                    b = math.tau * (i + 0.5 * (q % 2)) / n_; o = oo * math.cos(b) + nn * math.sin(b); w.plate(c + ta * e * (H + 10 + 10 * (q % 2)) + o * r * R(b) / TB, ta * e, o, (math.tau * r / n_ * 0.86, 15, 24), subject if q % 2 == 0 else leaf_)
            for i in range(5):                                  # crystals
                b = 1.257 * i + k; o = oo * math.cos(b) + nn * math.sin(b); d = W.unit(ta * e + 0.55 * o); p = c + ta * e * (H + 34) + o * 15; rod_([p, p + d * (34 + 9 * math.sin(3 * i))], 17, 17, leaf_, "crystals", 40)
    hp = at(30, -880, 470)                                      # and there is a heap
    for i in range(70):
        a = i * W.GOLDEN; v = (i * 0.7549) % 1; r = 210 * math.sqrt(v); p = hp + X * r * math.cos(a) + G * r * 0.7 * math.sin(a) + U * (110 * (1 - v) * (0.4 + 0.6 * ((i * 0.5698) % 1)))
        if np.linalg.norm(p) < 1130:
            z = 26 + 12 * math.sin(2.1 * i); w.part = "sorry heap"; w.plate(p, W.unit(U + 0.8 * math.sin(3 * i) * X + 0.5 * math.cos(2 * i) * G), W.unit(X + 0.9 * math.sin(i) * G), (z, z * 0.72, z * 1.2), (subject, leaf_, second)[i % 3])
    for i in range(34):                                         # dear trees
        a = i * W.GOLDEN; v = (i + 0.5) / 34; p = at((170 + 300 * v) * math.cos(a), -600 - 190 * math.sin(2.3 * i) - 160 * v, 560 + 210 * math.sin(a)); n_ = W.unit(G + 0.7 * math.sin(2 * i) * X + 0.7 * math.cos(1.6 * i) * U); y_ = W.unit(np.cross(n_, X + 0.4 * math.sin(i) * U)); x_ = np.cross(y_, n_)
        if not 440 < np.linalg.norm(p) < 1110 or np.linalg.norm(p - hp) < 170:
            continue
        w.part = "letters"; w.plate(p, n_, x_, (46, 11, 74), leaf_)
        for e in (-1, 1):
            rod_([p + n_ * 14 + x_ * e * 32 + y_ * 18, p + n_ * 14 - y_ * 5], 8, 9, subject, "letter flaps", 40)
    sg = at(-300, -760, 640); fs = W.unit(G + 0.3 * X); sx = W.unit(np.cross(U, fs))      # it says on the sign
    rod_([sg - U * 110, sg + U * 20], 26, 22, second, "small sign", 50)
    for j in range(3):
        w.part = "small sign"; w.plate(sg + U * (38 + 31 * j), fs, sx, (29, 14, 170), subject)
    for j in (0, 1, 2):
        for i in range(4 - j % 2):
            w.part = "sign writing"; w.plate(sg + U * (38 + 31 * j) + sx * (-54 + 36 * i) + fs * 15, fs, sx, (11, 12, 25), leaf_)
    for (x, y, z, sc) in ((-560, 190, 320, 1.0),):              # a lizard, on the warm side
        k = 3; a0 = math.tau * k / ND + 0.42; pts = []
        ca = X * math.cos(a0) + Y * math.sin(a0); c = ca * (CR + 26 * math.sin(1.7 * k)) + Z * 46 * math.sin(2.4 * k); q = c + ca * (TB + 32); tn = W.unit(-X * math.sin(a0) + Y * math.cos(a0))
        lz = [q + tn * (150 - 34 * i) + Z * 26 * math.sin(0.9 * i) for i in range(11)]
        for i in range(10):
            d = W.unit(lz[i + 1] - lz[i]); w.part = "lizard"; w.plate((lz[i] + lz[i + 1]) / 2, ca, d, ((34, 38, 52, 50, 48, 38, 28, 21, 16, 12)[i], 24, 32), subject)
        for i in (2, 4):
            for e in (-1, 1):
                rod_([lz[i] + Z * e * 28, lz[i] + Z * e * 62 + tn * 14, lz[i] + Z * e * 84 + tn * 38 - ca * 8], 14, 14, subject, "lizard legs", 28)
    for i in range(22):                                         # and one or two that are not stone yet
        k = i % ND; a0 = math.tau * k / ND + 0.42; ca = X * math.cos(a0) + Y * math.sin(a0); tn = W.unit(-X * math.sin(a0) + Y * math.cos(a0)); s = -0.7 + 1.4 * ((i * 0.7549) % 1); b = -0.9 + 1.8 * ((i * 0.5698) % 1); d = W.unit(ca * math.cos(b) + Z * math.sin(b)); p = ca * (CR + 26 * math.sin(1.7 * k)) + Z * 46 * math.sin(2.4 * k) + tn * CR * 0.315 * s + d * (TB + 12); h = 95 + 45 * math.sin(2 * i) ** 2
        if np.linalg.norm(p + d * h) > 1140 or k == 3:
            continue
        g = W.unit(np.cross(d, tn)); k_ = np.cross(d, g); rod_([p, p + d * 36], 17, 17, second, "pine trunks", 40)
        for t_ in range(3):
            r = (50 - 13 * t_) * h / 140; y = h * (0.26 + 0.24 * t_); w.part = "small pines"; T.sheet(w, lambda a, u: p + d * (y + u * h * 0.30) + (g * math.cos(a) + k_ * math.sin(a)) * r * (1 - 0.86 * u), np.linspace(0, math.tau, 9), np.linspace(0, 1, 3), leaf_, thick=11)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1130, d, W.BED)
    first(w, "crystals", "letters", "letter flaps", "small sign", "sign writing", "lizard", "lizard legs")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, -60, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-740, 260, 780).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 960, 520).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(420, -520, 860).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Hourglass", "membrane": "Strata", "cytoplasm": ("Ordovician", "even"), "sky": "Tyrants"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moloch", "Time"), ("FrilledLizard", "Space"), ("Jerboa", "Mass"), ("Scarab", "Charge"), ("Sidewinder", "Space"), ("Tarsier", "Time"))]
HIVES = []
