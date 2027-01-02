"""A dolphin at the top of a leap, with the core underneath it, and her calf half a second behind.

The sea is still coming off her tail. In front of her the water is flat, and there is a ring on it already where she is going to land.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "dolphins"
SEED = 389
NAME = "Clean Over"
DESCRIPTION = "A dolphin has jumped the core, with her calf beside her and a third one following. Fly the same leap, out of the splash they came from, along her back past the fin, and down with her to the flat water on the other side."
PARTS = {"nucleus": "Allofyouacross", "membrane": "Highdive", "cytoplasm": ("Underice", "arches"), "sky": "Tallships"}
ORIGIN = {
    "maker": "three living dolphins, and nobody making them do it",
    "today": "everything in a cell moves in order to eat or not to be eaten",
    "needs": "play: a creature that has eaten enough and goes over the core for no reason, with others copying whoever did it last",
}
Y = W.unit(np.array([0.03, 0.99, 0.07]))
Z = W.unit(np.array([-0.94, 0.0, -0.33]) - Y * (np.array([-0.94, 0.0, -0.33]) @ Y))    # toward the open side
X = np.cross(Y, Z)                                                          # the way they are going
BACK, BELLY, SEA = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def fin(w, root, g, tip, wide, thick, team, rows=6):
    """A swept fin: ribs across from a root line to a tip, each a little further back."""
    o = W.unit(np.cross(g, tip))
    for i in range(rows):
        t = (i + 0.5) / rows
        wd = wide * (1 - t) ** 0.7 + 18
        c = root + tip * t - g * (0.42 * np.linalg.norm(tip) * t * t)
        for q in range(3):
            w.plate(c + g * (q - 1) * wd * 0.33, o, W.unit(tip), (wd * 0.31, thick, np.linalg.norm(tip) / rows * 0.94), W.BLUE if q == 2 and i % 2 == 0 else team)


def dolphin(w, a0, a1, R, z0, z1, k, rows, tag=""):
    """Tail at angle `a0`, beak at `a1`, along an arc of radius `R` over the core. `k` is the size of the body."""
    ang = lambda s: a0 + (a1 - a0) * s
    side = lambda s: z0 + (z1 - z0) * s
    path = B.path(np.array([at(R * math.cos(ang(s)), R * math.sin(ang(s)), side(s)) for s in np.linspace(0, 1, 60)]))
    body = B.Body(path, [(0, 24 * k), (0.10, 40 * k), (0.35, 118 * k), (0.60, 160 * k), (0.80, 132 * k), (0.90, 92 * k), (1, 58 * k)],
                  [(0, 44 * k), (0.10, 62 * k), (0.35, 140 * k), (0.60, 180 * k), (0.80, 146 * k), (0.90, 108 * k), (1, 52 * k)])
    c, g, o, b = body.frame(1.0)
    w.part = tag + "beak"
    for up in (1, -1):
        L = (190 if up > 0 else 172) * k
        n = 5
        for i in range(n):
            t = (i + 0.5) / n
            wd = 66 * k * (1 - 0.45 * t)
            for q in (-1, 0, 1):
                w.plate(c + g * (L * t + 8) + o * up * (20 - 5 * t) * k - o * 6 * k + b * q * wd * 0.52, W.unit(o * up + b * q * 0.75), g, (wd * 0.52, max(8, 14 * k), L / n * 0.90), BACK if up > 0 else BELLY)
    for m in (-1, 1):
        w.part = tag + "eye"
        p, n = body.at(0.895, m * 1.62, 7), body.out(0.895, m * 1.62)
        w.ring(p + n * 4, n, max(14, 25 * k), 18 * k + 3, 14, 8, SEA, face="axis")
        w.plate(p + n * 12, n, g, (20 * k + 3, 11, 20 * k + 3), W.BLUE)
        w.part = tag + "smile"
        for i in range(5):
            s = 0.985 - 0.020 * i
            w.plate(body.at(s, m * (1.95 - 0.055 * i), 8), body.out(s, m * 1.9), g, (12 * k + 2, 12, 34 * k), W.BLUE)
    w.part = tag + "skin"
    line = lambda s: 1.72 + 0.32 * math.sin(math.pi * min(1, max(0, (s - 0.12) / 0.8)) * 1.0) - (0.28 if s > 0.9 else 0)
    body.lay(w, rows, 40 * max(0.72, k), lambda s, f, i, q: BELLY if abs(f) > line(s) else W.BLUE if abs(abs(f) - line(s) + 0.22) < 0.13 and i % 2 else BACK, thick=22, stagger=1.0)
    w.part = tag + "fin"
    c, g, o, b = body.frame(0.52)
    fin(w, body.at(0.53, 0, 2), g, o * 185 * k - g * 30 * k, 190 * k, max(9, 16 * k), BACK)
    for m in (-1, 1):
        r0 = body.at(0.74, m * 2.05, 2)
        fin(w, r0, g, (b * m * 0.75 - o * 0.42 - g * 0.35) * 235 * k, 118 * k, max(9, 15 * k), BACK)
    w.part = tag + "fluke"
    c, g, o, b = body.frame(0.0)
    for m in (-1, 1):
        fin(w, c - g * 26 * k + b * m * 16 * k, g, (b * m - g * 0.12) * 270 * k, 150 * k, max(9, 16 * k), BACK, 7)
    return body


def pod(w):
    she = dolphin(w, math.radians(172), math.radians(13), 800, -30, 0, 1.0, 40)
    calf = dolphin(w, math.radians(147), math.radians(62), 800, 330, 420, 0.52, 21, "calf ")
    late = dolphin(w, math.radians(196), math.radians(96), 800, -400, -430, 0.74, 25, "far ")
    for b, s in ((she, 0.3), (she, 0.7), (late, 0.5)):
        w.sow(b.at(s, 0, 16), b.out(s, 0), W.CLIMB)


OUT = W.unit(at(-0.80, -0.62, 0.02))                                       # where they left the water
IN = W.unit(at(0.76, -0.66, 0.02))                                         # and where they will meet it again


def sea(w):
    """Two sets of rings, one from where they came out and one from where they will go in, crossing in the middle."""
    rm = D.Room(w)
    w.part = "sea"
    pole = -Y
    u, v = W.tangent_pair(pole)
    n = 0
    for i in range(23):
        t = 0.03 + 0.052 * i
        r = 1130 * math.sin(t)
        m = max(6, int(2 * math.pi * r / 62))
        for k in range(m):
            a = 2 * math.pi * (k + 0.5 * (i % 2)) / m
            d = pole * math.cos(t) + (u * math.cos(a) + v * math.sin(a)) * math.sin(t)
            x, y = math.acos(min(1, d @ OUT)), math.acos(min(1, d @ IN))
            h = 1.0 * math.cos(16 * x) * math.exp(-1.0 * x) + 0.7 * math.cos(16 * y) * math.exp(-1.7 * y)
            if x < 0.13:
                continue
            p = d * (1122 - 34 * h)
            near = OUT if x < y else IN
            g = W.unit(near - d * (near @ d))
            s = np.cross(d, g)
            tilt = 0.55 * math.sin(16 * min(x, y))
            if rm.free(p, 26, 4):
                w.plate(p, W.unit(-d + g * tilt), s, (50, 9, 53), W.BLUE if h > 0.40 else SEA)
                if n % 70 == 0:
                    w.sow(p - d * 26, -d, W.CLIMB)
                n += 1


def splash(w):
    """The crown of water they came up through, still standing, and what runs off the tail back down into it."""
    u, v = W.tangent_pair(-OUT)
    root = OUT * 1100
    w.part = "crown"
    for ring_, (r0, tall, n, out) in enumerate(((150, 300, 17, 0.55), (105, 420, 11, 0.28))):
        for k in range(n):
            a = 2 * math.pi * (k + 0.5 * ring_) / n
            d = u * math.cos(a) + v * math.sin(a)
            h = tall * (0.72 + 0.28 * math.sin(k * 2.6 + ring_))
            P = [root + d * (r0 + out * L * (L / h)) - OUT * L for L in np.linspace(10, h, 8)]
            P = [p for p in P if 480 < np.linalg.norm(p) < 1135]
            if len(P) > 2:
                w.rod(P, 46, 15, h / 7.6, W.BLUE if k % 4 == 0 else SEA, normal=d, taper=lambda t: 1.15 - 0.75 * t)
                tip = P[-1] + d * 34 - OUT * 16
                w.ring(tip, d, 14, 16, 13, 6, SEA)
    rm = D.Room(w)
    w.part = "drip"
    for k in range(60):
        t = (k * 0.618) % 1
        a = math.radians(212 - 60 * t)
        z = 230 * math.sin(k * 2.4) * (0.4 + 0.6 * t)
        r = 790 + 130 * math.cos(k * 1.7)
        p = at(r * math.cos(a), r * math.sin(a), z)
        if not 480 < np.linalg.norm(p) < 1120 or not rm.free(p, 26, 5):
            continue
        g = W.unit(-Y + X * 0.4)
        w.rod([p + g * L for L in (0, 26, 50)], 15, 14, 24, SEA if k % 3 else W.BLUE, normal=Z, taper=lambda t: 0.6 + 0.6 * t)
        rm.see()


def build(w):
    pod(w)
    splash(w)
    sea(w)
    B.first(w, "eye", "calf eye", "far eye", "smile", "beak", "calf beak", "far beak", "fin", "calf fin", "far fin", "fluke", "calf fluke", "far fluke")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 5, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 60, 1110).tolist(), "target": at(0, 40, 0).tolist(), "fov": 108},
    "head": {"pos": at(560, 330, 800).tolist(), "target": at(620, 330, 0).tolist(), "fov": 92},
    "leap": {"pos": at(-960, -80, 460).tolist(), "target": at(120, 420, 0).tolist(), "fov": 100},
    "landing": {"pos": at(860, -380, 520).tolist(), "target": at(-60, 200, -60).tolist(), "fov": 104},
}
FLORA = [
    {"species": "Elkhorn", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "GiantKelp", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.0},
    {"species": "SeaFan", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "MermaidCup", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Flyingfish", "Mass"), ("Minnow", "Time"), ("Tern", "Space"), ("Turtle", "Charge"))]
HIVES = []
