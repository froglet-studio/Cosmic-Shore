"""A stingray going up past the core with its underside to the pilot, and on it what everybody takes for a face.

Those are its nostrils. The eyes are on the other side, and they saw you some time ago.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "stingray"
SEED = 547
NAME = "That Is Not Its Face"
DESCRIPTION = "A stingray is going up past the core with its pale side to you, smiling. Those are its nostrils. Fly up the middle over the gills, round the rippling edge of a wing and down the other side, where the eyes are, then follow the tail to the sting."
PARTS = {"nucleus": "Submarine", "membrane": "Starfish", "cytoplasm": ("Jelly", "streams"), "sky": "Trench"}
ORIGIN = {
    "maker": "a living stingray, getting up off the sand",
    "today": "a creature looks the same to its prey as it does to itself",
    "needs": "a creature with two sides: one that the world below sees and trusts, and one that is watching",
}
Y = W.unit(np.array([0.10, 0.98, 0.10]))
Z = W.unit(np.array([0.30, 0.0, 0.95]) - Y * (np.array([0.30, 0.0, 0.95]) @ Y))
X = np.cross(Y, Z)
BELLY, BACK, TRIM = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
EDGE = np.array([(-640, 150), (-560, 270), (-400, 520), (-160, 850), (60, 1010), (230, 960), (430, 760), (640, 480), (790, 260), (900, 40)], float)


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def half(y):
    return float(np.interp(y, EDGE[:, 0], EDGE[:, 1]))


def sheet(x, y):
    """How far behind the core the ray is at (x, y): it is cupped round the core, and its wings are in mid beat."""
    u = abs(x) / 1000
    return -560 * math.exp(-(x * x + y * y) / 760 ** 2) - 30 + 170 * u * u * math.sin(y / 150 + 0.6) + 190 * u


def on(x, y, out=0.0):
    e = 6.0
    gx, gy = (sheet(x + e, y) - sheet(x - e, y)) / (2 * e), (sheet(x, y + e) - sheet(x, y - e)) / (2 * e)
    n = W.unit(at(-gx, -gy, 1))
    return at(x, y, sheet(x, y)) + n * out, n


def disc(w):
    step = 41.0
    rows = int(1540 / step)
    for i in range(rows):
        y = -632 + step * (i + 0.5)
        h = half(y)
        m = max(1, int(2 * h / step))
        for q in range(m):
            x = (q + 0.5 - m / 2) * 2 * h / m
            u = abs(x) / h
            thick = 74 * (1 - u ** 2) ** 0.6 * math.exp(-((y - 120) / 620) ** 2) + 10
            rim = h - abs(x) < 74 or y > 820
            for side in (1, -1):
                p, n = on(x, y, side * thick)
                if not 430 < np.linalg.norm(p) < 1150:
                    continue
                along = W.unit(on(x, y + 8)[0] - on(x, y - 8)[0])
                wd = 2 * h / m
                w.part = "belly" if side > 0 else "back"
                spot = side < 0 and (int(x // 82) * 5 + int(y // 82) * 3) % 7 == 0
                w.plate(p, n * side, along, (wd * 0.90, 15, step * 0.90), TRIM if rim else W.BLUE if spot else BELLY if side > 0 else BACK)


def line(w, part, pts, wide, thick, step, dom, out):
    P = [on(x, y, out)[0] for x, y in pts]
    w.part = part
    w.rod(W.resample(np.array(P), step), wide, thick, step, dom, normal=lambda p: on(p @ X, p @ Y)[1])


def underside(w):
    line(w, "smile", [(x, 590 + 0.0026 * x * x) for x in np.linspace(-232, 232, 50)], 50, 30, 30, TRIM, 112)
    line(w, "lip", [(x, 540 + 0.0022 * x * x) for x in np.linspace(-170, 170, 40)], 20, 22, 30, W.BLUE, 106)
    for m in (-1, 1):
        p, n = on(m * 140, 752, 88)                                        # the nostrils, which look like eyes
        w.part = "nostril"
        w.plate(p + n * 14, n, Y, (48, 18, 48), W.BLUE)
        w.ring(p + n * 8, n, 60, 34, 22, 13, TRIM, face="axis")
        w.part = "gill"
        for j in range(5):
            y = 400 - 62 * j
            x = 330 - 13 * j
            line(w, "gill", [(m * (x + 1.0 * t), y + 16 * math.sin(t / 34)) for t in np.linspace(-62, 62, 14)], 22, 24, 31, TRIM, 98)
    for m in (-1, 1):                                                      # the small fins by the tail
        for j in range(9):
            f = m * (0.35 + 0.17 * j)
            d = X * math.sin(f) - Y * math.cos(f)
            root = at(m * 90, -610, -330)
            w.part = "small fin"
            w.rod([hold(root + d * e, 480) for e in (20, 66, 112, 158, 200 - 8 * abs(j - 4))], 34, 13, 44, TRIM if j in (0, 8) else BELLY, normal=Z)


def topside(w):
    for m in (-1, 1):                                                      # the eyes, on the other side, up on their own humps
        p, n = on(m * 190, 560, -92)
        w.part = "eye"
        w.plate(p - n * 76, -n, Y, (46, 18, 46), W.BLUE)
        for i, r in enumerate((44, 66, 84)):
            w.ring(p - n * (70 - 26 * i), -n, r, 26, 18, (12, 16, 20)[i], (TRIM, BACK, BACK)[i], face="axis")
        p, n = on(m * 225, 440, -92)
        w.part = "breath"
        w.ring(p - n * 14, -n, 38, 24, 18, 10, TRIM, face="axis")
    w.part = "thorn"
    for i in range(16):
        p, n = on(0, 470 - 62 * i, -84)
        w.rod([p - n * e for e in (4, 34, 60)], 20, 20, 28, TRIM, normal=Y, taper=lambda u: 1.2 - 0.8 * u)


def lash(w):
    P = B.bezier([at(0, -620, -330), at(40, -860, -330), at(-60, -1010, 0), at(-420, -930, 300), at(-760, -690, 330), at(-980, -330, 260)], 160)
    P = W.resample(np.array([hold(p, 480, 1130) for p in P]), 34)
    for i in range(1, len(P) - 1):
        r = 40 * (1 - i / len(P)) ** 0.7 + 9
        w.part = "tail"
        w.ring(P[i], W.unit(P[i + 1] - P[i - 1]), r, 29, 14, 7 if r > 26 else 5, W.BLUE if i % 6 == 0 else BACK if i % 6 < 4 else TRIM)
    i = int(len(P) * 0.52)
    g = W.unit(P[i + 1] - P[i - 1])
    o = W.unit(Y - g * (g @ Y))
    w.part = "sting"
    Q = [P[i] + g * e + o * (34 + 0.40 * e) for e in np.linspace(0, 260, 8)]
    w.rod(Q, 30, 24, 36, TRIM, normal=o, taper=lambda u: 1.3 - 1.0 * u)
    for j in range(6):
        for m in (-1, 1):
            b = W.unit(np.cross(o, g)) * m
            w.plate(P[i] + g * (30 + 34 * j) + o * (46 + 0.4 * (30 + 34 * j)) + b * (23 - 1.5 * j), o, W.unit(b - g * 0.9), (11, 12, 32), TRIM)


def sand(w):
    """The sand it got up from: ripples, and among them its own shape where it was lying."""
    for i in range(27):
        z = -640 + 58 * i
        P = []
        for x in np.linspace(-980, 980, 120):
            y = -690 - 0.00020 * x * x + 20 * math.sin(x / 130 + i * 0.5)
            P.append(at(x, y, z + 26 * math.sin(x / 170 + i * 0.35)))
        run = []
        for p in list(P) + [None]:
            ok = p is not None and 560 < np.linalg.norm(p) < 1135 and abs(abs(p @ X - 120) - 0.52 * half((p @ Z - 90) * -1.25)) > 24
            if ok:
                run.append(p)
                continue
            if len(run) > 5:
                w.part = "sand"
                w.rod(W.resample(np.array(run), 50), 25, 15, 50, BELLY if i % 4 == 1 else W.BLUE, normal=Y)
            run = []
    rm = D.Room(w)
    n = 0
    for i in range(700):                                                   # what it stirred up, hanging behind it in curls
        a = i * W.GOLDEN
        t = ((i * 0.61803) % 1)
        p = at(620 * math.sin(a) + 160 * math.sin(6 * t), -640 + 330 * t, 330 + 420 * math.cos(a * 1.3))
        if not 540 < np.linalg.norm(p) < 1100 or not rm.free(p, 32, 3):
            continue
        w.part = "grain"
        w.plate(p, W.unit(p), X, (17, 13, 17), TRIM if n % 3 else W.BLUE)
        rm.see()
        n += 1
        if n > 150:
            break


def build(w):
    disc(w)
    underside(w)
    topside(w)
    lash(w)
    sand(w)
    B.first(w, "smile", "nostril", "gill", "lip", "eye", "breath", "thorn", "sting", "tail", "small fin", "belly", "back")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 60, 1150).tolist(), "target": at(0, 190, 0).tolist(), "fov": 102},
    "smile": {"pos": at(60, 520, 720).tolist(), "target": at(0, 650, -200).tolist(), "fov": 96},
    "back": {"pos": at(330, 640, -1000).tolist(), "target": at(-60, 330, -200).tolist(), "fov": 104},
    "sting": {"pos": at(-420, -480, 1020).tolist(), "target": at(-300, -560, 0).tolist(), "fov": 100},
}
FLORA = [
    {"species": "Halimeda", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "GiantKelp", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.0},
    {"species": "SeaPen", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaFan", "element": "Mass", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Stingray", "Mass"), ("Stingray", "Time"), ("Scallop", "Charge"), ("Crab", "Space"))]
HIVES = []
