"""A crab at low tide with the core between its claws, on a beach it has written all over.

Sand bubbler crabs sift the wet sand for food and roll what is left into balls, and set them down in rays round the hole they came out of.
By the time the tide turns the whole beach is covered. The pattern is the crab's supper, and the core is what it found under it.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "crab"
SEED = 367
NAME = "Low Tide"
DESCRIPTION = "A crab holds the core up between its claws, over a beach it has covered in rays of rolled sand. Fly through the open claws, between the eyes on their stalks, and under the arches of its legs."
PARTS = {"nucleus": "Itislovelyout", "membrane": "Sandcastles", "cytoplasm": ("Tideline", "swell"), "sky": "Highwatermark"}
ORIGIN = {
    "maker": "a living crab, and everything it has rolled up since the water went out",
    "today": "creatures eat and leave nothing behind to show where they ate",
    "needs": "a grazer that leaves a pattern: rolled leavings set down in rays round its hole, wiped away when the tide of the cell turns",
}
Y = W.unit(np.array([0.02, 0.99, -0.06]))
Z = W.unit(np.array([-0.70, 0.0, -0.71]) - Y * (np.array([-0.70, 0.0, -0.71]) @ Y))      # the way it faces
X = np.cross(Y, Z)
SHELL, PALE, SAND = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def at(x, y, z):
    return X * x + Y * y + Z * z


def hold(p, lo=470.0, hi=1112.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def limb(w, P, size, rows, pane, dom, part, thick=15):
    """A straight piece of armour between two joints, and a dark hoop at the far one."""
    a, b = np.array(P[0]), np.array(P[-1])
    mid = P[1] if len(P) > 2 else (a + b) / 2
    body = B.Body(B.path(B.bezier([a, mid, b], 24)), size)
    w.part = part
    body.lay(w, rows, pane, dom, thick=thick, stagger=0.5, fill=0.90)
    g = W.unit(b - a)
    r = size[-1][1]
    w.part = "joint"
    w.ring(b, g, r * 1.02, r * 0.55, 15, max(7, int(r / 6)), W.BLUE)
    return body


def claw(w, root, tip, fat):
    """The hand and its two fingers, open round the side of the core. The inner edges carry teeth."""
    up = W.unit(tip - root)
    out = W.unit(Z - up * (Z @ up))                                      # flat to whoever it is facing
    side = W.unit(np.cross(up, out))
    palm = B.Body(B.path(B.bezier([root, root + up * 100, root + up * 215], 24)), [(0, fat * 0.45), (0.5, fat), (1, fat * 0.86)], [(0, fat * 0.40), (0.5, fat * 0.66), (1, fat * 0.52)], back=out)
    w.part = "claw"
    palm.lay(w, 7, 34, lambda s, f, i, k: W.BLUE if i == 6 else SHELL, thick=18, stagger=0.5, fill=0.90)
    heel = root + up * 215
    L = np.linalg.norm(tip - heel)
    for q, big in ((1, 1.0), (-1, 0.80)):
        s0 = side * q
        P = [hold(heel + s0 * (fat * 0.50 + 104 * math.sin(math.pi * min(1, 0.95 * t)) * big) * (1 - 0.62 * t * t) + up * L * big * t, 520) for t in np.linspace(0.02, 1, 14)]
        w.part = "finger"
        w.rod(P, fat * 0.80, fat * 0.62, 38, lambda k, n: PALE if k > n - 4 else SHELL, normal=out, taper=lambda t: 1.0 - 0.72 * t)
        w.part = "tooth"
        for k in range(6):
            p = P[2 + 2 * k - (k > 4)]
            w.plate(p - s0 * fat * (0.52 - 0.055 * k), out, -s0, (25 - 2 * k, 17, 22), W.BLUE)


def crab(w):
    # the shell: a wide low dome, sharp at the front corners, with the marks of its organs pressed in the top
    c = at(0, -770, -70)
    w.part = "shell"
    rows = 12
    for i in range(rows):
        v = (i + 0.5) / rows * 2 - 1                                       # -1 at the back, 1 at the front
        half = 430 * (1 - 0.30 * max(0, -v) ** 1.5) * math.sqrt(max(0.02, 1 - 0.80 * v * v * (1 if v < 0 else 0.72)))
        n = max(5, int(2 * half / 48))
        for k in range(n):
            u = (k + 0.5) / n * 2 - 1
            h = 172 * (1 - u * u) ** 0.6 * (1 - v * v) ** 0.45
            p = c + X * u * half + Z * v * 250 + Y * h
            o = W.unit(Y * 1.0 + X * u * 0.75 + Z * v * 0.62)
            groove = abs(abs(u) - 0.42 - 0.16 * math.sin(3 * v)) < 0.055 or (abs(u) < 0.42 and abs(v + 0.10 + 0.3 * u * u) < 0.07)
            w.plate(p, o, W.unit(Z - o * (Z @ o)), (2 * half / n * 0.90, 20, 500 / rows * 0.89), W.BLUE if groove else SHELL)
    w.part = "belly"
    for i in range(7):
        v = (i + 0.5) / 7 * 2 - 1
        half = 330 * math.sqrt(1 - 0.75 * v * v)
        n = max(4, int(2 * half / 66))
        for k in range(n):
            u = (k + 0.5) / n * 2 - 1
            p = c + X * u * half + Z * v * 215 - Y * (22 + 66 * (1 - u * u) * (1 - v * v))
            w.plate(p, W.unit(-Y + X * u * 0.4 + Z * v * 0.4), X, (52, 15, 2 * half / n * 0.9), PALE)
    w.part = "horn"
    for m in (-1, 1):
        for k in range(5):
            a = 0.10 + 0.17 * k
            p = c + X * m * 425 * math.cos(a) + Z * (225 * math.sin(a) + 60) + Y * 10
            g = W.unit(X * m * math.cos(a) + Z * (0.4 + math.sin(a)))
            w.plate(p + g * 30, Y, g, (34, 18, 56), W.BLUE if k % 2 else SHELL)
    # eyes on stalks, looking over the top of what it is holding
    for m in (-1, 1):
        a, b = c + at(m * 92, 60, 252), at(m * 150, -470, 330)
        w.part = "stalk"
        w.rod([a, (a + b) / 2 + X * m * 14, b], 32, 32, 26, PALE, normal=Z, taper=lambda t: 1.1 - 0.25 * t)
        w.part = "eye"
        top = b + W.unit(b - a) * 44
        for i, (h, r, n) in enumerate(((-34, 32, 9), (-10, 46, 12), (16, 44, 12), (40, 28, 8))):
            w.ring(top + Y * h, Y, r, 25, 17, n, W.BLUE if i in (1, 2) else PALE)
        w.plate(top + Y * 56, Y, X, (26, 14, 26), PALE)
    w.part = "mouth"
    for k in range(8):
        u = (k - 3.5) / 3.5
        w.rod([c + at(u * 92, 20 - 34 * t, 246 + 20 * t) for t in (0, 1, 2, 3)], 20, 16, 30, W.BLUE if k in (3, 4) else PALE, normal=Z, taper=lambda t: 1.0 - 0.3 * t)
    for m in (-1, 1):
        # the great arms: out, forward and up, and the claws close on the two sides of the core
        a, b, d = c + at(m * 300, 10, 200), at(m * 590, -760, 360), at(m * 720, -500, 260)
        limb(w, [a, b], [(0, 66), (0.5, 82), (1, 70)], 6, 36, SHELL, "arm", 17)
        limb(w, [b, d], [(0, 70), (0.5, 92), (1, 62)], 7, 36, SHELL, "arm", 17)
        claw(w, d, at(m * 690, 300, 130), 150 if m > 0 else 128)
        # four walking legs a side, each an arch
        for k, (hz, kz, fz) in enumerate(((120, 120, 200), (20, -60, -30), (-90, -280, -290), (-190, -520, -560))):
            wide = (800, 880, 800, 600)[k]
            hip = c + at(m * (360 - 34 * k), 6, hz + 40)
            knee = hold(at(m * wide * 0.86, -500 - 40 * (k == 3), kz))
            ankle = hold(at(m * (wide + 20), -680, (kz + fz) / 2), 470, 1080)
            foot = hold(at(m * (wide - 60), -900, fz), 470, 1112)
            limb(w, [hip, knee], [(0, 40), (0.5, 62), (1, 46)], 7, 30, SHELL, "leg", 13)
            limb(w, [knee, ankle], [(0, 46), (1, 36)], 4, 28, PALE, "leg", 12)
            w.part = "toe"
            w.rod([ankle, foot], 48, 36, 40, lambda i, n: W.BLUE if i == n - 1 else SHELL, normal=Z, taper=lambda t: 1.1 - 0.75 * t)
    for u in (-0.4, 0.4):
        w.sow(c + X * u * 430 + Y * 178, Y, W.LEDGE)


def beach(w):
    """Balls of sand in rays. Each hole has its own star, and where two stars meet they leave a path."""
    rm = D.Room(w)
    holes = [d for d in W.fibonacci(46) if d @ Y < 0.22]
    for h, c in enumerate(holes):
        u, v = W.tangent_pair(c)
        w.part = "hole"
        if rm.free(c * 1130, 40, 4):
            for k in range(9):
                q = 2 * math.pi * k / 9
                d = W.unit(c + (u * math.cos(q) + v * math.sin(q)) * 0.047)
                w.plate(d * 1140, W.unit(-c * 0.5 + u * math.cos(q) + v * math.sin(q)), -u * math.sin(q) + v * math.cos(q), (30, 12, 32), W.BLUE)
            if h % 3 == 0:
                w.sow(c * 1118, -c, W.CLIMB)
        w.part = "ball"
        rays = 13 + h % 4
        for k in range(rays):
            q0 = 2 * math.pi * k / rays + 0.4 * h
            for j in range(9):
                a = 0.095 + 0.036 * j
                q = q0 + 0.10 * math.sin(2.2 * a * 6 + h)
                d = W.unit(c * math.cos(a) + (u * math.cos(q) + v * math.sin(q)) * math.sin(a))
                near = max(d @ e for i, e in enumerate(holes) if i != h)
                if d @ c < near + 0.012 or d @ Y > 0.24 or a * 2 * math.pi / rays < 0.030:
                    continue
                size = 25 + 6 * math.sin(3 * j + k)
                p = d * (1142 - size * 0.6)
                if not rm.free(p, size * 0.7, 2):
                    continue
                g = W.unit(np.cross(d, c))
                w.plate(p, W.unit(d + g * 0.4), g, (size, size, size), PALE if (j + h) % 9 == 0 else SAND)


def build(w):
    crab(w)
    beach(w)
    B.first(w, "eye", "stalk", "mouth", "tooth", "finger", "claw", "joint", "toe")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 3, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(120, 60, 1090).tolist(), "target": at(0, -190, 0).tolist(), "fov": 100},
    "claw": {"pos": at(560, 300, 930).tolist(), "target": at(480, -60, 60).tolist(), "fov": 90},
    "back": {"pos": at(-380, 330, -960).tolist(), "target": at(0, -420, 0).tolist(), "fov": 100},
    "low": {"pos": at(-700, -560, 620).tolist(), "target": at(100, -640, -100).tolist(), "fov": 100},
}
FLORA = [
    {"species": "Halimeda", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "SeaPen", "element": "Charge", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Marram", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Elkhorn", "element": "Space", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crab", "Time"), ("Starfish", "Mass"), ("Gull", "Charge"), ("Scallop", "Space"))]
HIVES = []
