"""A slab of limestone split open, with the first bird in it, and the core where its heart was.

Teeth, claws, a long bony tail, and feathers. It was asked to choose and it did not.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "archaeopteryx"
SEED = 1075
NAME = "It Had Not Made Up Its Mind"
DESCRIPTION = "Somebody split a slab of stone for a roof, and there was a bird in it with teeth. It has claws half way along its wings and a tail like a lizard's, and every feather has left its mark. It had been in there for a hundred and fifty million years with its neck bent back. The core is where its heart was. Fly along the bones and over the feathers."
PARTS = {"nucleus": "Thereisonepieceover", "membrane": "Firebird", "cytoplasm": ("Fossils", "layers"), "sky": "Andhowdidthatmakeyoufeel"}
ORIGIN = {
    "maker": "the first living bird, and the still water that it came down in",
    "today": "a creature that has died is cleared away",
    "needs": "a dead creature that leaves its print: whatever comes down in still water stays there as a picture, and can be found again",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
STONE, FEATHER, BONE = W.TEAMS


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
    r2 = x * x + y * y
    n = W.unit(at(-0.00124 * x, -0.00124 * y, 1.0))
    return at(x, y, -600 + 0.00062 * r2) + n * up, n


def rim(a):
    """The broken edge of the slab."""
    return 985 + 46 * math.sin(3 * a + 0.6) + 30 * math.sin(7 * a + 2.0) + 18 * math.sin(13 * a)


BONES = []


def bone(w, P, wide, up=48, part="bone", knob=True, straight=False):
    wide *= 1.4
    line = [np.array(p, float) for p in P]
    C = np.array(line) if straight else np.array(B.bezier([np.append(p, 0) for p in line], 40))[:, :2]
    R = W.resample(np.array([hold(on(x, y, up)[0], 500, 1130) for x, y in C]), 38)
    n = on(*C[len(C) // 2])[1]
    w.part = part
    w.rod(R, wide, 34, 35, BONE, normal=n)
    if knob:
        for p in (R[0], R[-1]):
            ball(w, p + n * 4, (X, Y, Z), (wide * 0.82,) * 3, 14, (wide * 0.62, 16, wide * 0.62), BONE)
    BONES.append(C)


def slab(w):
    for row in range(-19, 20):
        for col in range(-20, 21):
            x, y = 56 * (col + 0.5 * (row % 2)), 53 * row
            r, a = math.hypot(x, y), math.atan2(y, x)
            e = rim(a)
            if r > e:
                continue
            p, n = on(x, y)
            if not 480 < np.linalg.norm(p) < 1130:
                continue
            q, _ = on(x + 20, y)
            w.part = "stone"
            w.plate(p, n, W.unit(q - p), (48, 5, 52), W.BLUE if (row * 7 + col * 3) % 19 == 0 else STONE)
    n = 104                                                                # the beds it is made of, at the edge
    for lay in range(3):
        for i in range(n):
            a = (i + 0.5 * lay) / n * math.tau
            r = rim(a) + 20 - 26 * lay
            p, nn = on(r * math.cos(a), r * math.sin(a), -34 - 30 * lay)
            if np.linalg.norm(p) > 1140:
                continue
            t = np.cross(nn, W.unit(at(math.cos(a), math.sin(a), 0)))
            w.part = "bed"
            w.plate(p, nn, W.unit(t), (54, 13, 54), W.BLUE if lay == 1 else STONE)


def print_(w, root, ang, L, wide, part="feather", up=26):
    """One feather: a quill with a vane on each side, pressed flat."""
    ux, uy = math.cos(ang), math.sin(ang)
    for j in range(int(L / 40)):
        t = (j + 0.5) * 40 / L
        half = wide * (0.55 + 0.6 * t if t < 0.7 else 0.97 - 2.0 * (t - 0.7))
        x, y = root[0] + ux * (j + 0.5) * 40, root[1] + uy * (j + 0.5) * 40
        if math.hypot(x, y) > rim(math.atan2(y, x)) - 24:
            break
        p, n = on(x, y, up)
        g = W.unit(on(x + ux * 20, y + uy * 20, up)[0] - p)
        s_ = np.cross(n, g)
        for m in (-1, 1):
            w.part = part
            w.plate(p + s_ * m * (half * 0.5 + 3), n, W.unit(g + s_ * m * 0.22), (half * 0.86, 22, 36), FEATHER)


def bird(w):
    for m in (-1, 1):
        S = (m * 300, 300)
        E = (m * 690, 470)
        H = (m * 850, 270)
        bone(w, [S, E], 40, straight=True)
        bone(w, [E, H], 30, straight=True)
        bone(w, [(E[0] - m * 8, E[1] - 52), (H[0] - m * 34, H[1] - 26)], 22, straight=True, knob=False)
        for j in range(3):                                                 # a hand, with claws on it
            a = (0.95 - 0.62 * j)
            c = (H[0] + m * 128 * math.cos(a), H[1] + 128 * math.sin(a))
            if math.hypot(*c) < 1040:
                bone(w, [(H[0] + m * 30 * math.cos(a), H[1] + 30 * math.sin(a)), c], 20, straight=True, knob=False, part="claw")
        for j in range(15):                                                # the flight feathers, off the back of the arm
            t = j / 14
            x = E[0] + (H[0] - E[0]) * t if t > 0.3 else E[0] - m * 300 * (0.3 - t)
            y = E[1] + (H[1] - E[1]) * t if t > 0.3 else E[1] - 130 * (0.3 - t)
            ang = -1.72 + 1.0 * t
            ang = ang if m > 0 else math.pi - ang
            print_(w, (x, y - 80), ang, 400 + 90 * t, 34, "wing", 24 + 20 * (j % 2))
    bone(w, [(20, 420), (330, 640), (250, 930), (-60, 900)], 34, part="neck")      # bent right back, as they all are
    # a small head, with teeth
    hx, hy = -150, 880
    p, n = on(hx, hy, 50)
    w.part = "skull"
    ball(w, p, (X, Y, Z), (124, 96, 60), 80, (36, 18, 36), BONE)
    w.part = "socket"
    w.ring(p + n * 58 + X * 0, n, 36, 16, 24, 20, W.BLUE, face="axis")
    for k in (0, 1):
        bone(w, [(hx - 80, hy + 26 - 70 * k), (hx - 330, hy - 60 - 78 * k)], 28, part="jaw", straight=True, knob=False)
        for j in range(5):
            x, y = hx - 118 - 46 * j, hy + 10 - 70 * k - 17 * j + (-30 if k == 0 else 30) - 2 * k * j
            p, n = on(x, y, 48)
            w.part = "tooth"
            w.plate(p, n, W.unit(on(x, y + 10)[0] - on(x, y)[0]), (12, 20, 26), W.BLUE)
    T = np.array(B.bezier([np.array(q + (0,), float) for q in ((60, -380), (120, -640), (330, -800), (560, -800))], 40))[:, :2]
    bone(w, [tuple(q) for q in T], 30, straight=True, part="tail", knob=False)
    for j in range(17):                                                    # and a tail with feathers down both sides of it
        i = int(6 + j * 32 / 16)
        d = T[min(39, i + 1)] - T[i - 1]
        a = math.atan2(d[1], d[0])
        for m in (-1, 1):
            c = T[i] + np.array([-math.sin(a), math.cos(a)]) * m * 40
            print_(w, c, a + m * 0.62, 200 + 60 * (j % 2), 30, "train", 24 + 20 * (j % 2))
    for m, P in ((-1, [(-150, -420), (-470, -560), (-330, -800), (-470, -900)]), (1, [(-60, -470), (-190, -700), (-80, -880), (-170, -960)])):
        for a, b in zip(P[:-1], P[1:]):
            bone(w, [a, b], 34 if a is P[0] else 24, straight=True, part="leg")
        for j in range(3):
            f = math.pi * (0.92 + 0.22 * j)
            c = (P[-1][0] + 96 * math.cos(f), P[-1][1] + 96 * math.sin(f) * 0.6)
            bone(w, [P[-1], c], 16, straight=True, knob=False, part="toe")


def build(w):
    bird(w)
    slab(w)
    B.first(w, "socket", "tooth", "claw", "toe", "jaw", "skull", "bone", "neck", "tail", "leg", "wing", "train", "bed", "stone")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "skull": {"pos": at(200, 800, 640).tolist(), "target": at(-20, 720, -200).tolist(), "fov": 108},
    "wing": {"pos": at(520, 420, 760).tolist(), "target": at(700, 200, -200).tolist(), "fov": 108},
    "tail": {"pos": at(-60, -700, 760).tolist(), "target": at(180, -640, -200).tolist(), "fov": 110},
}
FLORA = [
    {"species": "Cycad", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Ginkgo", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Horsetail", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "SeaLily", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Archaeopteryx", "Time"), ("Pterosaur", "Space"), ("Dragonfly", "Charge"), ("Ammon", "Mass"))]
HIVES = []
