"""An old steamer that was left in a bay to be broken up, and nobody came, and a wood of mangroves has grown in it instead. The hull goes all the way round the core, and the trees stand up out of it higher than the funnel.

The crew are all trees.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "rustship"
SEED = 5231
NAME = "The Crew Are All Trees"
DESCRIPTION = "She was only here to be broken up. They towed her in on a Thursday, and they took off the bell and the good taps, and then the price of iron went down, and they said, leave it till it comes back up. That is fifty years. So she sat there. And something floated in at one of the holes, a seed, about as big as a cigar, and it stuck in the mud in the bottom where the coal was. And then there was another one. And now she has got more people on her than she ever did. There is a very tall one up at the front, always looking where they are going. There is one that leans out over the side as if it is going to be sick. And they have got it all shipshape, there is a heron on watch, and when there is a wind all of them move at once, and she creaks, and you would swear that she had let go of the bottom. There is a man who goes round her in a small boat on Sundays. He used to be the cook. Fly in over the rail, down in the hold with the light and the roots, under the branches, and out at one of the rust holes. Mind the anchor."
ORIGIN = {
    "maker": "a ship that is still waiting for the price of iron",
    "today": "a flora signed on for one trip in 1972",
    "needs": "a flora has asked who is supposed to be steering",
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
    X = -S; at = lambda x, y, z: X * x + U * y + G * z
    def hull(t, a):                                             # a ship, from the keel up to the rail
        k = -610 + 400 * abs(t) ** 4; top = 40 + (190 if t > 0 else 90) * t * t; b = 640 * max(0, 1 - abs(t) ** 2.7) ** 0.62
        return at(985 * t + (70 * a if t > 0 else -30 * a) * t * t, k + (top - k) * a ** 1.55, b * a ** 0.46)
    NT, NA = 44, 11
    for sd in (-1, 1):
        for i in range(NT):
            for j in range(NA):
                hole = (math.sin(i * 0.9 + sd * 2) + math.sin(j * 1.7 + i * 0.35) > 1.35) or (i * 7 + j * 11 + sd) % 23 == 0
                t, a = -1 + 2 * (i + 0.5) / NT, 0.03 + 0.97 * (j + 0.5) / NA
                q = [hull(t + dt / NT, a + da * 0.485 / NA) for dt, da in ((-1, 0), (1, 0), (0, -1), (0, 1))]; p = hull(t, a)
                q = [e - 2 * G * (e @ G) if sd < 0 else e for e in q]; p = p - 2 * G * (p @ G) if sd < 0 else p
                L, H = q[1] - q[0], q[3] - q[2]; n = np.cross(L, H)
                if hole or np.linalg.norm(n) < 1 or not 440 < np.linalg.norm(p) < 1104:
                    continue
                n = W.unit(n); n = n if n @ G * sd > 0 else -n
                w.part = "great hull" if j != 8 else "great stripe"; w.plate(p, n, W.unit(L), (np.linalg.norm(H) * 0.90, 13, np.linalg.norm(L) * 0.90), subject if j != 8 else second)
        rail = [hull(-1 + 2 * v, 1.0) for v in np.linspace(0.004, 0.996, 60)]; rail = [(e - 2 * G * (e @ G) if sd < 0 else e) + U * 46 for e in rail]; rod_(rail, 26, 20, second, "great rail", 48)
        for i in range(3, 58, 3):
            w.part = "great rail"; w.plate(rail[i] - U * 24, G, U, (11, 11, 34), second)
        for i in range(4, NT - 3, 5):                           # her ribs
            r = [hull(-1 + 2 * i / NT, a) * 0.93 for a in np.linspace(0.12, 0.95, 12)]; r = [e - 2 * G * (e @ G) if sd < 0 else e for e in r]; rod_(r, 24, 24, second, "great ribs", 44)
    def crewman(b, h, r, k, lean):                              # and everybody on board
        up = W.unit(U + lean); w.part = 'great trunks'; T.stem(w, [b, b + up * h * 0.5 + X * 14 * math.sin(k), b + up * h], lambda t: 25 - 9 * t, 6, 44, second, thick=13)
        for m in range(5):                                      # standing on their toes
            v = math.tau * m / 5 + k; d = X * math.cos(v) + G * math.sin(v); rod_([b + up * 88 + d * 14, b + up * 52 + d * 52, b - up * 30 + d * 74], 13, 13, second, "great roots", 36)
        for m, (dx, dy, dz, q) in enumerate(((0, 0, 0, 1.0), (0.8, -0.28, 0.3, 0.72), (-0.8, -0.2, -0.3, 0.76), (0.1, -0.3, 0.85, 0.66))):
            solid(b + up * (h + r * 0.4) + (X * dx + U * dy + G * dz) * r, (X, U, G), (r * q, r * q * 0.66, r * q), int(30 * q * q * (r / 100) ** 2) + 8, (47, 11, 47), leaf_, "great leaves")
    for i in range(15):
        v = math.tau * (i + 0.3) / 15; b = at(745 * math.cos(v), 20 + 26 * math.sin(2 * i), 500 * math.sin(v)); o = X * math.cos(v) + G * math.sin(v)
        crewman(b, (250, 350, 300, 400)[i % 4] * (0.62 if math.sin(v) > 0.5 else 1), (112, 128, 104)[i % 3] * (0.85 if math.sin(v) > 0.5 else 1), 1.3 * i, o * (0.10 + 0.13 * (i % 3 == 0)))
    c = at(-560, 330, -120)                                     # the funnel, which nobody has told
    for i in range(8):
        for m in range(10):
            v = math.tau * (m + 0.5 * (i % 2)) / 10; d = X * math.cos(v) + G * math.sin(v); w.part = "great funnel"; p = c + U * (44 * i - 40) - X * 6 * i + d * 78; w.plate(p, d, U, (45, 12, 40), second if i in (5, 6) else subject)
    ch = [hull(0.97, 0.86) + X * 30, at(985, -40, 60), at(960, -240, 90), at(900, -430, 90)]; run = W.resample(ch, 38)     # mind the anchor
    for i, (a, b) in enumerate(zip(run, run[1:])):
        w.part = "small anchor"; w.plate((a + b) / 2, G if i % 2 else X, W.unit(b - a), (25, 10, 33), second)
    an = ch[-1]; rod_([an, an - U * 110], 20, 20, second, "small anchor", 40); rod_([an + X * 88 - U * 40, an + X * 56 - U * 100, an - U * 122, an - X * 56 - U * 100, an - X * 88 - U * 40], 22, 20, second, "small anchor", 36)
    for i in range(150):                                        # the bay
        v = i * W.GOLDEN; R = 640 + 440 * ((i * 0.7549) % 1); p = at(R * math.cos(v), -360 + 9 * math.sin(3 * v), R * math.sin(v) * 0.98)
        if np.linalg.norm(p) < 1096 and not (abs(p @ G) < 560 * max(0, 1 - abs((p @ X) / 985) ** 2.7) ** 0.62 + 40 and abs(p @ X) < 985):
            w.part = "great water"; w.plate(p, U, X, (24, 9, 92), leaf_)
    m = at(-330, -330, 800); f = X                               # he used to be the cook
    for i in range(7):
        a = (i - 3) / 3; h = 46 * math.sqrt(1 - 0.86 * a * a)
        for e in (-1, 1):
            w.part = "small boat"; w.plate(m + f * a * 116 + G * e * h, W.unit(G * e + U * -0.3), f, (44, 11, 35), subject)
        w.plate(m + f * a * 116 - U * 20, U, f, (h * 1.5, 10, 35), subject)
    solid(m + U * 42, (X, U, G), (24, 40, 24), 20, (19, 12, 20), leaf_, "small cook"); solid(m + U * 104, (X, U, G), (23, 23, 23), 14, (17, 11, 17), second, "small cook"); solid(m + U * 142, (X, U, G), (26, 20, 26), 12, (20, 11, 18), leaf_, "small cook")
    for e in (-1, 1):
        rod_([m + U * 50 + G * e * 26, m + U * 16 + G * e * 96, m - U * 24 + G * e * 170], 13, 12, second, "small oars", 34)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "small anchor", "small boat", "small cook", "small oars", "great funnel", "great rail")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(160, 560, 860).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-620, 420, 740).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(140, 1030, 330).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-180, -260, 1060).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Paddlesteamer", "membrane": "Shipyard", "cytoplasm": ("Bolt", "even"), "sky": "Trench"}
FLORA = [
    {"species": "Mangrove", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "BeardLichen", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Heron", "Space"), ("Crab", "Mass"), ("Mudskipper", "Time"), ("Pelican", "Space"), ("Eel", "Charge"), ("Minnow", "Time"))]
HIVES = []
