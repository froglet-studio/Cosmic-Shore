"""A nasturtium drawn up for battle, its round leaves locked edge to edge as shields and its flowers looking over the top as helmets, and the core inside the wall.

They are holding the line. It is quite a small line.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "nasturtium"
SEED = 3251
NAME = "Nobody Gets Past the Greenhouse"
DESCRIPTION = "It has a Latin name, and the Latin name means a trophy. The man who named it looked at the round leaves and he thought, shields, and he looked at the flowers, with the point at the back, and he thought, helmets, and they have some red on them. And it is a thing that grows up a compost heap. But nobody had ever said anything like that to it before. So it has taken it to heart. It has got them all up in a ring, shoulder to shoulder, shields out, edges over edges, and behind every shield there is a helmet, just looking over. They have been out there since May. So far it has been a cabbage white, twice, and a football. The cabbage white got through. They do not talk about it. Fly in at the gap in front, round the light, along behind the shields, and out over the helmets. Say friend. They are longing for somebody to say friend."
ORIGIN = {
    "maker": "a poor dry soil, a compost heap, and one remark in Latin",
    "today": "a flora holds its leaves up to the light and leaves its core to look after itself",
    "needs": "a flora that turns every leaf outward and overlaps them when something flies at its core",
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
    leaf_, vein, flame = W.TEAMS
    ok = lambda p: 446 < np.linalg.norm(p) < 1104 and clear(p, 190)
    mid = lambda B, i: (B[i] + B[i + 1]) / 2
    shields, helms = [], []
    for q, (lat, n, off) in enumerate(((-44, 8, 0.5), (-12, 11, 0.0), (21, 10, 0.5))):
        la = math.radians(lat)
        for i in range(n):
            a = math.tau * (i + off) / n + math.pi / 2          # the gap is toward the camera
            d = P(math.cos(la) * math.cos(a), math.sin(la), math.cos(la) * math.sin(a))
            if W.unit(d) @ W.unit(G + 0.05 * U) < 0.80:
                shields.append((d, 236 if q else 214, 730 + 44 * ((i + q) % 2), i + q))
    for d, R, r, k in shields:                                  # a leaf, round, dished, with the stalk off centre as they are
        t = W.unit(U - d * (U @ d)); s = np.cross(d, t)
        c = d * r
        hub = -t * R * 0.22
        def f(a, v, c=c, t=t, s=s, d=d, R=R, hub=hub):
            e = (t * math.cos(a) + s * math.sin(a)) * R * (1 + 0.035 * math.cos(9 * a))
            p = hub * (1 - v) + e * v
            return c + p + d * (66 * (1 - v * v) - 0.0 * v)
        A, V = np.linspace(0, math.tau, 28), np.linspace(0.10, 1, 6)
        w.part = "great shields"
        T.sheet(w, f, A, V, leaf_, thick=11, skip=lambda i, j, f=f: not ok(f(mid(A, i), mid(V, j))))
        w.part = "great veins"
        for j in range(9):
            a = math.tau * j / 9
            run = [f(a, v) + d * 34 for v in np.linspace(0.12, 0.90, 6)]
            run = [p for p in W.resample(run, 40) if ok(p)]
            if len(run) > 1:
                w.rod(run, 19, 16, 38, vein, normal=d)
        w.part = "great straps"                                 # and the inside, which is what you see when you are in
        for j in range(9):
            a = math.tau * j / 9
            run = [f(a, v) - d * 32 for v in np.linspace(0.16, 0.94, 6)]
            run = [p for p in W.resample(run, 42) if ok(p)]
            if len(run) > 1:
                w.rod(run, 22, 15, 40, flame if j % 3 == 0 else vein, normal=d)
        w.part = "great bosses"
        if ok(c + d * 130):
            w.plate(c + hub + d * 112, d, t, (92, 32, 92), flame)
            w.plate(c + hub + d * 142, d, t, (52, 26, 52), flame)
        w.part = "great stalks"                                 # held from behind
        root_ = P(0, -860, -60)
        h = c + hub - d * 40
        way = W.unit(h + root_ * 0.55) * 600
        run = [p for p in W.resample([h, way, W.unit(way + root_) * 720, root_], 44) if ok(p)]
        if len(run) > 3 and k % 2 == 0:
            w.rod(run, 17, 15, 42, vein)
    def helmet(c, look, R, part, n):
        """A flower, five petals and a long spur behind, up on its toes to see."""
        t = W.unit(U - look * (U @ look)); s = np.cross(look, t)
        us, vs = np.linspace(-1, 1, 5 if n else 4), np.linspace(0.16, 1, 6 if n else 4)
        for q in range(5):
            a0 = math.tau * q / 5
            def f(u, v, a0=a0):
                a = a0 + u * 0.56 * math.sin(math.pi * (0.12 + 0.70 * v)) ** 0.7
                return c + (t * math.cos(a) + s * math.sin(a)) * R * v ** 0.8 + look * R * (0.62 * v ** 2.2 - 0.06 * u * u)
            w.part = part
            T.sheet(w, f, us, vs, flame, thick=12, skip=lambda i, j, f=f: not ok(f(mid(us, i), mid(vs, j))))
            w.part = part + " marks"                            # war paint, two stripes to a petal
            for z in (-0.4, 0.4):
                run = [f(z, v) + look * 26 for v in (0.30, 0.44, 0.58)]
                if n and all(ok(p) for p in run):
                    w.rod(run, 15, 13, R * 0.15, vein, normal=look)
        w.part = part + " spurs"
        run = [c - look * R * 0.10, c - look * R * 0.7 + t * R * 0.10, c - look * R * 1.25 + t * R * 0.42]
        run = [p for p in W.resample(run, 24) if ok(p)]
        if len(run) > 2:
            T.stem(w, run, lambda v: R * (0.20 - 0.15 * v), 7, 23, flame, thick=12)
    for i in range(9):                                          # behind the top row, looking over
        a = math.tau * i / 9 + math.pi / 2 + math.tau / 18
        la = math.radians(49 + 5 * math.sin(2 * i))
        d = P(math.cos(la) * math.cos(a), math.sin(la), math.cos(la) * math.sin(a))
        look = W.unit(P(math.cos(a), 0.12, math.sin(a)))
        c = d * 850
        if clear(c, 330):
            helmet(c, look, 190, "great helmets", True)
            w.part = "great stalks"
            run = [p for p in W.resample([c - look * 40 - U * 40, d * 600, W.unit(d - 0.7 * U) * 560], 44) if ok(p)]
            if len(run) > 2:
                w.rod(run, 17, 15, 42, vein)
    top = P(0, 940, -60)
    helmet(top, W.unit(G * 0.9 + 0.2 * U), 170, "great helmets", True)      # and one on top, who can see the whole garden
    w.part = "reserves"                                         # those who are not needed yet
    for q in range(22):
        a, r = q * W.GOLDEN + 0.4, 520 + 430 * ((q * 0.7549) % 1)
        s, g = r * math.cos(a), r * math.sin(a)
        lo = land(s, g)
        c = P(s, lo + 90 + 90 * (q % 3), g)
        if np.linalg.norm(c) > 1010 or not clear(c, 300) or np.linalg.norm(c) < 660:
            continue
        if q % 4 == 0:
            helmet(c + U * 40, W.unit(P(s, 0, g) + 0.5 * U), 92, "reserves", False)
        else:
            nrm = W.unit(U + 0.6 * W.unit(P(s, 0, g)))
            for j in range(8):
                o = T.round_about(nrm, math.tau * j / 8 + q)
                w.plate(c + o * 56, nrm, o, (66, 11, 92), leaf_)
        w.part = "reserves stalks"
        w.rod([c - U * 20, P(s, lo + 14, g)], 14, 13, 50, vein)
        w.part = "reserves"
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 960 or p @ G > 200):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    first(w, "great veins", "great straps", "great bosses", "great helmets marks")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(0, 60, 1114).tolist(), "target": P(0, 40, 0).tolist(), "fov": 122},
    "side": {"pos": P(880, 60, 680).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
    "above": {"pos": P(-440, 800, 640).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
    "low": {"pos": P(-340, -520, 930).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Boxingring", "membrane": "Snails", "cytoplasm": ("Duelling", "even"), "sky": "Countingonit"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 5, "sites": W.WATER, "scale": 0.45},
    {"species": "Ivy", "element": "Charge", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("MoonMoth", "Space"), ("Cassida", "Charge"), ("Beetle", "Charge"), ("Ant", "Mass"), ("Wisp", "Time"), ("GiraffeWeevil", "Mass"))]
HIVES = []
