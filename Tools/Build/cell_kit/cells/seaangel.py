"""A sea angel, which is a snail that gave up its shell, with the core where its heart is.

It is clear all through. It flies on what used to be its foot. Its head opens, and six arms come out of it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "seaangel"
SEED = 761
NAME = "An Angel Until Lunchtime"
DESCRIPTION = "A sea angel is flying under the ice, and it is so clear that the core can be seen beating inside it. Go in through its side and round the core, then out along a wing. The six orange arms come out of the top of its head. It only does that when it has seen something it likes."
PARTS = {"nucleus": "Itislovelyout", "membrane": "Slowtown", "cytoplasm": ("Snowflake", "even"), "sky": "Slowcoaches"}
ORIGIN = {
    "maker": "a living sea angel and the sea butterfly that it follows about all winter",
    "today": "nothing in the cell can be seen through, so a pilot never knows what a creature is carrying",
    "needs": "a glass body: a creature whose crystal shows from every side, and which stops being gentle the moment its own prey is near",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GLASS, GUT, INK = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


RIM = [(1.0, 60), (0.93, 150), (0.86, 188), (0.76, 176), (0.68, 142), (0.58, 214), (0.46, 336), (0.30, 440), (0.0, 505), (-0.28, 448), (-0.52, 340), (-0.74, 214), (-0.92, 96), (-1.0, 26)]


def wide(t):
    """How wide the bag is at height t."""
    ts, rs = zip(*RIM[::-1])
    return float(np.interp(t, ts, rs))


def bag(t, f, k=1.0):
    lean = 60 * math.sin(2.2 * t)
    return at(wide(t) * k * math.sin(f) + lean, 1010 * t, wide(t) * k * math.cos(f))


def angel(w):
    for j in range(14):                                                    # the seams, top to tail
        f = math.tau * (j + 0.5) / 14
        w.part = "seam"
        P = np.array([hold(bag(t, f), 482, 1120) for t in np.linspace(0.62, -0.98, 60)])
        w.rod(W.resample(P, 46), 30, 18, 46, GLASS if j % 2 else W.BLUE, normal=lambda q: W.unit(q - Y * (q @ Y) * 0.6), taper=lambda t: 1.15 - 0.75 * t)
    for t in (0.50, 0.36, -0.40, -0.56, -0.70, -0.82):                     # hoops, none across the core
        r, n = wide(t), max(8, int(math.tau * wide(t) / 52))
        for q in range(n):
            f = math.tau * q / n
            w.part = "hoop"
            p = hold(bag(t, f), 482, 1120)
            s_ = W.unit(bag(t, f + 0.02) - bag(t, f - 0.02))
            if min(abs((f / math.tau * 14 - 0.5) % 1.0), 1 - abs((f / math.tau * 14 - 0.5) % 1.0)) * math.tau * r / 14 > 34:
                w.plate(p, W.unit(np.cross(s_, Y)), s_, (20, 16, 36), GLASS)
    head = B.Body(B.path([bag(t, 0, 0) for t in np.linspace(0.60, 0.985, 20)], 20), [(0, 176), (0.2, 142), (0.42, 178), (0.68, 188), (0.86, 150), (1, 86)], [(0, 176), (0.2, 142), (0.42, 178), (0.68, 188), (0.86, 150), (1, 86)], back=Z)
    skin(w, head, 9, 44, 17, lambda s, f, i, q: ("collar", W.BLUE) if i == 1 else ("head", GLASS))
    for m in (-1, 1):                                                      # two horns
        r = bag(0.88, math.pi / 2 * m)
        w.part = "horn"
        w.rod(W.resample(np.array([hold(p, 480, 1130) for p in B.bezier([r, r + X * m * 130 + Y * 10, r + X * m * 210 + Y * 150], 12)]), 34), 46, 40, 34, INK, normal=Z, taper=lambda t: 1.2 - 0.7 * t)
    top = bag(0.97, 0, 0)
    for j in range(6):                                                     # and what comes out at lunchtime
        f = math.tau * j / 6 + 0.3
        d = X * math.sin(f) + Z * math.cos(f)
        P = [top + d * 60, top + d * 200 + Y * 90, top + d * 400 + Y * 20, top + d * 470 - Y * 190, top + d * 380 - Y * 260]
        tube(w, P, [(0, 52), (0.4, 46), (1, 14)], [(0, 52), (0.4, 46), (1, 14)], 16, 34, lambda s, g, i, q: ("arm", INK if i % 4 == 3 else GUT), back=d, lo=700, hi=1130, thick=16)
    # the gut, which is orange, under the heart
    gut = B.Body(B.path([bag(t, 0, 0) for t in np.linspace(-0.50, -0.93, 16)], 16), [(0, 60), (0.25, 170), (0.6, 120), (1, 26)], [(0, 60), (0.25, 170), (0.6, 120), (1, 26)], back=Z)
    skin(w, gut, 11, 42, 20, lambda s, f, i, q: ("gut", INK if (i + q) % 5 == 0 else GUT))


def wings(w):
    """What used to be a foot: two broad paddles, just past the top of the stroke."""
    for m in (-1, 1):
        def p(u, v):
            """u from the root to the tip, v from the back edge to the front one."""
            x = 410 + 640 * u
            chord = 390 * math.sin(math.pi * min(1, 0.22 + 0.74 * u)) ** 0.7
            y = 270 + 360 * u - 330 * u * u + v * chord
            return at(m * x, y, -60 + 330 * u * u + 110 * v * u)
        nu, nv = 15, 9
        for i in range(nu):
            for j in range(nv):
                u, v = (i + 0.5) / nu, (j + 0.5) / nv * 2 - 1
                q = p(u, v)
                a = p(u + 0.02, v) - p(u - 0.02, v)
                b = p(u, v + 0.04) - p(u, v - 0.04)
                n = W.unit(np.cross(a, b))
                g = W.unit(a)
                edge = i == nu - 1 or j in (0, nv - 1)
                if not 490 < np.linalg.norm(q) < 1120:
                    continue
                w.part = "wing edge" if edge else "wing"
                w.plate(q, n, g, (np.linalg.norm(b) / 0.08 * 2 / nv * 0.84, 16, np.linalg.norm(a) / 0.04 / nu * 0.86), INK if edge else W.BLUE if j % 3 == 1 else GLASS)


def ice(w):
    """The underside of the ice, broken, with the light coming down at the gaps."""
    for q, d in enumerate(W.fibonacci(190)):
        up = d @ Y
        if up < 0.42 or d @ Z > 0.45 or up > 0.90:
            continue
        r = 1085 + 22 * math.sin(q * 1.9)
        w.part = "ice"
        s_ = 70 + 34 * abs(math.sin(q * 2.7))
        g = W.unit(np.cross(d, W.unit(np.array([math.sin(q), math.cos(q * 1.3), 0.4]))))
        w.plate(d * r, W.unit(d + g * 0.16), g, (s_, 28, s_ * 1.25), W.BLUE)


def build(w):
    angel(w)
    wings(w)
    ice(w)
    B.first(w, "horn", "arm", "gut", "head", "collar", "wing edge", "wing", "seam", "hoop", "ice")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(120, 60, 1160).tolist(), "target": at(0, 40, 0).tolist(), "fov": 114},
    "head": {"pos": at(-520, 780, 820).tolist(), "target": at(0, 820, 0).tolist(), "fov": 88},
    "wing": {"pos": at(960, 620, 640).tolist(), "target": at(380, 220, 0).tolist(), "fov": 100},
    "below": {"pos": at(-460, -980, 520).tolist(), "target": at(0, -120, 0).tolist(), "fov": 108},
}
FLORA = [
    {"species": "SeaLily", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "SeaPen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "VenusBasket", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Copepod", "Time"), ("Krill", "Mass"), ("Salp", "Charge"), ("Squid", "Space"))]
HIVES = []
