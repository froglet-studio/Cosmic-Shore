"""A crocodile coming out of its egg, with the core for the yolk it has lived on.

The shell is cracked open at the top and split down one side. The young one is still wound round the core inside, and its head has
just come out over the edge. The rest of the clutch lies round about in the nest, some of them already calling.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "hatching"
SEED = 193
NAME = "Hatching"
DESCRIPTION = "A crocodile is coming out of its egg, still wound round the core. Drop in through the broken shell, follow the coil of its tail inside, and leave by the crack."
PARTS = {"nucleus": "Worldturtle", "membrane": "Rainforest", "cytoplasm": ("Nesting", "even"), "sky": "Tyrants"}
ORIGIN = {
    "maker": "a living crocodile that buried her eggs round something warm, so they would hatch without her",
    "today": "a new creature simply appears, full made",
    "needs": "eggs: a thing that lies still for a while, can be broken early, and opens from the inside",
}
Y = W.unit(np.array([0.28, 0.95, 0.10]))
Z = W.unit(np.array([0.20, 0.0, 0.98]) - Y * (np.array([0.20, 0.0, 0.98]) @ Y))      # the side that has split
X = np.cross(Y, Z)
CROC, SHELL, SKIN = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
A = np.array([800.0, 930.0, 800.0])


def cyl(a, y, q):
    return (Z * math.cos(a) + X * math.sin(a)) * q + Y * y


COIL = B.Body(lambda s: cyl(-5.2 + 6.9 * s, -430 + 640 * s ** 1.5 + 50 * math.sin(4 * s), 640 - 190 * max(0, s - 0.72) * 0.6 - 70 * (1 - s) ** 2),
              [(0, 10), (0.18, 40), (0.42, 80), (0.60, 126), (0.80, 134), (0.93, 104), (1, 92)],
              [(0, 16), (0.18, 48), (0.42, 78), (0.60, 104), (0.80, 108), (0.93, 90), (1, 84)])
END, GO = COIL.path(1.0), COIL.frame(1.0)[1]
LOOK = W.unit(cyl(-1.35, 0, 1) * 0.97 + Y * 0.10)      # across the opening, not at the wall
CROWN = W.unit(Y - LOOK * (Y @ LOOK))
SIDE = np.cross(CROWN, LOOK)
HC = cyl(1.20, 800, 330)
NECK = B.Body(B.path([END - GO * 20, END + GO * 170 + Y * 110, HC - LOOK * 260 - Y * 60, HC - LOOK * 60], 50), [(0, 92), (0.5, 90), (1, 118)], [(0, 84), (0.5, 84), (1, 96)])


def shell(d):
    q = np.array([d @ X, d @ Y, d @ Z])
    r = 1 / math.sqrt((q * q / (A * A)).sum())
    n = q / (A * A)
    return d * r, W.unit(X * n[0] + Y * n[1] + Z * n[2])


def broken(d):
    """How far inside the hole a direction lies: above 0 the shell is gone. The edge is a row of teeth, as broken shell is."""
    a = math.atan2(d @ X, d @ Z)
    lat = math.asin(max(-1, min(1, d @ Y)))
    jag = 0.10 * abs(((a * 11 / math.tau) % 1) * 2 - 1) + 0.07 * abs(((a * 17 / math.tau + 0.3) % 1) * 2 - 1)
    top = lat - (0.74 + jag - 0.20 * math.cos(a - 1.0))
    half = 0.62 * max(0, (lat + 0.62) / 1.3) ** 0.7 if lat > -0.62 else 0
    split = half * (0.75 + 0.6 * abs(((lat * 3.4) % 1) * 2 - 1)) - abs((a + 0.25 * math.sin(3 * lat) + math.pi) % math.tau - math.pi)
    return max(top, split)


def egg(w):
    w.part = "shell"
    rows = 40
    for i in range(rows):
        th = math.pi * (i + 0.5) / rows
        n = max(5, int(round(math.tau * math.sin(th) * 815 / 72)))
        for k in range(n):
            a = (k + 0.5 * (i % 2)) * math.tau / n
            d = Y * math.cos(th) + (Z * math.cos(a) + X * math.sin(a)) * math.sin(th)
            b = broken(d)
            if b > 0:
                continue
            p, nrm = shell(d)
            g = W.unit(np.cross(np.cross(nrm, Y), nrm))
            w.plate(p, nrm, g, (math.tau * math.sin(th) * 815 / n * 0.93, 11, math.pi * 870 / rows * 0.95), W.BLUE if b > -0.055 else SHELL)
    w.part = "membrane"                                  # the skin inside the shell, hanging in rags from the edge
    for k in range(34):
        a = k * math.tau / 34
        lo, hi = -0.6, 1.5
        for _ in range(18):                              # find the edge above this angle
            mid = (lo + hi) / 2
            d = Y * math.sin(mid) + (Z * math.cos(a) + X * math.sin(a)) * math.cos(mid)
            lo, hi = (lo, mid) if broken(d) > 0 else (mid, hi)
        d = Y * math.sin(lo) + (Z * math.cos(a) + X * math.sin(a)) * math.cos(lo)
        p, nrm = shell(d)
        g = W.unit(-nrm * 0.7 - Y * 0.8)
        L = 90 + 90 * ((k * 0.618) % 1)
        w.rod([p - nrm * 18 + g * L * t + Y * -26 * t * t for t in np.linspace(0, 1, 5)], 58, 12, 34, SKIN, normal=nrm, taper=lambda t: 1.1 - 0.8 * t)


def scutes(w, body, rows, first=0.0, last=1.0):
    """Two keels of upright plates down the back, joining into one on the tail."""
    w.part = "scute"
    for i in range(rows):
        s = first + (last - first) * (i + 0.5) / rows
        c, z, o, b = body.frame(s)
        size = body.wide(s)
        for f in ((-0.52, 0.52) if size > 74 else (0.0,)):
            q = body.out(s, f)
            w.plate(body.at(s, f, 5 + size * 0.17), np.cross(q, z), W.unit(q - z * 0.5), (body.length(40) * (last - first) / rows * 0.68, 13, size * 0.44), W.BLUE)


def croc(w):
    band = lambda s, f, i, k: SKIN if abs(f) > 1.75 else CROC
    w.part = "body"
    COIL.lay(w, 78, 40, band, thick=30, stagger=0.5, first=0.015)
    NECK.lay(w, 9, 42, band, thick=26, stagger=0.5)
    scutes(w, COIL, 62, 0.08, 1.0)
    scutes(w, NECK, 7)
    w.part = "head"
    skull = B.Body(lambda s: HC + LOOK * (-110 + 260 * s), [(0, 108), (0.4, 142), (0.75, 124), (1, 92)], [(0, 84), (0.4, 92), (0.75, 72), (1, 48)], back=CROWN)
    skull.lay(w, 7, 36, band, thick=13, stagger=0.5)
    for j, (h, tilt, dom) in enumerate(((14, 0.20, CROC), (-46, -0.34, SKIN))):
        g = W.unit(LOOK + CROWN * tilt)                 # the two jaws, open: it is calling
        up = W.unit(CROWN - g * (CROWN @ g)) * (1 if j == 0 else -1)
        root = HC + LOOK * 130 + CROWN * h
        jaw = B.Body(lambda t: root + g * 300 * t, [(0, 100), (0.35, 76), (0.7, 60), (0.88, 68), (1, 40)], [(0, 38), (0.6, 26), (0.88, 32), (1, 18)], back=up)
        w.part = "jaw"
        jaw.lay(w, 9, 34, dom, thick=11, stagger=0.5)
        w.part = "tooth"
        for m in (-1, 1):
            for k in range(8):
                t = 0.10 + 0.115 * k
                w.plate(jaw.at(t, m * 1.95, 14), np.cross(up, g), up, (15, 13, 36 if k % 3 else 48), SHELL)
        if j == 0:
            for m in (-1, 1):
                w.part = "nostril"
                w.plate(jaw.at(0.93, m * 0.5, 10), up, g, (22, 20, 26), W.BLUE)
    w.plate(HC + LOOK * 210 - CROWN * 18, CROWN, LOOK, (84, 12, 170), SKIN)
    for m in (-1, 1):
        w.part = "eye"                                   # high on the head, with a slit
        p, o = skull.at(0.52, m * 0.72, 24), W.unit(skull.out(0.52, m * 0.72) + SIDE * m * 0.5)
        w.ring(p, o, 24, 22, 40, 9, CROC)
        w.ring(p + o * 18, o, 15, 26, 12, 6, SHELL, face="axis")
        w.plate(p + o * 28, o, CROWN, (9, 9, 46), W.BLUE)
        w.part = "leg"                                   # forefeet up on the edge of the shell, hind feet still inside
        d = W.unit(cyl(1.02 + m * 0.52, 660, 560))
        rim, nrm = shell(d)
        P = [NECK.at(0.15, m * 1.4, -20), NECK.at(0.5, m * 1.6, 90), rim * 1.0 + Y * 110, rim + nrm * 60 - Y * 10]
        P = [p if np.linalg.norm(p) < 1090 else W.unit(p) * 1090 for p in P]
        B.Body(B.path(P, 40), [(0, 62), (0.5, 50), (1, 34)]).lay(w, 11, 34, CROC, thick=11, stagger=0.5)
        for k in range(5):
            g = W.unit(-Y + np.cross(nrm, Y) * (k - 2) * 0.34 + nrm * 0.10)
            w.rod([P[-1] + g * L for L in (10, 44, 78, 106)], 23, 20, 32, CROC, normal=nrm)
            w.plate(P[-1] + g * 134, nrm, g, (13, 13, 32), W.BLUE)
        s = 0.60
        hip = COIL.at(s, m * 1.5, -10)
        c, z, o, b = COIL.frame(s)
        P = [hip, hip + b * m * 100 + z * 60 - o * 20, hip + b * m * 120 - z * 60 + o * 40, hip + b * m * 170 - z * 130 + o * 30]
        B.Body(B.path(P, 40), [(0, 58), (0.5, 48), (1, 30)]).lay(w, 9, 34, CROC, thick=11, stagger=0.5)


def small_egg(w, c, up, R, state, rng):
    """state 0 is whole, 1 is chipped, 2 has a head coming out."""
    u, v = W.tangent_pair(up)
    w.part = "clutch"
    a0 = rng.uniform(0, math.tau)
    for i in range(9):
        th = math.pi * (i + 0.5) / 9
        n = max(4, int(round(math.tau * math.sin(th) * 2.6)))
        for k in range(n):
            a = (k + 0.5 * (i % 2)) * math.tau / n
            if state == 2 and th < 0.95 or state == 1 and th < 1.4 and abs((a - a0 + math.pi) % math.tau - math.pi) < 0.7:
                continue
            q = u * math.cos(a) + v * math.sin(a)
            o = W.unit(up * math.cos(th) / 1.32 + q * math.sin(th))
            g = W.unit(np.cross(np.cross(o, up), o))
            w.plate(c + (up * math.cos(th) * 1.32 + q * math.sin(th)) * R, o, g, (math.tau * math.sin(th) * R / n * 0.92, 7, R * 0.42), SHELL)
    if state == 2:
        w.part = "small croc"
        g = W.unit(u * math.cos(a0) + v * math.sin(a0) + up * 0.5)
        B.Body(B.path([c, c + up * R * 1.0, c + up * R * 1.5 + g * R * 0.3], 20), R * 0.36).lay(w, 4, R * 0.42, CROC, thick=9, stagger=0.5)
        h = c + up * R * 1.55 + g * R * 0.2
        for s, tilt in ((1, 0.30), (-1, -0.30)):
            j = W.unit(g + up * tilt)
            w.rod([h + j * R * t + up * s * R * 0.10 for t in (0.0, 0.45, 0.9, 1.3)], R * 0.52, R * 0.18, R * 0.44, CROC if s > 0 else SKIN, normal=up, taper=lambda t: 1.15 - 0.6 * t)
        b = np.cross(up, g)
        for m in (-1, 1):
            w.plate(h + b * m * R * 0.26 + up * R * 0.30 + g * R * 0.1, b * m + up, g, (R * 0.17, 9, R * 0.2), W.BLUE)


def nest(w):
    rng = np.random.default_rng(SEED)
    rm = D.Room(w)
    n = 0
    for d in D.scatter(rng, 240, 0.2):
        R = rng.uniform(78, 104)
        c = d * (1130 - R * 0.9)
        if n >= 15 or d @ W.unit(Z * 1080 + X * 100 + Y * 300) > 0.52 or not rm.free(c, R * 1.25, 8):
            continue
        st = (0, 2, 1, 0, 2)[n % 5]
        if st == 2 and not rm.free(c - d * R * 1.2, R * 1.1, 8):
            st = 0
        up = -d if st == 2 else W.unit(-d * 0.5 + rng.normal(size=3) * 0.6)
        small_egg(w, c, up, R, st, rng)
        if n % 3 == 0:
            w.sow(c - d * R * 1.6, -d, W.BASKET)
        rm.see()
        n += 1
    w.part = "shard"                                     # bits of the great shell, still falling
    n = 0
    for d in D.scatter(rng, 200, 0.18):
        c = d * rng.uniform(980, 1080)
        if n >= 22 or d @ W.unit(Z * 1080 + X * 200 + Y * 300) > 0.70 or not rm.free(c, 74, 10):
            continue
        o = W.unit(d + rng.normal(size=3) * 0.5)
        u, v = W.tangent_pair(o)
        for k in range(5):
            g = u * math.cos(k * math.tau / 5) + v * math.sin(k * math.tau / 5)
            w.plate(c + g * 30 - o * 6, W.unit(o + g * 0.25), g, (38, 14, rng.uniform(34, 62)), SHELL if k else W.BLUE)
        n += 1
    w.part = "reed"                                      # the nest itself: stems bent round the bottom of the egg
    rm = D.Room(w)
    for j in range(70):
        lat = -1.25 + 0.95 * ((j * 0.618) % 1)
        a0, span = j * W.GOLDEN, 0.9 + 0.8 * ((j * 0.37) % 1)
        R = 985 + 26 * (j % 5)
        P = [((Z * math.cos(a) + X * math.sin(a)) * math.cos(q) + Y * math.sin(q)) * R for a, q in ((a0 + span * t, lat + (0.5 if j % 2 else -0.3) * (t - 0.5)) for t in np.linspace(0, 1, 22))]
        run = []
        for p in P:
            if rm.free(p, 26, 4):
                run.append(p)
            elif len(run) > 5:
                break
            else:
                run = []
        if len(run) > 5:
            w.rod(run, 40, 24, 60, SKIN if j % 4 else CROC, normal=lambda p: p, taper=lambda t: 0.4 + 0.8 * math.sin(math.pi * min(1, max(0, t))))


def build(w):
    croc(w)
    egg(w)
    nest(w)
    B.first(w, "eye", "nostril", "tooth", "scute")
    B.plots(w, W.BED, 9, air=(430, 470))
    B.plots(w, W.CLIMB, 9, air=(430, 480))
    B.plots(w, W.BASKET, 6, air=(500, 1050))
    B.plots(w, W.LEDGE, 9, air=(860, 1080))
    B.plots(w, W.WATER, 9, air=(500, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": (Z * 1080 + X * 380 + Y * 420).tolist(), "target": (Y * 190 + X * 60).tolist(), "fov": 106},
    "face": {"pos": (Z * 1060 + X * 60 + Y * 500).tolist(), "target": (HC + LOOK * 60).tolist(), "fov": 84},
    "inside": {"pos": (-Z * 470 + Y * 250 - X * 200).tolist(), "target": (Z * 500 - Y * 40).tolist(), "fov": 104},
    "crack": {"pos": (Z * 1170 - Y * 60 - X * 240).tolist(), "target": (Y * 40).tolist(), "fov": 96},
}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Horsetail", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.4},
    {"species": "VeilLantern", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.6},
    {"species": "Radiolarian", "element": "Space", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crocodile", "Time"), ("Crocodile", "Mass"), ("Heron", "Space"), ("Egret", "Time"), ("Dragonfly", "Charge"), ("TreeFrog", "Time"))]
HIVES = []
