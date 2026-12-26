"""The bones of a great hunter, still standing, with the core where its heart was.

The backbone goes over the top of the core in one bow from the skull to the end of the tail. The ribs come down round the core on both
sides and nearly meet below. It died on its feet with its mouth open, and nothing has dared to push it over.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "oldking"
SEED = 307
NAME = "The Old King"
DESCRIPTION = "The skeleton of a tyrant stands with the core inside its ribs. Run the cage from hip to collar, thread the windows of the skull and go out between the teeth, or slalom the spines of its back to the tip of the tail."
PARTS = {"nucleus": "Rootball", "membrane": "Strata", "cytoplasm": ("Grain", "layers"), "sky": "Starfield"}
ORIGIN = {
    "maker": "a hunter that died standing, so long ago that ferns have grown round its feet and died back ten thousand times",
    "today": "a fallen giant lies down where it dies",
    "needs": "awe: small creatures that will not come near the bones of what used to hunt them",
}
Y = W.unit(np.array([0.12, 0.98, -0.16]))
Z = W.unit(np.array([-0.88, 0.0, 0.47]) - Y * (np.array([-0.88, 0.0, 0.47]) @ Y))      # the way it faces
X = np.cross(Y, Z)
RIB, SPINE, SKULL = W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]


def at(x, y, z):
    return X * x + Y * y + Z * z


def hold(p, lo=455.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def curve(pts, n=120):
    """Through its points, evenly paced."""
    P = np.array(pts, float)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    L = np.array([[np.interp(q, d, P[:, a]) for a in range(3)] for q in np.linspace(0, d[-1], n)])
    for _ in range(int(n * 0.6)):
        L[1:-1] = (L[:-2] + 2 * L[1:-1] + L[2:]) / 4
    return L


BACK = B.path(curve([at(330, -560, -870), at(230, -160, -1050), at(90, 260, -960), at(0, 520, -690), at(0, 690, -340), at(0, 740, 20), at(0, 690, 360),
                     at(0, 640, 540), at(0, 680, 640)], 150))
HIP, COLLAR = 0.44, 0.83


def bone(w, pts, r, dom, rows=None, knob=1.5, flat=1.0, back=None, pane=24, thick=9):
    """A long bone: thin in the shaft, and a knuckle at either end."""
    P = B.path(B.bezier(pts, 40))
    size = [(0, r * knob * 0.7), (0.06, r * knob), (0.17, r * 1.05), (0.5, r * 0.86), (0.83, r * 1.05), (0.94, r * knob), (1, r * knob * 0.7)]
    b = B.Body(P, size, [(s, v * flat) for s, v in size], back=back)
    n = rows or max(5, int(b.length(30) / 34))
    b.lay(w, n, pane, lambda s, f, i, k: W.BLUE if s < 0.10 or s > 0.90 else dom, thick=thick, stagger=0.5, fill=0.88)
    return b


def spine(w):
    n = 58
    for i in range(n):
        s = (i + 0.5) / n
        c = BACK(s)
        z = W.unit(BACK(min(1, s + 0.01)) - BACK(max(0, s - 0.01)))
        o = W.unit(c - z * (c @ z))
        x = np.cross(z, o)
        r = float(np.interp(s, (0, 0.2, 0.42, 0.85, 1), (9, 22, 38, 34, 25)))
        long = 1390 * 1.9 / n
        w.part = "vertebra"
        for k in range(6):
            a = (k + 0.5) / 6 * math.tau
            d = o * math.cos(a) + x * math.sin(a)
            w.plate(c + d * r, d, z, (r * 0.96, 11, long * 0.70), SPINE)
        w.part = "blade"                                                   # the spines of the back, tallest over the hips
        h = float(np.interp(s, (0, 0.12, 0.40, 0.60, 0.86, 1), (0, 20, 124, 112, 82, 40)))
        m = int(h / 34) + 1
        for k in range(m):
            if h > 18:
                p = c + o * (r + 10 + h * (k + 0.5) / m) - z * 12 * (k + 0.5) / m
                if np.linalg.norm(p) < 1140:
                    w.plate(p, x, o, (26 - 3 * k, 11, h / m * 0.9), SPINE if k < m - 1 else W.BLUE)
        if 0.06 < s < 0.84:
            w.part = "wing"                                                # and the short ones to the side
            L = float(np.interp(s, (0.06, 0.40, 0.84), (14, 62, 40)))
            for q in (-1, 1):
                w.plate(c + x * q * (r + 9 + L / 2) + o * 6, W.unit(o - x * q * 0.3), x, (22, 10, L), SPINE)
        if s < 0.40 and i % 2:
            w.part = "chevron"
            w.plate(c - o * (r + 32), x, W.unit(-o - z * 0.4), (15, 9, 46), W.BLUE)
        if i in (24, 34, 42):
            w.sow(c + o * (r + h + 26), o, W.LEDGE)


def ribs(w):
    w.part = "rib"
    n = 9
    for i in range(n):
        s = HIP + 0.075 + (COLLAR - HIP - 0.075) * i / (n - 1)
        c = BACK(s)
        z = W.unit(BACK(s + 0.01) - BACK(s - 0.01))
        full = math.sin(math.pi * (0.16 + 0.70 * i / (n - 1))) ** 0.6
        ahead = -0.62 + 1.22 * i / (n - 1)
        for m in (-1, 1):
            P = []
            for t in np.linspace(0, 1, 30):
                a = 0.10 + (1.15 + 1.62 * full) * t                        # down from the back, round the side and in underneath
                d = Y * math.cos(a) + X * m * math.sin(a)
                lean = Z * (ahead * (1 - 0.15 * t) - 0.24 * math.sin(math.pi * t * 0.8))
                r = (1 - t) ** 3 * (np.linalg.norm(c) - 34) + (1 - (1 - t) ** 3) * (505 + 34 * math.sin(math.pi * t))
                P.append(W.unit(d + lean) * r)
            w.rod(P, 38, 22, 45, RIB, normal=W.unit, taper=lambda t: 1.0 - 0.45 * t)
            if m > 0 and i % 3 == 1:
                w.sow(P[15] * 1.05, W.unit(P[15]), W.LEDGE)
    w.part = "belly"                                                       # the fine cross ribs that floated in the skin below
    for j in range(8):
        lean = -0.50 + 0.135 * j
        for m in (-1, 1):
            P = [W.unit(-Y * math.cos(a) + X * m * math.sin(a) + Z * (lean + 0.10 * a)) * 580 for a in np.linspace(0.03, 0.50, 6)]
            w.rod(P, 15, 11, 44, W.BLUE, normal=W.unit)


def leg(w, m):
    hip = BACK(HIP) + X * m * 96 - Y * 40
    stride = 150 * m
    knee, ankle, toe = at(m * 420, -170, -430 + stride), at(m * 440, -560, -700 + stride * 0.9), at(m * 400, -905, -440 + stride)
    w.part = "leg"
    bone(w, [hip, hip * 0.4 + knee * 0.6 + X * m * 90, knee], 48, SKULL, knob=1.6, pane=30, thick=13)
    bone(w, [knee, (knee + ankle) / 2 + X * m * 12, ankle], 37, SKULL, knob=1.7, pane=28, thick=12)
    bone(w, [knee + X * m * 50 - Z * 26, (knee + ankle) / 2 + X * m * 58, ankle + X * m * 26], 13, W.BLUE, knob=1.2, pane=17, thick=8)
    bone(w, [ankle, (ankle + toe) / 2, toe], 33, SKULL, knob=1.5, pane=27, thick=12)
    w.part = "toe"
    for k, L in ((-1, 215), (0, 260), (1, 215)):
        a = k * 0.50
        g = W.unit(Z * math.cos(a) + X * math.sin(a))
        P = [toe + g * (20 + L * t) - Y * (26 - 52 * math.sin(math.pi * t) * (1 - t)) for t in np.linspace(0, 0.72, 4)]
        for p, q in zip(P[:-1], P[1:]):
            bone(w, [hold(p, hi=1105), hold(q, hi=1105)], 21, SKULL, rows=3, knob=1.25, pane=22, thick=10)
        c = hold(P[-1], hi=1105)
        w.rod([hold(c + g * 78 * t - Y * 34 * t * t, hi=1130) for t in np.linspace(0.05, 1, 4)], 34, 22, 25, W.BLUE, normal=Y, taper=lambda t: 1.0 - 0.75 * t)
    w.part = "hip"                                                         # the blade above the hip, and the two bars below it
    c = BACK(HIP)
    z = W.unit(BACK(HIP + 0.01) - BACK(HIP - 0.01))
    o = W.unit(c - z * (c @ z))
    for i in range(9):
        u = (i + 0.5) / 9 * 2 - 1
        h = 150 * (1 - 0.65 * u * u)
        for k in range(3):
            p = c + X * m * (78 + 12 * abs(u)) + z * u * 190 + o * (h * (k + 0.5) / 3 - 40)
            if 440 < np.linalg.norm(p) < 1140:
                w.plate(p, X * m, o, (39, 13, h / 3 * 0.9), RIB if k < 2 else W.BLUE)
    bone(w, [hip, hip - Y * 210 - Z * 80, hold(at(m * 40, -120, -860), hi=1000)], 21, RIB, pane=22)
    w.part = "arm"                                                         # and the arms everybody laughs at
    sh = hold(at(m * 330, 330, 470), 520)
    el, wr = hold(at(m * 420, 90, 560), 560), hold(at(m * 350, 70, 730), 560)
    bone(w, [sh, el], 17, RIB, pane=19)
    bone(w, [el, wr], 13, RIB, pane=17)
    for q in (-1, 1):
        w.rod([wr + (Z * 0.7 - Y * 0.6 + X * q * 0.3) * L_ - Y * 0.003 * L_ * L_ for L_ in np.linspace(12, 92, 4)], 15, 12, 25, W.BLUE, normal=X, taper=lambda t: 1.1 - 0.7 * t)


def skull(w):
    """Built the way it was: struts round open windows. u from the back of the head to the nose, v from the jaw line to the crown."""
    root = BACK(1.0)
    go = W.unit(at(0, -0.44, 0.90))
    up = W.unit(Y - go * (Y @ go))
    L = 420.0
    base = at(0, 650, 560)

    def side(m, u, v):
        top = np.interp(u, (0, 0.18, 0.45, 0.80, 0.95, 1), (150, 176, 158, 126, 88, 48))
        low = np.interp(u, (0, 0.3, 1), (-66, -34, -22))
        wide = np.interp(u, (0, 0.22, 0.45, 0.85, 1), (128, 136, 84, 62, 26))
        return base + go * L * u + up * (low + (top - low) * v) + X * m * wide * (1 - 0.42 * v ** 2)

    windows = ((0.13, 0.42, 0.075, 0.36), (0.31, 0.66, 0.062, 0.22), (0.54, 0.46, 0.125, 0.27), (0.88, 0.60, 0.05, 0.20))      # u, v, half sizes
    nu, nv = 18, 9
    for m in (-1, 1):
        w.part = "skull"
        for i in range(nu):
            for j in range(nv):
                u, v = (i + 0.5) / nu, (j + 0.5) / nv
                if any((abs(u - a) / p) ** 2.6 + (abs(v - b) / q) ** 2.6 < 1 for a, b, p, q in windows):
                    continue
                a, b = side(m, u + 0.02, v) - side(m, u - 0.02, v), side(m, u, v + 0.04) - side(m, u, v - 0.04)
                p = side(m, u, v)
                if np.linalg.norm(p) < 1140:
                    w.plate(p, np.cross(a, b), a, (np.linalg.norm(b) / 0.08 / nv * 0.89, 15, np.linalg.norm(a) / 0.04 / nu * 0.89), SKULL)
        w.part = "eye"
        p = side(m, 0.31, 0.66)
        w.ring(p + X * m * 9, W.unit(X * m + up * 0.3), 34, 15, 14, 12, W.BLUE, face="axis")
        w.part = "tooth"
        for k in range(11):
            u = 0.36 + 0.60 * k / 10
            h = 62 * (0.72 + 0.28 * math.sin(k * 2.4)) * (1 - 0.35 * k / 10)
            r0 = side(m, u, 0)
            g = W.unit(-up - go * 0.22)
            for q, wd in ((0.28, 19), (0.76, 12)):
                w.plate(r0 + g * (8 + h * q), X * m, g, (wd, wd * 0.8, h * 0.46), W.BLUE if q < 0.5 else RIB)
    w.part = "skull"
    for i in range(nu):                                                    # the roof, with a ridge along the nose
        u = (i + 0.5) / nu
        a, b = side(-1, u, 1), side(1, u, 1)
        for k in range(3):
            w.plate(a + (b - a) * (k + 0.5) / 3 + up * (7 if k == 1 else 0), up, go, (np.linalg.norm(b - a) / 3 * 0.86, 15, L / nu * 0.88), SKULL if k != 1 else W.BLUE)
    down = W.unit(go * 0.80 - up * 0.60)                                   # the jaw, dropped wide open
    hinge = base - up * 78 + go * 26
    ju = W.unit(up - down * (up @ down))
    for m in (-1, 1):
        w.part = "jaw"
        for i in range(13):
            u = (i + 0.5) / 13
            wide = np.interp(u, (0, 0.3, 0.85, 1), (112, 92, 52, 20))
            h = np.interp(u, (0, 0.25, 0.6, 1), (70, 92, 58, 42))
            for j in range(2):
                p = hinge + down * 385 * u + X * m * wide + ju * h * (j - 0.5) * 0.52
                w.plate(hold(p, 470, 1135), X * m, down, (h * 0.46, 15, 385 / 13 * 0.88), SKULL)
        w.part = "tooth"
        for k in range(9):
            u = 0.34 + 0.62 * k / 8
            wide = np.interp(u, (0, 0.3, 0.85, 1), (112, 92, 52, 20))
            h = 50 * (0.75 + 0.25 * math.sin(k * 2.1 + 1))
            r0 = hinge + down * 385 * u + X * m * wide + ju * np.interp(u, (0, 0.25, 0.6, 1), (35, 48, 31, 23))
            for q, wd in ((0.28, 17), (0.76, 11)):
                w.plate(hold(r0 + ju * (6 + h * q), 470, 1135), X * m, ju, (wd, wd * 0.8, h * 0.46), W.BLUE if q < 0.5 else RIB)


def ferns(w):
    """What came up round its feet."""
    rm = D.Room(w)
    w.part = "fern"
    n = 0
    for i, d in enumerate(W.fibonacci(150)):
        if d @ Y > -0.50 or not rm.free(d * 1060, 74, 8):
            continue
        u, v = W.tangent_pair(d)
        k_ = 6
        for k in range(k_):
            a = k / k_ * math.tau + i
            g = u * math.cos(a) + v * math.sin(a)
            P = [d * (1142 - 150 * t + 95 * t * t) + g * 118 * t for t in np.linspace(0.08, 1, 6)]
            for q in range(5):
                c, z = (P[q] + P[q + 1]) / 2, W.unit(P[q + 1] - P[q])
                b = W.unit(np.cross(z, d))
                wd = 40 * math.sin(math.pi * (0.25 + 0.62 * q / 5))
                for s in (-1, 1):
                    w.plate(c + b * s * wd * 0.52, W.unit(np.cross(z, b)), W.unit(b * s + z * 0.5), (12, 5, wd), SPINE if (k + n) % 3 else W.BLUE)
        if n % 2 == 0:
            w.sow(d * 1090, -d, W.CLIMB)
        n += 1


def build(w):
    spine(w)
    ribs(w)
    for m in (-1, 1):
        leg(w, m)
    skull(w)
    ferns(w)
    B.first(w, "eye", "tooth", "skull", "jaw", "rib", "toe")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.CLIMB, 4, air=(430, 460))
    B.plots(w, W.LEDGE, 3, air=(700, 1080))
    B.plots(w, W.WATER, 9, air=(560, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(1080, 120, 330).tolist(), "target": at(0, 30, 20).tolist(), "fov": 100},
    "front": {"pos": at(420, 260, 1060).tolist(), "target": at(0, 200, 0).tolist(), "fov": 100},
    "head": {"pos": at(560, 520, 860).tolist(), "target": at(0, 560, 720).tolist(), "fov": 88},
    "ribs": {"pos": at(-60, -40, 1080).tolist(), "target": at(0, 40, -200).tolist(), "fov": 96},
}
FLORA = [
    {"species": "Haircap", "element": "Space", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.4},
    {"species": "Horsetail", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Cycad", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GlowThreads", "element": "Time", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Pterosaur", "Space"), ("Triceratops", "Mass"), ("Ankylosaur", "Charge"), ("Dragonfly", "Time"))]
HIVES = []
