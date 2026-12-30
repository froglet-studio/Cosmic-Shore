"""A cassowary and his four chicks. Their mother has gone; it is he who does this part, for nine months.

He is the most dangerous bird there is. He is being very careful where he puts his feet.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import Bigger, ball, skin
import room
import world as W

KEY = "cassowary"
SEED = 661
NAME = "Mind Your Father"
DESCRIPTION = "A cassowary is standing over the core as if it had just hatched, and his four striped chicks are all going different ways. Fly in under his feathers, up the bare neck to the helmet, and back down to the claw that nobody argues with. Count the chicks. He is."
PARTS = {"nucleus": "Everybodyacross", "membrane": "Oldshoe", "cytoplasm": ("Hatchery", "even"), "sky": "Twentytofive"}
ORIGIN = {
    "maker": "a living cassowary, left in charge",
    "today": "a creature's young look after themselves",
    "needs": "a parent: small ones that wander off a little way and run back under a big one, which is gentle with them and with nobody else",
}
Y = W.unit(np.array([0.0, 0.98, 0.18]))
Z = W.unit(np.array([0.98, 0.0, 0.18]) - Y * (np.array([0.98, 0.0, 0.18]) @ Y))
X = np.cross(Y, Z)
NECK, PLUME, HORN = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def plumage(w):
    """Not feathers so much as hair. It hangs in long strands over the core like a thatch."""
    rows = ((0.30, 13, 300), (0.62, 24, 380), (0.92, 32, 430), (1.20, 38, 430), (1.46, 42, 400))
    for r, (t0, n, L) in enumerate(rows):
        for j in range(n):
            f = 2 * math.pi * (j + 0.5 * (r % 2)) / n
            if abs(((f + math.pi) % (2 * math.pi)) - math.pi) < (0.62 if r > 2 else 0.45 if r == 2 else 0) and r > 1:
                continue                                                    # parted in front, so that you can see what he is minding
            d0 = Z * math.cos(f) + X * math.sin(f)
            R0 = 560 + 18 * r
            k = int(L / 46)
            P = []
            for i in range(k + 1):
                t = t0 + (L * i / k) / (R0 + 40)
                P.append((Y * math.cos(t) + d0 * math.sin(t)) * (R0 + 10 + 34 * (i / k) + 12 * math.sin(j * 1.9 + i * 0.7)) * (1.0 + 0.10 * abs(math.sin(f))))
            w.part = "plume"
            w.rod(P, 40 - 2 * r, 14, 46, W.BLUE if (j + r) % 6 == 0 else PLUME, normal=W.unit(P[len(P) // 2]), taper=lambda u: 1.2 - 0.6 * u)
    w.part = "back"
    for q, d in enumerate(W.fibonacci(260)):
        if d[1] > 0.30:
            w.plate(d * 540, d, W.unit(np.cross(d, X) + Y * 1e-3), (52, 14, 52), PLUME)


def neck(w):
    c = B.path(B.bezier([at(-60, 540, 100), at(-330, 680, 260), at(-270, 900, 190), at(60, 690, 320)], 40), 30)
    body = B.Body(c, [(0, 108), (0.4, 72), (0.8, 60), (1, 74)], [(0, 108), (0.4, 72), (0.8, 60), (1, 76)], back=X)
    skin(w, body, 15, 34, 17, lambda s, f, i, q: ("neck", W.BLUE if (i + q) % 6 == 0 else NECK))
    h = at(150, 680, 380)
    w = Bigger(w, h, 1.30)
    look = W.unit(X * 0.93 - Y * 0.16 + Z * 0.30)
    up = W.unit(Y - look * (Y @ look))
    x = np.cross(up, look)
    for m in (-1, 1):
        o = W.unit(x * m + look * 0.25 + up * 0.1)
        w.part = "eye"
        w.plate(h + x * m * 92 + up * 14 + look * 30, o, up, (40, 16, 40), W.BLUE)
        w.ring(h + x * m * 78 + up * 14 + look * 30, o, 42, 24, 17, 10, HORN, face="axis")
        w.part = "wattle"                                                  # two red drops at the throat
        P = [h - up * (74 + e) + x * m * (26 + 0.15 * e) + look * 20 for e in (0, 40, 82, 124, 160)]
        w.rod(P, 36, 32, 40, HORN, normal=look, taper=lambda u: 0.7 + 0.7 * math.sin(math.pi * (0.2 + 0.7 * u)))
    w.part = "head"
    ball(w, h, (x, up, look), (80, 78, 110), 84, (34, 16, 34), NECK)
    for s_, L in ((1, 186), (-1, 160)):
        w.part = "bill"
        w.rod([h + look * (94 + e) + up * (s_ * 15 - 10 - 0.0010 * e * e) for e in np.linspace(0, L, 5)], 62, 26, L / 4 * 0.95, HORN if s_ > 0 else W.BLUE, normal=up, taper=lambda u: 1.15 - 0.80 * u)
    w.part = "helmet"                                                      # nobody knows what it is for, and nobody has asked twice
    for i in range(8):
        t = (i + 0.5) / 8
        a = -1.0 + 1.9 * t
        for j in range(4):
            r = 92 + 40 * j
            if j > 1 + 3.0 * math.sin(math.pi * min(1, 0.1 + 0.85 * t)):
                continue
            p = h + look * math.sin(a) * r * 0.85 + up * (20 + math.cos(a) * r)
            if np.linalg.norm(h + (p - h) * 1.30) < 1130:
                for m in (-1, 1):
                    w.plate(p + x * m * (30 - 6 * j), W.unit(x * m + up * 0.12 * j), W.unit(p - h), (r * 1.9 / 8 * 0.95, 17, 37), HORN if (i + j) % 5 else W.BLUE)


def legs(w):
    for m, foot in ((-1, at(-400, -900, 330)), (1, at(470, -880, -40))):
        knee = at(m * 560, -560, -120 if m > 0 else 60)
        thigh = B.Body(B.path([at(m * 640, -40, -160), at(m * 660, -300, -60), knee], 20), [(0, 118), (1, 58)], [(0, 118), (1, 58)], back=Z)
        w.part = "thigh"
        B.tufts(w, thigh, 9, 46, lambda s, f, i, q: PLUME, along=1, out=0.1, long=1.5, thick=16, seed=3 + m)
        shin = B.Body(B.path([knee, (knee + foot) / 2, foot], 16), [(0, 54), (0.5, 42), (1, 46)], [(0, 54), (0.5, 42), (1, 46)], back=Z)
        skin(w, shin, 10, 38, 17, lambda s, f, i, q: ("shin", W.BLUE if i % 3 == 2 else HORN))
        for j, a in enumerate((-0.55, 0.0, 0.55)):
            g = W.unit(Z * math.cos(a) + X * math.sin(a) - Y * 0.10)
            w.part = "toe"
            w.rod([hold(foot + g * e, 480, 1120) for e in (24, 66, 108, 150)], 40, 34, 42, HORN, normal=Y)
            L = 210 if (j == (2 if m < 0 else 0)) else 80                  # the inside one
            w.part = "claw"
            w.rod([hold(foot + g * (176 + e) + Y * 0.0016 * e * (L - e), 480, 1140) for e in np.linspace(0, L, 5 if L > 100 else 3)], 24, 22, L / (4 if L > 100 else 2) * 0.92, W.BLUE, normal=Y, taper=lambda u: 1.3 - 0.9 * u)


def chick(w, c, look, k, seed):
    """Striped along, from end to end, like a humbug."""
    z = W.unit(look * at(1, 0, 1))
    x = np.cross(Y, z)
    body = B.Body(B.path([c - z * 92 * k, c, c + z * 74 * k + Y * 20 * k, c + z * 110 * k + Y * 92 * k, c + z * 134 * k + Y * 150 * k], 24), [(0, 22 * k), (0.3, 66 * k), (0.55, 54 * k), (0.78, 30 * k), (1, 34 * k)], [(0, 22 * k), (0.3, 60 * k), (0.55, 50 * k), (0.78, 30 * k), (1, 34 * k)], back=Y)
    skin(w, body, 13, 24 * k, 14, lambda s, f, i, q: ("chick", W.BLUE if int(abs(f) * 2.6 + 0.5) % 2 else HORN))
    h = c + z * 146 * k + Y * 176 * k
    w.part = "chick head"
    ball(w, h, (x, Y, z), (36 * k, 34 * k, 42 * k), 30, (24 * k, 13, 24 * k), HORN)
    w.rod([h + z * e * k - Y * 4 * k for e in (52, 82)], 22 * k, 15 * k, 28 * k, NECK, normal=Y)
    for m in (-1, 1):
        w.part = "chick leg"
        f = c - Y * 150 * k + z * (30 * m) * k + x * m * 30 * k
        w.rod([c - Y * 62 * k + x * m * 30 * k, (c - Y * 62 * k + x * m * 30 * k + f) / 2 - z * 12 * k, f, f + z * 44 * k], 14 * k, 13, 42 * k, NECK, normal=x)


def floor(w):
    rm = D.Room(w)
    n = 0
    for i in range(1300):
        a, r = i * W.GOLDEN, 830 * math.sqrt((i + 0.5) / 1300)
        p = at(r * math.cos(a), -950 + 0.00026 * r * r, r * math.sin(a))
        if not 620 < np.linalg.norm(p) < 1125 or not rm.free(p, 60, 4):
            continue
        g = W.unit(X * math.cos(i * 2.1) + Z * math.sin(i * 2.1))
        s_ = np.cross(Y, g)
        for j, wd in enumerate((24, 44, 46, 26)):
            for m in (-1, 1):
                w.part = "leaf"
                w.plate(p + g * (j - 1.5) * 36 + s_ * m * (wd * 0.5 + 3), W.unit(Y - s_ * m * 0.3), g, (wd, 13, 32), W.BLUE if n % 4 == 0 else NECK)
        rm.see()
        n += 1
        if n >= 95:
            break


def build(w):
    neck(w)
    legs(w)
    chick(w, at(140, -700, 600), at(0.9, 0, 0.5), 1.25, 1)
    chick(w, at(-690, -640, 340), at(-0.4, 0, 0.9), 1.15, 2)
    chick(w, at(760, -590, 330), at(-0.8, 0, 0.6), 1.15, 3)
    chick(w, at(-150, -740, 420), at(-0.9, 0, 0.35), 1.05, 4)
    plumage(w)
    floor(w)
    B.first(w, "eye", "helmet", "bill", "wattle", "head", "neck", "claw", "toe", "shin", "chick", "chick head", "chick leg", "plume", "thigh", "back", "leaf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1165).tolist(), "target": at(0, 0, 0).tolist(), "fov": 110},
    "head": {"pos": at(160, 640, 1080).tolist(), "target": at(120, 700, 340).tolist(), "fov": 96},
    "chicks": {"pos": at(60, -480, 1080).tolist(), "target": at(40, -660, 300).tolist(), "fov": 98},
    "side": {"pos": at(1010, 240, 520).tolist(), "target": at(0, 100, 60).tolist(), "fov": 100},
}
FLORA = [
    {"species": "TreeFern", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Heliconia", "element": "Charge", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Fiddlehead", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Anthurium", "element": "Space", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ostrich", "Mass"), ("Macaw", "Space"), ("TreeFrog", "Charge"), ("Butterfly", "Time"))]
HIVES = []
