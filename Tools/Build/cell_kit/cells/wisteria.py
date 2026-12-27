"""A wisteria has swallowed whatever it climbed, and left one long tunnel of itself winding round the core.

Six woody vines wind round the tunnel and round each other; hoops of younger growth tie them. Everything that flowers
hangs, always toward the core, so half the way the blossom comes down from the roof like rain, and where the tunnel
turns over it stands along one wall.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "wisteria"
SEED = 81
NAME = "Wisteria Walk"
DESCRIPTION = "One endless arbour of twisted vines, hung with blossom, winds round the whole core. Race the inside of it, or slip out between two vines and back in at the next bend."
ORIGIN = {
    "maker": "a climbing plant that wound round something straight until the something was gone, and goes on winding round itself",
    "today": "flora climb outward from one crystal; a vessel's own passing keeps a lane eaten open through what grows",
    "needs": "a plant whose shoots coil round the nearest standing mass, its own old stems included",
}
A0, TUBE, WAY = 0.80, 112.0, 770.0


def seam(t):
    a = t * math.tau
    return W.unit([A0 * math.cos(a) + (1 - A0) * math.cos(3 * a), A0 * math.sin(a) - (1 - A0) * math.sin(3 * a), 2 * math.sqrt(A0 * (1 - A0)) * math.sin(2 * a)])


_C = np.array([seam(t) * (WAY + 60 * math.sin(math.tau * 3 * t)) for t in np.linspace(0, 1, 1441)])
_S = np.r_[0, np.cumsum(np.linalg.norm(np.diff(_C, axis=0), axis=1))]
LONG = float(_S[-1])


def way(s):
    """(centre, travel, up, side) at a distance s along the tunnel."""
    q = s % LONG
    c = np.array([np.interp(q, _S, _C[:, i]) for i in range(3)])
    n = np.array([np.interp((q + 6) % LONG, _S, _C[:, i]) for i in range(3)])
    go = W.unit(n - c)
    up = W.unit(c - go * np.dot(c, go))
    return c, go, up, np.cross(go, up)


def wall(s, a, r=TUBE):
    c, _go, up, side = way(s)
    return c + (up * math.cos(a) + side * math.sin(a)) * r


def raceme(w, at, down, L, dom, turn):
    """A hanging spike of blossom: florets in turns of three, wide at the top, the last ones still shut."""
    n = max(4, int(L / 14))
    u, v = W.tangent_pair(down)
    for j in range(n):
        t = (j + 0.5) / n
        f = (0.55 + 0.75 * math.sin(math.pi * min(1, 0.25 + 0.62 * t))) * (1.05 - 0.62 * t)
        for i in range(3 if t < 0.8 else 1):
            a = turn + i * math.tau / 3 + j * 1.05
            o = u * math.cos(a) + v * math.sin(a)
            g = W.unit(o + down * 0.55)
            w.plate(at + down * (10 + L * t) + o * 10.5 * f * (t < 0.8), W.unit(o - down * 0.6), g, (17 * f, 4, 17 * f), W.BLUE if t > 0.8 or (i + j) % 7 == 0 else dom)


def build(w):
    rng = w.rng
    turns = 11
    tint = lambda s: W.TEAMS[int(s / LONG * 12) % 3]
    w.part = "vine"
    for v in range(6):
        pair, m = v // 2, v % 2
        P = []
        for s in np.arange(0, LONG, 18.0):
            x = math.tau * s / LONG
            a = pair * math.tau / 3 + turns * x + 0.35 * math.sin(7 * x + pair)
            twist = 17 * x * 3 + m * math.pi
            P.append(wall(s, a + 0.115 * math.sin(twist), TUBE + 6 + 13 * math.cos(twist)))
        n = len(P)
        w.rod(P, 16 - 4 * m, 5 - m, 29, lambda k, tot, v=v: W.BLUE if v % 2 and k % 9 < 2 else tint(k / tot * LONG), normal=W.unit, closed=True, fill=0.92)
        del n
    w.part = "hoop"
    hoops = int(LONG / 96)
    for h in range(hoops):
        s = (h + 0.5) * LONG / hoops
        dom = tint(s)
        ring = [wall(s + 20 * math.sin(2 * a + h), a, TUBE - 9 + 5 * math.sin(3 * a + h)) for a in np.linspace(-2.45, 2.45, 26)]
        w.rod(ring, 6.5, 5, 30, dom, normal=lambda p, s=s: p - way(s)[0], fill=0.9)
    w.part = "foot"
    for k in range(12):                                         # the trunks it all grows from
        s = (k + 0.5) * LONG / 12
        c, go, up, _side = way(s)
        foot = W.unit(c) * (T.FLOOR + 6)
        head = wall(s, math.pi * 0.86, TUBE + 26) if k % 2 else wall(s, -math.pi * 0.86, TUBE + 26)
        x, y = W.tangent_pair(head - foot)
        for i in range(3):
            q = lambda t, i=i: foot + (head - foot) * t + (x * math.cos(i * math.tau / 3 + 7 * t) + y * math.sin(i * math.tau / 3 + 7 * t)) * (15 + 24 * math.exp(-t / 0.1) + 16 * t ** 4)
            w.rod([q(t) for t in np.linspace(0, 1, 18)], 14, 11, 27, tint(s) if i else W.BLUE, normal=lambda p, a=foot, b=head: p - (a + (b - a) * np.clip(np.dot(p - a, b - a) / np.dot(b - a, b - a), 0, 1)), taper=lambda t: 1.3 - 0.5 * t)
        for j in range(6):
            o = T.round_about(W.unit(foot), j * math.tau / 6 + k)
            w.rod([T.ground(W.unit(foot), o, 44 + 120 * t, 3 + 14 * (1 - t) ** 2) for t in np.linspace(0, 1, 7)], 10, 7, 20, tint(s), normal=W.unit, taper=lambda t: 1.15 - 0.8 * t)
            if j % 2:
                b = T.ground(W.unit(foot), o, 96, 2)
                w.sow(b, b, W.BED)
    w.part = "blossom"
    n = int(LONG / 52)
    for k in range(n):
        s = (k + 0.5) * LONG / n
        c, go, up, side = way(s)
        down = -W.unit(c)
        for i in range(3):
            a = (-0.62, 0.0, 0.62)[i] + 0.18 * math.sin(k * 2.4 + i) + (0.31 if k % 2 else 0)
            edge = abs(a)
            at = wall(s + 9 * i, a, TUBE - 16)
            L = (46 if edge < 0.45 else 92) + 22 * math.sin(k * 1.3 + 2 * i)
            if (k + i) % 6 == 5:
                w.sow(at, down, W.WATER)
                continue
            if (k + i) % 2 == 0:
                raceme(w, at, down, L, tint(s + 500), k + i)
        if k % 2 == 0:                                            # and the longest hang clear, under the tunnel
            a = math.pi + (0.55 if k % 4 else -0.55)
            raceme(w, wall(s, a, TUBE + 30), down, 150 + 40 * math.sin(k * 1.9), tint(s + 500), k)
        if k % 2:                                                 # feathered leaves lie outside, on the roof
            w.part = "leaf"
            a = 0.95 * math.sin(k * 1.7)
            p = wall(s, a, TUBE + 32)
            o = W.unit(p - c)
            g = W.unit(go * (1 if k % 4 == 1 else -1) + side * 0.7 * math.sin(k * 3) + o * 0.30)
            h = np.cross(o, g)
            rib = lambda t: p + g * 120 * t + o * 26 * math.sin(math.pi * t)
            w.rod([rib(t) for t in np.linspace(0, 1, 7)], 4.5, 3.5, 20, tint(s), normal=o)
            for j in range(5):
                for m in (-1, 1):
                    f = W.unit(h * m + g * 0.35 - o * 0.25)
                    w.plate(rib(0.14 + 0.18 * j) + f * 24, W.unit(o + h * m * 0.3), f, (20, 4, 46 - 3 * j), tint(s) if j % 3 else W.BLUE)
        w.part = "petal"                                          # what has dropped lies in a road on the core, right under it
        foot = W.unit(c)
        for i in range(5):                                        # five abreast, so one row never lies on the next
            q = T.ground(foot, side * (1 if i > 2 else -1), abs(i - 2) * 38 + 7 * math.sin(k * 2.1 + i), 5 + 2 * (i % 2))
            f = T.round_about(foot, i * 1.9 + k)
            w.plate(q, W.unit(foot + f * 0.28), T.round_about(foot, i * 0.8 + k), (17, 2.4, 21), tint(s + 500) if i % 5 else W.BLUE)
        w.part = "blossom"
        if k % 5 == 0:
            p = wall(s, 0.3, TUBE + 38)
            w.sow(p, W.unit(p - c), W.LEDGE)
    detail.paint(w, vine=W.TEAMS[2], foot=W.TEAMS[2], blossom=W.TEAMS[1], petal=W.TEAMS[1], leaf=W.TEAMS[0], hoop=W.TEAMS[0])


C0, G0, U0, S0 = way(900.0)
SHOTS = {
    "whole": {"azimuth": 34, "elevation": 24, "radius": 1130, "distance": 1.02, "centreOrigin": True, "fov": 92},
    "inside": {"pos": (C0 - U0 * 34).tolist(), "target": (way(1160)[0]).tolist(), "fov": 96},
    "beside": {"pos": (C0 + S0 * 420 - U0 * 60).tolist(), "target": (way(1000)[0]).tolist(), "fov": 74},
    "roof": {"pos": (C0 + U0 * 290 - G0 * 200).tolist(), "target": (way(1200)[0]).tolist(), "fov": 80},
}
PARTS = {"nucleus": "Ropebridge", "membrane": "Tendrils", "cytoplasm": ("Butterfly", "streams"), "sky": "Pleats"}
FLORA = [
    {"species": "Wisteria", "element": "Time", "count": 20, "cap": 24, "sites": W.WATER, "scale": 1.3},
    {"species": "Wisteria", "element": "Space", "count": 8, "cap": 12, "sites": W.WATER, "scale": 0.7},
    {"species": "Rose", "element": "Charge", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.4},
    {"species": "Fiddlehead", "element": "Time", "count": 16, "cap": 24, "sites": W.BED, "scale": 1.6},
    {"species": "Lotus", "element": "Mass", "count": 6, "cap": 10, "sites": W.BED, "scale": 0.8},
    {"species": "Rosette", "element": "Space", "count": 14, "cap": 20, "sites": W.LEDGE, "scale": 1.5},
    {"species": "Thistledown", "element": "Time", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 1.3},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hummingbird", "Time"), ("Hummingbird", "Space"), ("Silkmoth", "Charge"), ("Silkmoth", "Time"), ("Hornet", "Charge"), ("Beetle", "Mass"))]
HIVES = [("Bee Hive", "Time")]
