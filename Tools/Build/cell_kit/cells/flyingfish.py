"""A flying fish that has just left the sea, with its tail still in it, going over the core.

It can stay up for the length of four football fields. It is not flying. It is only falling slowly.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "flyingfish"
SEED = 809
NAME = "Falling Slowly, on Purpose"
DESCRIPTION = "A flying fish has come out of the sea with something behind it, and opened all four of its wings. Only the tip of its tail is still in the water, beating, and it has drawn a row of rings there. Fly up the rings, along its side, and out between the ribs of a wing. It can keep this up for longer than whatever is chasing it can wait."
PARTS = {"nucleus": "Itisnotintherules", "membrane": "Nearlyhadit", "cytoplasm": ("Slowlane", "streams"), "sky": "Thatisabigone"}
ORIGIN = {
    "maker": "a living flying fish and the thing underneath it that made it jump",
    "today": "a creature that is chased goes faster, or is caught",
    "needs": "a glider: a creature that leaves its pursuer by going where it cannot follow, and has to come down again somewhere",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SCALE, SEA, RIB = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def fish(w):
    P = (at(-900, 330, 60), at(-620, 620, 30), at(-160, 730, 0), at(330, 580, 0), at(720, 180, 0), at(860, -230, 0))
    b = B.Body(B.path([hold(p, 620, 1000) for p in P], 70), [(0, 40), (0.07, 96), (0.25, 136), (0.5, 128), (0.8, 66), (1, 26)], [(0, 44), (0.07, 104), (0.25, 150), (0.5, 138), (0.8, 74), (1, 34)], back=Y)
    skin(w, b, 40, 42, 19, lambda s, f, i, q: ("gill", RIB) if i == 8 else ("belly", W.BLUE) if abs(f) > 1.75 else ("line", W.BLUE) if 1.1 < abs(f) < 1.45 and i > 8 else ("face" if s < 0.2 else "back", SCALE))
    g = W.unit(b.path(0.0) - b.path(0.03))
    for m in (-1, 1):
        p, o = b.at(0.085, m * 1.20, 0), b.out(0.085, m * 1.20)
        a, c = W.tangent_pair(o)
        w.part = "eye"
        w.ring(p + o * 22, o, 58, 26, 18, 14, RIB, face="axis")
        w.plate(p + o * 26, o, a, (56, 22, 56), SEA)
    w.part = "lip"
    for t in (-1, 1):
        w.rod([hold(b.path(0.0) + g * e + W.unit(b.path(0.0)) * t * 22, 480, 1120) for e in (16, 48, 76)], 60, 24, 30, RIB, normal=W.unit(b.path(0.0)), taper=lambda u: 1.1 - 0.5 * u)
    # the tail: the lower half is the long one
    e, d = b.path(1.0), W.unit(b.path(1.0) - b.path(0.97))
    side = W.unit(np.cross(d, Z))
    if side @ X < 0:
        side = -side
    for t, L in ((-1, 400), (1, 220)):
        for j in range(5):
            u = W.unit(d * (0.95 - 0.09 * j) + side * t * (0.42 + 0.15 * j))
            LL = L * (1 - 0.14 * j)
            w.part = "tail"
            w.rod(W.resample(np.array([hold(e + d * 24 + u * r, 480, 1125) for r in np.linspace(20 + 26 * j, LL, 10)]), 42), 42, 16, 42, W.BLUE if j % 2 else RIB, normal=Z, taper=lambda v: 1.1 - 0.4 * v)
    w.part = "fin"
    for j in range(8):                                                     # the one on its back
        s = 0.66 + 0.022 * j
        o = b.out(s, 0.0)
        w.rod([hold(b.at(s, 0, 10) + W.unit(o + d * 0.7) * r, 480, 1125) for r in np.arange(20, 160 - 12 * j, 40)] , 16, 12, 38, RIB, normal=Z)
    return b


def wings(w, b):
    for name, s0, L, n, sweep, spread in (("wing", 0.24, 860, 13, 0.05, 1.25), ("back wing", 0.60, 430, 8, 0.45, 0.95)):
        for m in (-1, 1):
            root = b.at(s0, m * 1.35, 6)
            fwd = W.unit(b.path(s0 - 0.03) - b.path(s0 + 0.03))
            out = W.unit(Z * m * 0.92 + Y * 0.30)
            out = W.unit(out - fwd * (out @ fwd))
            nn = np.cross(fwd, out)
            nn = nn * (1 if nn @ Y > 0 else -1)
            def p(a, r):
                """Along a rib at angle a back from the front edge."""
                g = out * math.cos(a) - fwd * math.sin(a)
                return hold(root - fwd * 90 * a + g * r + nn * (150 * math.sin(math.pi * 0.62 * r / L) - 0.00030 * r * r * (1 + a)), 500, 1112)
            for j in range(n):
                a = sweep + spread * j / (n - 1)
                Lj = L * (1 - 0.50 * (j / (n - 1)) ** 1.5)
                w.part = name
                R = W.resample(np.array([p(a, r) for r in np.linspace(40 + 12 * (j % 2) * 5, Lj, 30)]), 46)
                w.rod(R, 26 if j else 44, 18, 46, RIB if j else SCALE, normal=nn, taper=lambda t: 1.15 - 0.55 * t)
                if j == n - 1:
                    continue
                a1 = a + spread / (n - 1) / 2                              # the skin between two ribs
                for i in range(int(Lj / 62)):
                    r = 150 + 58 * i
                    if r > Lj * 0.95:
                        break
                    gap = r * spread / (n - 1)
                    if gap < 44:
                        continue
                    w.part = name + " skin"
                    q = p(a1, r)
                    w.plate(q, nn, W.unit(p(a1, r + 6) - p(a1, r - 6)), (gap - 38, 9, 50), W.BLUE if (i + j) % 4 else SCALE)


def sea(w):
    """The top of the water, from above and below, and the rings the tail has made in it."""
    for i in range(-10, 11):
        for j in range(-9, 10):
            x, z = 96 * i + 48 * (j % 2), 96 * j
            r2 = x * x + z * z
            if r2 > 880 ** 2:
                continue
            y = -640 + 46 * math.sin(x * 0.010 + z * 0.004) + 26 * math.sin(z * 0.013 - x * 0.004)
            p = at(x, y, z)
            if not 500 < np.linalg.norm(p) < 1105 or min(math.hypot(x - 860 + 330 * k, z) for k in range(4)) < 150 - 14 * 0:
                continue
            n = W.unit(Y - X * 0.46 * math.cos(x * 0.010 + z * 0.004) - Z * 0.32 * math.cos(z * 0.013 - x * 0.004))
            w.part = "crest" if y > -592 else "sea"
            w.plate(p, n, X, (84, 18, 84), W.BLUE if y > -592 else SEA)
    for k in range(4):
        c = at(860 - 330 * k, -610, 0)
        for r in (62, 118)[: 2 if k else 1]:
            n = int(math.tau * r / 38)
            for q in range(n):
                f = math.tau * q / n
                d = X * math.cos(f) + Z * math.sin(f)
                p = c + d * r + Y * (16 if r < 100 else 0)
                if 490 < np.linalg.norm(p) < 1120:
                    w.part = "ring"
                    w.plate(p, W.unit(Y + d * 0.5), np.cross(Y, d), (24, 20, 33), RIB if r < 100 else W.BLUE)
    # and what is underneath
    b = B.Body(B.path([hold(p, 700, 1040) for p in B.bezier([at(420, -800, 60), at(80, -930, 40), at(-420, -900, 0), at(-760, -720, -60)], 30)], 30), [(0, 20), (0.2, 74), (0.5, 88), (1, 14)], [(0, 24), (0.2, 82), (0.5, 96), (1, 16)], back=Y)
    skin(w, b, 24, 40, 18, lambda s, f, i, q: ("hunter", SEA if i % 5 else W.BLUE))
    e, d = b.path(1.0), W.unit(b.path(1.0) - b.path(0.95))
    side = W.unit(np.cross(d, Z))
    for t in (-1, 1):
        w.part = "hunter"
        w.rod([hold(e + d * (20 + 0.45 * r) + side * t * r, 480, 1125) for r in (24, 64, 104, 144, 184)], 40, 16, 40, SEA, normal=Z, taper=lambda u: 1.2 - 0.7 * u)


def build(w):
    b = fish(w)
    wings(w, b)
    sea(w)
    B.first(w, "eye", "lip", "gill", "tail", "fin", "wing", "back wing", "wing skin", "back wing skin", "face", "line", "back", "belly", "ring", "hunter", "crest", "sea")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(-420, 470, 960).tolist(), "target": at(0, 40, 0).tolist(), "fov": 114},
    "face": {"pos": at(-1020, 460, 440).tolist(), "target": at(-560, 480, 0).tolist(), "fov": 96},
    "above": {"pos": at(-200, 1130, 200).tolist(), "target": at(0, 300, 0).tolist(), "fov": 112},
    "rings": {"pos": at(900, -330, 640).tolist(), "target": at(340, -300, 0).tolist(), "fov": 104},
}
FLORA = [
    {"species": "GiantKelp", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.0},
    {"species": "SeaFan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "TableCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "TubeSponge", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Flyingfish", "Time"), ("Marlin", "Charge"), ("Tern", "Space"), ("Mola", "Mass"))]
HIVES = []
