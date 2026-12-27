"""One seahorse holding the core in its tail, the way it would hold a stem of grass against the current.

The tail winds more than one and a half times round, then opens into an armoured body that rises beside the core and
bows its head over it. It is a father: the pouch is open and his young are drifting out among the grass.
"""
import math

import numpy as np

import ground as G
import bodies as B
import world as W

KEY = "seahorse"
SEED = 77
NAME = "Seahorse"
DESCRIPTION = "A seahorse holds on to the core with his tail while his young drift out of the pouch. Fly down through the coil, up his ridged back, and under his long bowed snout."
PARTS = {"nucleus": "Seahorses", "membrane": "Kelp", "cytoplasm": ("Helix", "clumps"),
         "sky": "Pleats"}
ORIGIN = {
    "maker": "one living seahorse that took the core for something to hold on to",
    "today": "a colony of members keeps a body's shape (the giants of ECOSYSTEM 26); none holds on to anything",
    "needs": "a creature that anchors itself to the core or a plant by its tail, and one that carries its young",
}
WEED, YOUNG, HIDE = W.TEAMS                              # one colour to a kind of thing: striped in all three, he could not be told from the grass
AXIS = W.unit(np.array([0.24, 0.93, 0.27]))
_U, _V = W.tangent_pair(AXIS)
# (turn, latitude, distance from the middle, half width) from the tip of the tail to the back of the head
KEYS = [(-0.4, -0.98, 470, 13), (0.9, -0.86, 480, 19), (2.4, -0.62, 487, 25), (4.0, -0.40, 494, 32), (5.6, -0.24, 502, 40), (7.2, -0.12, 514, 49),
        (8.6, 0.00, 536, 60), (9.6, 0.05, 590, 74), (10.35, 0.10, 690, 98), (10.8, 0.24, 800, 140), (11.0, 0.45, 852, 158), (11.02, 0.66, 850, 140), (10.90, 0.86, 890, 106),
        (10.72, 1.02, 925, 78), (10.45, 1.12, 940, 74)]


def place(a, lat, r):
    return ((_U * math.cos(a) + _V * math.sin(a)) * math.cos(lat) + AXIS * math.sin(lat)) * r


_K = G.smooth(np.array(KEYS), 900)
_P = np.array([place(a, l, r) for a, l, r, _ in _K])
_D = np.r_[0, np.cumsum(np.linalg.norm(np.diff(_P, axis=0), axis=1))]
LONG = _D[-1]


def at(s):
    """Middle, half width, way along, out from the core and side at a distance s from the tip of the tail."""
    s = min(max(s, 0), LONG)
    p = np.array([np.interp(s, _D, _P[:, i]) for i in range(3)])
    h = float(np.interp(s, _D, _K[:, 3]))
    a, b = (np.array([np.interp(min(max(s + d, 0), LONG), _D, _P[:, i]) for i in range(3)]) for d in (-9, 9))
    go = W.unit(b - a)
    out = W.unit(p)
    out = W.unit(out - go * float(out @ go))
    return p, h, go, out, np.cross(go, out)


def body(w):
    """Ring after bony ring: square in section, a ridge along each corner, skin sunk between."""
    s, k = 6.0, 0
    while s < LONG - 10:
        p, h, go, out, side = at(s)
        L = 17 + 0.27 * h
        deep = h * (1.0 if h < 90 else 1.12)
        own = k // 2 % 3
        corners = [(out * x * deep + side * y * h * 0.82) for x, y in ((1, 1), (1, -1), (-1, -1), (-1, 1))]
        w.part = "skin"
        for c in range(4):
            a, b = corners[c], corners[(c + 1) % 4]
            n = max(1, int(round(np.linalg.norm(b - a) * 0.74 / 25)))
            for i in range(n):
                t = 0.15 + 0.70 * (i + 0.5) / n
                q = (a + (b - a) * t) * (0.86 + 0.16 * math.sin(math.pi * t))
                w.plate(p + q, W.unit(a + b), go, (np.linalg.norm(b - a) * 0.70 / n * 0.86, 3, L * 0.80), W.BLUE if c == 2 or own == 0 and h < 90 else HIDE)     # a pale belly, and pale bands down the tail
        w.part = "ridge"
        for c in range(4):
            o = W.unit(corners[c])
            w.plate(p + corners[c] * 0.98, o, go, (8 + h * 0.10, 6, L * 0.9), W.BLUE)
            if k % 2 and h > 24:
                w.plate(p + corners[c] + o * (6 + 0.13 * h), side, o - go * 0.35, (5 + 0.05 * h, 5, 12 + 0.26 * h), W.BLUE)
        if h > 90 and k % 2 == 0:
            w.sow(p - out * (deep + 14), -out, W.WATER)
        if k % 9 == 4 and h > 28:
            w.sow(p + out * (deep + 10), out, W.LEDGE)
        s += L
        k += 1
    w.part = "fin"                                               # the fin on his back that does all the work, mid beat
    for i in range(24):
        s = LONG * 0.785 + i * 13
        p, h, go, out, side = at(s)
        tall = 125 * math.sin(math.pi * (i + 1.5) / 26) ** 0.6
        lean = out + side * 0.42 * math.sin(i * 0.75) + go * 0.25
        w.rod([p + out * h * 1.10 + W.unit(lean) * tall * q for q in (0.0, 0.5, 1.0)], 10, 3.5, 36, YOUNG if i % 3 else W.BLUE, normal=go)


def neck_frame():
    """The head is bowed in over the core, chin down, crest outward."""
    p, h, _, _, _ = at(LONG)
    in_ = -W.unit(p - AXIS * float(p @ AXIS))
    fwd = W.unit(in_ * 0.84 - AXIS * 0.52)
    side = np.cross(fwd, in_)
    side = W.unit(side)
    top = np.cross(side, fwd)
    return p, h, fwd, top if top @ AXIS > 0 else -top, side


def head(w):
    p, h, fwd, top, side = neck_frame()
    c = p + fwd * 26
    w.part = "head"
    line = [c - fwd * 60 + top * 6, c, c + fwd * 60, c + fwd * 104, c + fwd * 150, c + fwd * 235, c + fwd * 270]
    G.loft(w, line, (52, 84, 74, 42, 31, 29, 40), lambda i, k, m, n: W.BLUE if i % 5 == 4 else HIDE, step=17, pane=19, thick=4, ref=top, squash=0.78)
    w.ring(c + fwd * 276, fwd, 34, 9, 9, 10, W.BLUE, face="axis")
    w.part = "eye"
    for m in (-1, 1):                                            # turrets that look two ways at once
        e = c + fwd * 34 + side * m * 66 + top * 16
        o = W.unit(side * m + fwd * 0.4 * m + top * 0.2)
        for j, r in enumerate((32, 27, 20, 11)):
            w.ring(e + o * 9 * j, o, r, 7, 7, (12, 10, 8, 5)[j], (HIDE, W.BLUE, YOUNG, W.BLUE)[j], face="axis")
        w.add(e + o * 36, W.frame(o, top), (13, 13, 8), W.BLUE)
        w.plate(c - fwd * 30 + side * m * 70, side * m, top - fwd * 0.6, (44, 4, 54), YOUNG)                       # a small fin at each cheek
        for j in range(5):
            w.plate(c - fwd * (52 + 5 * j) + side * m * (72 + 9 * j) + top * (14 * j - 26), top, side * m - fwd * 0.7, (12, 3, 44), YOUNG)
    w.part = "crown"
    for k in range(5):
        a = k * math.tau / 5
        o = fwd * math.cos(a) + side * math.sin(a)
        b = c - fwd * 26 + top * 76 + o * 24
        w.rod([b, b + top * 34 + o * 10, b + top * 62 + o * 34], 13, 10, 24, HIDE, normal=np.cross(top, o), taper=lambda t: 1.2 - 0.5 * t)
        for j in (-1, 0, 1):
            w.plate(b + top * 72 + o * 40 + np.cross(top, o) * 11 * j, o, top + o * 0.6 + np.cross(top, o) * 0.6 * j, (6, 5, 26), W.BLUE)
    for j in range(7):                                           # spines down the back of the neck
        q, hh, go, out, sd = at(LONG - 20 - 46 * j)
        w.plate(q + out * (hh * 1.0 + 24), sd, out - go * 0.5, (10, 7, 46 - 3 * j), W.BLUE)


def young(w, c, fwd, top, size, k):
    side = np.cross(fwd, top)
    dom, two = YOUNG, HIDE
    pts = [c + (top * y + fwd * x) * size for x, y in ((6, 56), (-10, 44), (-14, 24), (2, 4), (4, -16), (-6, -34), (-18, -46), (-14, -60), (0, -58))]
    P = G.smooth(np.array(pts), 40)
    R = np.interp(np.linspace(0, 1, 40), (0, .3, .5, 1), (7, 11, 10, 2.5)) * size
    Q = W.resample(P, 9.5 * size)
    for i in range(len(Q) - 1):
        r = float(np.interp(i / len(Q), np.linspace(0, 1, 40), R))
        w.plate((Q[i] + Q[i + 1]) / 2, side, Q[i + 1] - Q[i], (2 * r, 1.5 * r, 8.2 * size), W.BLUE if i % 4 == 3 else dom)
    h = c + (top * 60 + fwd * 14) * size
    w.plate(h, side, fwd - top * 0.35, (15 * size, 13 * size, 20 * size), two)
    w.plate(h + (fwd * 21 - top * 7) * size, side, fwd - top * 0.35, (6 * size, 6 * size, 24 * size), dom)
    w.plate(h + (top * 13 - fwd * 5) * size, side, top - fwd * 0.3, (6 * size, 4 * size, 13 * size), W.BLUE)
    w.plate(c + (top * 22 - fwd * 28) * size, side, -fwd + top * 0.3, (18 * size, 2.5, 15 * size), two)


def pouch(w):
    p, h, go, out, side = at(LONG * 0.835)
    front = -out
    w.part = "pouch"
    rim = p + front * (h * 1.22) + go * 40
    w.ring(rim, W.unit(front + go * 0.8), 40, 14, 9, 14, W.BLUE, face="axis")
    w.ring(rim - W.unit(front + go * 0.8) * 13, W.unit(front + go * 0.8), 52, 14, 9, 16, HIDE, face="axis")
    w.part = "young"
    base = at(LONG * 0.835)
    for k in range(26):                                          # out of the pouch and away round the core, growing as they go
        t = (k + 0.5) / 26
        a = 11.0 + 0.30 + 5.3 * t
        c = place(a, 0.58 + 0.30 * math.sin(4.6 * t) - 0.25 * t + 0.10 * math.sin(k * 2.4), 640 + 300 * t ** 0.7 + 62 * math.sin(k * 1.7))
        if k < 2:
            c = rim + W.unit(front + go * 0.8) * (52 + 62 * k)
        face = W.unit(np.cross(AXIS, W.unit(c)) * (1 if k % 4 else -1) + W.unit(c) * 0.5 * math.sin(k))
        up = W.unit(AXIS + W.unit(c) * 0.4 * math.sin(k * 1.3))
        up = W.unit(up - face * float(up @ face))
        young(w, c, face, up, 0.7 + 0.75 * t, k)
    del base


def grass(w):
    """Long blades that all lean with one current, in tufts between the turns of the tail and over the far side."""
    tail = _P[:: 18]
    tufts = 0
    for k, d in enumerate(W.fibonacci(130)):
        gap = np.linalg.norm(tail - d * 470, axis=1).min()
        if gap < 84 or d @ AXIS > 0.88:
            continue
        tufts += 1
        u, v = W.tangent_pair(d)
        flow = W.unit(np.cross(AXIS, d) + AXIS * 0.35 * math.sin(3 * d[0]))
        w.part = "grass"
        for j in range(3):
            a = j * 2.094 + k
            root = W.unit(d + (u * math.cos(a) + v * math.sin(a)) * 0.035) * 426
            tall = 150 + 120 * ((k * 7 + j * 3) % 10) / 10
            line = [root + d * tall * q + flow * tall * 0.62 * q ** 2 + np.cross(d, flow) * 12 * math.sin(5 * q + k) for q in np.linspace(0.02, 1, 14)]
            w.rod(line, 13, 3.5, 30, (YOUNG if k % 3 == 0 else WEED) if j or k % 4 else W.BLUE, normal=np.cross(d, flow), taper=lambda t: 1.15 - 0.75 * t ** 2)
        e = W.unit(d + u * 0.09)
        w.sow(e * 424, e, (W.BED, W.CLIMB, W.BASKET)[tufts % 3])


def grown(w, draw, about, by):
    """Draw something `by` times as big round a point."""
    n = len(w.c)
    draw(w)
    keep = []
    for i in range(n, len(w.c)):
        w.c[i] = about + (w.c[i] - about) * by
        w.s[i] = w.s[i] * by
        reach, d = np.linalg.norm(w.s[i]) / 2, np.linalg.norm(w.c[i])
        if w.inner < d - reach and d + reach < w.outer:
            keep.append(i)
    for rows in (w.c, w.R, w.s, w.dom, w.kind, w.tag):
        rows[n:] = [rows[i] for i in keep]


def eelgrass(w):
    """A few giant blades, twisting as they rise, with small rings of sea squirts along them."""
    tail = _P[:: 18]
    for k, d in enumerate(W.fibonacci(44)):
        if min(np.linalg.norm(tail - d * r, axis=1).min() for r in (450, 600, 760)) < 150 or d @ AXIS > 0.80:
            continue
        flow = W.unit(np.cross(AXIS, d) + AXIS * 0.35 * math.sin(3 * d[0]))
        cross = np.cross(d, flow)
        tall = 470 + 110 * math.sin(k * 2.3)
        line = np.array([d * (428 + tall * q) + flow * 330 * q ** 1.8 + cross * 45 * math.sin(4.5 * q + k) for q in np.linspace(0, 1, 40)])
        P = W.resample(line[np.linalg.norm(line, axis=1) < 1140], 34)
        w.part = "eelgrass"
        for i in range(len(P) - 1):
            t = i / len(P)
            go = W.unit(P[i + 1] - P[i])
            a = 2.6 * t + k
            x = W.unit(cross * math.cos(a) + np.cross(go, cross) * math.sin(a))
            for m in (-1, 1):
                wide = 23 * (1.1 - 0.7 * t ** 2)
                w.plate((P[i] + P[i + 1]) / 2 + x * m * wide * 0.56, np.cross(go, x) + x * m * 0.25, go, (wide, 4, 29), W.BLUE if i % 6 == 5 else YOUNG)
        w.part = "squirt"
        for q in (0.35, 0.55, 0.75):
            c = P[int(q * (len(P) - 1))]
            w.ring(c, W.unit(P[int(q * (len(P) - 1)) + 1] - c), 32, 9, 12, 9, WEED)


def build(w):
    eelgrass(w)
    grown(w, head, neck_frame()[0], 1.5)
    body(w)
    pouch(w)
    grass(w)
    B.first(w, "pouch")


_n = neck_frame()
_b = at(LONG * 0.86)
SHOTS = {
    "whole": {"pos": place(8.95, 0.42, 1120).tolist(), "target": (AXIS * 190).tolist(), "fov": 84},
    "head": {"pos": (_n[0] + _n[2] * 190 + _n[4] * 640 + _n[3] * 130).tolist(), "target": (_n[0] + _n[2] * 170).tolist(), "fov": 66},
    "young": {"pos": place(12.2, 0.85, 960).tolist(), "target": place(13.1, 0.60, 760).tolist(), "fov": 84},
    "coil": {"pos": place(3.2, -0.15, 640).tolist(), "target": place(4.1, -0.32, 520).tolist(), "fov": 88},
}
FLORA = [
    {"species": "GiantKelp", "element": "Space", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 2.4},
    {"species": "Coral", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.9},
    {"species": "Anemone", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.7},
    {"species": "BrainCoral", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "Reed", "element": "Space", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.7},
    {"species": "StarMoss", "element": "Time", "count": 6, "cap": 8, "sites": W.LEDGE, "scale": 0.6},
    {"species": "BeardLichen", "element": "Time", "count": 5, "cap": 6, "sites": W.WATER, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Copepod", "Time"), ("Ray", "Time"), ("Glasscud", "Mass"), ("Salp", "Time"), ("Seahorse", "Space"), ("Seahorse", "Charge"), ("Nettle", "Space"))]
HIVES = []
