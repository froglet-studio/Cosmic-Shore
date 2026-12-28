"""A redwood so wide that somebody cut a tunnel through the bottom of it for the road, with the core hanging in the tunnel and an old car just coming out with its mirrors folded in.

It was perfectly all right before.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "drivethrough"
SEED = 3821
NAME = "Fold Your Mirrors In"
DESCRIPTION = "It had been there for two thousand four hundred years, and nobody had thought it wanted a hole in it. And then somebody had a car. And he said, you know what would be good. And they cut it out, all the way through, and they put up a sign, and it was a dollar. And everybody came. You had to queue. And dad wound the window down and folded the mirror in, and mum breathed in, she breathed in the whole way, as if that would help. And it was dark for a moment, and it was cool, and it smelled like the inside of a pencil. And I put my hand out, and I touched it, going by. All of it. It took ages. It was still going past. And then it was sunny, and dad said, well, there you are. And there is a photograph, and it is mostly tree. Fly in over the bonnet, round the light, through the dark, and out the other side. That one came down in a storm. I have still got the sticker."
ORIGIN = {
    "maker": "two thousand four hundred years, a two-handed saw, and a man with an idea about a dollar",
    "today": "a flora is something you go round",
    "needs": "a flora you can go through, if you breathe in",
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
    hw, sp, fl = 505, 90, -560                                  # the hole, with a round top
    inside = lambda x, y, g=0.0: abs(x) < hw + g and y < sp + math.sqrt(max(0, (hw + g) ** 2 - x * x))
    ro = lambda a, y: 745 + 26 * math.sin(6 * a + 0.002 * y) + 16 * math.sin(13 * a + 1) + 150 * max(0, (-330 - y) / 330) ** 1.6 - 60 * max(0, y / 900)
    n = 92; w.part = "great bark"
    for i in range(n):
        a0 = math.tau * i / n; y = -640 + 23 * (i % 4)
        while y < 800:
            L = 88 + 20 * math.sin(2.7 * i + y); a = a0 + 0.02 * math.sin(0.006 * y + i); yc = y + L / 2; y += L + 6; r = ro(a, yc) + (18 if i % 2 else 0); p = P(math.cos(a) * r, yc, math.sin(a) * r)
            if inside(p @ S, yc, 40) and abs(p @ G) > 250:
                continue
            if ok(p) and np.linalg.norm(p) < 1096:
                w.plate(p, W.unit(P(math.cos(a), 0, math.sin(a)) + 0.35 * (1 if i % 2 else -1) * P(-math.sin(a), 0, math.cos(a))), U, (math.tau * r / n * 0.92, 5, L), leaf_)
    path = [(-hw, y) for y in np.arange(fl, sp, 46)] + [(-hw * math.cos(t), sp + hw * math.sin(t)) for t in np.linspace(0, math.pi, 34)] + [(hw, y) for y in np.arange(sp, fl, -46)]
    w.part = "great tunnel"                                     # like the inside of a pencil
    for (x0, y0), (x1, y1) in zip(path, path[1:]):
        c = P((x0 + x1) / 2, (y0 + y1) / 2, 0); t = P(x1 - x0, y1 - y0, 0); L = np.linalg.norm(t); t = W.unit(t); nm = np.cross(G, t); lim = math.sqrt(max(0, 730 ** 2 - ((x0 + x1) / 2) ** 2))
        for g_ in np.arange(-lim + 40, lim - 30, 74):
            p = c + G * g_
            if ok(p):
                w.plate(p, nm, G, (L * 0.90, 10, 69), second)
    for z in (-1, 1):                                           # and rings, where it was cut
        for k in (24, 66):
            w.part = "great arch"
            for (x0, y0), (x1, y1) in zip(path, path[1:]):
                e = W.unit(P((x0 + x1) / 2, max(0, (y0 + y1) / 2 - sp), 0)) if (y0 + y1) / 2 > sp else S * (1 if x0 > 0 else -1); c = P((x0 + x1) / 2, (y0 + y1) / 2, 0) + e * k
                g_ = math.sqrt(max(0, 770 ** 2 - (c @ S) ** 2)); p = c + G * z * g_
                if ok(p):
                    w.plate(p, G, W.unit(P(x1 - x0, y1 - y0, 0)), (34, 20, np.linalg.norm(P(x1 - x0, y1 - y0, 0)) * (0.92 + k / 700)), subject if k < 40 else second)
    # the car, with everybody breathing in
    cy = -478; cg = 560; at = lambda x, y, z: P(x, cy + y, cg + z)
    def box(x0, x1, y0, y1, z0, z1, dom, tag, faces="xyz", st=62):
        w.part = tag
        for ax, (a0, a1), (b0, b1), (c0, c1), f in (("x", (x0, x1), (y0, y1), (z0, z1), lambda a, b, c: at(a, b, c)), ("y", (y0, y1), (x0, x1), (z0, z1), lambda a, b, c: at(b, a, c)), ("z", (z0, z1), (x0, x1), (y0, y1), lambda a, b, c: at(b, c, a))):
            if ax not in faces:
                continue
            nm = {"x": S, "y": U, "z": G}[ax]; al = {"x": G, "y": G, "z": U}[ax]; nb, nc = max(1, round((b1 - b0) / st)), max(1, round((c1 - c0) / st))
            for a in (a0, a1):
                for i in range(nb):
                    for j in range(nc):
                        p = f(a, b0 + (b1 - b0) * (i + 0.5) / nb, c0 + (c1 - c0) * (j + 0.5) / nc)
                        if ok(p) and clear(p, 120):
                            w.plate(p, nm, al, ((b1 - b0) / nb * 0.92, 15, (c1 - c0) / nc * 0.92), dom)
    box(-150, 150, -34, 46, -250, 210, subject, "great car")
    box(-122, 122, 50, 150, -190, 40, second, "great car top", faces="y")
    for x in (-122, 122):
        for z in (-188, -76, 38):
            w.part = "great car top"; w.rod([at(x, y, z) for y in np.linspace(56, 142, 4)], 20, 17, 28, second)
    for x in (-152, 152):                                       # wheels
        for z in (-168, 138):
            for r, m in ((52, 11), (24, 5)):
                w.part = "great wheels"
                for i in range(m):
                    b = math.tau * i / m; o = U * math.cos(b) + G * math.sin(b); p = at(x * 1.05, -44, z) + o * r
                    if ok(p):
                        w.plate(p, S if r < 40 else o, np.cross(S, o), (26 if r < 40 else 34, 14, math.tau * r / m * 0.9), leaf_ if r > 40 else second)
    for x in (-92, 92):
        w.part = "great lamps"; solid(at(x, 22, 222), (S, U, G), (34, 34, 22), 22, (22, 13, 22), second, "great lamps")
        w.part = "great mirrors"; w.plate(at(x * 1.86, 84, 26), S, U, (22, 14, 36), leaf_)      # folded in
    w.part = "great grille"
    for i in range(7):
        w.plate(at(-42 + 14 * i, 14, 222), S, U, (8, 9, 62), leaf_)
    w.part = "great bumper"; w.rod([at(x, -30, 240) for x in np.linspace(-170, 170, 9)], 24, 18, 40, leaf_)
    for i, (x, z, k) in enumerate(((58, -34, 1.0), (-58, -34, 1.0), (52, -140, 0.8), (-46, -140, 0.72))):
        solid(at(x, 88 - 8 * (i > 1), z), (S, U, G), (33 * k, 38 * k, 33 * k), 34, (24, 12, 24), leaf_ if i % 2 else second, "great family")
    for i, (x, z, L) in enumerate(((-70, -140, 100), (30, -90, 120), (60, -150, 80))):          # on the roof rack
        w.part = "great cases"; w.plate(at(x, 182 + 0 * i, z), U, S, (66, 42, L), subject if i % 2 else leaf_)
    arm = W.resample([at(-128, 88, -60), at(-215, 104, -50), at(-300, 122, -72)], 28); w.part = "great hand"            # it was still going past
    for a, b in zip(arm, arm[1:]):
        if ok((a + b) / 2):
            w.plate((a + b) / 2, U, W.unit(b - a), (24, 22, 27), second)
    w.part = "road"
    for z in np.arange(-900, 960, 74):
        for x in (-220, -73, 73, 220):
            p = P(x, land(x, z) + 30, z)
            if ok(p) and clear(p, 180) and (abs(z) > 520 or p @ U < -470):
                w.plate(p, W.unit(p * 0.3 + U), G, (138, 7, 68), leaf_ if abs(x) > 80 or int((z + 900) // 74) % 2 else second)
    for z in (-1, 1):                                           # what it does with the rest of itself
        for q in range(5):
            a = (0.15 + 0.35 * q) * z + (0 if z > 0 else 0); p0 = P(math.cos(a) * 690, 640 + 40 * q, math.sin(a) * 690); e = W.unit(P(math.cos(a), 0.15, math.sin(a))); run = [p0 + e * 250 * t - U * 60 * t * t for t in np.linspace(0, 1, 9)]; run = [p for p in run if np.linalg.norm(p) < 1085]
            if len(run) > 4:
                w.part = "great boughs"; T.stem(w, W.resample(run, 32), lambda t: 38 - 20 * t, 7, 32, leaf_, thick=11)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great family", "great mirrors", "great lamps", "great grille", "great bumper", "great wheels", "great cases", "great hand", "great car", "great car top", "great arch")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(430, -40, 1010).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-720, 330, 790).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(420, 900, 440).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(60, -250, 1070).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Rushhour", "membrane": "Welldeep", "cytoplasm": ("Barb", "pillars"), "sky": "Nighttrain"}
FLORA = [
    {"species": "NestFern", "element": "Time", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Haircap", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Moth", "Space"), ("Beetle", "Mass"), ("Wisp", "Charge"), ("Midge", "Time"), ("Flittermouse", "Space"))]
HIVES = []
