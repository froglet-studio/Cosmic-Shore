"""A stork coming in over the roofs of a sleeping town with the core in a sling.

The cloth is knotted at the top and the knot is in its bill. Every chimney below is a place it might be going.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "stork"
SEED = 397
NAME = "Special Delivery"
DESCRIPTION = "A stork is bringing the core in by night, slung in a cloth from its bill. Fly up the folds of the cloth to the knot, along the long bill to the wings, and down between the chimneys of the town that is waiting for it."
PARTS = {"nucleus": "Windings", "membrane": "Plumage", "cytoplasm": ("Feather", "even"), "sky": "Starfield"}
ORIGIN = {
    "maker": "a living stork, and a town that has left its chimneys cold on purpose",
    "today": "a new life starts where its parent stands",
    "needs": "a bringer: a creature that carries something small and new right across a cell, and sets it down where there is room for it",
}
Y = W.unit(np.array([0.02, 0.99, 0.09]))
Z = W.unit(np.array([0.62, 0.0, -0.78]) - Y * (np.array([0.62, 0.0, -0.78]) @ Y))      # toward the open side
X = np.cross(Y, Z)                                                          # the way it is flying
WHITE, BLACK, CLOTH = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


KNOT = at(90, 740)


def fur(w, part, body, rows, pane, dom, long=1.6, along=1, out=0.15, seed=1, skip=None):
    w.part = part
    B.tufts(w, body, rows, pane, dom, along=along, out=out, long=long, thick=11, seed=seed, skip=skip)


def sling(w):
    """One square of cloth: a bowl under the core, drawn up at both sides into folds that meet at the knot, open at the front and the back."""
    def rim(q):
        return -0.30 + 0.62 * abs(math.sin(q)) ** 1.5

    def point(q, t):
        """`q` round the core from the front, `t` from 0 at the bottom to 1 at the edge of the bowl and 2 at the knot."""
        fold = 13 * math.sin(11 * q)
        side = X * math.sin(q) + Z * math.cos(q)
        if t <= 1:
            e = -math.pi / 2 + (rim(q) + math.pi / 2) * t
            return (side * math.cos(e) + Y * math.sin(e)) * (486 + fold * t)
        a = point(q, 1.0)
        b = t - 1
        mid = a * (1 - b) + KNOT * b + W.unit(a * (1 - b) + KNOT * b) * 96 * math.sin(math.pi * b)
        return hold(mid + side * fold * (1 - b), 470)
    w.part = "cloth"
    n = 66
    for i in range(17):
        t0, t1 = i / 17, (i + 1) / 17
        m = max(8, int(n * math.sin(math.pi / 2 * (i + 0.6) / 17) + 0.5))
        for k in range(m):
            q = 2 * math.pi * (k + 0.5) / m
            p = point(q, (t0 + t1) / 2)
            g = point(q, t1) - point(q, t0)
            s = point(q + math.pi / m, (t0 + t1) / 2) - point(q - math.pi / m, (t0 + t1) / 2)
            hem = i == 16
            w.plate(p, np.cross(s, g), g, (np.linalg.norm(s) * 0.90, 13, np.linalg.norm(g) * 0.90), W.BLUE if hem or (i % 5 == 3 and k % 3 == 0) else CLOTH)
    w.part = "gather"
    for k in range(34):
        q = 2 * math.pi * (k + 0.5) / 34
        if abs(math.sin(q)) < 0.52:
            continue
        P = [point(q, t) for t in np.linspace(1.02, 1.95, 13)]
        w.rod(P, 74, 13, 46, W.BLUE if k % 4 == 0 else CLOTH, normal=W.unit, taper=lambda t: 1.1 - 0.72 * t)
    w.part = "knot"
    for k, d in enumerate(W.fibonacci(30)):
        w.plate(KNOT + d * 48, d, np.cross(d, Y + X * 0.1), (32, 18, 34), CLOTH)
    for m in (-1, 1):                                                      # the two ears of the knot
        P = [KNOT + (Y * 0.75 + Z * m * 0.65) * L - Y * 0.0022 * L * L for L in np.linspace(56, 250, 6)]
        w.rod(P, 74, 13, 40, CLOTH, normal=X, taper=lambda t: 0.7 + 0.55 * t)


def bird(w):
    c = at(-300, 860)
    look = W.unit(KNOT + Y * 30 - c)
    up = W.unit(Y - look * (Y @ look))
    skull = B.Body(B.path([c - look * 95, c, c + look * 105], 20), [(0, 66), (0.45, 98), (1, 48)], [(0, 66), (0.45, 96), (1, 46)], back=up)
    for m in (-1, 1):
        w.part = "eye"
        p, o = skull.at(0.62, m * 1.35, 7), skull.out(0.62, m * 1.35)
        w.plate(p + o * 13, o, up, (24, 12, 24), W.BLUE)
        w.ring(p + o * 5, o, 28, 19, 14, 9, BLACK, face="axis")
    w.part = "bill"
    L = np.linalg.norm(KNOT - c) + 70
    walk = [c + look * q for q in np.linspace(96, L, 10)]
    for i in range(9):
        t = i / 9
        r = 44 - 25 * t
        for q in range(6):
            a = 2 * math.pi * (q + 0.5) / 6
            d = up * math.cos(a) + Z * math.sin(a)
            p = (walk[i] + walk[i + 1]) / 2 + d * r
            w.plate(p, d, look, (r, 15, np.linalg.norm(walk[1] - walk[0]) * 0.92), BLACK)
    fur(w, "head", skull, 9, 27, lambda s, f, i, k: WHITE, long=1.45, along=-1, seed=3)
    neck = B.Body(B.path(B.bezier([at(-370, 850), at(-560, 860), at(-560, 600), at(-740, 520)], 50)), [(0, 74), (0.5, 72), (1, 128)])
    fur(w, "neck", neck, 15, 31, lambda s, f, i, k: W.BLUE if (3 * i + k) % 12 == 0 else WHITE, seed=2)
    trunk = B.Body(B.path(B.bezier([at(-690, 560), at(-840, 330), at(-900, 60), at(-880, -170)], 50)), [(0, 118), (0.35, 178), (0.75, 124), (1, 62)], [(0, 112), (0.35, 160), (0.75, 112), (1, 52)])
    fur(w, "body", trunk, 19, 36, lambda s, f, i, k: W.BLUE if (3 * i + k) % 12 == 0 else WHITE, seed=1)
    c, g, o, b = trunk.frame(0.97)
    w.part = "tail"
    for k in range(9):
        a = (k - 4) * 0.17
        d = W.unit(g * math.cos(a) + b * math.sin(a))
        w.rod([hold(c + d * L) for L in np.linspace(10, 230, 6)], 46, 12, 42, W.BLUE if k % 4 == 0 else WHITE, normal=o, taper=lambda t: 0.8 + 0.35 * t)
    for m in (-1, 1):                                                      # long red legs, held straight out behind
        w.part = "leg"
        P = np.array([hold(p, 600, 1060) for p in B.bezier([trunk.at(0.86, 2.6 * m, -10), at(-880, -330, m * 62), at(-760, -600, m * 74), at(-560, -820, m * 80)], 50)])
        walk = W.resample(P, 44)
        for i in range(len(walk) - 1):
            g2 = W.unit(walk[i + 1] - walk[i])
            w.ring((walk[i] + walk[i + 1]) / 2, g2, 30 if i == len(walk) // 2 else 19, 40, 15, 6, W.BLUE if i == len(walk) // 2 else BLACK)
        for q in (-1, 0, 1):
            g2 = W.unit(walk[-1] - walk[-2])
            s2 = np.cross(g2, W.unit(walk[-1]))
            w.rod([hold(walk[-1] + W.unit(g2 + s2 * q * 0.4) * L, 600, 1100) for L in (10, 45, 80, 112)], 19, 17, 32, BLACK, normal=W.unit)
    # wings: raised, white in front, with the black flight feathers streaming off behind
    for m in (-1, 1):
        arm = np.array([hold(p, 640, 1040) for p in B.bezier([at(-700, 520, m * 110), at(-420, 820, m * 300), at(-560, 640, m * 560), at(-690, 330, m * 800)], 60)])
        curve = B.path(arm)
        fall = lambda t: W.unit(at(-0.55 - 0.1 * t, -0.62 - 0.25 * t, m * (0.10 + 0.62 * t)))
        n = 21
        w.part = "flight"
        for k in range(n):
            t = 0.10 + 0.90 * k / (n - 1)
            r0, o = curve(t), W.unit(curve(t))
            d = fall(t)
            d = W.unit(d - o * (d @ o) * 0.95)
            far = 330 + 150 * math.sin(math.pi * min(1, 0.2 + 0.62 * t))
            P = [hold(r0 + d * L + o * (18 - 0.00020 * L * L), 560, 1125) for L in np.linspace(70, far, 9)]
            w.rod(P, 58, 13, far / 9.6, W.BLUE if k % 5 == 4 else BLACK, normal=o, taper=lambda t: 1.0 - 0.32 * t * t)
        w.part = "covert"
        for row, (a0, len_, lift) in enumerate(((44, 116, 34), (4, 92, 52), (-30, 70, 66))):
            for k in range(26):
                t = (k + 0.5 * (row % 2)) / 25.5
                r0, o = curve(min(1, t)), W.unit(curve(min(1, t)))
                d = fall(t)
                d = W.unit(d - o * (d @ o))
                w.rod([hold(r0 + d * (a0 + L) + o * lift, 560, 1125) for L in (len_ * 0.25, len_ * 0.75)], 44, 12, len_ * 0.46, W.BLUE if (k + row) % 9 == 0 else WHITE, normal=o)
        w.part = "arm"
        walk = W.resample(arm, 40)
        w.rod(walk, 62, 54, 37, WHITE, normal=W.unit, taper=lambda t: 1.15 - 0.55 * t)
        w.sow(curve(0.5) + W.unit(curve(0.5)) * 70, W.unit(curve(0.5)), W.LEDGE)


def town(w):
    """Roofs seen from above, all sizes, with the chimneys out and one or two lit windows."""
    rm = D.Room(w)
    pole = -Y
    n = 0
    for k, d in enumerate(W.fibonacci(330)):
        if d @ pole < 0.34:
            continue
        size = 74 + 26 * math.sin(k * 1.9)
        o = -d
        a = 0.9 * math.sin(k * 0.7) + (math.pi / 2 if k % 3 == 0 else 0)
        u, v = W.tangent_pair(o)
        x = W.unit(u * math.cos(a) + v * math.sin(a))                        # along the ridge
        z = np.cross(o, x)
        base = d * 1120
        wall = 70 + 40 * ((k * 0.618) % 1)
        if not rm.free(base + o * (wall * 0.7), size * 1.05, 5):
            continue
        long_, half = size * 1.05, size * 0.66
        w.part = "wall"
        for m in (-1, 1):
            for j in range(3):
                w.plate(base + o * wall / 2 + z * m * half + x * (j - 1) * long_ * 0.66, z * m, x, (wall * 0.9, 13, long_ * 0.60), W.BLUE if j == 1 and k % 3 == 0 else WHITE)
            w.plate(base + o * wall / 2 + x * m * long_, x * m, z, (wall * 0.9, 13, half * 1.75), WHITE)
        w.part = "roof"
        pitch = 0.80
        slope = W.unit(o * math.sin(pitch) - z * math.cos(pitch))
        for m in (-1, 1):
            s = o * math.sin(pitch) - z * m * math.cos(pitch)
            nrm = o * math.cos(pitch) + z * m * math.sin(pitch)
            L = half / math.cos(pitch) + 20
            for i in range(3):
                for j in range(4):
                    p = base + o * (wall - 14) + z * m * (half + 14) + s * L * (i + 0.5) / 3 + x * (j - 1.5) * long_ * 0.55
                    w.plate(p + nrm * 5, nrm, x, (L / 3 * 0.90, 14, long_ * 0.50), W.BLUE if (i + j + k) % 9 == 0 else BLACK)
        w.part = "chimney"
        top = base + o * (wall + half * math.tan(pitch)) + x * long_ * 0.55
        for i in range(4):
            w.ring(top + o * (24 * i - 6), o, 19 if i < 3 else 25, 21, 13, 4, W.BLUE if i == 3 else CLOTH)
        if n % 5 == 0:
            w.sow(top + o * 96, o, W.CLIMB)
        rm.see()
        n += 1


def build(w):
    sling(w)
    bird(w)
    town(w)
    B.first(w, "eye", "bill", "knot", "gather", "cloth", "head", "tail", "leg", "neck", "flight")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 3, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(560, 640))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(130, 60, 1110).tolist(), "target": at(-60, 60, 0).tolist(), "fov": 106},
    "knot": {"pos": at(330, 760, 700).tolist(), "target": at(-110, 740, 0).tolist(), "fov": 90},
    "wing": {"pos": at(520, 420, 900).tolist(), "target": at(-420, 420, 60).tolist(), "fov": 96},
    "town": {"pos": at(700, -260, 760).tolist(), "target": at(-160, -160, 0).tolist(), "fov": 104},
}
FLORA = [
    {"species": "Clover", "element": "Charge", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Space", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.4},
    {"species": "CottonGrass", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Thistledown", "element": "Space", "count": 5, "cap": 8, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Time"), ("Swallow", "Space"), ("Ladybird", "Charge"), ("Beetle", "Mass"))]
HIVES = []
