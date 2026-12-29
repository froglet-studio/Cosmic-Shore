"""One water hyacinth afloat with the core in the middle of it, round leaves up on stalks blown like balloons, a spike of eyed flowers on top, and a yard of black feathers hanging down in the wet.

On Monday there was one.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "waterhyacinth"
SEED = 3041
NAME = "There Was Only One on Monday"
DESCRIPTION = "Somebody brought it home from abroad because it was pretty. And it is pretty. It has got a flower like a peacock, and it floats, each of its stalks has a little balloon in it, and she put it in the pond, just the one. And on the Friday there were two, which was nice. She gave one to a friend. And now it is August, and you cannot see the pond, and you cannot see the friend's pond, and there is a man from the council standing on the bank looking at a lake with a clipboard, and there is no lake. There is a lawn. And a boat in the middle of it, stuck. Fly over the leaves, between the balloons, round the core, and down through the roots, where it is dark and the fish have moved in."
ORIGIN = {
    "maker": "a pretty flower, a suitcase, and one warm pond",
    "today": "a flora sows a neighbour when its own prisms are done",
    "needs": "a flora that floats, doubles itself in a week along its runners, and shades out all that grows below",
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


def pad(w, c, n, h, R, dom, vein, big):
    """A round leaf, a shallow dish, with its veins running round with the edge."""
    s = np.cross(n, h)
    if not big:
        T.leaf(w, c - h * R, h, n, 2 * R, 1.9 * R, dom, fold=0.10, thick=11)
        return
    A, V = np.linspace(0, math.tau, 25), np.linspace(0.14, 1, 7)
    f = lambda a, v: c + (h * math.cos(a) * 1.06 + s * math.sin(a)) * R * v + n * (0.24 * R * v * v + 6 * math.sin(3 * a) * v)
    T.sheet(w, f, A, V, lambda i, j: vein if i % 6 == 0 or j == 4 else dom, thick=13,
            skip=lambda i, j: not 446 < np.linalg.norm(f((A[i] + A[i + 1]) / 2, (V[j] + V[j + 1]) / 2)) < 1104)


def raft(w, c, k, n, leaves, balloon, flower, big=True, spin=0.0):
    """One plant: balloons round the middle, a leaf on each, and roots."""
    x = T.round_about(n, spin); y = np.cross(n, x)
    m = 9 if big else 5
    part = w.part
    for q in range(m):
        a = math.tau * q / m + (0.12 if q % 2 else 0)
        o = x * math.cos(a) + y * math.sin(a)
        p = c + (o * (610 if big else 190) - n * (270 if big else 20)) * k
        h = W.unit(n * (0.95 if q % 2 else 0.72) + o * 0.42)
        L = (430 if big else 330) * k
        w.part = part + " balloons"
        if big:
            if clear(p, 260):
                T.turned(w, p, h, lambda v: (118 * math.sin(math.pi * (0.06 + 0.88 * v)) ** 0.8, L * v), 12, 11, balloon, thick=13,
                         skip=lambda i, j: i % 4 == 1 and 2 < j < 9)
        else:
            w.rod([p, p + h * L * 0.5, p + h * L], 34, 30, L * 0.48, balloon)
        e = p + h * L
        t_ = e + (h * 0.5 + n * 0.6) * (110 if big else 90) * k
        w.part = part + " stalks"
        w.rod([e + h * 6, t_], 24 if big else 12, 22 if big else 11, max(40, 90 * k), leaves)
        w.part = part + " leaves"
        l_ = W.unit(o * 0.62 + n * 0.62) if big else W.unit(o * 0.85 + n * 0.35)
        n_ = W.unit(n - l_ * (n @ l_) - 0.25 * o)
        n_ = W.unit(n_ - l_ * (n_ @ l_))
        R = (196 if big else 200) * k
        cc = t_ + l_ * R * 0.9
        while big and np.linalg.norm(cc) + R > 1098:
            R *= 0.93
            cc = t_ + l_ * R * 0.9
        if not big or clear(cc, 250):
            pad(w, cc, n_, l_, R, leaves, balloon, big)
    w.part = part


def build(w):
    leaf_, balloon, flower = W.TEAMS
    n = W.unit(U * 0.84 + G * 0.53 - S * 0.10)
    w.part = "great"
    raft(w, U * 0, 1.0, n, leaf_, balloon, flower, spin=0.35)
    w.part = "spike"                                            # flowers all the way up, each with an eye on its top petal
    T.stem(w, [n * r for r in np.linspace(470, 1000, 17)], lambda t: 30 - 12 * t, 7, 32, leaf_, thick=12)
    for i in range(15):
        t = i / 14
        o = T.round_about(n, i * W.GOLDEN)
        c = n * (560 + 420 * t) + o * (165 - 70 * t)
        d = W.unit(o + 0.5 * n)
        x = W.unit(n - d * (n @ d)); y = np.cross(d, x)
        if not clear(c, 230):
            continue
        w.part = "flowers"
        for q in range(6):
            a = math.tau * q / 6
            h = W.unit(x * math.cos(a) + y * math.sin(a) + 0.35 * d)
            L = (196 if q == 0 else 160) * (1 - 0.35 * t)
            if np.linalg.norm(c + h * (L + 14)) < 1102:
                T.leaf(w, c + h * 14, h, W.unit(d - h * (d @ h)), L, L * 0.62, flower, fold=0.12, thick=12)
                if q == 0:
                    w.part = "eyes"
                    w.plate(c + h * (14 + L * 0.55) + W.unit(d - h * (d @ h)) * 17, W.unit(d - h * (d @ h)), h, (L * 0.2, 12, L * 0.34), balloon)
                    w.part = "flowers"
    w.part = "roots"                                            # black feathers
    for i in range(58):
        a = i * W.GOLDEN
        r = 60 + 560 * math.sqrt((i + 0.5) / 58)
        o = T.round_about(n, a)
        top = o * r - n * (max(470, math.sqrt(max(0, 500 ** 2 - r * r)) + 20) if r < 480 else 380)
        L = 520 - 0.35 * r + 60 * math.sin(2.1 * i)
        pts = [top - n * L * t + T.round_about(n, a + 1.3) * 40 * math.sin(3.0 * t + i) * t for t in np.linspace(0, 1, 9)]
        pts = [p for p in pts if 460 < np.linalg.norm(p) < 1090 and clear(p, 210)]
        if len(pts) < 4:
            continue
        w.rod(pts, 13, 12, np.linalg.norm(pts[1] - pts[0]) * 0.96, flower)
        for j in range(1, len(pts) - 1):
            e = T.round_about(n, a + 2.2 * j)
            for z in (-1, 1):
                w.rod([pts[j] + e * z * 12, pts[j] + e * z * 58 - n * 26], 10, 10, 50, flower)
    w.part = "others"                                           # by Friday
    m, rafts = 0, []
    for q in range(26):
        a = q * W.GOLDEN + 0.5
        r = 800 + 170 * ((q * 0.7549) % 1)
        c = T.round_about(n, a) * r - n * (330 + 20 * math.sin(3 * q))
        if not clear(c, 300) or np.linalg.norm(c) > 985 or any(np.linalg.norm(c - e) < 215 for e in rafts):
            continue
        rafts.append(c)
        m += 1
        raft(w, c, 0.26, n, leaf_, balloon, flower, big=False, spin=q)
        for j in range(5):
            o = T.round_about(n, math.tau * j / 5 + q)
            p = c + o * 34 - n * 24
            w.rod([p, p - n * 90 + o * 10, p - n * 170], 11, 10, 84, flower)
        if m % 2:
            w.rod([c, c + n * 120], 14, 13, 118, leaf_)
            for j in range(6):
                h = W.unit(T.round_about(n, math.tau * j / 6) + 0.6 * n)
                if np.linalg.norm(c + n * 122 + h * 80) < 1100:
                    T.leaf(w, c + n * 122 + h * 12, h, n, 66, 40, flower, fold=0.1, thick=10)
    w.part = "runners"
    raft_ = rafts
    for i, c in enumerate(raft_):
        b = min((e for e in raft_ if e is not c), key=lambda e: np.linalg.norm(e - c))
        w.rod(W.resample([c - n * 14, (b + c) / 2 - n * 40, b - n * 14], 48), 13, 12, 46, balloon)
    w.part = "water"                                            # what can still be seen of it
    for i in range(150):
        a = i * W.GOLDEN
        r = 500 + 540 * math.sqrt((i + 0.5) / 150)
        p = T.round_about(n, a) * r - n * 372
        if np.linalg.norm(p) < 1090 and clear(p, 200):
            w.plate(p, n, T.round_about(n, a + 1.57), (22, 9, 78), balloon)
    w.part = "fish"
    for q, (s, u, g) in enumerate(((-420, -640, 380), (330, -720, 330), (-120, -820, 420), (620, -600, 60), (-640, -600, -120), (160, -760, -380))):
        c = P(s, u, g)
        if clear(c, 230):
            d = T.round_about(U, 1.1 + 0.8 * q)
            T.turned(w, c - d * 50, d, lambda v: (30 * math.sin(math.pi * (0.06 + 0.88 * v)), 104 * v), 7, 5, leaf_, thick=11)
            T.leaf(w, c - d * 56, -d, np.cross(d, U), 58, 66, leaf_, fold=0.05, thick=10)
    w.part = "ground"
    floor(w, leaf_, 420, 0.4)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(80, 330, 1060).tolist(), "target": P(0, 40, 0).tolist(), "fov": 122},
    "side": {"pos": P(1010, 420, 200).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
    "above": {"pos": P(-880, 640, -60).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "low": {"pos": P(-330, -760, 720).tolist(), "target": P(0, -60, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Hippopotamus", "membrane": "Onlyashower", "cytoplasm": ("Tadpole", "even"), "sky": "Croakers"}
FLORA = [
    {"species": "StarMoss", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "Haircap", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Charge"), ("Wisp", "Charge"), ("Beetle", "Time"), ("Butterfly", "Mass"), ("Wisp", "Space"), ("Ant", "Time"))]
HIVES = []
