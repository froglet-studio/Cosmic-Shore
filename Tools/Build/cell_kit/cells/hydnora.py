"""One hydnora, a mouth that has come up through the desert floor, three thick jaws joined at the tips with bristles down their edges, and the core inside.

It has no leaves, and no opinions.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "hydnora"
SEED = 3331
NAME = "Do Not Lean In"
DESCRIPTION = "The ground is perfectly flat. It is a desert, there is nothing on it, you can see for ten miles. And then there is a crack, and some of the ground lifts up, and it is a mouth. It is just a mouth. There is not anything behind it. It has three thick lips, and they are orange on the inside, and it has whiskers all down the edges, and they are not quite shut, they are joined at the top so that you have to go in sideways. And it smells of something that you would rather not say. And beetles go in. And after about two days they come out again, and they are all right, they have been fed, they have got pollen on them, and they never talk about it. It is a flower. It is as much a flower as a daffodil is. It has just not been told. Fly in between two lips, past the bristles, round the light, and out by the next gap along. You will be perfectly all right. It is only the way it was brought up."
ORIGIN = {
    "maker": "a dry pan, the root of somebody else, and no need whatever to be liked",
    "today": "a flora stands up out of the ground and is seen",
    "needs": "a flora that is nearly all below the floor, and opens a door in it",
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
    nv = 30
    def lobe(q, u, v, m=0.0):
        """Lobe q, u across from edge to edge, v up from the ground to where the three tips are joined, m proud of the skin."""
        a0 = math.pi / 2 + math.tau * (q + 0.5) / 3
        gap = 0.10 + 0.62 * math.sin(math.pi * min(1, max(0, (v - 0.16) / 0.84))) ** 0.9 * (1 if v > 0.16 else 0)
        a = a0 + u * (math.pi / 3) * (1 - gap * 0.72)
        r = 700 * math.sin(math.pi * (0.20 + 0.76 * v)) ** 0.62 * (1 + 0.10 * (1 - u * u)) + m
        return P(r * math.cos(a), -760 + 1620 * v, r * math.sin(a))
    us, vs = np.linspace(-1, 1, 15), np.linspace(0, 0.985, nv + 1)
    for q in range(3):
        w.part = "great lips"
        fo = lambda u, v, q=q: lobe(q, u, v)
        T.sheet(w, fo, us, vs, second, thick=13, skip=lambda i, j, fo=fo: not ok(fo(mid(us, i), mid(vs, j))) or (i in (4, 9) and j % 7 in (3, 4) and 6 < j < 24))
        w.part = "great lining"                                 # orange, and rather too clean
        fi = lambda u, v, q=q: lobe(q, u * 0.9, v, -88)
        T.sheet(w, fi, np.linspace(-1, 1, 12), vs, subject, thick=12, skip=lambda i, j, fi=fi: not ok(fi(mid(np.linspace(-1, 1, 12), i), mid(vs, j))) or (i in (3, 7) and j % 7 in (3, 4)))
        for z in (-1, 1):
            w.part = "great edges"
            run = [lobe(q, z * 1.0, v, -30) for v in np.linspace(0.16, 0.97, 44)]
            run = [p for p in W.resample(run, 38) if ok(p)]
            w.rod(run, 40, 40, 36, subject)
            w.part = "great bristles"
            for k, v in enumerate(np.linspace(0.20, 0.92, 34)):
                p = lobe(q, z, v, -20)
                sd = W.unit(lobe(q, z, v) - lobe(q, z * 0.8, v))
                L = 150 + 40 * math.sin(3.1 * k)
                e = W.unit(sd * 0.9 + W.unit(p) * (0.45 if k % 2 else -0.05) + U * 0.10)
                if ok(p + e * 30) and ok(p + e * L):
                    w.plate(p + e * (30 + L / 2), W.unit(p), e, (13, 13, L - 14), leaf_)
    w.part = "great crust"                                      # what it came up through, in plates, tipped back
    for ring, (r, n, up) in enumerate(((600, 17, 0.9), (740, 21, 0.5), (880, 25, 0.22))):
        for i in range(n):
            a = math.tau * (i + 0.5 * (ring % 2)) / n + 0.06 * math.sin(5 * i)
            o = P(math.cos(a), 0, math.sin(a))
            s, g_ = r * math.cos(a), r * math.sin(a)
            p = P(s, max(land(s, g_), -880) + 60 + 70 * up, g_)
            nn = W.unit(U - o * up)
            if ok(p) and clear(p, 230):
                w.plate(p, nn, np.cross(nn, o), (150 - 14 * ring, 15, math.tau * r / n * 0.84), second if (i * 7 + ring) % 3 else subject)
                w.plate(p - nn * 36, nn, np.cross(nn, o), (120 - 14 * ring, 13, math.tau * r / n * 0.66), second)
    for q, (s, g_, k) in enumerate(((-820, 230, 0.21), (830, 260, 0.23), (-840, -300, 0.29), (820, -330, 0.26), (-420, -830, 0.3), (460, -820, 0.33), (0, -930, 0.24))):
        lo = land(s, g_); c = P(s, lo + 700 * k, g_)
        if not clear(c, 330) or np.linalg.norm(c) > 1060:
            continue
        for z in range(3):
            a0 = q + math.tau * z / 3
            o = P(math.cos(a0), 0, math.sin(a0)); sd = np.cross(U, o)
            uu, ww = np.linspace(-1, 1, 5), np.linspace(0, 1, 8)
            h = lambda u, v, c=c, o=o, sd=sd, k=k: c + (o * 640 * math.sin(math.pi * (0.2 + 0.76 * v)) ** 0.62 * (1 - 0.2 * u * u) + sd * u * 420 * (1 - 0.5 * math.sin(math.pi * v)) * math.sin(math.pi * (0.2 + 0.78 * v)) ** 0.7 + U * (-700 + 1500 * v)) * k
            w.part = "others"
            T.sheet(w, h, uu, ww, lambda i, j: subject if i in (0, 3) else second, thick=11, skip=lambda i, j, h=h: not ok(h(mid(uu, i), mid(ww, j))))
    w.part = "beetles"                                          # they never talk about it
    for i in range(15):
        a = 0.35 + 5.6 * i / 15; r = 470 + 30 * i
        s, g_ = r * math.sin(a), r * math.cos(a)
        p = P(s, max(land(s, g_), -880) + 190, g_)
        if ok(p) and clear(p, 260):
            e = W.unit(P(math.cos(a), 0, -math.sin(a)))
            w.plate(p, U, e, (44, 30, 62), leaf_)
            w.plate(p + e * 46, U, e, (28, 22, 24), leaf_)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great edges", "great bristles")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(20, 160, 1104).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(860, 200, 670).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-440, 900, 440).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-340, -420, 970).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Anglerfish", "membrane": "Caravan", "cytoplasm": ("Underarock", "layers"), "sky": "Upwelling"}
FLORA = [
    {"species": "Lithops", "element": "Charge", "count": 3, "cap": 5, "sites": W.WATER, "scale": 0.45},
    {"species": "Hoodia", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Beetle", "Time"), ("Beetle", "Space"), ("Wisp", "Charge"), ("Echidna", "Charge"), ("Wisp", "Space"))]
HIVES = []
