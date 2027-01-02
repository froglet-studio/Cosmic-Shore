#!/usr/bin/env python3
"""A ribcage, the bones of a hand, a bacterium cut open and a molecule of caffeine (FigureFlora).

    python3 Tools/Build/anatomy_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT
from small_figures import cord
from wild_figures import ROOM, UP
import world as W

np = W.np
F = W.unit(NEAR * 0.90 + RIGHT * 0.34 + UP * 0.10)
X = W.unit(RIGHT - F * float(RIGHT @ F))
Y = np.cross(X, F)
Y = Y if float(Y @ UP) > 0 else -Y


def spot(u, v, z=0.0):
    return X * u + Y * v + F * z


def bar(f, p, q, wide, thick, part, step=8.0, face=None, root=False):
    """A straight run of plates from p to q, broad side to `face`."""
    face = F if face is None else face
    d = q - p
    long = float(np.linalg.norm(d))
    d = d / long
    nrm = W.unit(face - d * float(face @ d))
    n = max(1, round(long / step))
    for i in range(n):
        f.plate(p + d * long * (i + 0.5) / n, nrm, d, (wide, thick, long / n * 0.95), part, root=root and i == 0)


def rib_cage():
    """A ribcage: ten pairs of ribs swinging out from the backbone, forward and down, the upper seven fastened to a flat breastbone, the lower ones to each other, two more too short to reach, and a collarbone each side. Every gap is wide enough to look through. The crystal is where the heart was."""
    f = Figure()
    top = 56.0
    ends = {}

    def rib(i, s):
        back = top - 10.6 * i
        w = 27.0 + 29.0 * math.sin(min(1.0, (i + 0.6) / 7.0) * math.pi / 2) - (3.0 * (i - 7) if i > 7 else 0.0)
        d = 0.70 * w + 2.0
        drop = 13.0 + 1.9 * i
        stop = {7: 0.84, 8: 0.76, 9: 0.68, 10: 0.44, 11: 0.36}.get(i, 0.93) * math.pi

        def at(a):
            return spot(s * w * math.sin(a), back - drop * (1 - math.cos(a)) / 2, -d * math.cos(a) + 4.0)
        fine = np.array([at(a) for a in np.linspace(0.14, stop, 160)])
        run = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(fine, axis=0), axis=1))])
        n = max(3, round(run[-1] / 8.4))
        for k in range(n):
            a, m, b = (fine[min(159, int(np.searchsorted(run, run[-1] * (k + q) / n)))] for q in (0.04, 0.5, 0.96))
            along = W.unit(b - a)
            out = W.unit(m - Y * float(m @ Y) - F * 4.0)
            f.plate(m, W.unit(out - along * float(out @ along)), along, (5.4, 3.0, run[-1] / n * 0.95), "rib")
        ends[i, s] = fine[-1]
    for i in range(12):
        for s in (1, -1):
            rib(i, s)
    first = True
    for k in range(17):          # the backbone
        y = top + 8.0 - 8.4 * k
        f.plate(spot(0.0, y, -24.0 - 14.0 * math.sin(min(1.0, (k + 2) / 12.0) * math.pi / 2)), F, X, (7.2, 9.0, 11.0), "backbone", root=(k == 7))
    chest = [ends[0, 1] * 0.5 + ends[0, -1] * 0.5, ends[6, 1] * 0.5 + ends[6, -1] * 0.5]
    d = chest[1] - chest[0]
    along = W.unit(d)
    nrm = W.unit(F - along * float(F @ along))
    for k in range(9):          # the breastbone
        f.plate(chest[0] + d * (k / 8.0 * 1.04 - 0.02) + nrm * 1.0, nrm, along, (15.0 if k == 0 else 9.4 if k < 8 else 5.0, 4.0, float(np.linalg.norm(d)) / 8 * 0.95), "breastbone")
    for s in (1, -1):
        for i in (7, 8, 9):          # each lower rib is fastened to the one above
            bar(f, ends[i, s], ends[i - 1, s] * 0.84 + ends[i, s] * 0.16, 3.6, 3.0, "gristle", step=7.0)
        a = chest[0] + X * s * 11.0 + Y * 5.0
        line = [a + X * s * 46.0 * t + Y * (9.0 * t + 4.0 * math.sin(t * math.pi)) - F * 16.0 * t for t in np.linspace(0, 1, 7)]
        for p, q in zip(line, line[1:]):
            f.plate((p + q) / 2, F, W.unit(q - p), (4.6, 4.6, float(np.linalg.norm(q - p)) * 0.95), "collarbone")
    return f.finish(13.0, heart=ROOM)


def hand_bones():
    """The bones of a hand held up and open: two long bones in the arm, a double row of pebbles at the wrist, five long bones fanning through the palm and three to each finger, two to the thumb, every one narrow in the middle and knobbed at the ends. The crystal floats just in front of the palm."""
    f = Figure()
    deep = -15.0

    def bone(p, q, w, root=False):
        d = q - p
        long = float(np.linalg.norm(d))
        d = d / long
        n = max(3, round(long / 7.0))
        for i in range(n):
            v = (i + 0.5) / n
            end = i in (0, n - 1)
            f.plate(p + d * long * v, F, d, (w * (1.0 if end else 0.56), w * (0.9 if end else 0.6), long / n * 0.94), "bone", root=root and i == n // 2)
        return d
    wrist = np.array([0.0, -34.0])
    fingers = ((-19.0, 108.5, (37.0, 26.0, 16.0, 12.0)), (-7.0, 96.0, (38.0, 29.0, 18.5, 13.0)), (5.0, 84.5, (35.0, 26.5, 17.5, 12.5)), (16.0, 72.0, (32.0, 21.0, 13.0, 11.0)))
    for k, (u, deg, bones) in enumerate(fingers):
        a = math.radians(deg)
        p = spot(u, -20.0 - 0.02 * u * u, deep)
        for j, long in enumerate(bones):
            a2 = a + (0.0 if j == 0 else 0.0)
            d = X * math.cos(a2) + Y * math.sin(a2) + F * 0.10 * j
            d = W.unit(d)
            bone(p, p + d * long, (9.0, 8.4, 7.4, 6.4)[j], root=(k == 1 and j == 0))
            p = p + d * (long + 1.8)
    a = math.radians(141.0)
    p = spot(-23.0, -29.0, deep + 2.0)
    for j, long in enumerate((26.0, 21.0, 15.0)):
        d = W.unit(X * math.cos(a - 0.13 * j) + Y * math.sin(a - 0.13 * j) + F * 0.12)
        bone(p, p + d * long, (9.6, 8.8, 7.4)[j])
        p = p + d * (long + 1.8)
    for row, (y, us) in enumerate(((-29.0, (-14.0, -4.0, 6.0, 15.5)), (-38.5, (-12.0, -2.0, 8.0, 16.5)))):          # the pebbles of the wrist
        for i, u in enumerate(us):
            t = 0.35 * math.sin(3.1 * i + 2.0 * row)
            f.plate(spot(u, y - 0.012 * u * u + 1.2 * math.sin(2.2 * i + row), deep), F, W.unit(Y + X * t), (8.6, 7.4, 7.8), "wrist")
    bone(spot(-7.0, -46.0, deep), spot(-11.0, -102.0, deep - 3.0), 13.0)
    bone(spot(11.0, -48.0, deep), spot(13.0, -102.0, deep - 3.0), 9.4)
    return f.finish(13.0, heart=ROOM)


def bacterium():
    """A bacterium with its near side cut away: a long capsule in a tiled coat, short hairs all over it, one long thread of instructions looped and crumpled inside, a scatter of grains, and three long tails waving behind. The crystal is among the loops."""
    f = Figure()
    ax = W.unit(RIGHT * 0.95 + NEAR * 0.20 + UP * 0.20)
    fr = W.unit(NEAR - ax * float(NEAR @ ax))
    up = np.cross(ax, fr)
    up = up if float(up @ UP) > 0 else -up
    half, r = 36.0, 34.0
    prof = [(-half - r * math.sin(b), r * math.cos(b)) for b in np.linspace(1.30, 0.0, 6)] + [(-half + 2 * half * i / 8, r) for i in range(1, 8)] + [(half + r * math.sin(b), r * math.cos(b)) for b in np.linspace(0.0, 1.30, 6)]
    prof = np.array(prof)
    for i in range(len(prof) - 1):
        m = (prof[i] + prof[i + 1]) / 2
        d = prof[i + 1] - prof[i]
        long = float(np.linalg.norm(d))
        d = d / long
        n = max(5, round(TAU * m[1] / 9.6))
        for q in range(n):
            a = (q + 0.5) * TAU / n
            o = fr * math.cos(a) + up * math.sin(a)
            if abs(m[0]) < half + 14.0 and math.cos(a) > 0.30:          # the window
                continue
            c = ax * m[0] + o * m[1]
            along = W.unit(ax * d[0] + o * d[1])
            nr = W.unit(o * d[0] - ax * d[1])
            body = abs(m[0]) < half + 14.0
            if body and math.cos(a) < -0.42:          # the far side: thin hoops, so that the thread shows
                if i % 2 == 0:
                    f.plate(c, nr, W.unit(np.cross(nr, along)), (2.6, 2.6, TAU * m[1] / n * 0.95), "hoop")
                continue
            f.plate(c, nr, along, (TAU * m[1] / n * 0.93, 5.0, long * 0.94), "coat")
            if (q * 7 + i * 3) % 6 == 0 and math.cos(a) < 0.55:
                f.plate(c + nr * 8.0, along, W.unit(nr + along * 0.2 * math.sin(i + q)), (1.9, 1.9, 11.0), "hair")
    v = np.linspace(0, TAU, 900)          # the thread: one closed crumpled loop
    line = ax[None] * (38.0 * np.cos(v) + 7.0 * np.cos(4 * v))[:, None] + up[None] * (13.0 * np.sin(v) + 9.0 * np.sin(5 * v))[:, None] + fr[None] * (9.0 * np.sin(3 * v + 0.6) - 4.0)[:, None]
    cord(f, line, 5.4, 4.6, "thread", step=7.2, toward=lambda p: fr, fill=0.94, root=True)
    for i in range(14):          # grains
        s = 2.4 * i
        c = ax * (-50.0 + 7.6 * i) + up * 25.0 * math.sin(s) - fr * (18.0 + 4.0 * abs(math.cos(s)))
        f.plate(c, fr, ax, (4.4, 4.4, 4.4), "grain")
    for k in range(3):          # tails
        a = k * TAU / 3 + 0.5
        w = np.linspace(0, 1, 300)
        o = fr * math.cos(a) + up * math.sin(a)
        base = ax * (-half - r - 1.0)
        tail = np.array([base + o * (6.0 + 17.0 * t) - ax * 74.0 * t + up * 11.0 * math.sin(TAU * 1.5 * t + k * 0.9) * min(1.0, 3 * t) for t in w])
        cord(f, tail, 3.6, 3.6, "tail", step=8.0, toward=lambda p: fr, fill=0.94)
    return f.finish(13.0, heart=ROOM)


def wide_awake():
    """A molecule of caffeine, exactly as it is drawn on mugs: a ring of six and a ring of five sharing a side, two arms ending in one ball each, three ending in a ball with three small ones, sticks between, double where the bond is double. The crystal sits in the ring of six."""
    f = Figure()
    at = {"C6": (0.0, 1.4), "N1": (-1.21, 0.7), "C2": (-1.21, -0.7), "N3": (0.0, -1.4), "C4": (1.21, -0.7), "C5": (1.21, 0.7),
          "N7": (2.54, 1.13), "C8": (3.33, 0.0), "N9": (2.54, -1.13), "O6": (0.0, 2.75), "O2": (-2.38, -1.375),
          "M1": (-2.45, 1.415), "M3": (0.0, -2.85), "M7": (2.98, 2.50), "H8": (4.42, 0.0)}
    size = {"C": 8.6, "N": 8.6, "O": 9.6, "M": 8.6, "H": 5.6}
    bonds = [("C6", "N1", 1), ("N1", "C2", 1), ("C2", "N3", 1), ("N3", "C4", 1), ("C4", "C5", 2), ("C5", "C6", 1), ("C5", "N7", 1), ("N7", "C8", 1), ("C8", "N9", 2), ("N9", "C4", 1),
             ("C6", "O6", 2), ("C2", "O2", 2), ("N1", "M1", 1), ("N3", "M3", 1), ("N7", "M7", 1), ("C8", "H8", 1)]
    pos = {k: np.array([v[0], v[1], 0.0]) * 21.5 for k, v in at.items()}
    for m, host in (("M1", "N1"), ("M3", "N3"), ("M7", "N7")):
        d = pos[m] - pos[host]
        d = d / np.linalg.norm(d)
        e = np.array([-d[1], d[0], 0.0])
        z = np.array([0.0, 0.0, 1.0])
        for j in range(3):
            a = j * TAU / 3 + 0.4
            k = f"H{m}{j}"
            pos[k] = pos[m] + (d * 0.36 + (e * math.cos(a) + z * math.sin(a)) * 0.93) * 19.0
            bonds.append((m, k, 1))
    put = {k: spot(*v) for k, v in pos.items()}

    def ball(c, r, part, root=False):
        rows = 3 if r > 7 else 2
        for i in range(rows):
            b = (i - (rows - 1) / 2) * math.pi / (rows + 0.35)
            n = max(4, round(TAU * r * math.cos(b) / (5.6 if r > 7 else 5.0)))
            for q in range(n):
                a = (q + 0.5 * (i % 2)) * TAU / n
                o = (X * math.cos(a) + F * math.sin(a)) * math.cos(b) + Y * math.sin(b)
                up = Y * math.cos(b) - (X * math.cos(a) + F * math.sin(a)) * math.sin(b)
                f.plate(c + o * r, o, up, (TAU * r * math.cos(b) / n * 0.90, 3.0, math.pi * r / (rows + 0.35) * 0.90), part, root=root and i == 1 and q == 0)
        for s in (1.0, -1.0):
            f.plate(c + Y * s * (r + 0.6), Y, X, (r * 0.62, 2.6, r * 0.62), part)
    for k, c in put.items():
        ball(c, size[k[0]], {"C": "carbon", "N": "nitrogen", "O": "oxygen", "M": "carbon", "H": "hydrogen"}[k[0]], root=(k == "C6"))
    for p, q, n in bonds:
        a, b = put[p], put[q]
        d = W.unit(b - a)
        side = np.cross(d, F)
        a2, b2 = a + d * (size[p[0]] + 1.6), b - d * (size[q[0]] + 1.6)
        if float((b2 - a2) @ d) < 2.0:
            continue
        for s in ((0.0,) if n == 1 else (-3.3, 3.3)):
            bar(f, a2 + side * s, b2 + side * s, 4.4 if n == 1 else 3.0, 4.4 if n == 1 else 3.0, "bond", step=9.0)
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "RibCage": (rib_cage, "ribs swinging out from a backbone, forward and down to a flat breastbone, with a collarbone each side and gaps to look through",
        "This is where one was always kept. Each element is its own plant."),
    "HandBones": (hand_bones, "the bones of an open hand: two in the arm, pebbles at the wrist, five fanning through the palm and knobbed bones to each finger",
        "Twenty-seven pieces, and it can still thread a needle. Each element is its own plant."),
    "Bacterium": (bacterium, "a long tiled capsule with its near side cut away, one crumpled loop of thread inside, short hairs, and three waving tails",
        "It was here before anyone, and it is not planning to leave. Each element is its own plant."),
    "WideAwake": (wide_awake, "a ring of six and a ring of five sharing a side, balls at the corners and sticks between, with three arms that end in three small balls",
        "Found in a bean, and responsible for most of this. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
