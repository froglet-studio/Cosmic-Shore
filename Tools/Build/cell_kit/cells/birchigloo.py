"""An igloo in a birch wood, a thousand miles too far south, and not melting.

Whoever built it cut every block to lean on the last one, going round and round, so that it was never not holding itself up.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "birchigloo"
SEED = 1747
NAME = "Mind Your Head"
DESCRIPTION = "One wall, laid in one long spiral from the snow to the last block, every block leaning on the one before it. It ought to have been water by April. The core keeps it warm inside, which is the clever part. Come in low by the tunnel, round the core under the dome, and out where a few blocks have slipped. There is a sledge, eight harnesses, and no dogs that anybody has noticed."
ORIGIN = {
    "maker": "somebody caught out by the weather, with one good knife and an hour of light",
    "today": "a wall in the open sea stands only as long as every piece of it is there",
    "needs": "a dead flora that grows as one line, and holds itself up at every length",
}
U = W.unit(np.array([-0.04, 0.99, 0.08]))
G = W.unit(np.array([0.72, 0.0, 0.69]) - U * (np.array([0.72, 0.0, 0.69]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 520.0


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
                T.leaf(w, y + h * 12, h, W.unit(U + o * 0.4), 92, 62, leaves, fold=0.3, thick=12)


R = 640.0


def build(w):
    pine, bark, snow = W.TEAMS
    dome = lambda la, lo, r=R: P(math.cos(la) * math.cos(lo), math.sin(la) * 1.0, math.cos(la) * math.sin(lo)) * r if la > 0 else P(math.cos(lo) * (1 - 0.10 * la), la, math.sin(lo) * (1 - 0.10 * la)) * r
    DOOR = 1.15                                                 # which way the tunnel goes out
    w.part = "dome"
    la, lo, k = -0.82, 0.3, 0
    turns = 0
    while la < 1.50:
        wide = 92 / (R * (max(0.10, math.cos(la)) if la > 0 else 1.05))
        h = 86.0
        mid = lo + wide / 2
        p = dome(la, mid)
        if la < 0:
            face_ = W.unit(p - U * (p @ U))
        slip = math.hypot((la - 0.42) / 0.24, (((mid - 2.35 + math.pi) % math.tau) - math.pi) / 0.42) < 1
        inn = abs(((mid - DOOR + math.pi) % math.tau) - math.pi) < 0.36 and la < -0.10
        if not inn and not (slip and k % 5):
            d = W.unit(p) if la > 0 else face_
            out = 26 if slip else 5 * math.sin(2.1 * k)
            east = W.unit(np.cross(U, d)) if abs(d @ U) < 0.999 else S
            north = np.cross(d, east)
            tilt = 0.10 * math.sin(1.3 * k)
            w.plate(p + d * out, d, W.unit(east + north * (tilt + 0.05)), (h * 0.93, 13, 92 * 0.95), pine if k % 13 == 5 else snow)
        lo += wide
        la += h / R * wide / math.tau                           # always climbing
        k += 1
    w.plate(U * (R + 6), U, S, (120, 30, 120), snow)
    w.part = "tunnel"
    d = P(math.cos(DOOR), 0, math.sin(DOOR))
    x = np.cross(U, d)
    for i in range(6):
        c = d * (R + 24 + 74 * i) - U * (300 + 8 * i)
        for q in range(13):
            a = math.pi * (q + 0.5 * (i % 2) + 0.25) / 13
            o = x * math.cos(a) + U * math.sin(a)
            p = c + o * (214 - 5 * i)
            if np.linalg.norm(p) < 1140:
                w.plate(p, o, d, (50, 14, 68), snow)
    w.part = "knife"                                            # still in the last block it cut
    c = d * 700 + x * 330 - U * 340
    for i in range(3):
        w.plate(c + x * 100 * i + U * 20 * (i == 1), U, x, (92, 40, 88), snow)
    w.rod([c + U * (60 + 190 * t) + x * 20 * t for t in np.linspace(0, 1, 7)], 40, 15, 31, bark, normal=d)
    w.rod([c + U * (260 + 90 * t) + x * (20 + 8 * t) for t in np.linspace(0, 1, 4)], 28, 28, 29, pine)
    # skins on the floor inside, and a lamp
    w.part = "skins"
    for k in range(60):
        a = 2.4 * k
        r = 560 * math.sqrt((k + 6) / 66)
        p = P(r * math.cos(a), -475, r * math.sin(a))
        if np.linalg.norm(p) > 480:
            w.plate(p, U, T.round_about(U, a + 0.4), (70, 14, 74), bark)
    # the sledge, and what is left of the team
    w.part = "sledge"
    c0, h = P(-560, 0, 760), W.unit(P(0.95, 0, 0.18))
    y = np.cross(U, h)
    base = land(-560, 760) + 40
    for z in (-1, 1):
        run = [c0 + U * (base + 130 * max(0, t - 0.72) ** 2 * 9) + h * 470 * (t - 0.5) + y * z * 92 for t in np.linspace(0, 1, 13)]
        w.rod([p for p in run if np.linalg.norm(p) < 1140], 22, 26, 38, bark)
        for t in (0.15, 0.4, 0.65):
            q = c0 + h * 470 * (t - 0.5) + y * z * 92
            w.rod([q + U * (base + v) for v in (10, 60, 104)], 18, 18, 46, bark)
    for i in range(9):
        w.plate(c0 + U * (base + 116) + h * (-190 + 44 * i), U, y, (30, 16, 220), bark)
    for i in range(3):
        w.plate(c0 + U * (base + 164) + h * (-140 + 100 * i), U, y, (86, 70, 150), pine)
    lead = c0 + U * (base + 110) + h * 240
    for q in range(8):
        e = lead + h * (120 + 62 * (q // 2)) + y * (-1) ** q * 58 - U * 20
        s, g = e @ S, e @ G
        e = P(s, land(s, g) + 60, g)
        if np.linalg.norm(e) < 1120:
            w.rod([lead + (e - lead) * t - U * 50 * math.sin(math.pi * t) for t in np.linspace(0, 1, 7)], 12, 12, 40, bark)
            w.ring(e, h, 40, 18, 14, 9, pine)
    w.part = "tracks"                                           # which stop
    for q in range(26):
        s, g = -330 + 40 * q, 900 - 0.5 * q * q
        if np.linalg.norm(P(s, land(s, g), g)) < 1130:
            w.plate(P(s, land(s, g) + 20, g + 34 * (-1) ** q), U, S, (24, 12, 30), bark)
    # the snow, and the birches: white trunks, banded, bare
    w.part = "ground"
    floor(w, snow, 520, 0.3)
    w.part = "birches"
    rng = np.random.default_rng(SEED)
    k = 0
    for q in range(12):
        a = math.tau * q / 12 + 0.1 * math.sin(5 * q)
        r = 900 + 90 * math.sin(3 * q)
        s, g = r * math.cos(a), r * math.sin(a)
        f = P(s, land(s, g), g)
        up = W.unit(U * 0.9 + P(s, 0, g) / 9000)
        top = math.sqrt(max(0, 1130 ** 2 - r * r)) - (f @ U)
        if not all(clear(f + up * v, 430) for v in (0, 300, 600)) or abs(((a - DOOR + math.pi) % math.tau) - math.pi) < 0.35:
            continue
        L = [f + up * top * t + T.round_about(U, q + 2 * t) * 24 * t for t in np.linspace(0, 0.97, 16)]
        L = [p for p in L if np.linalg.norm(p) < 1135]
        path = W.resample(L, 46)
        for i in range(len(path) - 1):
            d_ = W.unit(path[i + 1] - path[i])
            g_ = 34 - 20 * i / len(path)
            for j in range(6):
                o = T.round_about(d_, math.tau * j / 6)
                w.plate((path[i] + path[i + 1]) / 2 + o * g_, o, d_, (g_ * 1.0, 11, 43), snow if (i * 5 + j * 3 + q) % 9 == 0 else bark)
        for i in range(9):
            p = path[int(len(path) * (0.40 + 0.06 * i))]
            o = W.unit(T.round_about(U, 2.4 * i + q) + U * 0.8)
            tw = [p + o * (40 + 200 * t) - U * 70 * t * t for t in np.linspace(0, 1, 5)]
            tw = [v for v in tw if 700 < np.linalg.norm(v) < 1135 and clear(v, 240)]
            if len(tw) > 2:
                w.rod(tw, 13, 13, 48, pine)
                for v in tw[1:]:
                    w.rod([v, v - U * 60 + o * 14, v - U * 120 + o * 18], 10, 10, 58, pine)
    w.part = "firs"                                             # small ones, coming up through it
    from cells.stavechurch import fir
    for q in range(9):
        a = 2.4 * q + 0.9
        s, g = 820 * math.cos(a), 820 * math.sin(a)
        f = P(s, land(s, g), g)
        if clear(f + U * 150, 330) and abs(((a - DOOR + math.pi) % math.tau) - math.pi) > 0.6:
            fir(w, f, 330 + 60 * math.sin(q), 120, pine, 6, 9, snow)
    for d_ in T.spread(14, 359, jitter=0.4):
        w.sow(d_ * (T.FLOOR + 2), d_, W.WATER)


SHOTS = {
    "whole": {"pos": P(-260, 330, 1040).tolist(), "target": P(0, 20, 0).tolist(), "fov": 112},
    "tunnel": {"pos": P(960, -30, 560).tolist(), "target": P(0, -40, 0).tolist(), "fov": 108},
    "slipped": {"pos": P(-800, 640, 400).tolist(), "target": P(0, 60, 0).tolist(), "fov": 108},
    "above": {"pos": P(430, 990, -160).tolist(), "target": P(0, 0, 0).tolist(), "fov": 108},
}
PARTS = {"nucleus": "Penguinmarch", "membrane": "Brambles", "cytoplasm": ("Snowmen", "layers"), "sky": "Woodland"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Wisp", "Time"), ("Hummingbird", "Mass"))]
HIVES = []
