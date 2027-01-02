"""One ball of fat and seeds in a green net round the core, hung from a branch, with nine tits clinging to it any way up and a squirrel coming down from above by its back feet.

It says on the packet that squirrels do not like it.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "fatball"
SEED = 3659
NAME = "That Is for the Birds"
DESCRIPTION = "It said on the packet, for the birds. It has a picture of one. And I hung it on the thin end of the branch, on purpose, because he is quite heavy. And I went in, and I put the kettle on, and I looked. And he was there. He had got hold of the branch with his feet, only his feet, and the rest of him was all pointing down. And he had one hand on the net. And there were nine of them on the other side, upside down, going as fast as they could. And nobody was saying anything. So I banged on the window. And they all went. And he did not. He looked at me, the wrong way up. And he ate it at me. I have bought the sort with chilli on. He has asked if there is any more of that. Fly in where they have pecked it, round the light, out between the tits, and up past his chin."
ORIGIN = {
    "maker": "a hard frost, a kind person, and a packet with a picture on it",
    "today": "a flora puts out its seeds and hopes",
    "needs": "a flora that is hung out on a string, every seed in it from somewhere else, and gone by Thursday",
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
    R = 560; front = W.unit(G * 0.97 + U * 0.10)
    lump = lambda d: R + 16 * math.sin(6.1 * d[0] + 2.0) * math.sin(5.3 * d[1]) + 13 * math.sin(7.7 * d[2] + 1.0)
    def gone(d):                                                # where they have been at it
        return d @ front > 0.70 + 0.07 * math.sin(5 * math.atan2(d @ U, d @ S)) or d @ W.unit(-G * 0.6 - S * 0.7 + U * 0.3) > 0.84
    w.part = "great fat"
    for i, d in enumerate(W.fibonacci(1500)):
        d = np.asarray(d)
        if not gone(d) and ok(d * lump(d)):
            w.plate(d * lump(d), W.unit(d + 0.25 * T.round_about(d, 2.1 * i)), T.round_about(d, i), (44, 18, 44), second)
    w.part = "great seeds"                                      # every one from somewhere else
    for i, d in enumerate(W.fibonacci(170)):
        d = np.asarray(d); p = d * (lump(d) + 28)
        if not gone(d) and ok(p):
            w.plate(p, d, T.round_about(d, 1.9 * i), (28, 24, 52), subject if i % 2 else leaf_)
    knot = U * 720
    for z in (-1, 1):                                           # the net
        for q in range(13):
            w.part = "great net"; run = []
            for t in np.linspace(0.04, 0.97, 60):
                b = math.pi * t; a = math.tau * q / 13 + z * 1.9 * t; d = U * math.cos(b) + (S * math.cos(a) + G * math.sin(a)) * math.sin(b)
                run.append((d, d * ((R + 62 + z * 9) if t > 0.13 else (R + 62) + (0.13 - t) * 900)))
            for (d, x), (_, y) in zip(run, run[1:]):
                p = (x + y) / 2
                if ok(p) and d @ front < 0.80:
                    w.plate(p, W.unit(d), W.unit(y - x), (15, 13, np.linalg.norm(y - x) * 0.92), leaf_)
    w.part = "cord"
    w.rod([U * h for h in np.linspace(720, 925, 9)], 22, 22, 28, leaf_)
    w.part = "great branch"                                     # the thin end
    bough = lambda t: P(-560 + 1240 * t, 940 + 60 * math.sin(2.4 * t + 0.2) - 190 * t * t, -40 + 90 * math.sin(3 * t))
    run = [p for p in W.resample([bough(t) for t in np.linspace(0, 1, 50)], 36) if ok(p)]
    T.stem(w, run, lambda t: 27 + 25 * t, 8, 36, leaf_, thick=13, furrow=0.15)
    w.part = "twigs"
    for q in range(9):
        p0 = bough(0.05 + 0.105 * q); d = W.unit((-U * 0.2 if q % 2 else U * 0.7) + G * (0.8 if q % 3 else -0.8) - S * 0.5); run = [p0 + d * (40 + 150 * t) - U * 40 * t * t for t in np.linspace(0, 1, 7)]
        if all(ok(p) for p in run):
            w.rod(run, 13, 13, 30, leaf_)
            for m in range(4):                                  # buds, it is only January
                w.plate(run[2 + m] + U * 15, U, W.unit(d + U), (14, 14, 28), second)
    def solid(at, frame, size, n, plate, dom, tag, keep=lambda e: True):
        """An egg of small tiles. `frame` is across, back, nose."""
        w.part = tag; x, y, z = frame
        for i, e in enumerate(W.fibonacci(n)):
            e = np.asarray(e); o = W.unit(x * e[0] / size[0] + y * e[1] / size[1] + z * e[2] / size[2]); p = at + x * e[0] * size[0] + y * e[1] * size[1] + z * e[2] * size[2]
            if ok(p) and keep(e):
                w.plate(p, o, W.unit(z - o * (z @ o) + 0.01 * x), plate, dom(e) if callable(dom) else dom)
    def tit(d, turn, k):
        """Feet to the net, back to the world, and any way up."""
        d = W.unit(d); z = W.unit(T.round_about(d, turn)); x = np.cross(d, z); c = d * (R + 78 + 74 * k); hd = c + z * 88 * k + d * 26 * k
        solid(c, (x, d, z), (58 * k, 60 * k, 92 * k), 72, (27 * k, 12, 30 * k), lambda e: second if e[1] < -0.35 else subject, "great tits")
        solid(hd, (x, d, z), (50 * k, 48 * k, 50 * k), 44, (25 * k, 12, 25 * k), lambda e: second if abs(e[0]) > 0.5 and e[1] < 0.45 else subject, "great tits heads", keep=lambda e: e[2] > -0.6)
        w.part = "great tits eyes"
        for s in (-1, 1):
            p = hd + x * s * 48 * k + d * 20 * k + z * 24 * k
            w.plate(p + x * s * 9, W.unit(x * s + d * 0.4), z, (20 * k, 14, 20 * k), leaf_)
        w.part = "great tits bills"
        w.plate(hd + z * 66 * k - d * 8, d, W.unit(z - d * 0.5), (17 * k, 17 * k, 38 * k), leaf_)
        w.part = "great tits wings"
        for s in (-1, 1):
            for j in range(4):
                p = c + x * s * (58 + 5 * j) * k + d * (30 - 17 * j) * k - z * (34 + 7 * j) * k
                w.plate(p + x * s * 9 + d * 9, W.unit(x * s + d * 0.55), W.unit(-z + x * s * 0.05), (18 * k, 11, 118 * k), leaf_ if j == 1 else subject)
        w.part = "great tits tails"
        for j in (-1, 0, 1):
            p = c - z * (142 + 4 * abs(j)) * k + d * 24 * k + x * j * 17 * k
            if ok(p):
                w.plate(p, d, W.unit(-z + x * j * 0.16 + d * 0.15), (16 * k, 12, 118 * k), subject)
        w.part = "great tits feet"
        for s in (-1, 1):
            w.rod([d * (R + 74) + x * s * 24 * k + z * 14 * k, d * (R + 74 + 30 * k) + x * s * 24 * k], 10, 10, 16, leaf_)
    for i, (a, h, tn) in enumerate(((0.15, 0.05, 2.0), (0.80, 0.52, 0.4), (0.62, -0.50, 3.3), (2.42, -0.12, 5.2), (3.05, -0.52, 1.1), (3.65, 0.32, 4.0), (4.40, -0.10, 2.6), (5.30, 0.40, 0.8), (5.85, -0.42, 5.9))):
        tit((S * math.cos(a) + G * math.sin(a)) * math.sqrt(1 - h * h) + U * h, tn, 1.12)
    # and him
    f0 = bough(0.20)
    spine = [f0 + P(0, -20, 60), f0 + P(-8, -110, 105), P(-395, 690, 60), P(-470, 560, 95), P(-545, 455, 130)]
    sp = W.resample([np.array([np.interp(t, np.linspace(0, 1, 5), [q[k] for q in spine]) for k in range(3)]) for t in np.linspace(0, 1, 50)], 27)
    w.part = "great squirrel"
    T.stem(w, sp, lambda t: 40 + 46 * math.sin(math.pi * min(1, 0.12 + 0.80 * t)), 13, 27, lambda k, i: second if 4 < i < 8 else subject, thick=13)
    z = W.unit(P(-0.35, -0.62, 0.62)); y = W.unit(P(-0.75, 0.15, -0.2) - z * (P(-0.75, 0.15, -0.2) @ z)); x = np.cross(y, z); hd = sp[-1] + z * 84 + y * 34
    solid(hd, (x, y, z), (80, 78, 114), 130, (34, 14, 36), lambda e: second if e[1] < -0.45 else subject, "great squirrel head", keep=lambda e: e[2] > -0.75)
    for s in (-1, 1):
        w.part = "great squirrel eyes"
        w.plate(hd + x * s * 84 + y * 26 + z * 20, x * s, z, (40, 20, 40), leaf_)
        w.part = "great squirrel ears"
        for m in range(3):
            p = hd + x * s * (46 + 6 * m) + y * (88 + 28 * m) - z * (50 + 9 * m)
            w.plate(p, W.unit(z + 0.3 * x * s), y, (46 - 12 * m, 14, 29), subject)
        w.part = "great squirrel arms"                          # one hand on the net
        sh = sp[-3] + x * s * 58; e_ = W.unit(P(-0.62, 0.42, 0.52) if s < 0 else P(-0.40, 0.30, 0.86)) * (R + 92)
        run = W.resample([sh, (sh + e_) / 2 + W.unit(sh) * 42, e_], 28)
        for a, b in zip(run, run[1:]):
            if ok((a + b) / 2):
                w.plate((a + b) / 2, W.unit(a), W.unit(b - a), (30, 26, 27), subject)
        w.part = "great squirrel legs"                          # only his feet
        hp = sp[2] + x * s * 52; run = W.resample([hp, hp + P(0, 60, 40), f0 + P(s * 46, 44, 26)], 28)
        for a, b in zip(run, run[1:]):
            if ok((a + b) / 2):
                w.plate((a + b) / 2, G, W.unit(b - a), (34, 30, 27), subject)
    w.plate(hd + z * 122 + y * 6, z, x, (32, 16, 24), leaf_)
    w.part = "great squirrel tail"
    tl = lambda t: f0 + P(-40 - 250 * t - 60 * math.sin(3 * t), 10 + 60 * math.sin(3.0 * t) - 210 * t * t, -30 - 260 * t)
    pts = [tl(t) for t in np.linspace(0.05, 1, 22)]
    for m, (a, b) in enumerate(zip(pts, pts[1:])):
        d = W.unit(b - a); u, v = W.tangent_pair(d); wd = 40 + 62 * math.sin(math.pi * (m + 2) / 24)
        for q in range(9):
            o = u * math.cos(math.tau * q / 9) + v * math.sin(math.tau * q / 9); p = (a + b) / 2 + o * wd * 0.62
            if ok(p):
                w.plate(p, np.cross(o, d), W.unit(o + d * 0.9), (20, 12, wd * 0.72), subject)
    w.part = "crumbs"
    for i in range(70):
        a, r = i * W.GOLDEN, 330 * math.sqrt((i * 0.7549) % 1) + 340 * (i % 3 == 0); s, g_ = r * math.cos(a), 120 + r * math.sin(a); p = P(s, land(s, g_) + 30, g_)
        if ok(p):
            w.plate(p, W.unit(U + 0.4 * T.round_about(U, i)), T.round_about(U, 2 * i), (30, 24, 40), second if i % 3 else subject)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great squirrel eyes", "great squirrel ears", "great squirrel head", "great tits eyes", "great tits bills", "great tits heads", "great tits", "great squirrel", "great squirrel arms", "great squirrel legs", "great net")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(60, 100, 1102).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-760, 330, 740).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 900, 540).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-420, -330, 960).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Dandelionclock", "membrane": "Doorstomanual", "cytoplasm": ("Firwood", "even"), "sky": "Treehouses"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Siskin", "Charge"), ("Moth", "Space"), ("Wisp", "Time"), ("Beetle", "Mass"), ("Midge", "Space"))]
HIVES = []
