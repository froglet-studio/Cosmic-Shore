"""The garden from below: carrots, beets, onions and garlic hang from the sky by their leaves, each as big as a tower.

A root keeps a summer for the winter, and every kind packs it differently. A carrot is a spike with a ring for every pause,
a beet a globe drawn to a tail, an onion coats inside coats, garlic a ring of cloves, ginger a hand that keeps growing
fingers, and a peanut buries its own fruit. The ground is overhead, and the core is the dark below.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "undergarden"
SEED = 463
NAME = "Under the Garden"
DESCRIPTION = "Carrots, beets, onions and ginger hang down from the ground above, each as big as a tower. Spiral round a spike, dive into a cut onion, and weave through the root hairs."
ORIGIN = {
    "maker": "living plants putting a summer away where the frost cannot reach it",
    "today": "plants in the game keep nothing back; what they eat, they become",
    "needs": "a plant that stores crystals below ground, fat after a rich round and thin after a poor one",
}
SKY = 1046.0
SPOTS = T.spread(27, 127, jitter=0.35)
KINDS = ("carrot", "onion", "beet", "carrot", "garlic", "ginger", "carrot", "beet", "peanut")
KIND = [KINDS[k % 9] for k in range(27)]
WEIGHT = {"carrot": 3.4, "onion": 4.4, "beet": 4.0, "garlic": 3.2, "ginger": 2.6, "peanut": 2.4}
DOMS = T.share([WEIGHT[x] * (1 + 0.01 * k) for k, x in enumerate(KIND)])


def tops(w, d, o, n, L, dom, k, broad=0.0):
    """What the garden sees: a tuft of leaves going up and out, cut short by the sky."""
    w.part = "top"
    for i in range(n):
        u = W.unit(T.round_about(d, i * math.tau / n + k) * 1.25 + d * 0.42)
        s = np.cross(d, u)
        c = d * SKY + W.unit(u - d * np.dot(u, d)) * 13
        w.rod([c + u * L * t + d * -L * 0.22 * t * t for t in np.linspace(0, 1, 5)], 8, 7, L / 3.2, dom, normal=d, taper=lambda t: 1.2 - 0.6 * t)
        for j in range(3):
            p = c + u * L * (0.42 + 0.27 * j) - d * L * 0.22 * (0.42 + 0.27 * j) ** 2
            for q in (-1, 1):
                h = W.unit(s * q + u * 0.6)
                l = (L * 0.34 if broad == 0 else L * 0.30) * (1 - 0.18 * j)
                w.plate(p + h * (4 + l / 2), d + s * q * 0.2, h, (13 if broad == 0 else 30, 3.5, l), W.BLUE if (i + j + k) % 9 == 0 and q > 0 else dom)


def hairs(w, at, d, r, n, dom, k, lo=0.25, hi=0.95):
    w.part = "hair"
    for i in range(n):
        t = lo + (hi - lo) * (i + 0.5) / n
        o = T.round_about(d, i * 2.39996 + k)
        q = np.cross(d, o)
        L = 52 + 34 * ((i * 0.618) % 1)
        p = at(t) + o * (r(t) + 3)
        w.rod([p + o * L * x - d * L * 0.55 * x * x + q * 9 * math.sin(4 * x + i) for x in np.linspace(0, 1, 5)], 5, 4.5, 24, dom, normal=d, taper=lambda x: 1.3 - 0.8 * x)


def carrot(w, d, o, k, dom):
    L = 520 + 40 * math.sin(k)
    at = lambda t: d * (SKY - L * t) + o * 26 * math.sin(2.4 * t) * t
    r = lambda t: 66 * (1 - t) ** 0.62 * (1 - 0.35 * math.exp(-t * 22)) + 3
    w.part = "carrot"
    T.stem(w, [at(t) for t in np.linspace(0, 1, 24)], lambda t: r(t) * (1 - 0.06 * (int(t * 19) % 3 == 0)), 11, 27, lambda j, i: W.BLUE if (j * 7 + i * 3) % 53 == 0 else dom, thick=7, stagger=0.5, long=0.90)
    hairs(w, at, d, r, 9, T.after(dom), k)
    tops(w, d, o, 5, 118, T.after(dom, 2), k)


def beet(w, d, o, k, dom):
    R = 104
    prof = lambda t: R * math.sin(math.pi * min(1, t * 1.62) ** 0.80) ** 0.75 if t < 0.50 else R * 0.70 * math.exp(-(t - 0.50) * 7.5) + 3
    L = 430
    at = lambda t: d * (SKY - 8 - L * t) + o * 40 * max(0, t - 0.5) ** 1.5
    w.part = "beet"
    T.stem(w, [at(t) for t in np.linspace(0.02, 1, 30)], lambda t: max(3, prof(0.02 + 0.98 * t)), 15, 26, lambda j, i: T.after(dom, 2) if j % 5 == 4 else dom, thick=7, stagger=0.5, long=0.88)
    hairs(w, at, d, lambda t: max(4, prof(t)), 7, T.after(dom), k, 0.5, 0.92)
    tops(w, d, o, 5, 124, T.after(dom, 2), k, broad=1)


def onion(w, d, o, k, dom):
    """Coats inside coats, with a quarter cut away so the inside can be flown."""
    c0 = d * (SKY - 158)
    a0 = k * 1.7
    w.part = "coat"
    for j, R in enumerate((138, 96, 56)):
        n = max(7, round(R / 7.6))
        rows = max(4, round(R / 17))
        f = lambda x: (math.sin(x) ** 0.85, math.cos(x) * (1.18 if math.cos(x) > 0 else 0.92))
        for i in range(n):
            a = (i + 0.5) * math.tau / n
            if a < 1.45 + 0.25 * j:                             # the cut
                continue
            u = T.round_about(d, a + a0)
            for m in range(rows):
                x0, x1 = 0.16 + (m + 0.04) / rows * 2.78, 0.16 + (m + 0.96) / rows * 2.78
                (r0, h0), (r1, h1) = f(x0), f(x1)
                p, q = c0 + (u * r0 + d * h0) * R, c0 + (u * r1 + d * h1) * R
                w.add((p + q) / 2, W.frame(q - p, u), (max(6, (r0 + r1) / 2 * R * math.tau / n * 0.86), 5, np.linalg.norm(q - p) * 0.95), dom if j != 1 else T.after(dom))
    w.part = "hair"
    for i in range(12):                                         # the beard of roots at the bottom
        u = T.round_about(d, i * math.tau / 12)
        b = c0 - d * 134 + u * 15
        w.rod([b + u * 74 * x - d * (84 + 24 * (i % 3)) * x ** 0.8 for x in np.linspace(0, 1, 5)], 5, 5, 26, T.after(dom, 2), normal=u, taper=lambda x: 1.2 - 0.7 * x)
    tops(w, d, o, 4, 112, T.after(dom, 2), k)


def garlic(w, d, o, k, dom):
    c0 = d * (SKY - 128)
    w.part = "clove"
    for i in range(7):
        u = T.round_about(d, i * math.tau / 7 + k)
        s = np.cross(d, u)
        for j in range(5):
            x = 0.22 + j / 5 * 2.55
            y = x + 0.46
            p, q = c0 + u * (32 + 62 * math.sin(x) ** 0.8) + d * 96 * math.cos(x), c0 + u * (32 + 62 * math.sin(y) ** 0.8) + d * 96 * math.cos(y)
            wide = 62 * math.sin((x + y) / 2) ** 0.7
            for z in (-1, 0, 1):
                w.add((p + q) / 2 + s * z * wide * 0.36 - u * abs(z) * 11, W.frame(q - p, u + s * z * 0.75), (wide * 0.36, 6, np.linalg.norm(q - p) * 0.93), T.after(dom) if j == 0 else dom)
    w.part = "hair"
    for i in range(14):
        u = T.round_about(d, i * math.tau / 14)
        b = c0 - d * 92 + u * 16
        w.rod([b + u * 46 * x - d * (76 + 30 * (i % 2)) * x for x in np.linspace(0, 1, 4)], 5, 5, 27, T.after(dom, 2), normal=u, taper=lambda x: 1.2 - 0.6 * x)
    tops(w, d, o, 4, 108, T.after(dom, 2), k)


def ginger(w, d, o, k, dom):
    """A hand that keeps growing fingers: short fat joints, each budding two more."""
    rng = np.random.default_rng(800 + k)
    todo = [(d * (SKY - 34), W.unit(o - d * 0.55), 0), (d * (SKY - 34), W.unit(-o - d * 0.75), 0)]
    while todo:
        c, g, n = todo.pop(0)
        L, r = 104 - 13 * n, 33 - 4.5 * n
        e = c + g * L
        if np.linalg.norm(e) < 520 or np.linalg.norm(e) > SKY + 10:
            g = W.unit(g + d * (1.2 if np.linalg.norm(e) < 520 else -1.2))
            e = c + g * L
        w.part = "ginger"
        T.stem(w, [c + g * L * t for t in np.linspace(0.05, 1, 6)], lambda t: r * (0.62 + 0.55 * math.sin(math.pi * (0.12 + 0.76 * t))), 7, 24, lambda j, i: T.after(dom) if j % 4 == 3 else dom, thick=7, stagger=0.5)
        if n < 3:
            s = W.unit(np.cross(g, W.unit(e)) + rng.normal(size=3) * 0.25)
            for q in (-1, 1):
                if n < 2 or q > 0:
                    todo.append((e, W.unit(g * 0.65 + s * q - d * 0.18), n + 1))
        elif rng.random() < 0.7:
            w.part = "hair"
            w.rod([e + g * 10 + (g - d) * 40 * x for x in np.linspace(0, 1, 4)], 6, 5, 24, T.after(dom, 2), normal=o)
    tops(w, d, o, 4, 116, T.after(dom, 2), k)


def peanut(w, d, o, k, dom):
    """Pegs that go down from the flowers and swell where it is dark: a waisted pod, netted, on each."""
    for i in range(6):
        u = T.round_about(d, i * math.tau / 6 + k)
        L = 170 + 250 * ((i * 0.618 + k * 0.37) % 1)
        a, b = d * SKY + u * 24, d * (SKY - L) + u * (88 + 26 * (i % 2))
        w.part = "peg"
        w.rod([a + (b - a) * t + u * 26 * math.sin(math.pi * t) for t in np.linspace(0, 1, 9)], 8, 7, 32, T.after(dom), normal=u)
        g = W.unit(u * 0.55 - d)
        w.part = "pod"
        T.stem(w, [b + g * 118 * t for t in np.linspace(0, 1, 9)], lambda t: 38 * (1 - 0.40 * math.exp(-((t - 0.5) / 0.15) ** 2)) * math.sin(math.pi * (0.10 + 0.80 * t)) ** 0.55, 9, 23, lambda j, m: T.after(dom, 2) if (j + m) % 4 == 0 else dom, thick=6, stagger=0.5, long=0.86)
    tops(w, d, o, 6, 116, T.after(dom, 2), k, broad=1)


MAKE = dict(carrot=carrot, beet=beet, onion=onion, garlic=garlic, ginger=ginger, peanut=peanut)


def crust(w):
    """The ground overhead: clods in a broken net, leaving the garden's light between them."""
    w.part = "clod"
    for i, d in enumerate(W.fibonacci(300)):
        if (SPOTS @ d).max() > math.cos(0.125) or (i * 7) % 5 == 0:
            continue
        o = T.round_about(d, i * 2.1)
        c = d * (1084 + 12 * math.sin(i * 1.7))
        for j in range(3):                                      # a lump of three faces, broken off along no line
            g = T.round_about(d, j * math.tau / 3 + i)
            z = 21 + 5 * math.sin(i * 2.3 + j)
            w.plate(c + g * z, W.unit(g * 0.9 - d * 0.7), np.cross(d, g) + g * 0.2, (40, 10, 46), W.TEAMS[i % 3])


def pebbles(w):
    """On the core, stones and a few sprouting seeds to plant round."""
    w.part = "stone"
    for i, d in enumerate(T.spread(54, 17, jitter=0.6)):
        o = T.round_about(d, i * 1.3)
        for j in range(5):
            g = T.round_about(d, j * math.tau / 5 + i)
            w.plate(d * (T.FLOOR + 14) + g * 21, W.unit(g + d * 0.75), np.cross(d, g), (25, 7, 23), W.TEAMS[i % 3])
        w.plate(d * (T.FLOOR + 27), d, o, (25, 6, 25), W.TEAMS[i % 3])
        b = T.ground(d, o, 88, 2)
        w.sow(b, b, W.BED)


def build(w):
    for k, d in enumerate(SPOTS):
        MAKE[KIND[k]](w, d, T.round_about(d, k * 2.3), k, DOMS[k])
        if k % 2:
            p = d * (SKY - 60) + T.round_about(d, k * 1.1) * 122
            w.sow(p, -d, W.LEDGE)
    crust(w)
    pebbles(w)
    # one team to a kind of thing, not to a plant: bark, leaf and fruit tell themselves apart from across the cell
    detail.paint(w, clod=W.BLUE, carrot=W.TEAMS[2], pod=W.TEAMS[2], beet=W.TEAMS[1], stone=W.TEAMS[1], peg=W.TEAMS[1], ginger=W.TEAMS[0], coat=W.TEAMS[0], top=W.TEAMS[0], clove=W.TEAMS[0], hair=W.TEAMS[0])


def spot(k, r, a, off):
    return (SPOTS[k] * r + T.round_about(SPOTS[k], a) * off).tolist()


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "carrot": {"pos": spot(0, 640, 1.0, 330), "target": spot(0, 830, 1.0, 0), "fov": 90},
    "onion": {"pos": spot(1, 820, 1.7 + 0.8, 330), "target": spot(1, 890, 0, 0), "fov": 86},
    "ginger": {"pos": spot(5, 700, 0.8, 300), "target": spot(5, 900, 0, 0), "fov": 90},
}
PARTS = {"nucleus": "Abitofftheside", "membrane": "Upperiscope", "cytoplasm": ("Acorn", "layers"), "sky": "Upwelling"}
FLORA = [
    {"species": "LanternCap", "element": "Charge", "count": 14, "cap": 20, "sites": W.BED, "scale": 0.8},
    {"species": "Morel", "element": "Mass", "count": 12, "cap": 18, "sites": W.BED, "scale": 0.7},
    {"species": "Trumpet", "element": "Space", "count": 10, "cap": 15, "sites": W.BED, "scale": 0.7},
    {"species": "Haircap", "element": "Time", "count": 14, "cap": 20, "sites": W.BED, "scale": 0.9},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ant", "Time"), ("Ant", "Charge"), ("StagBeetle", "Mass"), ("StagBeetle", "Time"), ("Armadillo", "Time"), ("Armadillo", "Space"), ("Firefly", "Time"))]
HIVES = [("Bee Hive", "Time")]
