"""A gorilla behind the core with one fist up and one just landed, telling the whole valley.

It is not cross. It is announcing.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "gorilla"
SEED = 619
NAME = "This Is a Good One"
DESCRIPTION = "A gorilla has found out what noise the core makes. One fist has just come down on it and the other is on its way, and you can see the sound going out in rings. Fly up one arm, over the shoulders and round behind the head, and get down the other arm before it lands."
PARTS = {"nucleus": "Shattered", "membrane": "Canopy", "cytoplasm": ("Leaf", "even"), "sky": "Tissue"}
ORIGIN = {
    "maker": "a living gorilla with a new drum",
    "today": "nothing in a cell makes a noise on purpose",
    "needs": "a sound that is also a place: rings that go out from a blow and push whatever they pass, so that a beat can be felt right across the cell",
}
Y = W.unit(np.array([0.0, 0.99, 0.12]))
Z = W.unit(np.array([0.12, 0.0, -0.99]) - Y * (np.array([0.12, 0.0, -0.99]) @ Y))
X = np.cross(Y, Z)
LEAF, FUR, SKIN_ = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def skin(w, body, n, pane, thick, look):
    """One plate deep, laid as hoops. `look(s, f, i, q)` gives a plate's part and colour, or None to leave it out."""
    for i in range(n):
        s = (i + 0.5) / n
        m = max(5, int(math.tau * math.sqrt((body.wide(s) ** 2 + body.tall(s) ** 2) / 2) / pane))
        L = np.linalg.norm(body.path(min(1, s + 0.5 / n)) - body.path(max(0, s - 0.5 / n)))
        g = W.unit(body.path(min(1, s + 0.01)) - body.path(max(0, s - 0.01)))
        for q in range(m):
            f = ((q + 0.5) / m * math.tau + math.pi) % math.tau - math.pi
            got = look(s, f, i, q)
            p = body.at(s, f, 0)
            if got is None or not 470 < np.linalg.norm(p) < 1140:
                continue
            w.part = got[0]
            w.plate(p, body.out(s, f), g, (np.linalg.norm(body.at(s, f + math.pi / m) - body.at(s, f - math.pi / m)) * 0.90, thick, L * 0.90), got[1])


def ball(w, o, axes, radii, n, size, dom, keep=lambda d: True):
    """An egg of plates. `axes` are its own right, up and forward."""
    a, u, k = axes
    for q, d in enumerate(W.fibonacci(n)):
        if keep(d):
            out = W.unit(a * d[0] / radii[0] + u * d[1] / radii[1] + k * d[2] / radii[2])
            w.plate(o + a * d[0] * radii[0] + u * d[1] * radii[1] + k * d[2] * radii[2], out, W.unit(u - out * (u @ out) + a * 1e-3), size, dom(q, d) if callable(dom) else dom)


def limb(w, P, wd, ht, rows, pane, back, name="fur", seed=2):
    body = B.Body(B.path(B.bezier(P, 40), 30), wd, ht, back=back)
    w.part = name
    B.tufts(w, body, rows, pane, lambda s, f, i, q: W.BLUE if (3 * i + 5 * q) % 19 == 0 else FUR, along=1, out=0.10, long=1.45, thick=17, seed=seed)
    return body


def fist(w, c, g, up, k, name):
    """A round fist: the back of the hand, four fingers curled over the front of it, and a thumb across."""
    g = W.unit(g)
    up = W.unit(up - g * (up @ g))
    x = np.cross(up, g)
    for j in range(4):
        r = c + x * (j - 1.5) * 50 * k + g * 40 * k
        for i in range(5):                                                 # each finger is a bow of joints
            f = 1.75 - 0.88 * i
            d = up * math.sin(f) + g * math.cos(f)
            w.part = name
            w.plate(r + d * 50 * k, d, np.cross(x, d), (41 * k, 22 * k, 36 * k), W.BLUE if i == 1 else SKIN_)
    w.part = name
    ball(w, c - g * 34 * k, (x, up, g), (98 * k, 54 * k, 62 * k), 44, (30 * k, 16, 30 * k), SKIN_, lambda d: d[2] < 0.35)
    for i in range(4):
        w.plate(c - up * (66 + 6 * math.sin(i)) * k + x * (72 - 38 * i) * k + g * (6 + 13 * i) * k, -up, x, (36 * k, 22 * k, 33 * k), SKIN_)


def gorilla(w):
    # the arm that has landed, and the arm that has not
    limb(w, [at(330, 500, -160), at(720, 640, 40), at(860, 300, 300), at(520, 300, 480)], [(0, 128), (0.35, 118), (0.6, 100), (0.85, 104), (1, 66)], [(0, 128), (0.35, 124), (0.6, 100), (0.85, 106), (1, 66)], 25, 50, Z, "arm", 3)
    fist(w, at(385, 255, 535), W.unit(-X * 0.85 - Y * 0.45 + Z * 0.05), W.unit(Y + Z * 0.5), 1.55, "hand")
    limb(w, [at(-330, 500, -160), at(-760, 420, 0), at(-900, 380, 240), at(-690, 640, 360)], [(0, 128), (0.35, 118), (0.6, 100), (0.85, 104), (1, 66)], [(0, 128), (0.35, 124), (0.6, 100), (0.85, 106), (1, 66)], 25, 50, Z, "arm", 4)
    fist(w, at(-625, 720, 400), W.unit(Z * 0.55 + X * 0.45 + Y * 0.45), W.unit(Y - X * 0.6), 1.6, "hand")
    for m in (-1, 1):
        limb(w, [at(m * 260, -480, -360), at(m * 640, -330, -120), at(m * 720, -480, 200), at(m * 470, -800, 270)], [(0, 140), (0.45, 128), (0.8, 80), (1, 62)], [(0, 140), (0.45, 128), (0.8, 80), (1, 62)], 20, 50, Z, "leg", 6 + m)
        c = at(m * 470, -858, 330)
        for j in range(5):
            g = W.unit(Z * 0.9 + X * ((j - 2) * 0.24 + m * 0.1))
            w.part = "foot"
            w.rod([c + X * (j - 2) * 38 + g * e for e in (-40, 6, 52, 92)], 36, 34, 44, SKIN_, normal=Y)
    w.part = "shoulders"
    ball(w, at(0, 612, -70), (X, Y, Z), (330, 92, 150), 190, (42, 18, 44), lambda q, d: W.BLUE if q % 17 == 0 else FUR, lambda d: d[1] > -0.35)
    back_ = B.Body(B.path([at(0, -560, -480), at(0, -120, -650), at(0, 300, -620), at(0, 560, -330)], 30), [(0, 260), (0.4, 330), (0.75, 400), (1, 300)], [(0, 100), (0.5, 120), (1, 120)], back=Z)
    skin(w, back_, 17, 62, 20, lambda s, f, i, q: ("chest", SKIN_ if abs(f) < 1.2 and 0.45 < s < 0.92 else FUR))


def head(w):
    c = at(20, 742, 170)
    look = W.unit(Z * 0.94 - Y * 0.24 + X * 0.10)
    up = W.unit(Y - look * (Y @ look))
    x = np.cross(up, look)
    ax = (x, up, look)
    for m in (-1, 1):
        e = c + x * m * 66 + up * 30 + look * 162
        w.part = "eye"
        w.plate(e + look * 24, look, up, (36, 14, 30), W.BLUE)
        w.ring(e + look * 12, look, 40, 22, 16, 9, LEAF, face="axis")
        w.part = "ear"
        w.ring(c + x * m * 186 + up * 10 + look * 40, W.unit(look + x * m * 0.5), 30, 24, 16, 8, SKIN_, face="axis")
    w.part = "brow"                                                        # one great shelf
    for j in range(7):
        u = (j - 3) / 3
        w.plate(c + x * u * 132 + up * (88 - 16 * u * u) + look * (182 - 40 * u * u), W.unit(look + up * 0.5 + x * u * 0.4), x, (44, 34, 41), FUR)
    w.part = "nose"
    for m in (-1, 1):
        w.ring(c + x * m * 34 - up * 34 + look * 196, W.unit(look + x * m * 0.25), 25, 23, 20, 8, SKIN_, face="axis")
    w.part = "mouth"                                                       # hooting: round, and pushed right out
    o = c - up * 118 + look * 176
    w.ring(o, look, 56, 40, 30, 12, SKIN_)
    w.ring(o - look * 30, look, 80, 36, 24, 14, SKIN_)
    w.plate(o - look * 44, look, up, (84, 12, 70), LEAF)
    w.part = "face"
    ball(w, c - up * 20 + look * 40, ax, (134, 128, 132), 120, (30, 14, 30), SKIN_, lambda d: d[2] > 0.25 and d[1] < 0.62)
    w.part = "crown"
    ball(w, c + up * 34 - look * 10, ax, (182, 176, 160), 230, (38, 16, 42), lambda q, d: W.BLUE if q % 17 == 0 else FUR, lambda d: d[2] < 0.42 or d[1] > 0.62)
    ball(w, c + up * 190 - look * 40, ax, (92, 66, 110), 60, (34, 15, 36), FUR, lambda d: d[1] > -0.1)


def sound(w):
    """The beat before this one, and the one before that."""
    for j, (r, z) in enumerate(((880, -330), (968, -300), (1052, -270))):
        n = int(2 * math.pi * r / 62)
        for i in range(n):
            f = 2 * math.pi * i / n
            if (i // 4 + j) % 5 == 4:                                      # it has already begun to break up
                continue
            d = X * math.cos(f) + Y * math.sin(f)
            w.part = "sound"
            w.plate(d * r + Z * z, W.unit(Z + d * 0.4), np.cross(Z, d), (46 - 9 * j, 16, 52), W.BLUE if j == 1 else LEAF)
    for j, r in enumerate((90, 150, 215)):                                 # and this one, where the fist came down
        c = at(330, 235, 440)
        g = W.unit(at(0.55, 0.40, 0.73))
        a, b = W.tangent_pair(g)
        n = 10 + 6 * j
        for i in range(n):
            f = 2 * math.pi * (i + 0.5 * j) / n
            p = c + g * (30 + 30 * j) + (a * math.cos(f) + b * math.sin(f)) * (r + 60)
            if 470 < np.linalg.norm(p) < 1140:
                w.part = "blow"
                w.plate(p, g, a * math.cos(f) + b * math.sin(f), (20, 13, 40), LEAF)


def ground(w):
    """Big leaves, flattened. It has been sitting here all morning."""
    rm = D.Room(w)
    n = 0
    for i in range(900):
        a, r = i * W.GOLDEN, 700 * math.sqrt((i + 0.5) / 900)
        p = at(r * math.cos(a), -930 + 0.00020 * r * r, r * math.sin(a))
        if not 600 < np.linalg.norm(p) < 1110 or not rm.free(p, 74, 4):
            continue
        g = W.unit(X * math.cos(i * 2.1) + Z * math.sin(i * 2.1))
        s_ = np.cross(Y, g)
        for j, wd in enumerate((26, 48, 54, 40, 20)):
            for m in (-1, 1):
                w.part = "leaf"
                w.plate(p + g * (j - 2) * 38 + s_ * m * (wd * 0.5 + 4), W.unit(Y - s_ * m * 0.3), g, (wd, 13, 34), W.BLUE if n % 4 == 0 else LEAF)
        rm.see()
        n += 1
        if n >= 60:
            break


def build(w):
    head(w)
    gorilla(w)
    sound(w)
    ground(w)
    B.first(w, "eye", "nose", "mouth", "brow", "ear", "face", "crown", "shoulders", "hand", "foot", "blow", "arm", "leg", "chest", "sound", "leaf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1160).tolist(), "target": at(0, 20, 0).tolist(), "fov": 110},
    "face": {"pos": at(120, 700, 1010).tolist(), "target": at(20, 720, 200).tolist(), "fov": 86},
    "fist": {"pos": at(330, 420, 1050).tolist(), "target": at(520, 160, 420).tolist(), "fov": 92},
    "up": {"pos": at(-640, 280, 980).tolist(), "target": at(-600, 720, 260).tolist(), "fov": 96},
}
FLORA = [
    {"species": "Fiddlehead", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "TreeFern", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Orchid", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Anthurium", "element": "Space", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Longhorn", "Charge"), ("Grasshopper", "Time"), ("Chameleon", "Mass"), ("TreeFrog", "Space"))]
HIVES = []
