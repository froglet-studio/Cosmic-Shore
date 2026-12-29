"""A tree that is a whole band. The core is inside the big drum on its front, and it has got cymbals and a horn and a mouth organ on a bit of wire, and bells on its roots. It knows four tunes and they are all quite fast.

There is a hat on the ground with one button in it.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "onemanband"
SEED = 4793
NAME = "He Does Not Take Requests"
DESCRIPTION = "There were four of them, to begin with. There was an ash on the squeezebox, and a birch who sang, and they had a poster. And the birch met somebody. And the ash went in for furniture. So he does it all now. You bang that with your elbow. That one is a bit of string that goes round the back and down to his knee, and when he stamps it goes tish. He has got something for his nose to do. He does the slow one, and people think that is the end and they clap, and he does it again but fast. There is a badger who comes every night. There is a badger who has got his coat on. He has put a button in. Fly in through the front of the drum, round the light, and out between the strings, over the cymbals just after they have gone, not before, up past his face, and into the horn and round. He is taking a breath. Oh, he is doing the fast one."
ORIGIN = {
    "maker": "a tree that used to be in a band of four",
    "today": "a flora is inside the horn and has learned to brace itself",
    "needs": "a flora comes in on the third beat, and it should not",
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
    X = -S; at = lambda x, y, z=0: X * x + U * y + G * z; DR = 560
    for g_ in (-215, 215):                                      # the big drum
        for r, wd in ((DR + 26, 60),):
            rod_([at(math.cos(a) * r, math.sin(a) * r, g_) for a in np.linspace(0, math.tau, 93)], wd, 34, second, "great hoops", 42)
    for i in range(78):
        a = math.tau * i / 78
        for j in range(6):
            z = -150 + 60 * j; o = X * math.cos(a) + U * math.sin(a); w.part = "great shell"
            if (i // 3 + j) % 4 != 3:
                w.plate(o * DR + G * z, o, G, (math.tau * DR / 78 * 0.92, 9, 56), subject)
    for k in range(26):                                         # and its strings
        a0, a1 = math.tau * k / 26, math.tau * (k + 0.5) / 26
        for p, q in ((a0, a1), (a0 + math.tau / 26, a1)):
            rod_([at(math.cos(p + (q - p) * v) * (DR + 40), math.sin(p + (q - p) * v) * (DR + 40), -190 + 380 * v) for v in np.linspace(0, 1, 9)], 16, 14, leaf_, "great cords", 44)
    tr = [at(0, -900, -560), at(-10, -600, -600), at(0, -200, -640), at(10, 250, -600), at(0, 560, -460), at(0, 700, -300)]; w.part = "great trunk"; T.stem(w, W.resample(tr, 34), lambda s: 176 - 44 * s, 19, 34, second, thick=9)
    for k in range(7):                                          # bells on its roots
        a = math.tau * k / 7 + 0.4; o = X * math.cos(a) + G * math.sin(a); q = [tr[0] + U * 50 + o * 130, tr[0] - U * 4 + o * 230, tr[0] - U * 20 + o * 330, tr[0] + U * 6 + o * 430, tr[0] + U * 60 + o * 500]; q = [z for z in q if np.linalg.norm(z) < 1130]
        if len(q) < 3:
            continue
        rod_(q, 58, 46, second, "great roots", 42); c = q[-1] + U * 64
        solid(c, (X, G, U), (38, 38, 40), 18, (27, 12, 28), lambda e: subject, "great bells")
    HC = at(0, 740, -200); fo = W.unit(G + 0.16 * U); fx = W.unit(np.cross(U, fo)); fu = np.cross(fo, fx); fu = fu if fu @ U > 0 else -fu
    solid(HC, (fx, fu, fo), (168, 172, 150), 84, (50, 11, 52), lambda e: second, "great face")
    F = lambda x, y, z=0: HC + fx * x + fu * y + fo * (z + math.sqrt(max(1.0, 1 - (x / 168) ** 2 - (y / 172) ** 2)) * 150 + 14)
    for e in (-1, 1):                                           # eyes shut, it is the fast one
        rod_([F(e * (28 + 76 * v), 34 + 24 * math.sin(math.pi * v), 8) for v in np.linspace(0, 1, 7)], 23, 18, leaf_, "great eyes", 20); rod_([F(e * (22 + 90 * v), 90 + 26 * math.sin(math.pi * v), 8) for v in np.linspace(0, 1, 6)], 30, 24, subject, "great brows", 26)
        w.part = "great cheeks"; w.plate(F(e * 106, -34, 6), W.unit(fo + 0.7 * e * fx), fu, (52, 18, 46), subject)
        rod_([F(e * 128, -66, 40), HC + fx * e * 200 - fu * 100 + fo * 60, HC + fx * e * 170 - fu * 220 - fo * 20], 15, 15, subject, "great wire", 34)
    w.part = "great nose"; w.plate(F(0, 6, 30), fo, fu, (48, 56, 62), subject)
    for i in range(9):                                          # a mouth organ on a bit of wire
        for j in (-1, 0, 1):
            x = -112 + 28 * i; w.part = "great mouth organ"; w.plate(HC + fx * x + fu * (-84 + 23 * j) + fo * (186 - 0.0042 * x * x), fo, fu, (25, 40, 21), subject if j else leaf_)
    cc = at(0, 850, -330)                                       # leaves
    ls = [cc + X * q[0] * 330 + U * q[1] * 130 + G * q[2] * 190 for q in map(np.asarray, W.fibonacci(15))]
    for m, l in enumerate(ls):
        for i in range(44):
            d0 = np.asarray(W.fibonacci(44)[i]); d = W.unit(X * d0[0] + U * d0[1] + G * d0[2]); p = l + d * 108 * (1 + 0.12 * math.sin(3 * m))
            if d @ W.unit(l - cc) < -0.1 or np.linalg.norm(p) > 1140 or min(np.linalg.norm(p - z) for j, z in enumerate(ls) if j != m) < 104 or np.linalg.norm(p - HC) < 205 or ((p - HC) @ fo > 60 and (p - HC) @ fu < 170):
                continue
            y_ = W.unit(np.cross(d, G + 0.2 * U)); w.part = "great crown"; w.plate(p, d, W.unit(y_ + 0.5 * math.sin(i) * np.cross(d, y_)), (46, 16, 58), leaf_)
    aL = [at(-110, 480, -470), at(-380, 560, -420), at(-640, 500, -250), at(-760, 330, 0), at(-740, 200, 190), at(-660, 130, 330)]     # one arm for the drum
    aR = [at(110, 480, -470), at(400, 560, -430), at(680, 520, -300), at(720, 520, -60), at(580, 520, 150)]
    for a in (aL, aR):
        w.part = "great arms"; T.stem(w, W.resample(a, 28), lambda s: 66 - 26 * s, 10, 28, second, thick=8)
    st = aL[-1]; sd = W.unit(at(-330, -60, 420) - st); rod_([st - sd * 60 + sd * v for v in np.linspace(0, 340, 9)], 24, 24, second, "great stick", 38); solid(st + sd * 318, (X, U, G), (62, 62, 62), 34, (36, 14, 36), lambda e: leaf_, "great beater")
    hb = aR[-1]; hd = W.unit(0.72 * X + 0.42 * U + 0.55 * G)    # a horn
    g = W.unit(np.cross(hd, U)); h = np.cross(hd, g); rr = lambda v: 20 + 118 * v ** 3.0; w.part = "great horn"; T.sheet(w, lambda a, v: hb - hd * 120 + hd * 350 * v + (g * math.cos(a) + h * math.sin(a)) * rr(v), np.linspace(0, math.tau, 21), np.linspace(0, 1, 13), subject, thick=10)
    rod_([hb - hd * 130 - hd * 26 * math.cos(v) + h * 26 * math.sin(v) - hd * 26 for v in np.linspace(0, math.tau, 9)], 34, 30, leaf_, "great bulb", 24)
    for e in (-1, 1):                                           # cymbals, just after they have gone
        c = at(e * 58 - 300, 640, 170); n_ = W.unit(X * e + 0.10 * U); g = U - n_ * (U @ n_); g = W.unit(g); h = np.cross(n_, g); w.part = "great cymbals"; T.sheet(w, lambda a, v: c + (g * math.cos(a) + h * math.sin(a)) * (26 + 112 * v) + n_ * 26 * (1 - v) ** 2, np.linspace(0, math.tau, 25), np.linspace(0, 1, 5), subject, thick=11); rod_([c + n_ * 34, c + n_ * 70], 20, 20, leaf_, "great cymbal straps", 30)
    for k in range(7):                                          # tish
        a = math.tau * k / 7; o = U * math.cos(a) + G * math.sin(a); rod_([at(-300, 640, 170) + o * v for v in (176, 214, 252)], 13, 13, leaf_, "tish", 30)
    hp = at(330, -640, 600)                                     # a hat on the ground, with one button in it
    rod_([hp + (X * math.cos(a) + G * math.sin(a)) * 70 + U * 74 for a in np.linspace(0, math.tau, 19)], 60, 16, leaf_, "small hat", 32); w.part = "small hat"; T.stem(w, W.resample([hp + U * 60, hp + U * 20, hp - U * 20], 24), lambda s: 44 - 6 * s, 9, 24, leaf_, thick=11); w.part = "small button"; w.plate(hp + U * 112, U, X, (38, 14, 38), subject)
    bg = at(-40, -700, 640); bf = W.unit(-G + 0.1 * X); bs = np.cross(U, bf)        # a badger who has got his coat on
    solid(bg + U * 92, (bs, U, bf), (62, 88, 56), 44, (32, 13, 34), lambda e: leaf_, "badger coat"); solid(bg + U * 204 + bf * 16, (bs, U, bf), (42, 40, 60), 32, (24, 12, 26), lambda e: leaf_ if abs(e[0]) < 0.32 else second, "badger head")
    for e in (-1, 1):
        w.part = "badger ears"; w.plate(bg + U * 246 + bs * e * 34 - bf * 14, bf, U, (24, 13, 26), subject); rod_([bg + U * 22 + bs * e * 30, bg - U * 12 + bs * e * 32 + bf * 14], 26, 24, second, "badger feet", 26)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1130, d, W.BED)
    first(w, "great eyes", "great brows", "great mouth organ", "great nose", "great bells", "badger head")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, 60, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-620, 520, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 960, 520).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(560, -420, 860).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Marchingband", "membrane": "Orchestra", "cytoplasm": ("Marchpast", "even"), "sky": "Bigtop"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Lyrebird", "Time"), ("Cicada", "Space"), ("Badger", "Mass"), ("Firefly", "Charge"), ("Grasshopper", "Space"), ("Moth", "Time"))]
HIVES = []
