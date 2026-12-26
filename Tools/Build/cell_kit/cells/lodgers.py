"""A follicle mite at the size of a whale, with the core in its chest, holding on to an eyelash as thick as a tree.

Nearly everybody has them. They are eight-legged, shorter than a full stop, and they live at the roots of the lashes. By day they stand on their heads
in there. At night they come out and walk, at about the pace of the minute hand of a small clock.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "lodgers"
SEED = 1181
NAME = "Lodgers"
DESCRIPTION = "An avenue of eyelashes at three in the morning, and one of the lodgers out for a walk. It has eight stout legs, a long ringed tail and the core in its chest, and it has lived here all its life without once finding out that here is somebody. Slip in between the plates of its back, follow the tail down ring by ring, and fly the lash it is holding from root to tip."
ORIGIN = {
    "maker": "an animal that lives its whole life on another, and has never found out",
    "today": "a creature's home is the cell, never another creature (ECOSYSTEM 41.3.3)",
    "needs": "lodgers: small creatures that settle on a large one, walk about on it, and leave it none the worse",
}
CLAW, LASH, MITE = W.TEAMS
A = W.unit([0.92, 0.10, -0.38])                                              # the way it walks
UP = W.unit(np.array([0.10, 1.0, 0.05]) - A * (np.array([0.10, 1.0, 0.05]) @ A))
S = np.cross(UP, A)


def about(f):
    """Round the body: 0 is its back, pi its belly."""
    return UP * math.cos(f) + S * math.sin(f)


def tail_line():
    """Out behind the chest, and round to one side, the way the tail of anything drags when it turns."""
    P, p, d = [], -A * 452 + UP * 10, -A
    for i in range(60):
        P.append(p)
        d = W.unit(d + S * 0.052 * min(1, i / 14) + UP * 0.030 * math.sin(i / 7))
        p = p + d * 24
        far = np.linalg.norm(p)
        room_ = 1150 - (250 * (1 - i / 60) ** 0.85 + 45)                     # as far out as a ring this wide can go
        if far > room_ - 90:                                                 # bend along the edge of the world instead of into it
            z = p / far
            d = W.unit(d - z * max(0.0, d @ z) * min(1, (far - room_ + 90) / 90))
    return np.array(P)


def chest(w):
    """The shell round the core: hoops of plates that lap like a woodlouse's, with a gap left between the hoops to go in by."""
    hoops = 11
    for q in range(hoops):
        th = 0.50 + 2.10 * q / (hoops - 1)
        lift = 16 * (q % 2)
        for lap in (0, 1):                                                   # every hoop is two rows, the back one tucked under the next hoop
            t = th + 0.085 * lap
            r = 482 + lift - 24 * lap + 26 * math.sin(th)
            n = max(12, int(math.tau * r * math.sin(t) / 54))
            for i in range(n):
                f = math.tau * (i + 0.5 * (lap + q % 2)) / n
                back = abs((f + math.pi) % math.tau - math.pi)
                if q in (3, 6) and back < 0.75:                              # two doors in its back
                    continue
                d = A * math.cos(t) + about(f) * math.sin(t)
                n_ = W.unit(d - (A * math.sin(t) - about(f) * math.cos(t)) * (0.30 - 0.5 * lap))
                w.part = "back" if back < 1.9 else "belly"
                w.plate(d * r, n_, np.cross(A, about(f)), (44, 12, math.tau * r * math.sin(t) / n * 0.90), W.BLUE if back >= 1.9 or lap else MITE)
    w.part = "bristle"                                                       # a double row of studs down the middle of the back
    for q in range(hoops - 1):
        th = 0.60 + 2.10 * q / (hoops - 1)
        for m in (-1, 1):
            d = A * math.cos(th) + about(m * 0.17) * math.sin(th)
            w.plate(d * 548, W.unit(np.cross(d, A)), d, (16, 12, 46), CLAW)


def tail(w):
    P = tail_line()
    n = len(P)
    for i in range(1, n - 1):
        t = i / n
        g = W.unit(P[i + 1] - P[i - 1])
        r = (250 * (1 - t) ** 0.85 + 26) * (1.0 + 0.075 * (1 if i % 2 else -1))
        u = W.unit(UP - g * (UP @ g))
        x = np.cross(g, u)
        k = max(7, int(math.tau * r / 46))
        w.part = "tail" if i % 6 else "tail seam"
        for j in range(k):
            f = math.tau * (j + 0.5 * (i % 2)) / k
            if i % 6 == 3 and math.cos(f) > 0.45:                            # windows along the top, to drop in and out by
                continue
            o = u * math.cos(f) + x * math.sin(f)
            w.plate(P[i] + o * r, W.unit(o - g * (0.35 if i % 2 else -0.2)), np.cross(g, o), (21, 9, math.tau * r / k * 0.88), MITE if i % 6 else W.BLUE)
    return P


def legs(w):
    """Four a side and all at the front, each three short barrels and a fistful of hooks."""
    for q in range(4):
        th = 0.92 + 0.36 * q
        for m in (-1, 1):
            swing = 0.42 * math.sin(1.7 * q + (m > 0) * math.pi)
            f0 = m * 1.95
            root = (A * math.cos(th) + about(f0) * math.sin(th)) * 520
            d = W.unit(W.unit(root) + S * m * 0.35 + A * swing * 0.6)
            p = root
            for b, (long, r0, r1) in enumerate(((112, 74, 66), (104, 60, 50), (84, 46, 34))):
                x, y = W.tangent_pair(d)
                w.part = "leg"
                rows = 4 if b < 2 else 3
                for i in range(rows):
                    t = (i + 0.5) / rows
                    r = r0 + (r1 - r0) * t + 5 * math.sin(math.pi * t)
                    k = max(7, int(math.tau * r / 36))
                    for j in range(k):
                        f = math.tau * (j + 0.5 * (i % 2)) / k
                        o = x * math.cos(f) + y * math.sin(f)
                        w.plate(p + d * long * t + o * r, o, np.cross(d, o), (long / rows * 0.84, 9, math.tau * r / k * 0.88), MITE if i or b == 0 else W.BLUE)
                p = p + d * (long + 14)
                d = W.unit(d - UP * 0.62 - S * m * 0.34 * b + A * swing * 0.25)
            w.part = "claw"
            x, y = W.tangent_pair(d)
            for j in range(5):
                f = math.tau * j / 5 + 0.3
                o = x * math.cos(f) + y * math.sin(f)
                H = [p + o * (24 + 30 * math.sin(2.2 * t)) + d * (92 * t) for t in np.linspace(0, 1, 6)]
                w.rod(np.array(H), 20, 18, 25, CLAW, normal=o, taper=lambda t: 1.15 - 0.75 * t, fill=0.94)


def face(w):
    """What it has instead of a face: a collar, two feelers with a bunch of studs each, and a needle."""
    for h, r in ((500, 150), (548, 124), (590, 98)):
        w.part = "collar"
        w.ring(A * h - UP * 40, A, r, 38, 12, max(9, int(math.tau * r / 44)), MITE if h != 548 else W.BLUE, face="out")
    w.part = "feeler"
    for m in (-1, 1):
        c = A * 640 + S * m * 118 - UP * 30
        for i in range(4):
            d = W.unit(A + S * m * (0.45 - 0.42 * i) - UP * 0.10 * i)
            w.ring(c, d, 46 - 9 * i, 30, 14, 8 - i, CLAW, face="out")
            c = c + d * 40
        for j in range(5):
            o = W.unit(d + about(math.tau * j / 5) * 0.9)
            w.plate(c + o * 26, np.cross(o, UP), o, (13, 11, 38), CLAW)
    w.part = "needle"
    w.rod([A * 610 - UP * 40, A * 700 - UP * 50, A * 790 - UP * 66, A * 900 - UP * 92], 30, 26, 38, CLAW, normal=UP, taper=lambda t: 1.2 - 0.95 * t, fill=0.93)


def shingled(w, L, wide, tip=0.14):
    """A lash: scales lapped all the way up like slates, a cuff of them standing a little open at every tenth course."""
    n = len(L) - 1
    for i in range(n):
        t = i / n
        q = (L[i] + L[i + 1]) / 2
        g = W.unit(L[i + 1] - L[i])
        x = W.tangent_pair(g)[0]
        y = np.cross(g, x)
        r = wide * (1.0 - (1 - tip) * t ** 1.5)
        k = max(4, int(math.tau * r / 50))
        w.part = "lash"
        for j in range(k):
            f = math.tau * (j + 0.5 * (i % 2)) / k
            o = x * math.cos(f) + y * math.sin(f)
            open_ = 0.16 + (0.22 if i % 10 == 9 else 0)
            w.plate(q + o * r, W.unit(o - g * open_), W.unit(g + o * open_), (math.tau * r / k * 0.92, 8, np.linalg.norm(L[i + 1] - L[i]) * 0.97), LASH)


def grove(w):
    """The lash it is on, and the rest of the avenue going by on both sides, every one bowed the same way."""
    out = []
    #        along the side, up, thick
    for k, (s, h, wide) in enumerate(((0, -900, 92), (-560, -830, 62), (560, -800, 58), (-905, -330, 60), (900, -300, 56), (-930, 250, 52), (880, 330, 58), (-600, 800, 56), (60, 985, 50), (640, 780, 46))):
        half = math.sqrt(max(0, 1150 ** 2 - s * s - h * h))
        P = []
        for t in np.linspace(-1, 1, 40):
            p = A * half * 1.02 * t * (-1 if k % 2 and k > 2 else 1) + S * (s + 60 * math.sin(1.3 * t + k)) + UP * (h + (46 if h < 0 else -46) * (1 - t * t) * (0 if k == 0 else 1))
            m = np.linalg.norm(p)
            P.append(p * min(1, 1120 / m))
        L = W.resample(np.array(P), 38)
        shingled(w, L, wide)
        out.append((L, wide))
    return out


def mite(w, c, ahead, up, size, k):
    """Four pairs of stubs at the front, a blunt little face, and a long ringed tail that tapers to nothing."""
    ahead = W.unit(ahead)
    up = W.unit(up - ahead * (up @ ahead))
    s = np.cross(up, ahead)
    w.part = "mite"
    spine = [c + ahead * size * (0.52 - 1.9 * t) + s * size * 0.26 * math.sin(3.2 * t + k) * t + up * size * 0.05 * math.sin(5 * t + k) for t in np.linspace(0, 1, 13)]
    for i in range(12):
        t = i / 12
        g = W.unit(spine[i] - spine[i + 1])
        r = size * (0.20 if i == 0 else 0.30 if i < 5 else 0.27 * (1 - (i - 5) / 8.5))
        x = W.unit(np.cross(up, g))
        u = np.cross(g, x)
        n = 7 if i < 6 else 5
        q = (spine[i] + spine[i + 1]) / 2
        for j in range(n):
            f = math.tau * (j + 0.5 * (i % 2)) / n
            o = u * math.cos(f) + x * math.sin(f)
            w.plate(q + o * r, o, g, (math.tau * r / n * 0.90, size * 0.06, size * 1.9 / 12 * 0.88), MITE if i % 4 != 3 else W.BLUE)
    w.part = "face"
    for m in (-1, 1):
        w.plate(spine[0] + ahead * size * 0.09 + s * m * size * 0.09, W.unit(ahead + s * m * 0.5), up, (size * 0.14, size * 0.10, size * 0.20), CLAW)
    w.part = "leg"
    for q in range(4):
        root = spine[1 + q] * 0.7 + spine[min(2 + q, 12)] * 0.3
        for m in (-1, 1):
            swing = 0.45 * math.sin(1.9 * q + k + (m > 0) * math.pi)
            d1 = W.unit(s * m - up * 0.55 + ahead * swing)
            w.plate(root + d1 * size * 0.40, up, d1, (size * 0.15, size * 0.13, size * 0.26), MITE)
            d2 = W.unit(s * m * 0.35 - up + ahead * swing)
            w.plate(root + d1 * size * 0.53 + d2 * size * 0.13, ahead, d2, (size * 0.11, size * 0.10, size * 0.22), CLAW)




def neighbours(w, L):
    """The others, on the lashes either side: one going up, one coming home, and one who has stopped to think about it."""
    for i, (P, wide) in enumerate(L[1:]):
        for j in ((len(P) * (3 + 2 * (i % 3))) // 11,):
            g = W.unit(P[j + 1] - P[j - 1])
            up = -W.unit(P[j])
            up = W.unit(up - g * (up @ g))
            size = 128 + 22 * ((i * 0.38) % 1)
            mite(w, P[j] + up * (wide + size * 0.62), g * (1 if i % 2 else -1), up, size, i)


def loose(w):
    """Flakes of skin, each curled up at the edges, and a wax bead or two."""
    e = setting.Empty(w, A, 420)
    w.part = "flake"
    for k, p in enumerate(e.places(46, 80, 190)):
        z = W.unit(p + 500 * S * math.sin(2 * k) + 300 * UP * math.cos(3 * k))
        x, y = W.tangent_pair(z)
        for r, n, tip in ((26, 5, 0.25), (62, 9, 0.75)):
            for j in range(n):
                f = math.tau * j / n + k
                o = x * math.cos(f) + y * math.sin(f)
                if r > 30 and (j + k) % 9 < 2:
                    continue
                w.plate(p + o * r + z * r * 0.22, W.unit(z - o * tip), np.cross(z, o), (32, 13, math.tau * r / n * 0.88), W.BLUE if r < 30 else CLAW)


def build(w):
    chest(w)
    tail(w)
    legs(w)
    face(w)
    L = grove(w)
    neighbours(w, L)
    loose(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (430 if i % 2 else 760), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "claw", "feeler", "needle", "leg", "bristle", "face", "back")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


T = tail_line()
SHOTS = {
    "whole": eye(A * 300 + S * 1010 + UP * 60, A * 40 - UP * 20, 108),
    "face": eye(A * 1090 + S * 330 + UP * 90, A * 420 - UP * 40, 92),
    "tail": eye(T[34] + UP * 330 + S * 110, T[8], 96),
    "avenue": eye(-A * 700 + S * 640 - UP * 560, A * 500 + S * 330 - UP * 520, 100),
}
PARTS = {"nucleus": "SeedHead", "membrane": "Labyrinths", "cytoplasm": ("Bubbles", "layers"), "sky": "Edge"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "StarMoss", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Radiolarian", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.35},
    {"species": "Diatom", "element": "Charge", "count": 3, "cap": 5, "sites": W.WATER, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Tardigrade", "Time"), ("Owl", "Charge"), ("Kitten", "Mass"), ("Earwig", "Space"))]
HIVES = []
