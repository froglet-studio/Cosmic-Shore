"""A mandrill's face, all of it, with the core for a nose.

It has the brightest face of anything with fur, and it does not like it looked at.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "mandrill"
SEED = 1058
NAME = "It Is Rude to Stare"
DESCRIPTION = "This face fills the whole of one side of the cell, and the core is the end of its nose. The cheeks are ridged like a ploughed field, the beard is orange, and the eyes are small and a long way in and are looking at you. Fly up the bridge of the nose, along a cheek from ridge to ridge, and out through the mane."
PARTS = {"nucleus": "Bellowscamera", "membrane": "Nothingtowear", "cytoplasm": ("Leaf", "streams"), "sky": "Storyontopofstory"}
ORIGIN = {
    "maker": "a living mandrill and the figs that it has just been sitting on",
    "today": "a creature's colours are the same whatever it is feeling",
    "needs": "a face that says something: its colours come up brighter as a pilot comes nearer, and that is the only warning there is",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
RIDGE, MANE, WARM = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def on(x, y, up=0.0):
    """A place on the face, which is curved like the inside of a bowl round the core."""
    r2 = x * x + y * y
    p = at(x, y, -540 + 0.00062 * r2)
    n = W.unit(at(-0.00124 * x, -0.00124 * y, 1.0))
    return p + n * up, n


def strip(w, part, pts, broad, thick, dom, step=44, up=0.0, taper=None):
    """A band laid along a line on the face."""
    P = W.resample(np.array(B.bezier([np.array([x, y, 0.0]) for x, y in pts], 40)), step)
    n = len(P)
    for i in range(n):
        t = i / max(1, n - 1)
        p, nn = on(P[i][0], P[i][1], up)
        a, b = P[max(0, i - 1)], P[min(n - 1, i + 1)]
        g = W.unit(on(b[0], b[1])[0] - on(a[0], a[1])[0])
        if not 480 < np.linalg.norm(p) < 1130:
            continue
        w.part = part
        w.plate(p, nn, g, (broad * (taper(t) if taper else 1.0), thick, step * 0.90), dom(i) if callable(dom) else dom)


def face(w):
    for m in (-1, 1):
        for i in range(7):                                                 # the cheeks: ridge and furrow
            x0, x1 = 150 + 64 * i, 470 + 58 * i
            strip(w, "ridge", ((m * x0, 520 - 16 * i), (m * (x1 + 30), 260 - 10 * i), (m * (x1 + 10), -150), (m * (x1 - 110 + 6 * i), -470 + 22 * i)), 40, 58, lambda i_: RIDGE if i_ % 7 else W.BLUE, up=26, taper=lambda t: 0.55 + 1.5 * t * (1 - t) * 1.25)
        # small eyes, a long way in, under one long brow
        w.part = "eye"
        e, n_ = on(m * 245, 690, 50)
        w.ring(e, n_, 92, 46, 42, 18, WARM, face="axis")
        w.ring(e + n_ * 8, n_, 46, 32, 34, 20, W.BLUE, face="axis")
        w.plate(e + n_ * 16, n_, Y, (34, 24, 34), MANE)
        strip(w, "brow", ((m * 40, 790), (m * 200, 850), (m * 370, 800), (m * 440, 690)), 74, 78, lambda i_: MANE if i_ % 4 else W.BLUE, up=56)
        strip(w, "lid", ((m * 130, 612), (m * 230, 590), (m * 340, 630)), 34, 30, RIDGE, up=26)
        # ears
        for r in (92, 52):
            p, n_ = on(m * 800, 420, 40)
            w.part = "ear"
            w.ring(p, W.unit(n_ + X * m * 0.3), r, 44, 40, 18, RIDGE if r > 60 else WARM, face="axis")
        # the corners of the mouth, and the reason nobody argues
        strip(w, "lip", ((0, -600), (m * 220, -590), (m * 380, -520)), 56, 52, RIDGE, up=40)
        strip(w, "lip", ((0, -730), (m * 200, -720), (m * 330, -660)), 50, 44, RIDGE, up=30)
        strip(w, "tooth", ((m * 205, -590), (m * 215, -720), (m * 190, -850)), 62, 40, W.BLUE, step=38, up=86, taper=lambda t: 1.15 - 0.85 * t)
        for j in range(4):
            strip(w, "small tooth", ((m * (26 + 44 * j), -622), (m * (26 + 44 * j), -664)), 34, 26, W.BLUE, step=36, up=50)
    # the bridge of the nose, coming down on to the core
    for x in (-84, -42, 0, 42, 84):
        strip(w, "bridge", ((x * 0.55, 770), (x * 0.8, 660), (x * 1.25, 520)), 40, 60 - 0.25 * abs(x), WARM, step=40, up=70 - 0.35 * abs(x))
    for a in range(26):                                                    # and the nostrils' rim
        t = a / 26 * math.tau
        p = at(500 * math.cos(t), 500 * math.sin(t), -150)
        w.part = "rim"
        w.plate(p, W.unit(at(math.cos(t), math.sin(t), 0.9)), at(-math.sin(t), math.cos(t)), (104, 26, 60), WARM)


def fur(w):
    """Beard below, mane all round, in rows, longest outside."""
    for row, (r, n, long) in enumerate(((800, 58, 120), (890, 64, 124), (980, 70, 128), (1062, 76, 130))):
        for i in range(n):
            a = (i + 0.5 * (row % 2)) / n * math.tau
            x, y = r * math.cos(a), r * math.sin(a) * 1.0
            down = -math.sin(a)
            if row == 0 and (abs(math.cos(a)) > 0.80 and abs(y) < 640 or down > 0.93):
                continue
            p, n_ = on(x, y, 6 + 13 * row + 16 * math.sin(i * 2.4 + row))
            p = hold(p, 500, 1105)
            q, _ = on(x * 1.05, y * 1.05 - 26, 10)
            g = W.unit(q - on(x, y, 10)[0])
            beard = down > 0.62
            w.part = "beard" if beard else "mane"
            w.plate(p, W.unit(n_ + g * 0.18), g, (math.tau * r / n * 0.80, 20, long), W.BLUE if (i + row) % 6 == 0 else WARM if beard else MANE)


def build(w):
    face(w)
    fur(w)
    B.first(w, "eye", "tooth", "small tooth", "lid", "bridge", "rim", "brow", "lip", "ridge", "ear", "beard", "mane")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "eyes": {"pos": at(120, 660, 740).tolist(), "target": at(20, 640, -300).tolist(), "fov": 104},
    "cheek": {"pos": at(860, -60, 640).tolist(), "target": at(420, 60, -300).tolist(), "fov": 112},
    "mouth": {"pos": at(-200, -700, 700).tolist(), "target": at(0, -640, -300).tolist(), "fov": 108},
}
FLORA = [
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SausageTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.BASKET, "scale": 0.4},
    {"species": "ElephantEar", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "TitanArum", "element": "Charge", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Leopard", "Charge"), ("Beetle", "Mass"), ("Weaver", "Space"))]
HIVES = []
