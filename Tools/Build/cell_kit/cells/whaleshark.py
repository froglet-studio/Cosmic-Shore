"""A whale shark, the biggest fish there is, going slowly round the core with its mouth a little open.

It has three thousand teeth and has never used one. It lives on things too small to see, and it is not going anywhere in particular.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "whaleshark"
SEED = 521
NAME = "Mostly Plankton"
DESCRIPTION = "The biggest fish there is has gone nearly all the way round the core, spotted from nose to tail, with its followers under its chin. Fly the length of its back between the ridges, through the gap between nose and tail, and in at the front of the shoal."
PARTS = {"nucleus": "Nobodybreatheout", "membrane": "Ithasbeenfed", "cytoplasm": ("Swarm", "clumps"), "sky": "Pleats"}
ORIGIN = {
    "maker": "a living whale shark, with nothing to do today",
    "today": "the bigger a creature is the bigger the thing it hunts",
    "needs": "a gentle giant: a creature that lives on motes and never on prisms, that small creatures shelter under, and that a pilot can ride on",
}
Y = W.unit(np.array([0.05, 0.98, 0.16]))
Z = W.unit(np.array([-0.86, 0.0, 0.50]) - Y * (np.array([-0.86, 0.0, 0.50]) @ Y))
X = np.cross(Y, Z)
BACK, PALE, SHOAL = W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]
A0, A1 = 0.42, 0.42 + 2 * math.pi * 0.86                                     # nose, tail


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def way(s, r=800.0):
    a = A0 + (A1 - A0) * s
    r = r - 40 * math.exp(-((s - 0.0) / 0.12) ** 2)
    return X * math.cos(a) * r + Y * math.sin(a) * r + Z * (70 * math.sin(2 * math.pi * s) + 30)


def shark(w):
    body = B.Body(way, [(0, 205), (0.05, 236), (0.13, 232), (0.24, 200), (0.38, 150), (0.55, 108), (0.72, 72), (0.90, 42), (1, 30)],
                  [(0, 84), (0.05, 124), (0.13, 158), (0.24, 160), (0.38, 138), (0.55, 106), (0.72, 78), (0.90, 56), (1, 48)], back=Z)
    n = 92
    for i in range(n):
        s = (i + 0.5) / n
        rnd = math.tau * math.sqrt((body.wide(s) ** 2 + body.tall(s) ** 2) / 2)
        m = max(6, int(rnd / 47))
        L = np.linalg.norm(body.path(min(1, s + 0.5 / n)) - body.path(s - 0.5 / n))
        for q in range(m):
            f = ((q + 0.5) / m * math.tau + math.pi) % math.tau - math.pi
            p, o = body.at(s, f, 0), body.out(s, f)
            if not 470 < np.linalg.norm(p) < 1145:
                continue
            top = math.cos(f) > -0.30
            bar = i % 5 == 0
            # the pattern: a bar across, then rows of spots between the bars
            spot = top and i % 2 == 0 and (q + i // 2) % 2 == 0
            g = W.unit(body.path(min(1, s + 0.01)) - body.path(max(0, s - 0.01)))
            x = np.cross(o, g)
            f0, f1 = body.at(s, f - math.pi / m), body.at(s, f + math.pi / m)
            wd = np.linalg.norm(f1 - f0)
            w.part = "back" if top else "belly"
            w.plate(p, o, g, (wd * 0.90, 16, L * 0.90), BACK if top else PALE)
            if spot:
                w.part = "spot"
                w.plate(p + o * 19, o, g, (wd * 0.52, 14, L * 0.60), W.BLUE)
    for j, f in enumerate((-0.98, -0.52, 0.52, 0.98)):                      # the ridges
        P = [body.at(s, f, 26) for s in np.linspace(0.10, 0.88, 110)]
        w.part = "ridge"
        w.rod(W.resample(np.array(P), 44), 17, 26, 42, W.BLUE, normal=lambda p: Z)
    # the mouth: as wide as the head, open
    c, z, o, b = body.frame(0.0)
    w.part = "lip"
    for up in (1, -1):
        for j in range(17):
            u = (j - 8) / 8
            p = c - z * (34 + 40 * (1 - u * u)) + b * u * 214 + o * up * (26 + 44 * math.sqrt(max(0, 1 - u * u)))
            w.plate(p, W.unit(-z + o * up * 0.7), b, (34, 24, 24), PALE)
    w.part = "throat"
    for j in range(9):
        u = (j - 4) / 4.6
        w.plate(c + z * 26 + b * u * 190, -z, b, (96 * math.sqrt(1 - u * u) + 12, 12, 36), SHOAL)
    for m in (-1, 1):
        w.part = "eye"
        p, q = body.at(0.045, m * 1.62, 8), body.out(0.045, m * 1.62)
        w.plate(p + q * 22, q, z, (22, 13, 22), SHOAL)
        w.ring(p + q * 12, q, 30, 19, 14, 9, W.BLUE, face="axis")
        w.part = "gill"                                                     # five long slits
        for j in range(5):
            s = 0.135 + 0.016 * j
            P = [body.at(s, m * f, 22) for f in np.linspace(0.95, 1.9, 6)]
            w.rod(P, 11, 14, np.linalg.norm(P[1] - P[0]) * 0.92, SHOAL, normal=lambda p: Z)
        # the pectorals, held out like wings: the inner one lifts toward the pilot, since the core is in the way
        root, _z, _o, bb = body.frame(0.24)
        zz = _z
        d = W.unit(bb * m * 0.8 + (Z * 0.35 if (bb * m) @ root > 0 else Z * 1.3) + zz * 0.95)
        L = 430
        w.part = "pectoral"
        for j in range(8):
            e = (j + 0.5) / 8
            chord = 250 * (1 - e) ** 0.7 + 40
            st = root + bb * m * 190 * (1 if (bb * m) @ root > 0 else 0.80) + d * L * e
            for q in range(max(1, int(chord / 44))):
                k = max(1, int(chord / 44))
                p = st + zz * chord * ((q + 0.5) / k - 0.30)
                nn = W.unit(np.cross(d, zz))
                if 470 < np.linalg.norm(p) < 1150:
                    w.plate(p, nn, zz, (L / 8 * 0.92, 18, chord / k * 0.92), BACK)
    for s, H, part in ((0.44, 270, "dorsal"), (0.70, 130, "dorsal")):        # the fins on the back stand toward the pilot
        r0, zz, oo, bb = body.frame(s)
        for j in range(int(H / 36)):
            e = (j + 0.5) / int(H / 36)
            chord = H * 0.95 * (1 - e) + 34
            k = max(1, int(chord / 44))
            for q in range(k):
                w.part = part
                w.plate(r0 + oo * (body.tall(s) + 18 + H * e) + zz * (chord * ((q + 0.5) / k - 0.5) + H * 0.95 * e) + bb * H * 0.45 * e, bb, zz, (H / int(H / 36) * 0.92, 15, chord / k * 0.92), BACK)
    t0, zz, oo, bb = body.frame(1.0)
    for m, L in ((1, 380), (-1, 260)):                                      # the tail, upright
        d = W.unit(oo * m * 0.55 + bb * m * 0.80 + zz * 0.55)
        for j in range(int(L / 36)):
            e = (j + 0.5) / int(L / 36)
            chord = 150 * (1 - e) ** 0.8 + 36
            k = max(1, int(chord / 44))
            for q in range(k):
                w.part = "tail"
                p = t0 + d * L * e + zz * chord * ((q + 0.5) / k - 0.3)
                if 470 < np.linalg.norm(p) < 1150:
                    w.plate(p, W.unit(np.cross(d, zz)), d, (chord / k * 0.92, 15, L / int(L / 36) * 0.92), W.BLUE if j % 3 == 2 else BACK)
    for s in (0.12, 0.3, 0.45, 0.62, 0.8):
        w.sow(body.at(s, 0, 90), body.out(s, 0), W.CLIMB)
    return body


def little(w, c, g, up, k, team):
    s_ = np.cross(up, g)
    w.part = "follower"
    for a, h, wd in ((44, 26, 17), (12, 42, 24), (-20, 34, 19), (-50, 15, 12)):
        w.plate(c + g * a * k, s_, g, (h * k, wd * k, 29 * k), W.BLUE if a == 12 else team)
    for m in (-1, 1):
        w.rod([c + (-g * 60 + up * m * 6) * k, c + (-g * 88 + up * m * 30) * k], 18 * k, 10, 34 * k, team, normal=s_)


def shoal(w, body):
    """The ones who travel with it: under the chin, along the flanks, and a crowd in front that parts and closes."""
    rm = D.Room(w)
    n = 0
    for i in range(1100):
        t = (i * 0.61803) % 1
        a = A0 - 0.10 - 0.80 * t if i % 3 else A0 + 4.9 * t
        e = 2 * math.pi * ((i * 0.7549) % 1)
        spread = (60 + 190 * t if i % 3 else 300) * math.sqrt((i * 0.5698) % 1) + (0 if i % 3 else 60)
        r = 800 + spread * math.cos(e)
        p = X * math.cos(a) * r + Y * math.sin(a) * r + Z * (spread * math.sin(e) + 20)
        if not 500 < np.linalg.norm(p) < 1120 or p @ Z > 420:
            continue
        g = W.unit(X * math.sin(a) - Y * math.cos(a) + Z * 0.2 * math.sin(i))
        k = 0.80 + 0.35 * ((i * 0.313) % 1)
        if not rm.free(p, 74 * k, 4):
            continue
        little(w, p, g, W.unit(Z - g * (Z @ g)), k, SHOAL if n % 6 else PALE)
        rm.see()
        n += 1
        if n >= 250:
            break
    # rays of light from above, coming down through all of it
    for j in range(15):
        a = 0.62 + 1.9 * j / 14
        x = 1050 * math.cos(a)
        zz = -520 - 260 * math.sin(j * 2.2)
        P = [np.array(X * (x + 0.10 * (y - 600)) + Y * y + Z * zz) for y in np.linspace(980, -700 + 260 * math.sin(j * 1.7), 60)]
        P = [p for p in P if 640 < np.linalg.norm(p) < 1140]
        if len(P) > 6:
            for p in W.resample(np.array(P), 62):
                if rm.free(p, 34, 3) and 640 < np.linalg.norm(p) < 1140:
                    w.part = "light"
                    w.plate(p, Z, Y, (15 + 9 * (j % 3), 9, 52), W.BLUE if j % 2 else PALE)


def build(w):
    body = shark(w)
    shoal(w, body)
    B.first(w, "eye", "lip", "throat", "gill", "spot", "ridge", "dorsal", "tail", "pectoral", "back", "belly")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1150).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
    "nose": {"pos": at(560, -200, 900).tolist(), "target": at(700, 330, 40).tolist(), "fov": 96},
    "back": {"pos": at(-420, 1000, 380).tolist(), "target": at(-600, 100, 60).tolist(), "fov": 100},
    "shoal": {"pos": at(620, -760, 520).tolist(), "target": at(420, 160, 0).tolist(), "fov": 104},
}
FLORA = [
    {"species": "BrainCoral", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "SeaFan", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "TableCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Diatom", "element": "Mass", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("WhaleShark", "Space"), ("Krill", "Charge"), ("Copepod", "Time"), ("Ray", "Mass"))]
HIVES = []
