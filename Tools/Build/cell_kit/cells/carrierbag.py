"""A pair of binoculars with the lid off: two wide barrels side by side, two fat glass wedges in each that fold the light, and the gold beams going in at the big end and out at the small.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "carrierbag"
SEED = 2173
NAME = "It Is a Carrier Bag"
DESCRIPTION = "There. No, left of the tree. The other tree. The core is the little wheel in the middle that makes it sharp, and it is being turned one way and then back the other way by somebody who is holding their breath. The light comes in at the two big round windows, upside down and the wrong way about, and it goes round four corners inside two lumps of glass, and every corner puts one thing right. Ride a gold beam in and take the corners with it. You will come out of the small end the right way up. It is white. It is quite big. It has got a sort of a handle. It has not moved for twenty minutes, which is very like them. Nobody has breathed out. Nine people are writing it down. Oh. It is a carrier bag."
ORIGIN = {
    "maker": "a man in Italy who found that you could fold a telescope up like a letter",
    "today": "five in the morning in a wet hedge, with a flask",
    "needs": "two tunnels side by side, and a light that has to turn four corners to get through",
}
BARREL, GLASS, LIGHT = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
A = W.unit([0.20, -0.10, 0.97])                                              # the way it looks
Y = W.unit(UP - A * float(UP @ A))
X = np.cross(Y, A)
OUT, IN = 700.0, 560.0                                                       # how far apart the big windows are, and the small


def at(x, y, a):
    return X * x + Y * y + A * a


def ok(p, lo=446, hi=1155):
    return lo < np.linalg.norm(p) < hi


def tube(w, x, a0, a1, r0, r1, m, part, colour, open_top=False, step=72):
    n = max(1, int(abs(a1 - a0) / step))
    for i in range(n):
        t = (i + 0.5) / n
        r = r0 + (r1 - r0) * t
        for j in range(m):
            f = math.tau * j / m
            if open_top and math.sin(f) > 0.45:
                continue
            d = X * math.cos(f) + Y * math.sin(f)
            p = at(x, 0, a0 + (a1 - a0) * t) + d * r
            if ok(p):
                w.part = part
                w.plate(p, d, A, (math.tau * r / m * 0.93, 8, abs(a1 - a0) / n * 0.93), W.BLUE if i == 0 or i == n - 1 else colour)


def lens(w, x, a, r, bulge):
    for k in range(int(r / 56) + 1):
        rr = 56.0 * k
        m = max(1, int(math.tau * rr / 54))
        for j in range(m):
            f = math.tau * j / m
            d = X * math.cos(f) + Y * math.sin(f)
            p = at(x, 0, a + bulge * (1 - (rr / r) ** 2)) + d * rr
            if ok(p):
                w.part = "lens"
                w.plate(p, A + d * 2 * bulge * rr / r ** 2, d, (50, 13, 50), W.BLUE if k % 2 else GLASS)


def wedge(w, c, u, v, n, half, long):
    """A lump of glass: a wedge with a long flat face on u, the corner towards v, and two flat ends on n."""
    for s in (-1, 1):
        for i in range(5):                                                   # the two short faces, that the light turns on
            for j in range(4):
                t = (i + 0.5) / 5
                p = c + u * s * half * (1 - t) + v * half * t + n * (j - 1.5) * long / 4
                if ok(p):
                    w.part = "wedge"
                    w.plate(p, W.unit(u * s + v), n, (half * 1.414 / 5 * 0.92, 16, long / 4 * 0.92), GLASS)
        for i in range(5):                                                   # the flat ends
            for j in range(9):
                a, b = (j - 4) * half / 4.6, (i + 0.5) * half / 5
                if abs(a) < half - b - 8:
                    p = c + u * a + v * b + n * s * long / 2
                    if ok(p):
                        w.part = "wedge"
                        w.plate(p, n * s, u, (half / 5 * 0.90, 12, half / 4.6 * 0.90), W.BLUE)


def beam(w, pts):
    """The light, in arrowheads."""
    P = W.resample(np.array(pts), 60)
    g = np.gradient(P, axis=0)
    for i, p in enumerate(P):
        h = W.unit(g[i])
        a, b = W.tangent_pair(h)
        for s in (-1, 1):
            q = p + a * s * 17
            if ok(q):
                w.part = "beam"
                w.plate(q, b, h - a * s * 0.62, (26, 24, 58), LIGHT)


def build(w):
    for s in (-1, 1):
        tube(w, s * OUT, 150, 760, 250, 290, 22, "barrel", BARREL)
        lens(w, s * OUT, 770, 262, 60)
        tube(w, s * IN, -640, -900, 165, 150, 15, "barrel", BARREL)
        lens(w, s * IN, -905, 140, -34)
        c1, c2 = at(s * 720, -95, -190), at(s * 640, 130, 20)
        wedge(w, c1, Y, -A, X, 205, 180)                                     # the first turns it back, the second across
        wedge(w, at(s * 640, 110, 20), X, A, Y, 175, 170)
        beam(w, [at(s * OUT, 0, 1010 - 100), at(s * OUT, 0, 700), at(s * 720, 20, -280), at(s * 720, -190, -280), at(s * 720, -190, -120), at(s * 740, -60, 60), at(s * 730, 40, 100), at(s * 560, 60, 100), at(s * IN, 0, -100), at(s * IN, 0, -960)])
        for i in range(-4, 5):                                               # the box the glass sits in, with its lid off
            for j in range(-3, 4):
                p = at(s * 690 + j * 72, -260, -110 + i * 72)
                if ok(p):
                    w.part = "box"
                    w.plate(p, Y, A, (67, 8, 67), W.BLUE if abs(i) == 4 else BARREL)
            for k in range(7):
                p = at(s * 950, -225 + 72 * k, -110 + i * 72)
                if ok(p):
                    w.part = "box"
                    w.plate(p, X * s, A, (67, 8, 67), W.BLUE if k == 6 or abs(i) == 4 else BARREL)
    for a in (-330, 330):                                                    # the two bridges over and under the wheel
        for e in (-1, 1):
            for i in range(-6, 7):
                x = i * 74.0
                y = e * math.sqrt(max(0.0, 505 ** 2 - (x * 0.62) ** 2)) * 0.96
                for k in (-1, 1):
                    p = at(x, y, a + k * 34)
                    if ok(p):
                        w.part = "bridge"
                        w.plate(p, Y * e + X * 0.38 * x / 505, X, (64, 16, 69), LIGHT if i % 3 == 0 else BARREL)
    for j in range(40):                                                      # the wheel: a band of ridges round the core
        f = math.tau * j / 40
        d = X * math.cos(f) + Y * math.sin(f)
        for i in (-1, 0, 1):
            p = d * 486 + A * i * 66
            if ok(p):
                w.part = "wheel"
                w.plate(p, d, A, (46, 34 if j % 2 else 16, 62), LIGHT if j % 2 else W.BLUE)
    q = [at(-900, 230, -100), at(-1040, 420, -60), at(-760, 780, 120), at(-200, 1000, 220), at(330, 990, 120), at(820, 740, -40), at(1020, 420, -100), at(900, 230, -100)]
    w.part = "strap"
    w.rod([p for p in smooth(q) if ok(p, 470, 1130)], 74, 14, 66, BARREL)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "beam", "wedge", "lens", "wheel", "barrel", "bridge", "box", "strap")
    room.open_starts(w)


def smooth(pts):
    P = [np.asarray(p, float) for p in pts]
    P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    out = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for t in np.linspace(0, 1, 16, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(at(110, 260, 1110), at(0, 40, 0), 114),
    "side": eye(at(-360, 760, 760), at(0, -40, 0), 112),
    "turns": eye(at(560, 860, -420), at(620, -60, -60), 100),
    "back": eye(at(120, 330, -1060), at(0, 0, 0), 108),
}
PARTS = {"nucleus": "Washer", "membrane": "Itpicksupeverything", "cytoplasm": ("Laundry", "even"), "sky": "Brisk"}
FLORA = [
    {"species": "Mistletoe", "element": "Space", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Banksia", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Starling", "Space", 5), ("Tern", "Time", 3), ("Hedgehog", "Mass", 2), ("Beetle", "Charge", 4))]
HIVES = []
