"""A wentletrap, the staircase shell: one tube wound up round the core in open turns, held together by its ribs.

The turns never touch, which is what makes this shell rare. The skin between the ribs has worn to a lattice of threads,
so a pilot can fly the whole tube from its mouth to where it gets too tight, or slip in and out between two ribs.
"""
import math

import numpy as np

import bodies as B
import room
import detail as D
import world as W

KEY = "wentletrap"
SEED = 17
NAME = "Wentletrap"
DESCRIPTION = "A staircase shell winds up and over the core in one open spiral. Enter at the mouth, race up through its ribs as the turns tighten, and slip out between two of them before the top."
PARTS = {"nucleus": "Nautilus", "membrane": "Impossiblestairs", "cytoplasm": ("Ring", "streams"), "sky": "Slowcoaches"}
ORIGIN = {
    "maker": "fallen fauna: a giant sea snail whose shell was left, ribs whole and skin worn through",
    "today": "a dead giant leaves its body standing (ECOSYSTEM 26.11); none has a shell it lays as it grows",
    "needs": "a creature that adds to its own house from the front, a rib each time it rests",
}
UP = W.unit(np.array([-0.26, 0.93, 0.27]))
_F, _S = W.tangent_pair(UP)
# (turns, distance from the axle, height, radius of the tube)
KEYS = [(0.0, 788, -428, 191), (0.25, 785, -417, 183), (0.5, 777, -391, 177), (0.75, 770, -356, 171), (1.0, 757, -305, 166), (1.25, 744, -241, 159), (1.5, 726, -163, 152), (1.75, 703, -72, 145),
        (2.0, 676, 28, 137), (2.25, 641, 134, 129), (2.5, 598, 245, 120), (2.75, 540, 362, 108), (3.0, 474, 475, 96), (3.25, 402, 578, 84), (3.5, 326, 668, 71),
        (3.75, 252, 745, 59), (4.0, 184, 812, 47), (4.25, 126, 870, 37), (4.5, 78, 922, 28), (4.75, 42, 968, 20), (5.0, 16, 1010, 12)]
_T = np.linspace(0, 5, 1500)
_K = np.array(KEYS, float)
_cols = [np.interp(_T, _K[:, 0], _K[:, i]) for i in (1, 2, 3)]
_P = np.array([(_F * math.cos(t * math.tau) + _S * math.sin(t * math.tau)) * r + UP * h for t, r, h in zip(_T, _cols[0], _cols[1])])
_D = np.r_[0, np.cumsum(np.linalg.norm(np.diff(_P, axis=0), axis=1))]
LONG = _D[-1]


def tube(s):
    """Middle, radius, way along, out from the axle and the third way, at a distance s from the mouth."""
    s = min(max(s, 0), LONG)
    p = np.array([np.interp(s, _D, _P[:, i]) for i in range(3)])
    r = float(np.interp(s, _D, _cols[2]))
    a, b = (np.array([np.interp(min(max(s + d, 0), LONG), _D, _P[:, i]) for i in range(3)]) for d in (-12, 12))
    go = W.unit(b - a)
    out = p - UP * float(p @ UP)
    out = W.unit(out - go * float(out @ go)) if np.linalg.norm(out) > 1 else W.tangent_pair(go)[0]
    return p, r, go, out, np.cross(go, out)


def stations():
    """Where each rib stands: they come closer as the tube narrows."""
    s, out = 0.0, []
    while s < LONG - 6:
        out.append(s)
        s += 34 + 0.54 * float(np.interp(s, _D, _cols[2]))
    return out


RIB_AT = stations()


def whorl(s):
    """Each turn of the shell is one colour, ribs and skin alike, so the spiral can be counted from outside."""
    return W.TEAMS[(2, 1, 0, 2, 1)[min(4, int(np.interp(s, _D, _T)))]]


def shell(w):
    for k, s in enumerate(RIB_AT):
        p, r, go, out, up = tube(s)
        n = max(7, int(math.tau * r / 40))
        w.part = "rib"
        lip = 1.22 if k == 0 else 1.0
        for q in range(n):                                       # a rib is a blade standing off the tube, with a rolled edge
            a = q * math.tau / n
            o = out * math.cos(a) + up * math.sin(a)
            t = -out * math.sin(a) + up * math.cos(a)
            tall = (10 + 0.17 * r) * lip * (1 + 0.45 * max(0, math.cos(2 * a - 0.6)) ** 6)      # a small horn at the shoulder
            L = math.tau * (r + tall) / n * 0.88
            w.plate(p + o * (r + tall * 0.5), go - o * 0.25, t, (tall, 6, L), whorl(s))
            w.plate(p + o * (r + tall + 4) - go * 6, o, t, (12, 6, L), W.BLUE)
            if k == 0:
                w.plate(p + o * (r + tall + 22) - go * 16, o + go * 0.8, t, (24, 7, L * 1.08), whorl(s))
        if k + 1 >= len(RIB_AT):
            continue
        p2, r2, go2, out2, up2 = tube(RIB_AT[k + 1])
        w.part = "thread"                                        # what is left of the skin: threads along, and a few across
        m = max(6, int(math.tau * r / 62))
        for q in range(m):
            a = (q + 0.5) * math.tau / m
            if math.sin(3 * a + 0.55 * k) > 0.45 and r > 60:     # worn right through
                continue
            i, j = p + (out * math.cos(a) + up * math.sin(a)) * r, p2 + (out2 * math.cos(a) + up2 * math.sin(a)) * r2
            o = W.unit(out * math.cos(a) + up * math.sin(a))
            g = j - i
            reps = max(1, int(round(np.linalg.norm(g) / 42)))
            for e in range(reps):
                w.plate(i + g * (e + 0.5) / reps, o, g, (15 + 0.03 * r, 4, np.linalg.norm(g) / reps * 0.80), whorl(s))
        if k % 4 == 2 and r > 80:
            w.sow(p + out * (r + 34), out, W.LEDGE)
        if k % 5 == 1 and r > 90:
            w.sow(p + up * (r - 8), -up, W.WATER)


def sand(w):
    """The sea floor it was rolled across: ripples round the core, crossed by the one long groove it left."""
    w.part = "ripple"
    for j in range(1, 27):
        th = math.pi * j / 27
        n = int(math.tau * math.sin(th) * 432 / 40)
        for k in range(n):
            a = (k + 0.5 * (j % 2)) * math.tau / n
            wob = th + 0.075 * math.sin(3 * a + 1) + 0.04 * math.sin(7 * a)
            d = UP * math.cos(wob) + (_F * math.cos(a) + _S * math.sin(a)) * math.sin(wob)
            if math.sin(2 * a + 5 * th) > 0.93:
                if k % 2:
                    w.sow(d * 424, d, (W.BED, W.CLIMB, W.BASKET)[(j + k // 2) % 3])
                continue
            e = -_F * math.sin(a) + _S * math.cos(a)
            w.plate(d * 437, d + UP * 0.6, e, (21, 4, 32), W.BLUE if j % 6 == 0 else W.TEAMS[int((a / math.tau * 3 + j / 6) % 3)])


def wreck(w):
    """Smaller shells of its kind, tumbled about: a coil of ribs each, on the open side below."""
    w.part = "small"
    rng = np.random.default_rng(SEED)
    for k in range(26):
        a = k * W.GOLDEN
        h = rng.uniform(-0.95, 0.75)
        d = W.unit((_F * math.cos(a) + _S * math.sin(a)) * math.sqrt(1 - h * h) + UP * h)
        c = d * rng.uniform(1010, 1080) if k % 2 else d * rng.uniform(530, 590)
        if min(np.linalg.norm(_P[::15] - c, axis=1) - _cols[2][::15]) < 95:
            continue
        ax = W.unit(rng.normal(size=3))
        x, y = W.tangent_pair(ax)
        size = rng.uniform(0.8, 1.35)
        for i in range(26):
            t = i / 25
            b = t * 3.2 * math.tau
            R, r = (30 * (1 - t) ** 1.1 + 2) * size, (19 * (1 - t) + 4) * size
            o = x * math.cos(b) + y * math.sin(b)
            q = c + o * R + ax * (105 * t ** 0.8 - 45) * size
            g = -x * math.sin(b) + y * math.cos(b)
            w.plate(q, g, o, (2 * r * 0.8, 4, 2 * r), W.BLUE if i % 4 == 3 else W.TEAMS[(k + i // 4) % 3])


def build(w):
    shell(w)
    wreck(w)
    sand(w)
    D.paint(w, ripple=W.TEAMS[0], small=W.TEAMS[0])
    room.open_starts(w)                                          # a few small windows, so every pilot starts in clear air
    B.plots(w, W.CLIMB, 6, ('ripple', 'small'), apart=95)


def ride(s, ahead, off=0.0, fov=88):
    a, b = tube(s), tube(s + ahead)
    return {"pos": (a[0] + a[4] * a[1] * off).tolist(), "target": b[0].tolist(), "fov": fov}


SHOTS = {
    "whole": {"pos": (_F * 1650 + _S * -1250 + UP * 760).tolist(), "target": (UP * 90).tolist(), "fov": 54},
    "mouth": {"pos": (tube(0)[0] - tube(0)[2] * 760 + tube(0)[3] * 60 + UP * 120).tolist(), "target": tube(120)[0].tolist(), "fov": 64},
    "tube": ride(3100, 420),
    "top": {"pos": (UP * 1420 + _F * 520).tolist(), "target": (UP * 420).tolist(), "fov": 68},
}
FLORA = [
    {"species": "Coral", "element": "Time", "count": 8, "cap": 12, "sites": W.CLIMB, "scale": 1.0},
    {"species": "Anemone", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.8},
    {"species": "BrainCoral", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "Radiolarian", "element": "Time", "count": 5, "cap": 8, "sites": W.BASKET, "scale": 0.7},
    {"species": "Reed", "element": "Space", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.7},
    {"species": "StarMoss", "element": "Mass", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.7},
    {"species": "BeardLichen", "element": "Space", "count": 5, "cap": 6, "sites": W.WATER, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ammon", "Time"), ("Ammon", "Mass"), ("Copepod", "Time"), ("Brittlestar", "Time"), ("Clawfish", "Space"), ("Salp", "Time"))]
HIVES = []
