"""A temple town that the forest took back: a silk-cotton tree sits on every shrine and has poured its roots over the walls.

A bird dropped a seed on a roof. The roots went looking for the ground, ran along the ledges, found the corners, and came
down the walls like wax down a candle, and now the tree holds up what it broke. The doorways are still open.
"""
import math

import numpy as np

import land
import detail
import world as W
import wood as T

KEY = "rootruin"
SEED = 617
NAME = "Root and Ruin"
DESCRIPTION = "Stone shrines with a great tree sitting on every roof, its roots poured down the walls like wax. Go in by a doorway under the roots, through the shrine, and out into the wood."
ORIGIN = {
    "maker": "people who built in stone, and then, for five hundred years, trees that did not mind",
    "today": "nothing grows on what a pilot has built",
    "needs": "roots that creep over any wall left standing, and hold it together when it is hit",
}
N = 13


def build(w):
    feet = T.spread(N, 617, jitter=0.32)
    for i, d in enumerate(feet):
        stone, wood = W.TEAMS[i % 3], T.after(W.TEAMS[i % 3], 1 + (i // 3) % 2)
        x = T.round_about(d, i * 1.1)
        y = np.cross(d, x)
        A = 92 + 14 * math.sin(i * 2.2)                         # half the side of the shrine
        base = T.FLOOR + 26
        course = 25.0
        at = lambda u, v, h: d * (base + h) + x * u + y * v
        rows = 6 + i % 2
        faces = [(x, y), (y, -x), (-x, -y), (-y, x)]
        w.part = "root"                                         # the roots are laid first: the stones give way to them
        top = rows * course + 84
        lines = []
        for f, (o, s) in enumerate(faces):
            for j in range(4):
                v = ((j + 0.5) / 4 - 0.5) * 2 * A * 0.92 + 9 * math.sin(i + j * 3 + f)
                if abs(v) < 40:                                 # those over a door part round it
                    v = 40 * (1 if v > 0 else -1)
                b = lambda t, v=v, o=o, s=s, j=j, f=f: (
                    d * (base + top + 26 - 26 * t * 4) + o * (30 + (A * 0.62 - 30) * t * 4) + s * v * 0.75 * t * 4 if t < 0.25 else
                    d * (base + top - (top - rows * course - 10) * (t - 0.25) * 6.0) + o * (A * 0.62 + 16 + (A * 0.38) * (t - 0.25) * 6.0) + s * v * (0.75 + 0.25 * (t - 0.25) * 6) if t < 0.4167 else
                    d * (base + (rows * course + 10) * (1 - (t - 0.4167) * 2.2)) + o * (A + 19) + s * (v + 15 * math.sin(9 * t + j + i)) if t < 0.86 else
                    T.ground(d, W.unit(o * (A + 24) + s * v), math.hypot(A + 24, v) + 420 * (t - 0.86), 15 + 6 * math.sin(20 * t)))
                pts = [b(t) for t in np.linspace(0, 1, 44)]
                r = 12.5 + 3 * math.sin(j * 2 + f + i)
                w.rod(pts, r * 1.9, r * 1.5, 25, wood, normal=lambda p, o=o: o + d * 0.8, fill=0.92, taper=lambda t: 1.35 - 0.75 * t)
                lines.append(pts)
        for f in range(4):                                      # one root in the corner of every wall
            o = W.unit(faces[f][0] + faces[f][1])
            q = A * 1.414
            pts = [d * (base + top + 30) + o * 40, d * (base + top + 8) + o * A * 0.80, d * (base + rows * course + 14) + o * (q + 4), d * (base + rows * course * 0.5) + o * (q + 21), T.ground(d, o, q + 30, 24), T.ground(d, o, q + 130, 13)]
            w.rod(pts, 25, 19, 27, wood, normal=lambda p, o=o: o + d * 0.5, taper=lambda t: 1.3 - 0.7 * t)
        w.part = "trunk"
        H = 1120 - (base + top + 20)
        lean = T.round_about(d, i * 2.9)
        axis = lambda t: d * (base + top + 20 + H * 0.66 * t) + lean * 54 * math.sin(1.7 * t)
        T.stem(w, [axis(t) for t in np.linspace(0, 1, 16)], lambda t: 27 - 9 * t + 26 * math.exp(-t * 9), 8, 36, wood, thick=8, stagger=0.5)
        rng = np.random.default_rng(900 + i)                    # the crown: a wide flat one, high up
        P = axis(1)
        goals = []
        for z in range(46):
            a, q = z * 2.39996, 225 * math.sqrt((z + 0.5) / 46)
            g = P + (x * math.cos(a) + y * math.sin(a)) * q + d * (H * 0.26 + 26 * math.sin(z * 1.7) - q * 0.10)
            goals.append(W.unit(g) * min(1124, np.linalg.norm(g)))
        tree = T.reach(rng, [axis(0.94), axis(1)], goals, 38, kill=1.1, hold=0.35)
        w.part = "bough"
        T.limbs(w, tree, lambda q: 7 + 3.0 * q ** 0.5, wood)
        w.part = "leaf"
        for z, (e, g) in enumerate(T.ends(tree)):
            for v in range(4):
                h = W.unit(T.round_about(d, v * math.pi / 2 + z) + d * 0.25)
                w.plate(e + h * 21, W.unit(d - h * 0.3), h, (17, 4, 32), W.BLUE if (z * 4 + v) % 41 == 0 else T.after(wood, 1 + z % 2) if i % 3 == 5 else wood)
        w.part = "stone"
        for r in range(rows):                                   # walls in courses, a doorway in the middle of every side
            for f, (o, s) in enumerate(faces):
                n = 7
                for j in range(n):
                    v = ((j + 0.5) / n - 0.5) * 2 * A
                    if abs(v) < 0.33 * A and r < rows - 2:
                        continue
                    if (r * 5 + j * 3 + f * 7 + i * 11) % 23 == 0:
                        continue                                # fallen out
                    w.plate(d * (base + (r + 0.5) * course) + o * A + s * (v + (5 if r % 2 else -5)), o, s, (course * 0.92, 15, 2 * A / n * 0.93), stone)
        w.part = "frame"
        for o, s in faces:
            hh = (rows - 2) * course
            for q in (-1, 1):
                for z in range(4):
                    w.plate(d * (base + hh * (z + 0.5) / 4) + o * (A + 1) + s * q * 0.30 * A, o, d, (11, 27, hh / 4 * 0.92), T.after(stone, 3 - (1 + (i // 3) % 2)))
            w.plate(d * (base + hh + 7) + o * (A + 1), o, s, (15, 30, 0.88 * A), T.after(stone, 3 - (1 + (i // 3) % 2)))
        w.part = "roof"
        for z in range(4):                                      # a corbelled roof, stepping in
            q = A * (0.98 - 0.17 * z)
            h = rows * course + 11 + 19 * z
            for o, s in faces:
                m = max(3, 6 - z)
                for j in range(m):                              # each side stops short of the next one's end
                    w.plate(d * (base + h) + o * q + s * (((j + 0.5) / m - 0.5) * (2 * q - 30) + 15), d, s, (28, 16, (2 * q - 30) / m * 0.94), stone)
        w.part = "step"
        for o, s in faces:                                      # and steps down to the ground
            for z in range(3):
                for q in (-1, 0, 1):
                    p = T.ground(d, W.unit(o * (A + 24 + 30 * z) + s * q * 36), math.hypot(A + 24 + 30 * z, q * 36), 31 - 6 * z)
                    w.plate(p, W.unit(p), s, (25, 11, 31), stone)
        for z in range(4):
            o = W.unit(x * math.cos(z * math.pi / 2 + 0.42) + y * math.sin(z * math.pi / 2 + 0.42))
            b = T.ground(d, o, A * 1.4 + 74, 2)
            w.sow(b, b, W.BED)
        m = np.array(lines[2][17])
        w.sow(m, x, W.LEDGE)
    for j, c in enumerate(T.spread(70, 44, jitter=0.5)):        # pillars of a colonnade between them, some down
        if max(float(c @ f) for f in feet) > math.cos(0.47):
            continue
        dom = W.TEAMS[j % 3]
        o = T.round_about(c, j * 2.4)
        w.part = "pillar"
        n = 2 + j % 5
        for z in range(n):
            T.stem(w, [c * (T.FLOOR + 12 + 34 * z), c * (T.FLOOR + 12 + 34 * (z + 0.93))], lambda t: 17, 6, 40, dom, thick=9, spin=z * 0.3)
        w.plate(c * (T.FLOOR + 19 + 34 * n), c, o, (42, 9, 42), dom)
        for z in range(j % 3):
            p = T.ground(c, o, 74 + 42 * z, 28)
            T.stem(w, [p - o * 17, p + o * 17], lambda t: 17, 6, 40, dom, thick=9, spin=z)
    # one team to a kind of thing, not to a plant: bark, leaf and fruit tell themselves apart from across the cell
    detail.paint(w, root=W.TEAMS[1], trunk=W.TEAMS[1], stone=W.TEAMS[2], frame=W.TEAMS[2], step=W.TEAMS[2], pillar=W.TEAMS[2], roof=W.TEAMS[0], bough=W.TEAMS[0], leaf=W.TEAMS[0])
    land.first(w, "step", "roof")


D0 = T.spread(N, 617, jitter=0.32)[5]
X0 = T.round_about(D0, 5.5)
Y0 = np.cross(D0, X0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "shrine": {"pos": (D0 * 640 + X0 * 330 + Y0 * 190).tolist(), "target": (D0 * 600).tolist(), "fov": 84},
    "door": {"pos": (D0 * 545 + X0 * 260).tolist(), "target": (D0 * 510).tolist(), "fov": 84},
    "crown": {"pos": (D0 * 760 - Y0 * 400).tolist(), "target": (D0 * 850).tolist(), "fov": 92},
}
PARTS = {"nucleus": "Fiveroofs", "membrane": "Upperiscope", "cytoplasm": ("Sherd", "fountain"), "sky": "Gateways"}
FLORA = [
    {"species": "Frond", "element": "Time", "count": 12, "cap": 18, "sites": W.BED, "scale": 0.8},
    {"species": "StarMoss", "element": "Mass", "count": 16, "cap": 24, "sites": W.BED, "scale": 1.0},
    {"species": "Lotus", "element": "Space", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.7},
    {"species": "Ivy", "element": "Charge", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Peafowl", "Space"), ("Peafowl", "Mass"), ("Gecko", "Time"), ("Flittermouse", "Charge"), ("Elephant", "Mass"), ("Butterfly", "Time"), ("Draco", "Charge"))]
HIVES = [("Bee Hive", "Time")]
